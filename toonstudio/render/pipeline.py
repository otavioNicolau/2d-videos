"""Pipeline de produção de um episódio, cena a cena, com checkpoints por hash (só refaz o que mudou).

  validar → cenário → vozes (+visemas) → por cena: [timeline → desenhos (níveis) → OpenToonz (xsheet + tcomposer)
  → Godot (composição) → QA] → mixagem → montagem (FFmpeg) → pranchas de revisão.

Fluxo dos canais (23/11/2026): storyboard aprovado pelo usuário (`approval.storyboard`) = render DEFINITIVO
(sem etapa de candidato). Sem nenhuma aprovação humana (nem storyboard nem `approval.final_render`), sai como CANDIDATO.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ..animation import easing
from ..animation.timeline import compile_character, expose
from ..core.config import GODOT_PROJECT, LIBRARY, PROJECTS, ROOT, State, StudioError, file_sha, setting, sha, tool
from ..core.registry import character
from ..core.validate import load_background, validate
from ..integrations import opentoonz as ot

LEVEL_CANVAS = (1300, 1000)      # quadro padrão dos níveis (unidades) — igual para todos (câmera única no OpenToonz)
LEVEL_ANCHOR = (650, 900)
CODE_HASH_PATHS = [ROOT / "toonstudio" / "characters", ROOT / "toonstudio" / "animation", ROOT / "toonstudio" / "drawing"]


_TELA: dict = {}


def _tela_invisivel() -> dict | None:
    """11/12/2026 (usuário: "quando estiver renderizando não precisa mostrar a tela abrindo, atrapalha nas outras coisas
    que estou fazendo"): no WSLg a janela "Godot (Ubuntu)" ignorava o `--position` fora da tela, aparecia no canto do
    monitor e ROUBAVA O FOCO a cada plano (medido: só o Godot abre janela; OpenToonz e tcomposer não). Com o Xvfb
    instalado (`sudo apt install xvfb`), o Godot desenha numa tela virtual particular, invisível; sem ele, fica como antes.
    Um Xvfb por processo de build, aberto na 1ª composição e fechado no fim."""
    if "env" in _TELA:
        return _TELA["env"]
    _TELA["env"] = None
    xvfb = shutil.which("Xvfb")
    if not xvfb:
        print("  aviso: Xvfb não instalado — a janela do Godot vai aparecer no Windows (sudo apt install xvfb)", flush=True)
        return None
    import atexit
    import socket

    def conecta(n: int) -> bool:          # no WSL a pasta /tmp/.X11-unix é da tela do Windows (só leitura): o Xvfb
        s = socket.socket(socket.AF_UNIX)  # atende pelo socket ABSTRATO do Linux, que é o que o Godot (xcb) usa
        try:
            s.connect(f"\0/tmp/.X11-unix/X{n}")
            return True
        except OSError:
            return False
        finally:
            s.close()
    for n in range(91, 100):                                     # display livre só para este build
        if not Path(f"/tmp/.X{n}-lock").exists() and not conecta(n):
            break
    else:
        return None
    proc = subprocess.Popen([xvfb, f":{n}", "-screen", "0", "1920x1080x24", "-nolisten", "tcp"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        if conecta(n):
            break
        time.sleep(0.1)
    else:
        proc.terminate()
        print("  aviso: o Xvfb não abriu — a janela do Godot vai aparecer no Windows", flush=True)
        return None
    atexit.register(proc.terminate)
    env = {k: v for k, v in os.environ.items() if k != "WAYLAND_DISPLAY"}
    env["DISPLAY"] = f":{n}"
    _TELA["env"] = env
    return env


def _palavras_do_texto(ln: dict) -> list[dict]:
    """Legenda palavra a palavra com as palavras do TEXTO da letra (o que foi escrito) e só os TEMPOS do reconhecimento
    (usuário 25/11: a legenda mostrava "LUCAS! SOMBRA", "SIU!", "ESCANDIDINHO" — palavras do Whisper, sobras da linha
    vizinha). Cada palavra do texto pega o tempo da palavra reconhecida correspondente; as sem par são interpoladas."""
    import difflib
    import re
    norm = lambda t: re.sub(r"[^\wà-úÀ-Ú]", "", t.lower())
    toks = [t for t in ln.get("text", "").split() if norm(t)]
    ws = [w for w in ln.get("words", []) if norm(w["w"])]
    if not toks:
        return ws
    if [norm(t) for t in toks] == [norm(w["w"]) for w in ws]:
        return [{**w, "w": t} for t, w in zip(toks, ws)]
    s0, s1 = float(ln["s"]), float(ln["e"])
    ws = [w for w in ws if s0 - 0.3 <= float(w["s"]) <= s1 + 0.1] or ws
    sm = difflib.SequenceMatcher(None, [norm(t) for t in toks], [norm(w["w"]) for w in ws], autojunk=False)
    tempo: dict[int, tuple[float, float]] = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("equal", "replace") and (i2 - i1) == (j2 - j1):        # par a par (inclui grafia diferente: Siu/Psiu)
            for k in range(i2 - i1):
                tempo[i1 + k] = (float(ws[j1 + k]["s"]), float(ws[j1 + k]["e"]))
    for k in range(len(toks)):                                              # sem par: entre os vizinhos com tempo
        if k in tempo:
            continue
        ant = max([i for i in tempo if i < k], default=None)
        pos = min([i for i in tempo if i > k], default=None)
        a = tempo[ant][1] if ant is not None else s0
        b = tempo[pos][0] if pos is not None else s1
        livres = [i for i in range(k, (pos if pos is not None else len(toks)))]
        passo = max(0.05, (b - a) / max(1, len(livres)))
        for j, i in enumerate(livres):
            tempo[i] = (round(a + j * passo, 3), round(a + (j + 1) * passo, 3))
    return [{"w": t, "s": tempo[k][0], "e": tempo[k][1]} for k, t in enumerate(toks)]


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), msg, flush=True)


# ------------------------------------------------------------------ desenho dos níveis (paralelo)
def _draw_one(args):
    cid, pose, path, scale, seed, jitter = args
    ch = character(cid)
    ch.render_png(pose, path, scale=scale, seed=seed, jitter=jitter, canvas=LEVEL_CANVAS, anchor=LEVEL_ANCHOR)
    return path


class Episode:
    def __init__(self, slug: str):
        self.slug = slug
        self.dir = PROJECTS / slug
        self.ep = json.loads((self.dir / "episode.json").read_text(encoding="utf-8"))
        self.build = self.dir / "build"
        self.state = State(self.build / "state.json")
        self.fps = int(self.ep["fps"])
        self.W, self.H = self.ep["resolution"]
        self.scale = float(setting("render", "level_scale", 1.5))
        from ..core.canal import carregar, id_do_projeto
        try:
            raw = carregar(id_do_projeto(self.dir)).raw
        except Exception:
            raw = {}
        self.auto_escala = bool(raw.get("nivel_escala_auto"))
        # tremor de traço à mão (muda a cada desenho): 0,45 no canal da Laurinha; o Fofolucos é vetor liso (21/11: as
        # bordas "fervendo" pareciam baixa resolução)
        self.jitter = float(raw.get("tremor_traco", 0.45))
        self.report: dict = {"episode": self.ep["id"], "scenes": {}, "warnings": [], "lines": {}}

    # -------------------------------------------------------------- etapas
    def check(self) -> None:
        r = validate(self.ep)
        for w in r.warnings:
            log(f"aviso: {w}")
        self.report["warnings"] += r.warnings
        if not r.ok:
            raise StudioError("episódio inválido:\n  - " + "\n  - ".join(r.errors))
        sb = self.dir / "output" / "storyboard.json"
        board = json.loads(sb.read_text()) if sb.exists() else {}
        for s in self.ep["scenes"]:
            st = board.get(s["id"], {}).get("status", "sem storyboard")
            if st != "aprovado":
                note = board.get(s["id"], {}).get("notes", "")
                self.report["warnings"].append(f"storyboard {s['id']}: {st}{' — ' + note if note else ''}")
        log(f"validação ok ({len(self.ep['scenes'])} cenas)")

    def background(self) -> dict[str, dict]:
        """Todos os cenários usados (episódio + por cena), construídos sob demanda pelo registro."""
        from ..backgrounds import registry
        ids = {self.ep["background"]}
        for s in self.ep["scenes"]:
            for u in [s, *s.get("panels", [])]:
                if u.get("background"):
                    ids.add(u["background"])
        out = {}
        for bid in sorted(ids):
            out[bid] = registry.ensure(bid, scale=self.scale)
        return out

    def song(self) -> dict | None:
        """Análise da música (clipes): batidas, palavras, voz isolada. None em episódios sem trilha."""
        st = self.ep.get("soundtrack")
        if not st:
            return None
        sp = self.dir / st.get("analysis", "analise/song.json")
        if not sp.exists():
            raise StudioError(f"música sem análise: rode `toonstudio song analyze {self.slug}`")
        song = json.loads(sp.read_text(encoding="utf-8"))
        beats = song["beats"]
        if st.get("beat_grid", "half") == "half":
            beats = beats[song.get("downbeat_phase", 0) % 2::2]
        song["grid"] = beats
        return song

    def voices(self) -> dict[str, dict]:
        """Gera/recupera todas as falas. Retorna {chave: {wav, cues, duration, …}}."""
        from ..audio import voice as V
        lines = {}
        adir = self.build / "audio" / "lines"
        adir.mkdir(parents=True, exist_ok=True)
        try:
            for s in self.ep["scenes"]:
                for d in s.get("dialog", []):
                    vc = self.ep["cast"][d["who"]].get("voice")
                    if not vc:
                        raise StudioError(f"{d['who']} fala em {s['id']} mas não tem voz no elenco")
                    k = V.line_key(d["text"], vc, d.get("emotion", []))
                    wav, meta_p, cues_p = adir / f"{k}.wav", adir / f"{k}.json", adir / f"{k}.visemes.json"
                    if not (wav.exists() and meta_p.exists() and cues_p.exists()):
                        log(f"voz {d['who']}: “{d['text']}”")
                        meta = V.synth_line(d["text"], vc, d.get("emotion", []), wav, takes=5, log=log)
                        meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=2))
                        V.visemes(wav, d["text"], cues_p)
                    meta = json.loads(meta_p.read_text())
                    cues = [(c["start"], c["value"]) for c in json.loads(cues_p.read_text())["mouthCues"]]
                    if meta.get("warning"):
                        self.report["warnings"].append(f"{s['id']} {d['who']}: {meta['warning']} (ouvido: “{meta['heard']}”)")
                    lines[f"{s['id']}:{d['t']}"] = {"wav": str(wav), "cues": cues, **meta}
        finally:
            V.shutdown()
        self.report["lines"] = {k: {kk: v[kk] for kk in ("text", "heard", "similarity", "duration")} for k, v in lines.items()}
        return lines

    # -------------------------------------------------------------- cena
    def _nivel_escala(self, s: dict) -> float:
        """Resolução dos desenhos do plano. Padrão: level_scale (1,5). Canais com `nivel_escala_auto` (Fofolucos, 21/11:
        closes de 2,3x saíam serrilhados) desenham cada plano no tamanho em que ele aparece na tela: zoom máximo
        (+ batida/soco) × maior profundidade, entre o padrão e 3,0 — nítido no close sem pesar os planos abertos."""
        if not self.auto_escala:
            return self.scale
        cam = s.get("camera", {})
        beat = cam.get("beat") or {}
        z = max([k["zoom"] for k in cam.get("keys", [])] or [1.0])
        z *= (1 + float(beat.get("bar_zoom", 0.0))) * (1 + float(beat.get("pulse", 0.0)))
        z *= 1 + max([p.get("zoom", 0.2) for p in cam.get("punch", [])] or [0.0])
        d = 1.0
        for spec in s.get("characters", {}).values():
            d = max(d, float(spec.get("start", {}).get("depth", 1.0)),
                    *[float(k.get("pose", k).get("depth", 0)) for k in spec.get("keys", [])])
        return max(self.scale, min(3.0, math.ceil(z * d * 4) / 4))

    def scene(self, s: dict, bgs: dict, lines: dict, force: bool = False, offset: float = 0.0, song: dict | None = None) -> Path:
        if s.get("panels"):
            return self._split_scene(s, bgs, lines, force, offset, song)
        sid = s["id"]
        sdir = self.build / "scenes" / sid
        scale = self._nivel_escala(s)
        n = int(round(s["duration"] * self.fps))
        bg_id = s.get("background", self.ep["background"])
        bg = bgs[bg_id]
        perf = {**s.get("characters", {}), **s.get("props", {})}
        line_meta = {k: {"cues": v["cues"], "duration": v["duration"]} for k, v in lines.items() if k.startswith(sid + ":")}
        # música: tempo da cena na música, grade de batidas local e bocas do canto
        g0 = (self.ep["soundtrack"]["start"] + offset) if song else 0.0
        beats_local = [b - g0 for b in song["grid"] if -2 <= b - g0 <= s["duration"] + 2] if song else []
        sing_cues = self._sing(s, song, g0) if song else {}
        h = sha({"scene": s, "cast": {w: self.ep["cast"][w] for w in perf}, "lines": line_meta, "fps": self.fps,
                 "res": [self.W, self.H], "scale": scale, **({"jitter": self.jitter} if self.jitter != 0.45 else {}), "code": file_sha(*CODE_HASH_PATHS), "v": 4,
                 "godot": file_sha(GODOT_PROJECT / "compositor.gd"), "bg": [bg_id, bg.get("layers")],
                 "beats": [round(b, 3) for b in beats_local], "sing": sing_cues})
        comp_dir = sdir / "comp"
        qa_p = sdir / "qa.json"
        if not force and self.state.fresh(f"scene:{sid}", h, comp_dir / f"{n:06d}.png"):
            try:                                        # cena interrompida no meio da gravação: qa.json vazio → refaz
                self.report["scenes"][sid] = json.loads(qa_p.read_text()) if qa_p.exists() else {}
                log(f"{sid}: sem mudanças (cache)")
                return comp_dir
            except json.JSONDecodeError:
                log(f"{sid}: cache incompleto (render interrompido) — refazendo")
        log(f"{sid}: animando ({n} quadros)")
        qa = {"frames": n, "performers": {}, "issues": []}
        tracks, columns = {}, []
        for who, spec in perf.items():
            cid = self.ep["cast"][who]["character"]
            ch = character(cid)
            spans = []
            for d in s.get("dialog", []):
                if d["who"] == who:
                    L = lines[f"{sid}:{d['t']}"]
                    spans.append((d["t"], d["t"] + L["duration"], [(d["t"] + t, v) for t, v in L["cues"]]))
            for sp_ in sing_cues.get(who, []):
                spans.append(tuple(sp_))
            tl = compile_character(ch, spec, self.fps, s["duration"], spans, beats=beats_local)
            cells, drawings, stage = expose(tl, _campos_do_objeto(ch, spec))
            ldir = sdir / "levels" / who
            if ldir.exists():
                shutil.rmtree(ldir)
            ldir.mkdir(parents=True)
            jobs = [(cid, d, str(ldir / f"{who}.{i + 1:04d}.png"), scale, i, self.jitter) for i, d in enumerate(drawings)]
            with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 1)) as ex:
                list(ex.map(_draw_one, jobs, chunksize=4))
            (ldir / "drawings.json").write_text(json.dumps(drawings, default=str))
            columns.append({"name": who, "level_dir": str(ldir), "cells": cells})
            tracks[who] = {"stage": stage, "z": int(spec.get("start", {}).get("z", spec.get("z", 1)))}
            hidden = [i + 1 for i in range(n) if drawings[cells[i] - 1].get("hidden", 0) > 0.5]
            qa["performers"][who] = {"drawings": len(drawings), "hidden_frames": hidden,
                                     "exposure": {"1s": sum(1 for i in range(1, n) if cells[i] != cells[i - 1])}}
            log(f"  {who}: {len(drawings)} desenhos únicos para {n} quadros")
        # OpenToonz: cena de edição + cenas de render
        edit = sdir / f"{sid}.tnz"
        prev = self.state.data.get(f"tnz:{sid}")
        if edit.exists() and prev and ot.scene_hash(edit) != prev:
            manual = ot.read_cells(edit)
            for c in columns:
                if c["name"] in manual:
                    log(f"  {c['name']}: usando timing editado à mão no OpenToonz")
                    c["cells"] = (manual[c["name"]] + [manual[c["name"]][-1]] * n)[:n]
            qa["issues"].append("timing de cena editado no OpenToonz foi respeitado")
        log(f"  OpenToonz: montando xsheet ({len(columns)} colunas)")
        render_scenes = ot.build_scenes(edit, sdir / "otscenes", columns)
        cw, chh = int(LEVEL_CANVAS[0] * scale), int(LEVEL_CANVAS[1] * scale)
        for p in [edit, *render_scenes.values()]:
            ot.patch_camera(p, cw, chh, self.fps)
        self.state.mark(f"tnz:{sid}", ot.scene_hash(edit))
        performers = []
        from concurrent.futures import ThreadPoolExecutor
        log(f"  tcomposer: {', '.join(c['name'] for c in columns)} (em paralelo)")
        with ThreadPoolExecutor(max_workers=max(1, min(3, len(columns)))) as tp:      # cena só de cenário: 0 colunas
            rendered = dict(zip([c["name"] for c in columns],
                                tp.map(lambda c: ot.render(render_scenes[c["name"]], sdir / "otrender" / c["name"], n), columns)))
        for c in columns:
            who = c["name"]
            out = sdir / "otrender" / who
            frames = rendered[who]
            self._qa_level(qa, who, c["cells"], Path(c["level_dir"]), frames)
            st = tracks[who]["stage"]
            vis = [True] * n
            performers.append({"name": who, "dir": str(out), "pattern": "f.%04d.png",
                               "anchor": [LEVEL_ANCHOR[0] * scale, LEVEL_ANCHOR[1] * scale],
                               "level_scale": scale, "z": tracks[who]["z"],
                               "track": [[st[i]["x"], st[i]["y"], st[i].get("depth", 1.0), vis[i]] for i in range(n)]})
        # câmera por quadro
        cam = self._camera(s, n, song, g0)
        fade = [0.0] * n
        if s.get("transition_out") == "fade":
            k = int(0.7 * self.fps)
            for i in range(n - k, n):
                fade[i] = (i - (n - k) + 1) / k
        if s.get("escurece"):                      # luz baixando/voltando (noite): véu escuro de a0 a a1 ao longo da cena
            a0, a1 = (float(v) for v in s["escurece"])
            for i in range(n):
                fade[i] = max(fade[i], a0 + (a1 - a0) * i / max(1, n - 1))
        if s is self.ep["scenes"][0] and not s.get("sem_fade_in"):   # abertura do canal começa já na 1ª batida
            k = int(0.4 * self.fps)
            for i in range(k):
                fade[i] = max(fade[i], 1 - (i + 1) / k)
        bgdir = LIBRARY / "backgrounds" / bg_id / "layers"
        # impulso da batida por quadro (pulso do fundo, partículas)
        beat_hit = [0.0] * n
        if song:
            from ..animation.cycles import beat_phase
            for i in range(n):
                _, u = beat_phase(g0 + i / self.fps, song["grid"])
                beat_hit[i] = round(math.exp(-7.0 * max(0.0, u)), 3)
        pulse = float(s.get("bg_pulse", 0.0))
        layers = []
        for l in bg["layers"]:
            L = {"file": str(bgdir / l["file"]), "parallax": l["parallax"], "z": l["z"],
                 "scale": l.get("scale_override", bg["scale"])}
            if l.get("fixed"):
                L.update({"fixed": True, "center": bool(l.get("center")),
                          "x": 0.0 if l.get("center") else -(l["width"] - self.W) / 2,
                          "y": 0.0 if l.get("center") else -(l["height"] - self.H) / 2})
            if l.get("spin_per_beat") and song:
                from ..animation.cycles import beat_phase
                ang = []
                for i in range(n):
                    k_, u = beat_phase(g0 + i / self.fps, song["grid"])
                    ang.append(round(l["spin_per_beat"] * (k_ + (1 - (1 - min(u, 1)) ** 3)), 3))
                L["angles"] = ang
            if l.get("fixed") and (l.get("scroll") or pulse):
                vx, vy, px, py = (l.get("scroll") or [0, 0, 0, 0])
                anim = []
                for i in range(n):
                    tt = i / self.fps
                    dx = (px / 2 - (tt * vx) % px) if px else 0.0
                    dy = (py / 2 - (tt * vy) % py) if py else 0.0
                    k_ = 1 + pulse * beat_hit[i]
                    if not l.get("center"):        # escala em torno do centro da camada, não do canto
                        dx -= (k_ - 1) * l["width"] / 2
                        dy -= (k_ - 1) * l["height"] / 2
                    anim.append([round(dx, 2), round(dy, 2), round(k_, 5)])
                L["anim"] = anim
            layers.append(L)
        flash = [0.0] * n
        if s.get("flash_in"):
            for i, a in enumerate((1.0, 0.85, 0.6, 0.38, 0.2, 0.08)):
                if i < n:
                    flash[i] = a
        particles = []
        for k_, fx in enumerate(s.get("fx", [])):
            spec = {"type": fx} if isinstance(fx, str) else dict(fx)
            spec.setdefault("count", {"bolhas": 14, "confete": 60, "estrelas": 18, "coracoes": 14, "notas": 14, "chuva": 70, "neve": 34, "calor": 12}.get(spec["type"], 12))
            spec.setdefault("seed", 7 + k_ * 13 + len(sid))
            particles.append(spec)
        job = {"resolution": [self.W, self.H], "fps": self.fps, "frames": n, "camera": cam, "fade": fade, "flash": flash,
               "layers": layers, "performers": performers, "particles": particles, "beat_hit": beat_hit}
        jp = sdir / "job.json"
        jp.write_text(json.dumps(job))
        self._godot(jp, comp_dir, n)
        self._qa_comp(qa, comp_dir, n)
        (sdir / "qa.json").write_text(json.dumps(qa, indent=2, ensure_ascii=False))
        self.report["scenes"][sid] = qa
        self.state.mark(f"scene:{sid}", h)
        return comp_dir

    def _split_scene(self, s: dict, bgs: dict, lines: dict, force: bool, offset: float, song: dict | None) -> Path:
        """Tela dividida: cada painel é uma sub-cena completa (personagens, cenário, câmera, efeitos)."""
        from PIL import Image
        from .post import split_frame
        n = int(round(s["duration"] * self.fps))
        dirs = []
        for k, pn in enumerate(s["panels"]):
            sub = {**pn, "id": f"{s['id']}__p{k}", "duration": s["duration"]}
            for key in ("flash_in", "transition_in"):
                sub.pop(key, None)
            dirs.append(self.scene(sub, bgs, lines, force, offset, song))
        comp = self.build / "scenes" / s["id"] / "comp"
        if comp.exists():                    # quadros antigos de uma versão mais longa do plano dessincronizariam o vídeo
            shutil.rmtree(comp)
        comp.mkdir(parents=True)
        layout = s.get("layout", "diagonal")
        log(f"{s['id']}: tela dividida ({layout}, {len(dirs)} painéis)")
        for i in range(n):
            ims = [Image.open(d / f"{i + 1:06d}.png").convert("RGB") for d in dirs]
            split_frame(ims, layout, i / self.fps).convert("RGBA").save(comp / f"{i + 1:06d}.png", compress_level=1)
        self.report["scenes"][s["id"]] = {"frames": n, "panels": len(dirs), "issues": []}
        return comp

    def _sing(self, s: dict, song: dict, g0: float) -> dict[str, list]:
        """Bocas do canto: Rhubarb na voz isolada, só nos trechos marcados em `sing` (tempo local da cena)."""
        from ..audio import song as songmod
        out: dict[str, list] = {}
        cdir = self.build / "audio" / "sing"
        cdir.mkdir(parents=True, exist_ok=True)
        for k, sg in enumerate(s.get("sing", [])):
            a, b = g0 + sg["from"], g0 + sg["to"]
            text = " ".join(w["w"] for w in song["words"] if a - 0.1 <= w["s"] < b) or "a"
            cp = cdir / f"{s['id']}_{sg['who']}_{k}_{a:.2f}_{b:.2f}.json"
            if cp.exists():
                cues = [tuple(c) for c in json.loads(cp.read_text())]
            else:
                cues = songmod.sung_visemes(Path(song["files"]["vocals"]), a, b, text, cdir / "tmp_rhubarb.json")
                cp.write_text(json.dumps(cues))
            out.setdefault(sg["who"], []).append([sg["from"], sg["to"], [[round(t - g0, 3), v] for t, v in cues]])
        return out

    def _check_dialog_fits(self, lines: dict) -> None:
        """A fala gerada tem duração real: ela precisa caber no plano (senão a boca para no corte e o som invade o próximo)."""
        errs = []
        for s in self.ep["scenes"]:
            for d in s.get("dialog", []):
                end = d["t"] + lines[f"{s['id']}:{d['t']}"]["duration"]
                if end > s["duration"] - 0.05:
                    errs.append(f"{s['id']}: “{d['text']}” termina em {end:.2f}s, mas o plano tem {s['duration']}s "
                                f"(aumente a duração para ≥ {end + 0.25:.2f}s ou antecipe a fala)")
        if errs:
            raise StudioError("falas que não cabem no plano:\n  - " + "\n  - ".join(errs))

    def _camera(self, s: dict, n: int, song: dict | None = None, g0: float = 0.0) -> list[list[float]]:
        """Câmera por quadro: chaves com easing + tremores + (clipes) dinâmica na batida:
        pulso de zoom em cada batida, aproximar/afastar alternado por compasso, balanço lateral, quique vertical
        e "socos" de zoom (punch) em instantes marcados."""
        keys = s["camera"]["keys"]
        dyn = s["camera"].get("beat") if song else None
        punches = s["camera"].get("punch", [])
        from ..animation.cycles import beat_phase
        out = []
        rng = np.random.default_rng(len(s["id"]))
        shakes = s["camera"].get("shake", [])
        for i in range(n):
            t = i / self.fps
            k0 = keys[0]
            val = (k0["x"], k0["y"], k0["zoom"])
            for a, b in zip(keys, keys[1:]):
                if a["t"] <= t <= b["t"]:
                    u = (t - a["t"]) / max(1e-6, b["t"] - a["t"])
                    e = easing.get(b.get("ease", "inout"))(u)
                    val = tuple(a[c] + (b[c] - a[c]) * e for c in ("x", "y", "zoom"))
                    break
                if t > b["t"]:
                    val = (b["x"], b["y"], b["zoom"])
            x, y, z = val
            if dyn:
                bi, u = beat_phase(g0 + t, song["grid"])
                hit = math.exp(-7.0 * max(0.0, u))
                z *= 1 + float(dyn.get("pulse", 0.0)) * hit
                bz = float(dyn.get("bar_zoom", 0.0))
                if bz:      # a cada compasso (4 batidas) alterna perto/longe, com transição suave na virada
                    bar, frac = divmod(bi + u, 4)
                    target = 1 + bz if int(bar) % 2 == 0 else 1.0
                    prev = 1.0 if int(bar) % 2 == 0 else 1 + bz
                    e = easing.inout(min(1.0, frac / 0.6))
                    z *= prev + (target - prev) * e
                sw = float(dyn.get("sway", 0.0))
                x += sw * math.sin(math.pi * (bi + u) / 2)
                y += float(dyn.get("bounce", 0.0)) * hit
            for pu in punches:      # soco de zoom: entra rápido, volta com overshoot
                if pu["t"] <= t <= pu["t"] + pu.get("dur", 0.5):
                    q = (t - pu["t"]) / pu.get("dur", 0.5)
                    env = easing.ease_out(q / 0.25) if q < 0.25 else 1 - easing.back((q - 0.25) / 0.75)
                    z *= 1 + pu.get("zoom", 0.2) * env
            for sh in shakes:
                if sh["t"] <= t <= sh["t"] + sh["dur"]:
                    amp = max(0.0, sh["amp"] * (1 - (t - sh["t"]) / sh["dur"]))      # arredondamento no último quadro
                    x += rng.uniform(-amp, amp)
                    y += rng.uniform(-amp, amp)
            out.append([round(x, 2), round(y, 2), round(z, 4)])
        return out

    def _godot(self, job: Path, out_dir: Path, n: int) -> None:
        if out_dir.exists():
            shutil.rmtree(out_dir)
        out_dir.mkdir(parents=True)
        tmp = out_dir / "raw"
        tmp.mkdir()
        log(f"  Godot: compondo {n} quadros")
        t = time.time()
        override = GODOT_PROJECT / "override.cfg"
        if (self.W, self.H) != (1920, 1080):        # o Movie Maker grava no tamanho de tela do projeto (fixo na abertura):
            override.write_text(                     # vídeo vertical (Short) usa override.cfg só durante esta gravação
                "[display]\n\n"
                f"window/size/viewport_width={self.W}\nwindow/size/viewport_height={self.H}\n"
                f"window/size/window_width_override={self.W // 4}\nwindow/size/window_height_override={self.H // 4}\n",
                encoding="utf-8")
        try:
            # 30/11 (usuário: "você consegue ocultar essa tela do render?" → opção 1 autorizada): a janela do compositor
            # abre FORA da área visível do monitor; os quadros gravados são os mesmos (conferido pixel a pixel)
            env = _tela_invisivel()                  # 11/12: tela virtual (Xvfb) → nenhuma janela no Windows
            extra = ["--display-driver", "x11"] if env else []
            p = subprocess.run([tool("godot"), "--path", str(GODOT_PROJECT), *extra, "--position", "-10000,-10000",
                                "--write-movie", str(tmp / "f.png"),
                                "--fixed-fps", str(self.fps), "--", f"--job={job}"], capture_output=True, timeout=1800,
                               env=env)
        finally:
            if override.exists():
                override.unlink()
        outp = (p.stdout + p.stderr).decode("utf-8", "replace")
        if "COMPOSITOR_ERROR" in outp or "SCRIPT ERROR" in outp or "Parse Error" in outp:
            raise StudioError("Godot falhou:\n" + "\n".join(l for l in outp.splitlines() if "ERROR" in l or "Error" in l)[:2000])
        raw = sorted(tmp.glob("f*.png"))
        if len(raw) < n:
            raise StudioError(f"Godot gravou {len(raw)} de {n} quadros:\n{outp[-1500:]}")
        for i in range(n):
            raw[i].rename(out_dir / f"{i + 1:06d}.png")
        shutil.rmtree(tmp)
        log(f"  Godot: {n} quadros em {time.time() - t:.1f}s")

    # -------------------------------------------------------------- QA
    def _qa_level(self, qa, who, cells, level_dir: Path, frames: list[Path]) -> None:
        from PIL import Image, ImageChops
        issues = qa["issues"]
        # 1) render do OpenToonz == desenho de origem (amostra): pixel a pixel
        for row in sorted({0, len(cells) // 2, len(cells) - 1}):
            src = level_dir / f"{who}.{cells[row]:04d}.png"
            a = Image.open(frames[row]).convert("RGBA")
            b = Image.open(src).convert("RGBA")
            if a.size != b.size:
                issues.append(f"{who}: quadro {row + 1} com tamanho {a.size} ≠ desenho {b.size}")
                continue
            diff = max(e[1] for e in ImageChops.difference(a, b).getextrema())
            if diff > 8:
                issues.append(f"{who}: render do OpenToonz difere do desenho no quadro {row + 1} (dif. máx {diff})")
        # 2) quadros vazios (personagem sumindo)
        empty = [i + 1 for i, f in enumerate(frames) if Image.open(f).getchannel("A").getbbox() is None]
        hidden = set(qa["performers"][who].get("hidden_frames", []))
        empty_unexpected = [i for i in empty if i not in hidden]
        if empty_unexpected:
            empty = empty_unexpected
            issues.append(f"{who}: {len(empty)} quadros vazios (ex.: {empty[:5]})")
        qa["performers"][who]["empty_frames"] = len(empty)

    def _qa_comp(self, qa, comp_dir: Path, n: int) -> None:
        from PIL import Image
        got = len(list(comp_dir.glob("*.png")))
        if got != n:
            qa["issues"].append(f"composição com {got} quadros (esperado {n})")
        # quadros pretos/congelados inesperados
        prev = None
        frozen = 0
        for i in range(0, n, max(1, n // 24)):
            im = Image.open(comp_dir / f"{i + 1:06d}.png").convert("L").resize((96, 54))
            arr = np.asarray(im, dtype=np.float32)
            if arr.mean() < 6 and i > 0.4 * self.fps and i < n - 0.8 * self.fps:
                qa["issues"].append(f"quadro {i + 1} quase preto")
            if prev is not None and np.abs(arr - prev).mean() < 0.05:
                frozen += 1
            prev = arr
        qa["frozen_samples"] = frozen

    # -------------------------------------------------------------- áudio e montagem
    def mix(self, lines: dict) -> Path:
        st = self.ep.get("soundtrack")
        if st:
            # clipe: o áudio é a música original — só recortamos o trecho numa CÓPIA (o arquivo original não é tocado)
            out = self.build / "audio" / "trilha_trecho.wav"
            out.parent.mkdir(parents=True, exist_ok=True)
            dur = st["end"] - st["start"]
            af = []
            if st.get("fade_out"):
                af.append(f"afade=t=out:st={dur - st['fade_out']:.3f}:d={st['fade_out']:.3f}")
            cmd = [tool("ffmpeg"), "-y", "-loglevel", "error", "-ss", f"{st['start']:.3f}", "-t", f"{dur:.3f}",
                   "-i", str(self.dir / st["file"]), "-ar", "48000", "-ac", "2"]
            if af:
                cmd += ["-af", ",".join(af)]
            subprocess.run(cmd + [str(out)], check=True)
            return out
        from ..audio import mixer
        return mixer.mix_episode(self, lines)

    def _overlays(self, out_dir: Path) -> list[str]:
        """Filtros de texto/marca: letra palavra a palavra, aviso inicial, rodapé e logo (clipes)."""
        from . import brand
        ov = self.ep.get("overlays", {})
        cap = self.ep.get("captions")
        st = self.ep.get("soundtrack")
        total = sum(s["duration"] for s in self.ep["scenes"])
        lines = []
        if cap and st:
            data = json.loads((self.dir / cap["lyrics"]).read_text(encoding="utf-8"))
            for ln in data["lines"]:
                ws = [{"w": w["w"], "s": w["s"] - st["start"], "e": w["e"] - st["start"]} for w in _palavras_do_texto(ln)]
                if ws and ws[-1]["e"] > 0 and ws[0]["s"] < total:
                    lines.append({"s": ws[0]["s"], "e": ln["e"] - st["start"], "words": ws})
        if not (lines or ov.get("card") or ov.get("footer") or ov.get("logo") or any(s.get("callouts") for s in self.ep["scenes"])):
            return []
        callouts, off = [], 0.0
        for s in self.ep["scenes"]:
            for c in s.get("callouts", []):
                callouts.append({**c, "t": off + c["t"]})
            off += s["duration"]
        assf = brand.ass(self.build / "textos.ass", self.W, self.H, lines, ov.get("card"), ov.get("footer"), total,
                         float(ov.get("card_dur", 5.0)), callouts)
        filt = f"ass={assf}:fontsdir={LIBRARY / 'fonts'}"
        if ov.get("logo"):
            ch = ov.get("channel", ["LAURINHA", "e Luisinho"])
            if ov.get("logo_png") and Path(ov["logo_png"]).exists():          # canal com logo em imagem (Fofolucos)
                from PIL import Image
                im = Image.open(ov["logo_png"]).convert("RGBA")
                bb = im.getbbox()
                im = im.crop(bb) if bb else im
                im = im.resize((int(im.width * 96 / im.height), 96), Image.LANCZOS)
                lg = self.build / "logo.png"
                im.save(lg)
            else:
                lg = brand.logo(self.build / "logo.png", height=118, line1=ch[0], line2=ch[1])
            # -loop 1: a logo (imagem parada) vale para o vídeo inteiro, mesmo se o filtro reiniciar
            return ["-loop", "1", "-i", str(lg), "-filter_complex", f"[0:v][2:v]overlay=28:14:shortest=1[l];[l]{filt}[v]",
                    "-map", "[v]"]
        return ["-vf", filt, "-map", "0:v"]

    def assemble(self, wav: Path) -> Path:
        ap = self.ep.get("approval", {})
        approved = bool(ap.get("final_render") or ap.get("storyboard"))   # 23/11: storyboard aprovado → definitivo
        out_dir = self.dir / "output"
        out_dir.mkdir(exist_ok=True)
        seq = self.build / "episode_frames"
        if seq.exists():
            shutil.rmtree(seq)
        seq.mkdir()
        from .post import apply_transition
        k = 0
        prev_last = None
        trdir = self.build / "transitions"
        if trdir.exists():
            shutil.rmtree(trdir)
        for s in self.ep["scenes"]:
            frames = sorted((self.build / "scenes" / s["id"] / "comp").glob("*.png"))
            want = int(round(s["duration"] * self.fps))
            if len(frames) != want:          # trava de sincronia: cada plano entra com a duração exata dele
                log(f"AVISO {s['id']}: {len(frames)} quadros na pasta, {want} esperados — usando {min(len(frames), want)}")
                self.report["warnings"].append(f"{s['id']}: {len(frames)} quadros (esperado {want})")
                frames = frames[:want]
            tr = s.get("transition_in")
            repl = {}
            if tr and prev_last is not None:
                nt = max(1, int(round(float(tr.get("dur", 0.4)) * self.fps)))
                repl = apply_transition(prev_last, frames, tr["type"], nt, trdir)
            for i, f in enumerate(frames):
                k += 1
                os.link(repl.get(i, f), seq / f"{k:06d}.png")
            prev_last = frames[-1] if frames else prev_last
        name = f"{self.ep['id']}{'' if approved else '_CANDIDATO'}.mp4"
        mp4 = out_dir / name
        log(f"FFmpeg: montando {k} quadros → {mp4.name}")
        extra = self._overlays(out_dir)
        vmap = extra if extra else ["-map", "0:v"]
        subprocess.run([tool("ffmpeg"), "-y", "-loglevel", "error", "-framerate", str(self.fps), "-i", str(seq / "%06d.png"),
                        "-i", str(wav), *vmap, "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                        "-pix_fmt", "yuv420p", "-r", str(self.fps), "-c:a", "aac", "-b:a", "192k", "-shortest",
                        "-movflags", "+faststart", str(mp4)], check=True)
        shutil.rmtree(seq)
        return mp4

    def run(self, only: list[str] | None = None, force: bool = False) -> Path:
        t0 = time.time()
        self.check()
        # render interrompido (sessão fechada no meio) deixa .json vazios no cache: a cena inteira é refeita
        for vazio in self.build.rglob("*.json") if self.build.exists() else []:
            if vazio.stat().st_size == 0:
                cena = next((pp for pp in vazio.parents if pp.parent.name == "scenes"), None)
                log(f"cache incompleto: {vazio.relative_to(self.build)} — refazendo")
                vazio.unlink()
                if cena is not None:
                    shutil.rmtree(cena, ignore_errors=True)
        bgs = self.background()
        song = self.song()
        lines = self.voices()
        self._check_dialog_fits(lines)
        offset = 0.0
        for s in self.ep["scenes"]:
            if not (only and s["id"] not in only):
                self.scene(s, bgs, lines, force=force and (not only or s["id"] in only), offset=offset, song=song)
            offset += s["duration"]
        wav = self.mix(lines)
        mp4 = self.assemble(wav)
        from ..qa import review
        review.write(self, mp4)
        log(f"pronto em {time.time() - t0:.0f}s: {mp4}")
        return mp4


def _campos_do_objeto(ch, spec: dict) -> set[str] | None:
    """30/11 (render lento): canais que mudam o desenho de um OBJETO (prop) — os dele (defaults) e os que o roteiro anima.
    Personagem, ou objeto com ações (ex.: a bateria que "dança" kit_a4), continua com a chave completa (None)."""
    from ..characters.flat_props import _Prop
    if not isinstance(ch, _Prop) or spec.get("actions") or spec.get("acoes"):
        return None
    campos = set(ch.defaults) | {"sem_contorno"} | set(spec.get("start", {}))
    for k in spec.get("keys", []):
        campos |= set(k.get("pose", {}))
    return campos
