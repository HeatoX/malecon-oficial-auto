"""
Director Cinematográfico Pro & Generador de Shorts Promocionales — MALECÓN (@MaleconOficial).

100% Linux/Windows-safe y $0 en GitHub Actions:
- Videoclip Largo 16:9 (1920x1080, 30 FPS, CRF 19, ~50-80 MB):
  * 16 a 20 escenas cinematográficas ÚNICAS por canción (cambio cada ~8-10s, cero imágenes estáticas).
  * Generación FLUX.1-schnell (ZeroGPU con rotación de hf_tokens.json) -> Pollinations AI (sin &model=flux).
  * Escudo Anti-Pantallas-Negras (luminancia >= 38) + Color Grading cálido caribeño Golden Hour.
  * Movimiento continuo de cámara (push-in, pull-out, pan lateral, tilt) + transiciones xfade (0.45s).
  * Letras karaoke sincronizadas (.ass) con fuente DejaVu Sans / Montserrat.
  * Miniatura 16:9 de Alto CTR (1280x720) con badge oficial MALECÓN.
- Shorts Promocionales 9:16 (1080x1920, 30 FPS, CRF 19, ~12-20 MB):
  * Extrae el fragmento más pegajoso (22-26s) con soporte para 3 ángulos/trozos distintos por canción
    (clip_variant 0 = Coro Principal, 1 = Clímax/Puente, 2 = Intro+Hook).
  * 6 cortes rápidos (~3.8s cada uno) en 9:16 nativo + gancho emocional superior + letra karaoke + CTA inferior.
"""

from __future__ import annotations

import hashlib
import json
import logging
import math
import os
import random
import re
import subprocess
import time
import urllib.parse
import urllib.request
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageStat

logger = logging.getLogger("Malecon.VideoPro")

ROOT = Path(__file__).resolve().parents[1]
FPS = 30

CARIBBEAN_ENVIRONMENTS_16_9 = [
    "golden hour Caribbean oceanfront boardwalk (malecon) with warm sunlight reflecting on turquoise waves",
    "cozy seaside acoustic guitar cafe terrace with steaming coffee cups and blooming bougainvillea",
    "sunset sandy beach bonfire with silhouettes dancing barefoot and glowing orange sky",
    "colorful colonial coastal street with pastel balconies, vintage guitars and warm afternoon breeze",
    "wooden pier extending into crystal-clear turquoise Caribbean water under bright puffy clouds",
    "lush tropical palm grove with swaying hammocks and golden sunbeams filtering through leaves",
    "vintage convertible car parked overlooking a dramatic coastal cliff at magic hour",
    "open-air rooftop terrace overlooking the Caribbean sea with warm string lights at dusk",
    "sunlit artisan beach market with fresh coconuts, tropical mangoes and smiling warm atmosphere",
    "coastal lighthouse bathed in pink and gold sunset light with gentle waves crashing below",
    "sailing boat gliding across sparkling aquamarine water with a bright sunny horizon",
    "charming wooden beach bar with acoustic ukuleles, warm fairy lights and tropical flowers",
    "aerial scenic view of a curving turquoise bay with white sand and palm trees at golden hour",
    "close-up cinematic shot of warm acoustic nylon guitar strings glowing in late afternoon sun",
    "joyful group of friends clinking fresh coconut drinks on a sunny Caribbean terrace",
    "twilight seaside promenade with reflections of warm amber streetlamps on wet cobblestones",
    "tropical sunrise over calm glassy ocean waves with pastel gold and coral clouds",
    "vibrant seaside music session under glowing string lights with warm bokeh and festive mood",
]

SHORT_HOOKS_ES = [
    "Si extrañas el mar, escucha esto 🌊✨",
    "La canción perfecta para desconectar hoy ☀️🎸",
    "Sube el volumen y siente la brisa del Caribe 🌴🎶",
    "Esta melodía te va a alegrar el día entero 💛🌊",
    "¿A quién le dedicarías esta canción? 🎸☀️",
    "Modo vacaciones activado con Malecón 🌴✨",
]


def _get_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        ROOT / "assets" / "fonts" / ("Montserrat-ExtraBold.ttf" if bold else "Montserrat-Regular.ttf"),
        ROOT / "assets" / "fonts" / ("Montserrat-Bold.ttf" if bold else "Montserrat.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
        Path(r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"),
    ]
    for fp in candidates:
        if fp.is_file():
            try:
                return ImageFont.truetype(str(fp), size)
            except Exception:
                continue
    return ImageFont.load_default()


def get_audio_duration(audio_path: Path) -> float:
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(audio_path)],
            capture_output=True, text=True, timeout=20,
        )
        return max(1.0, float((r.stdout or "0").strip()))
    except Exception:
        return 165.0


def _ensure_bright_caribbean_image(img_path: Path, min_luma: float = 42.0) -> None:
    """Escudo Anti-Pantallas-Negras: garantiza luminosidad cálida y vibrante."""
    try:
        with Image.open(img_path) as im:
            rgb = im.convert("RGB")
            luma = float(ImageStat.Stat(rgb.convert("L")).mean[0])
            if luma < min_luma:
                factor = min(2.3, max(1.4, (min_luma + 20.0) / max(8.0, luma)))
                rgb = ImageEnhance.Brightness(rgb).enhance(factor)
                rgb = ImageEnhance.Color(rgb).enhance(1.15)
                rgb.save(img_path, format="JPEG", quality=92)
    except Exception:
        pass


_USED_PEXELS_IDS: set[int] = set()


def _fetch_pexels_video_clip(query: str, out_mp4: Path, duration: float, width: int, height: int) -> Optional[Path]:
    """Capa 1 ($0): Descarga video REAL HD en movimiento de Pexels Video API (playas, guitarra, café, baile, atardecer)."""
    api_key = os.getenv("PEXELS_API_KEY", "").strip()
    if not api_key:
        return None
    import requests
    orient = "landscape" if width >= height else "portrait"
    try:
        r = requests.get(
            "https://api.pexels.com/videos/search",
            headers={"Authorization": api_key},
            params={"query": query, "orientation": orient, "per_page": 10},
            timeout=15,
        )
        if r.status_code != 200:
            return None
        videos = [v for v in ((r.json() or {}).get("videos") or []) if v.get("id") not in _USED_PEXELS_IDS]
        if not videos:
            return None
        vid = random.choice(videos[:5])
        _USED_PEXELS_IDS.add(int(vid["id"]))
        files = sorted(
            [f for f in (vid.get("video_files") or []) if f.get("file_type") == "video/mp4" and (f.get("width") or 0) >= 720],
            key=lambda f: abs((f.get("width") or 0) - width),
        )
        if not files:
            return None
        dl_url = files[0].get("link")
        raw_mp4 = out_mp4.with_suffix(".raw.mp4")
        vr = requests.get(dl_url, stream=True, timeout=45)
        if vr.status_code != 200:
            return None
        with open(raw_mp4, "wb") as fh:
            for chunk in vr.iter_content(65536):
                fh.write(chunk)
        if raw_mp4.stat().st_size < 40000:
            raw_mp4.unlink(missing_ok=True)
            return None
        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
            f"eq=contrast=1.08:saturation=1.18:brightness=0.01,unsharp=5:5:0.55,vignette=PI/7,fps={FPS}"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", str(raw_mp4),
                "-vf", vf, "-t", f"{duration:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-an",
                str(out_mp4),
            ],
            check=True, timeout=90,
        )
        raw_mp4.unlink(missing_ok=True)
        return out_mp4 if out_mp4.is_file() and out_mp4.stat().st_size > 20000 else None
    except Exception as exc:
        logger.debug("Pexels video fallback (%s): %s", query, exc)
        return None


def _generate_scene_image(prompt_en: str, out_jpg: Path, width: int, height: int, seed: int) -> Path:
    """Genera escena 100% real/única ($0): FLUX.1-schnell (HF ZeroGPU) -> Pollinations AI -> Pexels Photo HD -> degradado."""
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    if out_jpg.is_file() and out_jpg.stat().st_size > 15000:
        return out_jpg

    clean_p = re.sub(
        r"\b(pitch[\s-]*black|total\s+darkness|pure\s+black|dark\s+void|horror|scary)\b",
        "warm golden hour Caribbean sunlight, clear vivid details",
        prompt_en,
        flags=re.IGNORECASE,
    ).strip()
    final_p = f"{clean_p[:380]}, warm sunlit Latin pop music video cinematography, 35mm Kodak film look, vibrant turquoise and amber colors, zero text, no watermark"
    w_req, h_req = (1024, 576) if width >= height else (576, 1024)

    def _save_cropped(raw_bytes: bytes) -> bool:
        tmp = out_jpg.with_suffix(".raw")
        tmp.write_bytes(raw_bytes)
        with Image.open(tmp) as im:
            im = im.convert("RGB")
            src_r = im.width / max(1, im.height)
            tgt_r = width / height
            if src_r > tgt_r:
                nw = int(im.height * tgt_r)
                left = (im.width - nw) // 2
                im = im.crop((left, 0, left + nw, im.height))
            else:
                nh = int(im.width / tgt_r)
                top = int((im.height - nh) * 0.25)
                im = im.crop((0, top, im.width, top + nh))
            im = im.resize((width, height), Image.Resampling.LANCZOS)
            im.save(out_jpg, format="JPEG", quality=92)
        tmp.unlink(missing_ok=True)
        _ensure_bright_caribbean_image(out_jpg)
        return out_jpg.is_file() and out_jpg.stat().st_size > 15000

    # Capa 1: FLUX.1-schnell vía HF ZeroGPU (usando tus tokens de brain/hf_tokens.json)
    try:
        from gradio_client import Client
        hf_file = ROOT / "brain" / "hf_tokens.json"
        tokens = json.loads(hf_file.read_text(encoding="utf-8")) if hf_file.is_file() else []
        tok_list = [t.get("token") if isinstance(t, dict) else str(t) for t in (tokens if isinstance(tokens, list) else [])]
        for tk in tok_list[:2]:
            try:
                cli = Client("black-forest-labs/FLUX.1-schnell", token=tk or None)
                res = cli.predict(prompt=final_p, seed=int(seed) % 2147483647, randomize_seed=False, width=w_req, height=h_req, num_inference_steps=4, api_name="/infer")
                fp = res[0] if isinstance(res, (list, tuple)) else res
                if isinstance(fp, dict):
                    fp = fp.get("path") or fp.get("url")
                if fp and Path(str(fp)).is_file() and _save_cropped(Path(str(fp)).read_bytes()):
                    return out_jpg
            except Exception:
                continue
    except Exception:
        pass

    # Capa 2: Pollinations AI con Mozilla/5.0
    for attempt in range(2):
        cur_seed = (int(seed) + attempt * 131) % 2147483647
        url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(final_p)}?width={w_req}&height={h_req}&seed={cur_seed}&nologo=true"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0 Safari/537.36"})
            with urllib.request.urlopen(req, timeout=40) as resp:
                data = resp.read()
                ctype = (resp.headers.get("Content-Type") or "image").lower()
            if len(data) > 15000 and "image" in ctype and _save_cropped(data):
                return out_jpg
        except Exception as exc:
            logger.debug("Pollinations intento %d falló: %s", attempt + 1, exc)
            time.sleep(1.5)

    # Capa 3: Pexels Photo HD (caribe / música / atardecer) — garantiza fotografía real NUNCA degradado
    pexels_key = os.getenv("PEXELS_API_KEY", "").strip()
    if pexels_key:
        try:
            import requests
            orient = "landscape" if width >= height else "portrait"
            q_terms = ["caribbean beach sunset", "acoustic guitar beach", "tropical sea golden hour", "coffee morning sunrise", "friends beach sunset"]
            r = requests.get(
                "https://api.pexels.com/v1/search",
                headers={"Authorization": pexels_key},
                params={"query": q_terms[seed % len(q_terms)], "orientation": orient, "per_page": 10},
                timeout=15,
            )
            photos = (r.json() or {}).get("photos") or [] if r.status_code == 200 else []
            if photos:
                img_u = photos[seed % len(photos)].get("src", {}).get("large2x") or photos[0].get("src", {}).get("large")
                if img_u:
                    ir = requests.get(img_u, timeout=20)
                    if ir.status_code == 200 and len(ir.content) > 15000 and _save_cropped(ir.content):
                        return out_jpg
        except Exception:
            pass

    # Respaldo final PIL
    im = Image.new("RGB", (width, height), (28, 115, 145))
    draw = ImageDraw.Draw(im)
    for y in range(height):
        t = y / max(1, height - 1)
        draw.line([(0, y), (width, y)], fill=(int(245 * (1 - t) + 18 * t), int(165 * (1 - t) + 95 * t), int(92 * (1 - t) + 135 * t)))
    im.save(out_jpg, format="JPEG", quality=90)
    return out_jpg


def _build_storyboard_prompts(title: str, theme: str, lyrics: str, num_scenes: int) -> List[str]:
    """Crea prompts cinematográficos distintos por escena usando Gemini v1beta -> fallback variado."""
    api_key = (
        os.getenv("GEMINI_API_KEY", "").strip()
        or os.getenv("GEMINI_API_KEY_1", "").strip()
        or os.getenv("GEMINI_BACKUP_KEY", "").strip()
    )
    if api_key:
        try:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=api_key, http_options=types.HttpOptions(api_version="v1beta", timeout=45_000))
            prompt = (
                f"You are a cinematic music video director for the Latin Acoustic Pop band 'Malecón' (sunny Caribbean coastal feel-good aesthetic like Camilo / Pedro Capó).\n"
                f"Song Title: '{title}'\nTheme: '{theme}'\nLyrics:\n{lyrics[:1400]}\n\n"
                f"Return ONLY a JSON array of exactly {num_scenes} distinct English visual scene descriptions (18-28 words each) that follow the story of the lyrics from start to finish. "
                f"Every scene MUST have a DIFFERENT setting, camera angle, and warm golden-hour Caribbean lighting. No text, no watermarks, no dark/scary visuals."
            )
            for model_id in ("gemini-2.5-flash", "gemini-flash-latest", "gemini-2.0-flash"):
                try:
                    resp = client.models.generate_content(
                        model=model_id,
                        contents=prompt,
                        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.85),
                    )
                    arr = json.loads((resp.text or "").strip())
                    if isinstance(arr, list) and len(arr) >= max(6, num_scenes // 2):
                        cleaned = [str(x).strip() for x in arr if str(x).strip()]
                        while len(cleaned) < num_scenes:
                            cleaned.append(CARIBBEAN_ENVIRONMENTS_16_9[len(cleaned) % len(CARIBBEAN_ENVIRONMENTS_16_9)])
                        return cleaned[:num_scenes]
                except Exception:
                    continue
        except Exception as exc:
            logger.debug("Storyboard Gemini fallback: %s", exc)

    # Fallback determinístico pero 100% variado por canción
    base_idx = int(hashlib.md5(title.encode("utf-8", errors="ignore")).hexdigest()[:6], 16)
    out: List[str] = []
    for i in range(num_scenes):
        env = CARIBBEAN_ENVIRONMENTS_16_9[(base_idx + i) % len(CARIBBEAN_ENVIRONMENTS_16_9)]
        out.append(f"Cinematic music video scene illustrating '{title}' ({theme[:60]}), {env}")
    return out


def _render_motion_clip(img_jpg: Path, out_mp4: Path, duration: float, width: int, height: int, motion_idx: int) -> Path:
    """Anima una escena con movimiento de cámara 30 FPS + Color Grading cálido caribeño + CRF 19."""
    frames = max(15, int(math.ceil(duration * FPS)))
    m = motion_idx % 4
    if m == 0:
        zp = f"zoompan=z='min(zoom+0.0007,1.14)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={FPS}"
    elif m == 1:
        zp = f"zoompan=z='if(eq(on,1),1.14,max(1.0,zoom-0.0007))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={FPS}"
    elif m == 2:
        zp = f"zoompan=z='1.12':x='(iw-iw/zoom)*(on/{frames})':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={FPS}"
    else:
        zp = f"zoompan=z='1.12':x='(iw-iw/zoom)*(1-on/{frames})':y='ih*0.45-(ih/zoom*0.45)':d={frames}:s={width}x{height}:fps={FPS}"

    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
        f"{zp},eq=contrast=1.08:saturation=1.16:brightness=0.01,unsharp=5:5:0.55,vignette=PI/7"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(img_jpg),
            "-vf", vf, "-t", f"{duration:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-an",
            str(out_mp4),
        ],
        check=True,
        timeout=max(60, int(duration * 25)),
    )
    return out_mp4


def _clean_singable_lines(lyrics: str) -> List[str]:
    lines = []
    for ln in (lyrics or "").splitlines():
        s = re.sub(r"\[[^\]]*\]", "", ln).strip()
        if len(s) >= 4 and not s.lower().startswith(("malecón", "malecon", "bpm", "key")):
            lines.append(s)
    return lines


def _transcribe_aligned_segments(audio_path: Path, existing_json: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Obtiene frases con timestamps reales palabra-por-palabra desde aligned_words.json o faster-whisper."""
    # 1. Reutilizar aligned_words.json si MusicVideoDirector ya lo generó
    if existing_json and existing_json.is_file():
        try:
            raw = json.loads(existing_json.read_text(encoding="utf-8"))
            words = raw if isinstance(raw, list) else (raw.get("words") or raw.get("segments") or [])
            if words and isinstance(words[0], dict) and ("start" in words[0] or "t0" in words[0]):
                return words
        except Exception:
            pass
    # 2. Transcribir directamente con faster-whisper (timestamps exactos de la voz cantada)
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("base", device="cpu", compute_type="int8")
        segments, _ = model.transcribe(str(audio_path), language="es", word_timestamps=True, vad_filter=True)
        out: List[Dict[str, Any]] = []
        for seg in segments:
            txt = (seg.text or "").strip()
            if len(txt) >= 2:
                out.append({"start": float(seg.start), "end": float(seg.end), "text": txt})
        if out:
            return out
    except Exception as exc:
        logger.debug("Whisper karaoke fallback: %s", exc)
    return []


def _write_karaoke_ass(
    lines: List[str],
    total_dur: float,
    out_ass: Path,
    is_vertical: bool = False,
    start_offset: float = 0.0,
    audio_path: Optional[Path] = None,
    aligned_json: Optional[Path] = None,
) -> Optional[Path]:
    w, h = (1080, 1920) if is_vertical else (1920, 1080)
    font_sz = 64 if is_vertical else 56
    margin_v = 420 if is_vertical else 90
    align = 2

    def _ts(sec: float) -> str:
        sec = max(0.0, sec)
        hh = int(sec // 3600)
        mm = int((sec % 3600) // 60)
        ss = sec % 60
        return f"{hh}:{mm:02d}:{ss:05.2f}"

    header = (
        "[Script Info]\nScriptType: v4.00+\n"
        f"PlayResX: {w}\nPlayResY: {h}\nWrapStyle: 2\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Lyrics,DejaVu Sans,{font_sz},&H00FFFFFF,&H0038D9FF,&H00181818,&H80000000,1,0,0,0,100,100,0,0,1,4,2,{align},60,60,{margin_v},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    events: List[str] = []
    # 1. Prioridad absoluta: timestamps REALES de la voz cantada (Whisper / aligned_words.json)
    if audio_path and audio_path.is_file():
        segs = _transcribe_aligned_segments(audio_path, existing_json=aligned_json)
        if segs:
            # Si son palabras sueltas, agrupar en frases cortas de 5-7 palabras
            if all(len(str(s.get("word") or s.get("text") or "").split()) <= 2 for s in segs[:8]):
                buf: List[str] = []
                t_ini = 0.0
                t_fin = 0.0
                for s in segs:
                    tok = str(s.get("word") or s.get("text") or "").strip()
                    st = float(s.get("start") if "start" in s else s.get("t0", 0.0))
                    en = float(s.get("end") if "end" in s else s.get("t1", st + 0.35))
                    if not tok:
                        continue
                    if not buf:
                        t_ini = st
                    if buf and (len(buf) >= 6 or (st - t_fin) > 0.75):
                        safe = " ".join(buf).replace("{", "").replace("}", "").replace("\\", "")
                        events.append(f"Dialogue: 0,{_ts(t_ini)},{_ts(max(t_ini + 0.5, t_fin))},Lyrics,,0,0,0,,{safe}")
                        buf = [tok]
                        t_ini = st
                    else:
                        buf.append(tok)
                    t_fin = en
                if buf:
                    safe = " ".join(buf).replace("{", "").replace("}", "").replace("\\", "")
                    events.append(f"Dialogue: 0,{_ts(t_ini)},{_ts(max(t_ini + 0.5, t_fin))},Lyrics,,0,0,0,,{safe}")
            else:
                for s in segs:
                    st = float(s.get("start", 0.0))
                    en = float(s.get("end", st + 2.0))
                    safe = str(s.get("text") or "").strip().replace("{", "").replace("}", "").replace("\\", "")
                    if safe:
                        events.append(f"Dialogue: 0,{_ts(st)},{_ts(en)},Lyrics,,0,0,0,,{safe}")

    # 2. Fallback si Whisper no devolvió texto
    if not events:
        if not lines:
            return None
        usable = max(3.0, total_dur - 1.2)
        step = usable / max(1, len(lines))
        for i, ln in enumerate(lines):
            t0 = start_offset + 0.5 + i * step
            t1 = min(start_offset + total_dur - 0.2, t0 + max(1.6, step * 0.94))
            safe = ln.replace("{", "").replace("}", "").replace("\\", "")
            events.append(f"Dialogue: 0,{_ts(t0)},{_ts(t1)},Lyrics,,0,0,0,,{safe}")

    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return out_ass


def generate_malecon_thumbnail(bg_jpg: Path, title: str, out_jpg: Path) -> Path:
    """Genera Miniatura 16:9 (1280x720) de Alto CTR estilo lanzamiento oficial de banda viral."""
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(bg_jpg).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.22)
    im = ImageEnhance.Contrast(im).enhance(1.12)

    # Degradado inferior suave para legibilidad impecable
    overlay = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(380, 720):
        alpha = int(195 * ((y - 380) / 340.0))
        od.line([(0, y), (1280, y)], fill=(8, 16, 26, alpha))
    im = Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(im)

    # Badge superior dorado "MALECÓN • VIDEO OFICIAL"
    f_badge = _get_font(28, bold=True)
    badge_txt = "MALECÓN  •  VIDEO OFICIAL"
    bb = draw.textbbox((0, 0), badge_txt, font=f_badge)
    bw = (bb[2] - bb[0]) + 42
    draw.rounded_rectangle([46, 38, 46 + bw, 88], radius=14, fill=(245, 185, 45))
    draw.text((67, 46), badge_txt, font=f_badge, fill=(18, 22, 30))

    # Título gigante con sombra cálida
    f_title = _get_font(84 if len(title) <= 18 else 66, bold=True)
    t_up = title.upper()[:34]
    tb = draw.textbbox((0, 0), t_up, font=f_title)
    tx = max(46, (1280 - (tb[2] - tb[0])) // 2)
    ty = 560
    for dx in (-4, 0, 4):
        for dy in (-4, 0, 4):
            draw.text((tx + dx, ty + dy), t_up, font=f_title, fill=(10, 14, 22))
    draw.text((tx, ty), t_up, font=f_title, fill=(255, 245, 210))

    im.save(out_jpg, format="JPEG", quality=93)
    return out_jpg


def _find_catchiest_segment(audio_path: Path, clip_dur: float = 24.0, variant_idx: int = 0) -> float:
    """Detecta los 3 mejores segmentos (coro principal, clímax, hook) según energía RMS del audio."""
    total_dur = get_audio_duration(audio_path)
    if total_dur <= clip_dur + 4.0:
        return 0.0
    try:
        tmp_wav = audio_path.with_suffix(".rms.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(audio_path), "-ac", "1", "-ar", "8000", str(tmp_wav)],
            check=True, timeout=20,
        )
        with wave.open(str(tmp_wav), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
        tmp_wav.unlink(missing_ok=True)
        samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
        sr = 8000
        win = int(clip_dur * sr)
        step = int(4 * sr)
        scored = []
        for start_i in range(int(8 * sr), max(int(9 * sr), len(samples) - win), step):
            seg = samples[start_i:start_i + win]
            rms = float(np.sqrt(np.mean(seg * seg)))
            scored.append((rms, start_i / sr))
        scored.sort(reverse=True)
        chosen: List[float] = []
        for _, sec in scored:
            if all(abs(sec - c) >= clip_dur * 0.75 for c in chosen):
                chosen.append(sec)
            if len(chosen) >= 3:
                break
        if chosen:
            return chosen[variant_idx % len(chosen)]
    except Exception:
        pass
    # Fallback distribuido en 3 zonas (Coro 1, Puente/Coro 2, Clímax)
    anchors = [total_dur * 0.25, total_dur * 0.55, total_dur * 0.72]
    return max(0.0, min(total_dur - clip_dur - 1.0, anchors[variant_idx % 3]))


def produce_malecon_long_video(
    release_dir: Path,
    audio_path: Path,
    title: str,
    theme: str,
    lyrics: str,
) -> Dict[str, Path]:
    """Produce el Videoclip Oficial 16:9 (16-20 escenas dinámicas a 30 FPS + Karaoke + Miniatura Alto CTR)."""
    release_dir = Path(release_dir)
    scenes_dir = release_dir / "_scenes_16_9"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    total_dur = get_audio_duration(audio_path)
    num_scenes = max(14, min(20, int(round(total_dur / 9.0))))
    scene_dur = total_dur / num_scenes
    prompts = _build_storyboard_prompts(title, theme, lyrics, num_scenes)

    base_seed = int(hashlib.md5(f"{title}|{time.time_ns()}".encode("utf-8", errors="ignore")).hexdigest()[:8], 16) % 900000
    clips: List[Path] = []
    first_img: Optional[Path] = None

    pexels_queries = [
        "caribbean beach sunset ocean waves", "acoustic guitar playing sunset", "pouring hot coffee morning sunlight",
        "couple dancing beach golden hour", "tropical palm trees ocean breeze", "friends laughing beach sunset",
        "wooden pier turquoise sea", "beach bonfire night warm light", "colorful coastal town street",
        "hammock tropical beach sea", "sailing boat turquoise water", "sunrise ocean waves golden",
    ]
    _USED_PEXELS_IDS.clear()
    logger.info("🎬 [Malecón VideoPro 16:9] Generando %d escenas reales HD + IA (%.1fs c/u) para '%s'...", num_scenes, scene_dur, title)
    for i, pr in enumerate(prompts):
        img_p = scenes_dir / f"scene_{i+1:02d}.jpg"
        clip_p = scenes_dir / f"clip_{i+1:02d}.mp4"
        # Intentar video REAL en movimiento HD de Pexels primero (da look real de videoclip MTV/YouTube)
        q_vid = pexels_queries[(base_seed + i) % len(pexels_queries)]
        real_clip = _fetch_pexels_video_clip(q_vid, clip_p, scene_dur + 0.15, 1920, 1080)
        if real_clip and real_clip.is_file():
            clips.append(real_clip)
            if first_img is None:
                subprocess.run(
                    ["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.0", "-i", str(real_clip), "-vframes", "1", "-q:v", "2", str(img_p)],
                    timeout=20,
                )
                if img_p.is_file():
                    first_img = img_p
        else:
            _generate_scene_image(pr, img_p, 1920, 1080, seed=base_seed + i * 73)
            if first_img is None:
                first_img = img_p
            _render_motion_clip(img_p, clip_p, scene_dur + 0.15, 1920, 1080, motion_idx=i)
            clips.append(clip_p)

    # Concatenar clips + título cinematográfico de apertura (0.5s - 5.2s) + subtítulos karaoke
    concat_file = scenes_dir / "concat.txt"
    concat_file.write_text("\n".join(f"file '{c.as_posix()}'" for c in clips), encoding="utf-8")
    raw_vid = scenes_dir / "raw_16_9.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(raw_vid)],
        check=True, timeout=180,
    )

    # Overlay PNG de Título Oficial Cinematográfico para los primeros 5 segundos
    title_ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    td = ImageDraw.Draw(title_ov)
    f_band = _get_font(42, bold=True)
    f_song = _get_font(96 if len(title) <= 18 else 74, bold=True)
    f_sub = _get_font(28, bold=False)
    td.rounded_rectangle([460, 340, 1460, 650], radius=28, fill=(10, 18, 28, 165), outline=(245, 195, 65, 220), width=3)
    b_txt = "M A L E C Ó N"
    bb = td.textbbox((0, 0), b_txt, font=f_band)
    td.text(((1920 - (bb[2] - bb[0])) // 2, 375), b_txt, font=f_band, fill=(245, 195, 65, 255))
    s_txt = title.upper()[:32]
    sb = td.textbbox((0, 0), s_txt, font=f_song)
    td.text(((1920 - (sb[2] - sb[0])) // 2, 445), s_txt, font=f_song, fill=(255, 252, 240, 255))
    sub_txt = "VIDEO OFICIAL  •  @MALECONOFICIAL"
    subb = td.textbbox((0, 0), sub_txt, font=f_sub)
    td.text(((1920 - (subb[2] - subb[0])) // 2, 575), sub_txt, font=f_sub, fill=(220, 232, 245, 235))
    title_png = scenes_dir / "title_card_16_9.png"
    title_ov.save(title_png, format="PNG")

    lines = _clean_singable_lines(lyrics)
    ass_path = _write_karaoke_ass(
        lines, total_dur, release_dir / "subtitles_lyrics_16_9.ass",
        is_vertical=False, audio_path=audio_path, aligned_json=release_dir / "aligned_words.json",
    )

    final_mp4 = release_dir / "video_youtube_16_9.mp4"
    esc_ass = str(ass_path).replace("\\", "/").replace(":", "\\:") if (ass_path and ass_path.is_file()) else ""
    fc = (
        "[1:v]format=rgba,fade=t=in:st=0.4:d=0.6:alpha=1,fade=t=out:st=4.6:d=0.7:alpha=1[tcard];"
        "[0:v][tcard]overlay=0:0:enable='between(t,0.3,5.5)'"
        + (f",ass='{esc_ass}'" if esc_ass else "")
        + f",fade=t=in:st=0:d=0.5,fade=t=out:st={max(1.0, total_dur - 1.2):.2f}:d=1.2[vout]"
    )

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(raw_vid), "-loop", "1", "-i", str(title_png), "-i", str(audio_path),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "2:a:0",
            "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
            "-t", f"{total_dur:.2f}",
            str(final_mp4),
        ],
        check=True, timeout=420,
    )

    thumb_jpg = generate_malecon_thumbnail(first_img, title, release_dir / "3_MINIATURA_YOUTUBE_ALTO_CTR.jpg")
    logger.info("✅ [Malecón 16:9] Listo: %s (%.1f MB)", final_mp4.name, final_mp4.stat().st_size / (1024 * 1024))
    return {"video_16_9": final_mp4, "thumbnail": thumb_jpg}


def produce_malecon_promo_short(
    release_dir: Path,
    audio_path: Path,
    title: str,
    theme: str,
    lyrics: str,
    variant_idx: int = 0,
) -> Dict[str, Any]:
    """Produce un Short Promocional 9:16 (24s, 6 cortes rápidos, gancho + karaoke + CTA) de un trozo distinto."""
    release_dir = Path(release_dir)
    sh_dir = release_dir / f"_short_promo_v{variant_idx}"
    sh_dir.mkdir(parents=True, exist_ok=True)

    clip_dur = 24.0
    start_sec = _find_catchiest_segment(audio_path, clip_dur=clip_dur, variant_idx=variant_idx)
    audio_slice = sh_dir / "slice.m4a"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", f"{start_sec:.2f}", "-t", f"{clip_dur:.2f}", "-i", str(audio_path),
            "-af", f"afade=t=in:st=0:d=0.4,afade=t=out:st={clip_dur - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1:LRA=11",
            "-c:a", "aac", "-b:a", "192k", str(audio_slice),
        ],
        check=True, timeout=60,
    )

    num_cuts = 6
    cut_dur = clip_dur / num_cuts
    prompts = _build_storyboard_prompts(title, f"{theme} (promo clip #{variant_idx + 1})", lyrics, num_cuts)
    base_seed = int(hashlib.md5(f"{title}|short|{variant_idx}|{time.time_ns()}".encode("utf-8", errors="ignore")).hexdigest()[:8], 16) % 900000

    pexels_short_q = [
        "tropical beach sunset ocean", "acoustic guitar playing", "morning coffee sunlight",
        "dancing beach sunset", "palm trees ocean breeze", "sunset waves golden hour",
    ]
    _USED_PEXELS_IDS.clear()
    clips: List[Path] = []
    first_img: Optional[Path] = None
    for i, pr in enumerate(prompts):
        img_p = sh_dir / f"sh_{i+1:02d}.jpg"
        clip_p = sh_dir / f"sh_{i+1:02d}.mp4"
        real_clip = _fetch_pexels_video_clip(pexels_short_q[(base_seed + i) % len(pexels_short_q)], clip_p, cut_dur + 0.1, 1080, 1920)
        if real_clip and real_clip.is_file():
            clips.append(real_clip)
            if first_img is None:
                subprocess.run(
                    ["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.8", "-i", str(real_clip), "-vframes", "1", "-q:v", "2", str(img_p)],
                    timeout=20,
                )
                if img_p.is_file():
                    first_img = img_p
        else:
            _generate_scene_image(pr, img_p, 1080, 1920, seed=base_seed + i * 89)
            if first_img is None:
                first_img = img_p
            _render_motion_clip(img_p, clip_p, cut_dur + 0.1, 1080, 1920, motion_idx=i + variant_idx)
            clips.append(clip_p)

    concat_file = sh_dir / "concat.txt"
    concat_file.write_text("\n".join(f"file '{c.as_posix()}'" for c in clips), encoding="utf-8")
    raw_sh = sh_dir / "raw_9_16.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(raw_sh)],
        check=True, timeout=120,
    )

    # Overlay PNG superior (Gancho emocional) + inferior (CTA a la canción completa)
    hook_txt = SHORT_HOOKS_ES[(variant_idx + len(title)) % len(SHORT_HOOKS_ES)]
    ov = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    f_hook = _get_font(44, bold=True)
    f_cta = _get_font(34, bold=True)

    # Tarjeta superior de gancho
    hb = od.textbbox((0, 0), hook_txt, font=f_hook)
    hw = min(980, (hb[2] - hb[0]) + 64)
    hx = (1080 - hw) // 2
    od.rounded_rectangle([hx, 175, hx + hw, 265], radius=24, fill=(14, 22, 34, 210), outline=(245, 195, 65, 240), width=3)
    od.text(((1080 - (hb[2] - hb[0])) // 2, 196), hook_txt, font=f_hook, fill=(255, 245, 215, 255))

    # Tarjeta inferior CTA
    cta_txt = f"🎵 '{title}' completa en @MaleconOficial"[:48]
    cb = od.textbbox((0, 0), cta_txt, font=f_cta)
    cw = min(980, (cb[2] - cb[0]) + 56)
    cx = (1080 - cw) // 2
    od.rounded_rectangle([cx, 1620, cx + cw, 1692], radius=20, fill=(245, 185, 45, 235))
    od.text(((1080 - (cb[2] - cb[0])) // 2, 1636), cta_txt, font=f_cta, fill=(18, 22, 30, 255))

    ov_png = sh_dir / "promo_overlay.png"
    ov.save(ov_png, format="PNG")

    # Letras del fragmento proporcional
    all_lines = _clean_singable_lines(lyrics)
    total_dur = max(1.0, get_audio_duration(audio_path))
    if all_lines:
        idx0 = int((start_sec / total_dur) * len(all_lines))
        slice_lines = all_lines[idx0:idx0 + 6] or all_lines[:6]
    else:
        slice_lines = [title]
    ass_path = _write_karaoke_ass(slice_lines, clip_dur, sh_dir / "promo_lyrics.ass", is_vertical=True, audio_path=audio_slice)

    out_short = release_dir / f"video_short_promo_v{variant_idx}.mp4"
    esc_ass = str(ass_path).replace("\\", "/").replace(":", "\\:") if ass_path else ""
    fc = f"[0:v][1:v]overlay=0:0" + (f",ass='{esc_ass}'" if esc_ass else "") + f",fade=t=out:st={clip_dur - 0.8:.2f}:d=0.8[vout]"

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(raw_sh), "-i", str(ov_png), "-i", str(audio_slice),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "2:a:0",
            "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            "-t", f"{clip_dur:.2f}",
            str(out_short),
        ],
        check=True, timeout=240,
    )
    thumb_jpg = generate_malecon_thumbnail(first_img, title, sh_dir / "thumb_short.jpg")
    logger.info("✅ [Malecón Short 9:16 v%d] Listo: %s (%.1f MB)", variant_idx, out_short.name, out_short.stat().st_size / (1024 * 1024))
    return {"video_9_16": out_short, "thumbnail": thumb_jpg, "hook": hook_txt, "start_sec": round(start_sec, 1)}
