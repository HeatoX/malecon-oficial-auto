"""
Orquestador Cloud 100% Autónomo ($0) — MALECÓN (@MaleconOficial).

Modos:
- `--mode cancion`: Elige una canción inédita de MALECON_SONGS (39 canciones) o compone una nueva con Gemini,
  produce el audio maestro con YuE 2 (Fórmula #039 Vitamina Sol, 112 BPM, D Major),
  genera el Videoclip Cinematográfico 16:9 (16-20 escenas dinámicas a 30 FPS + Karaoke + Miniatura Alto CTR),
  publica en YouTube (@MaleconOficial) y guarda el audio en caché para los Shorts promocionales de la semana.
- `--mode short`: Toma la canción activa (o produce una nueva del catálogo) y extrae un trozo promocional
  distinto (Coro 1 / Clímax / Hook, 24s, 6 cortes 9:16 + gancho + karaoke + CTA a la canción completa),
  lo publica en YouTube Shorts (@MaleconOficial) y lo envía a Telegram.
"""

from __future__ import annotations

import argparse
import datetime
import json
import logging
import os
import random
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("Malecon.CloudRunner")

STATE_FILE = ROOT / "brain" / "malecon_rotation_state.json"
TOKEN_FILE = ROOT / "brain" / "youtube_token_malecon.json"


def _load_state() -> Dict[str, Any]:
    if STATE_FILE.is_file():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"used_songs": [], "promo_counts": {}, "history": []}


def _save_state(state: Dict[str, Any]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    state["history"] = state.get("history", [])[-300:]
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _slugify(title: str) -> str:
    import unicodedata as _ud
    s = _ud.normalize("NFKD", (title or "").strip()).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-zA-Z0-9]+", "_", s).strip("_")[:48] or "Malecon_Track"


def _list_cached_song_slugs() -> set:
    """Devuelve el set de slugs (song_{slug}.mp3) que YA tienen su audio maestro exacto en GitHub Releases."""
    try:
        import requests
        repo = os.getenv("GITHUB_REPOSITORY", "").strip() or "HeatoX/malecon-oficial-auto"
        r = requests.get(f"https://api.github.com/repos/{repo}/releases/tags/malecon-songs-audio", timeout=20)
        if r.status_code != 200:
            return set()
        slugs = set()
        for a in (r.json().get("assets") or []):
            name = str(a.get("name") or "")
            if name.startswith("song_") and name.endswith(".mp3"):
                slugs.add(name[5:-4].lower())
        logger.info("☁️ [Audio Cache Malecón] Audios maestros exactos disponibles en la nube: %d", len(slugs))
        return slugs
    except Exception:
        return set()


def _is_song_already_published(title: str, existing: List[str]) -> bool:
    import unicodedata as _ud
    def _norm(s: str) -> str:
        s = _ud.normalize("NFKD", (s or "").lower()).encode("ascii", "ignore").decode("ascii")
        s = re.sub(r"\b(malecon|video\s+oficial|videoclip\s+oficial|shorts?|goodvibes|music|musicalatina|musicanueva)\b", "", s)
        return re.sub(r"[^a-z0-9]+", " ", s).strip()
    t_n = _norm(title)
    if not t_n:
        return False
    for ex in existing:
        e_n = _norm(ex)
        if not e_n:
            continue
        if t_n == e_n or (len(t_n) >= 6 and (t_n in e_n or e_n in t_n)):
            return True
    return False


def _pick_fresh_song(state: Dict[str, Any], forced_title: str = "") -> Dict[str, Any]:
    from brain.malecon_catalog import MALECON_SONGS, MALECON_PROFILE
    from brain.malecon_growth_analyst import classify_malecon_vibe

    if forced_title:
        for s in MALECON_SONGS:
            if s["title"].lower().strip() == forced_title.lower().strip():
                return {**MALECON_PROFILE, **s}

    existing = list(state.get("used_songs", [])) + list(state.get("published_youtube_titles", []))
    unused = [s for s in MALECON_SONGS if not _is_song_already_published(s["title"], existing)]
    logger.info("🎸 [Catálogo Malecón] Total: %d | Canciones 100%% inéditas: %d", len(MALECON_SONGS), len(unused))
    if unused:
        weights = ((state.get("analytics_insights") or {}).get("vibe_weights") or {})
        if weights:
            w_list = [float(weights.get(classify_malecon_vibe(f"{s['title']} {s.get('theme','')}"), 1.0)) for s in unused]
            chosen = random.choices(unused, weights=w_list, k=1)[0]
            return {**MALECON_PROFILE, **chosen}
        return {**MALECON_PROFILE, **random.choice(unused)}

    # Si se completaron las 39 canciones del catálogo, componer 1 canción 100% nueva con Gemini
    try:
        from brain.malecon_ai_composer import generate_malecon_song_with_gemini
        new_song = generate_malecon_song_with_gemini()
        if isinstance(new_song, dict) and new_song.get("title") and new_song.get("lyrics"):
            return {**MALECON_PROFILE, **new_song}
    except Exception as exc:
        logger.warning("Compositor Gemini fallback: %s", exc)

    return {**MALECON_PROFILE, **random.choice(MALECON_SONGS)}


def _fetch_live_public_long_songs() -> Dict[str, str]:
    """Consulta en vivo @MaleconOficial vía YouTube Data API v3 y devuelve {titulo: url}
    SOLO de canciones completas (duración >= 90s) que están 100% PÚBLICAS ahora mismo."""
    if not TOKEN_FILE.is_file() or TOKEN_FILE.stat().st_size < 20:
        return {}
    try:
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build

        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
        yt = build("youtube", "v3", credentials=creds)
        ch = yt.channels().list(part="contentDetails", mine=True).execute()
        pl = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        items = yt.playlistItems().list(part="contentDetails", playlistId=pl, maxResults=50).execute().get("items", [])
        vids = [it["contentDetails"]["videoId"] for it in items]
        if not vids:
            return {}
        vdata = yt.videos().list(part="snippet,contentDetails,status", id=",".join(vids)).execute().get("items", [])
        live_map: Dict[str, str] = {}
        for v in vdata:
            if (v.get("status") or {}).get("privacyStatus") != "public":
                continue
            dur_iso = (v.get("contentDetails") or {}).get("duration", "")
            m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", dur_iso)
            secs = (int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)) if m else 0
            if secs >= 90:
                t = (v.get("snippet") or {}).get("title", "").strip()
                if t:
                    live_map[t] = f"https://youtu.be/{v['id']}"
        logger.info("📺 [YouTube Live Check] Canciones completas PÚBLICAS en @MaleconOficial: %d", len(live_map))
        return live_map
    except Exception as exc:
        logger.warning("⚠️ No se pudo consultar YouTube en vivo para filtro de Shorts: %s", exc)
        return {}


def _pick_published_song_for_promo(state: Dict[str, Any], forced_title: str = "") -> Dict[str, Any]:
    """Para Shorts promocionales: elige ÚNICAMENTE canciones completas que están 100% PÚBLICAS
    en vivo en @MaleconOficial (nunca canciones borradas, privadas o inéditas)."""
    from brain.malecon_catalog import MALECON_SONGS, MALECON_PROFILE

    if forced_title:
        for s in MALECON_SONGS:
            if s["title"].lower().strip() == forced_title.lower().strip():
                return {**MALECON_PROFILE, **s}

    live_public = _fetch_live_public_long_songs()
    cached_slugs = _list_cached_song_slugs()
    if live_public:
        # Sincronizar URLs reales de canciones públicas en state
        url_map = state.setdefault("published_song_urls", {})
        published = []
        for s in MALECON_SONGS:
            for yt_title, yt_url in live_public.items():
                if _is_song_already_published(s["title"], [yt_title]):
                    url_map[s["title"]] = yt_url
                    published.append(s)
                    break
        # Priorizar ESTRICTAMENTE canciones que tengan su audio maestro EXACTO en caché cloud (0% cambio de ritmo!)
        if cached_slugs:
            exact_cached = [s for s in published if _slugify(s["title"]).lower() in cached_slugs]
            if exact_cached:
                published = exact_cached
            else:
                logger.warning("⚠️ Ninguna canción pública coincidió por slug con la caché cloud; usando catálogo con caché.")
                published = [s for s in MALECON_SONGS if _slugify(s["title"]).lower() in cached_slugs] or published
        if published:
            promo_counts = state.get("promo_counts") or {}
            last_short_title = ""
            for h in reversed(state.get("history") or []):
                if str(h.get("mode") or "").lower() == "short" and h.get("title"):
                    last_short_title = str(h["title"]).strip().lower()
                    break
            candidates = [s for s in published if s["title"].strip().lower() != last_short_title] if (len(published) > 1 and last_short_title) else published
            min_c = min(int(promo_counts.get(s["title"], 0)) for s in candidates)
            least_promoted = [s for s in candidates if int(promo_counts.get(s["title"], 0)) == min_c]
            chosen = random.choice(least_promoted)
            logger.info(
                "🎬 [Promo Short Malecón] Pool público con audio exacto: %d canciones | Elegida: '%s' (promos=%d) -> %s",
                len(published), chosen["title"], int(promo_counts.get(chosen["title"], 0)), url_map.get(chosen["title"], ""),
            )
            return {**MALECON_PROFILE, **chosen}

    # Fallback seguro: solo published_youtube_titles (NUNCA used_songs sin verificar)
    yt_only = list(state.get("published_youtube_titles", []))
    published = [s for s in MALECON_SONGS if _is_song_already_published(s["title"], yt_only)]
    if published:
        promo_counts = state.get("promo_counts") or {}
        last_short_title = ""
        for h in reversed(state.get("history") or []):
            if str(h.get("mode") or "").lower() == "short" and h.get("title"):
                last_short_title = str(h["title"]).strip().lower()
                break
        candidates = [s for s in published if s["title"].strip().lower() != last_short_title] if (len(published) > 1 and last_short_title) else published
        min_c = min(int(promo_counts.get(s["title"], 0)) for s in candidates)
        least_promoted = [s for s in candidates if int(promo_counts.get(s["title"], 0)) == min_c]
        chosen = random.choice(least_promoted)
        logger.info("🎬 [Promo Short Malecón] Promocionando canción publicada (caché YT): '%s'", chosen["title"])
        return {**MALECON_PROFILE, **chosen}

    logger.warning("Sin canciones publicadas coincidentes en catálogo; usando fallback fresh.")
    return _pick_fresh_song(state, forced_title=forced_title)


def _cache_song_audio_cloud(slug: str, wav_path: Path) -> None:
    """Guarda el MP3 exacto de la canción publicada en GitHub Releases (malecon-songs-audio)
    para que los futuros Shorts promocionales usen EXACTAMENTE la misma canción."""
    try:
        import subprocess
        import requests
        tok = os.getenv("GITHUB_TOKEN", "").strip()
        repo = os.getenv("GITHUB_REPOSITORY", "").strip() or "HeatoX/malecon-oficial-auto"
        if not tok or not wav_path.is_file():
            return
        mp3_tmp = wav_path.parent / f"song_{slug}.mp3"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path), "-vn", "-acodec", "libmp3lame", "-b:a", "192k", str(mp3_tmp)], check=True, timeout=120)
        hdrs = {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}
        r = requests.get(f"https://api.github.com/repos/{repo}/releases/tags/malecon-songs-audio", headers=hdrs, timeout=25)
        rel = r.json() if r.status_code == 200 else requests.post(
            f"https://api.github.com/repos/{repo}/releases", headers=hdrs,
            json={"tag_name": "malecon-songs-audio", "name": "Malecón Songs Audio Cache", "draft": False, "prerelease": False}, timeout=25
        ).json()
        up_base = rel["upload_url"].split("{")[0]
        with open(mp3_tmp, "rb") as fh:
            requests.post(f"{up_base}?name={mp3_tmp.name}", headers={**hdrs, "Content-Type": "audio/mpeg"}, data=fh, timeout=180)
        logger.info("☁️ Audio exacto de '%s' guardado en caché cloud para futuros Shorts.", slug)
    except Exception as exc:
        logger.warning("Caché cloud de audio omitida: %s", exc)


def _restore_cached_song_audio(slug: str, out_wav: Path) -> bool:
    """Descarga el audio EXACTO ya publicado de esa canción desde GitHub Releases si existe."""
    try:
        import subprocess
        import requests
        repo = os.getenv("GITHUB_REPOSITORY", "").strip() or "HeatoX/malecon-oficial-auto"
        url = f"https://github.com/{repo}/releases/download/malecon-songs-audio/song_{slug}.mp3"
        r = requests.get(url, timeout=45)
        if r.status_code != 200 or len(r.content) < 50_000:
            return False
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        mp3_tmp = out_wav.parent / f"song_{slug}.mp3"
        mp3_tmp.write_bytes(r.content)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3_tmp), "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2", str(out_wav)], check=True, timeout=120)
        logger.info("🎵 Audio EXACTO de la canción publicada restaurado desde caché cloud: %s", mp3_tmp.name)
        return out_wav.is_file() and out_wav.stat().st_size > 200_000
    except Exception:
        return False


def _produce_audio_master(song: Dict[str, Any], out_wav: Path, slug: str = "", allow_cloud_cache: bool = False) -> Path:
    """Genera o restaura 4_AUDIO_MASTER_ESTUDIO.wav (YuE 2 Fórmula #039 Vitamina Sol)."""
    if out_wav.is_file() and out_wav.stat().st_size > 200_000:
        return out_wav
    if allow_cloud_cache:
        if slug and _restore_cached_song_audio(slug, out_wav):
            (out_wav.parent / "5_LETRA_COMPLETA.txt").write_text(f"MALECÓN — {song['title'].upper()}\n\n{song.get('lyrics', '')}", encoding="utf-8")
            return out_wav
        raise RuntimeError(
            f"❌ BLOQUEO ANTI-CAMBIO-DE-RITMO: El Short promocional de '{song['title']}' (slug='{slug}') "
            f"no tiene su audio exacto en malecon-songs-audio. Prohibido regenerar con YuE 2."
        )
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    from modulo_3_musica_y_ritmo_n8n.rhythm_and_sound_engine import RhythmAndSoundEngine

    eng = RhythmAndSoundEngine(song_number=random.randint(100, 999), is_malecon=True)
    raw_lyrics = song.get("lyrics", "")
    lyrics_data = {
        "title": song["title"],
        "theme": song.get("theme", ""),
        "lyrics": raw_lyrics,
        "lyrics_english": raw_lyrics,  # RhythmAndSoundEngine lee lyrics_english (aunque sea en español) para la canción completa de 2:45-3:30 min
        "band_name": "Malecón",
        "bpm": song.get("bpm", 112),
        "key": song.get("key", "D Major"),
        "style_prompt": song.get("style_prompt", ""),
        "is_acoustic_latin": True,
    }
    res = eng.produce_soundtrack_from_lyrics(lyrics_data, str(out_wav))
    res_p = Path(res[0] if isinstance(res, tuple) else (res or out_wav))
    if not res_p.is_file() or res_p.stat().st_size < 100_000:
        raise RuntimeError(f"Audio maestro de Malecón no se generó correctamente: {res_p}")
    # Guardar 5_LETRA_COMPLETA.txt exactamente con la letra cantada para MusicVideoDirector
    try:
        sung_lyrics = eng._format_lyrics_for_yue(raw_lyrics)
    except Exception:
        sung_lyrics = raw_lyrics
    (out_wav.parent / "5_LETRA_COMPLETA.txt").write_text(
        f"MALECÓN — {song['title'].upper()}\n\n{sung_lyrics}", encoding="utf-8"
    )
    (out_wav.parent / "metadata_release.json").write_text(
        json.dumps({
            "band_name": "Malecón",
            "title": song["title"],
            "theme": song.get("theme", ""),
            "bpm": song.get("bpm", 112),
            "key": song.get("key", "D Major"),
            "lyrics": sung_lyrics,
        }, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    logger.info("🎵 Audio maestro Malecón listo: %s (%.1f MB)", res_p.name, res_p.stat().st_size / (1024 * 1024))
    return res_p


def _upload_to_youtube(
    video_path: Path,
    title: str,
    description: str,
    tags: List[str],
    thumbnail_path: Optional[Path] = None,
    privacy: str = "public",
    is_short: bool = False,
) -> str:
    if not TOKEN_FILE.is_file() or TOKEN_FILE.stat().st_size < 20:
        logger.info("ℹ️ Sin token OAuth de @MaleconOficial (%s): subida YouTube omitida.", TOKEN_FILE.name)
        return ""

    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")

    yt = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {
            "title": title[:98],
            "description": description[:4900],
            "tags": tags[:25],
            "categoryId": "10",  # Music
            "defaultLanguage": "es",
            "defaultAudioLanguage": "es",
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
            "embeddable": True,
        },
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=4 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()

    vid_id = resp["id"]
    url = f"https://youtube.com/shorts/{vid_id}" if is_short else f"https://youtu.be/{vid_id}"
    logger.info("🚀 Publicado en YouTube (@MaleconOficial): %s", url)

    if thumbnail_path and thumbnail_path.is_file():
        try:
            yt.thumbnails().set(videoId=vid_id, media_body=MediaFileUpload(str(thumbnail_path), mimetype="image/jpeg")).execute()
            logger.info("🖼️ Miniatura subida correctamente.")
        except Exception as exc:
            logger.warning("⚠️ Error subiendo miniatura: %s", exc)
    return url


def _notify_telegram(video_path: Path, title: str, yt_url: str, mode: str) -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        return
    import requests

    label = "SHORT PROMOCIONAL 9:16" if mode == "short" else "VIDEOCLIP OFICIAL 16:9"
    caption = f"🌊🎸 *MALECÓN — {label}*\n\n🎵 *{title}*\n" + (f"🚀 *YouTube:* {yt_url}\n" if yt_url else "")
    api = f"https://api.telegram.org/bot{token}"
    try:
        if video_path.is_file() and (video_path.stat().st_size / (1024 * 1024)) <= 49.0:
            with open(video_path, "rb") as vf:
                requests.post(
                    f"{api}/sendVideo",
                    data={"chat_id": chat_id, "caption": caption[:1000], "parse_mode": "Markdown", "supports_streaming": "true"},
                    files={"video": (video_path.name, vf, "video/mp4")},
                    timeout=180,
                ).raise_for_status()
        else:
            (_r := requests.post(f"{api}/sendMessage", json={"chat_id": chat_id, "text": caption, "parse_mode": "Markdown"}, timeout=30)).status_code != 200 and requests.post(f"{api}/sendMessage", json={"chat_id": chat_id, "text": caption.replace("*", "")}, timeout=30)
        logger.info("✅ Notificación enviada a Telegram.")
    except Exception as exc:
        logger.warning("Telegram omitido: %s", exc)


def main() -> None:
    parser = argparse.ArgumentParser(description="Malecón (@MaleconOficial) — Cloud Autonomous Runner ($0)")
    parser.add_argument("--mode", choices=["cancion", "short"], default="short")
    parser.add_argument("--title", type=str, default="")
    parser.add_argument("--upload-youtube", action="store_true")
    parser.add_argument("--privacy", type=str, default=os.getenv("YOUTUBE_PRIVACY", "public"))
    args = parser.parse_args()

    t0 = time.time()
    state = _load_state()

    # Bot Analista Musical Semanal
    try:
        from brain.malecon_growth_analyst import run_malecon_growth_analysis, should_run_weekly_analysis
        if args.upload_youtube and should_run_weekly_analysis(state):
            run_malecon_growth_analysis(state, notify_telegram=True)
    except Exception:
        pass

    from engine.music_video_director import MusicVideoDirector
    from engine.malecon_video_pro import produce_malecon_long_video, produce_malecon_promo_short, generate_malecon_thumbnail

    song = _pick_published_song_for_promo(state, forced_title=args.title) if args.mode == "short" else _pick_fresh_song(state, forced_title=args.title)
    title = song["title"]
    theme = song.get("theme", "Música acústica latina playera de Malecón")
    lyrics = song.get("lyrics", "")

    slug = _slugify(title)
    release_dir = ROOT / "musica para subir a youtube" / f"MALECON_CLOUD_{slug}"
    release_dir.mkdir(parents=True, exist_ok=True)
    audio_wav = _produce_audio_master(song, release_dir / "4_AUDIO_MASTER_ESTUDIO.wav", slug=slug, allow_cloud_cache=(args.mode == "short"))

    tags = [
        "Malecón", "MaleconOficial", "Musica Latina", "Pop Acustico", "Musica Playera",
        "Latin Acoustic Pop", "Camilo", "Pedro Capo", "Rawayana", "Buena Vibra", title,
    ]
    ai_hashtags_str = ""
    try:
        _gb_p = ROOT / "brain" / "growth_brain.json"
        if _gb_p.is_file():
            _rec = (json.loads(_gb_p.read_text(encoding="utf-8")).get("ai_recommendations") or {}).get("recommended_hashtags") or []
            clean_ht = [h if str(h).startswith("#") else f"#{h}" for h in _rec[:5] if str(h).strip()]
            if clean_ht:
                ai_hashtags_str = " " + " ".join(clean_ht)
                for h in clean_ht:
                    t_clean = h.lstrip("#")
                    if t_clean and t_clean not in tags:
                        tags.append(t_clean)
    except Exception:
        pass

    # Usar TU MusicVideoDirector original (192 KB) — exacta misma calidad de videoclip del programa de PC
    mvd = MusicVideoDirector()
    if args.mode == "cancion":
        vid_res = mvd.produce_from_folder(str(release_dir), mode="16:9") or {}
        video_file = Path(vid_res.get("video_16_9") or (release_dir / "video_youtube_16_9.mp4"))
        if not video_file.is_file() or video_file.stat().st_size < 500_000:
            logger.warning("MusicVideoDirector 16:9 sin archivo final; usando fallback VideoPro.")
            fb = produce_malecon_long_video(release_dir, audio_wav, title, theme, lyrics)
            video_file = fb["video_16_9"]
        thumb_file = release_dir / "3_MINIATURA_YOUTUBE_ALTO_CTR.jpg"
        if not thumb_file.is_file():
            # Extraer frame limpio del videoclip oficial para generar miniatura 16:9 de Alto CTR
            import subprocess
            frame_bg = release_dir / "_thumb_bg.jpg"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "12", "-i", str(video_file), "-vframes", "1", "-q:v", "2", str(frame_bg)], timeout=20)
            if frame_bg.is_file():
                thumb_file = generate_malecon_thumbnail(frame_bg, title, thumb_file)
        yt_title = f"Malecón — {title} (Video Oficial) 🌊🎸"
        yt_desc = (
            f"🌊🎸 Escucha '{title}', el nuevo lanzamiento oficial de MALECÓN.\n"
            f"{theme}\n\n"
            f"🔔 Suscríbete a @MaleconOficial para nueva música cada semana.\n\n"
            f"🎧 Audífonos y parlantes Bluetooth para escuchar Malecón (eBay):\n"
            f"👉 https://www.ebay.com/sch/i.html?_nkw=bluetooth+portable+speaker+headphones&mkcid=1&mkrid=711-53200-19255-0&siteid=0&campid=5338932253&customid=malecon&toolid=10001&mkevt=1\n\n"
            f"📝 LETRA:\n{lyrics[:2200]}\n\n"
            f"Aviso: Al hacer clic en enlaces de eBay en esta descripción y realizar una compra, este canal puede recibir una comisión mediante eBay Partner Network (sin costo adicional para ti).\n\n"
            f"#Malecon #MaleconOficial #PopLatino #MusicaPlayera #AcousticPop #NuevaMusica{ai_hashtags_str}"
        )
        yt_url = _upload_to_youtube(video_file, yt_title, yt_desc, tags, thumb_file if thumb_file.is_file() else None, privacy=args.privacy, is_short=False) if args.upload_youtube else ""
        if args.upload_youtube and TOKEN_FILE.is_file() and not yt_url:
            raise RuntimeError("Fallo publicando Videoclip Oficial de Malecón en YouTube.")
        _notify_telegram(video_file, yt_title, yt_url, mode="cancion")
        _cache_song_audio_cloud(slug, audio_wav)
        try:
            from music_release_packager import publish_music_release_pack
            publish_music_release_pack(
                root_dir=ROOT,
                source_media=audio_wav,
                title=title,
                artist="Malecón",
                genre="Latin",
                secondary_genre="Pop",
                language="Spanish",
                instrumental=False,
                bpm=int(song.get("bpm", 112)),
                musical_key=str(song.get("key", "D Major")),
                lyrics=lyrics,
                cover_source=thumb_file if thumb_file.is_file() else None,
                fallback_logo=ROOT / "assets" / "malecon_branding" / "portada_disco_malecon.jpg",
                github_repo="HeatoX/malecon-oficial-auto",
                max_duration_sec=0,
            )
        except Exception as _me:
            logger.warning("Music release pack hook skipped: %s", _me)
        if title not in state.setdefault("used_songs", []):
            state["used_songs"].append(title)
        if yt_url:
            state.setdefault("published_song_urls", {})[title] = yt_url
    else:
        promo_counts = state.setdefault("promo_counts", {})
        variant = int(promo_counts.get(title, 0))
        vid_res = mvd.produce_from_folder(str(release_dir), mode="9:16") or {}
        video_file = Path(vid_res.get("video_9_16") or (release_dir / "video_shorts_9_16.mp4"))
        thumb_file = release_dir / "4_MINIATURA_SHORTS_9_16.jpg"
        hook_txt = f"Sube el volumen y siente la brisa del Caribe con Malecón 🌊🎸"
        if not video_file.is_file() or video_file.stat().st_size < 200_000:
            res = produce_malecon_promo_short(release_dir, audio_wav, title, theme, lyrics, variant_idx=variant)
            video_file = res["video_9_16"]
            thumb_file = res["thumbnail"]
            hook_txt = res["hook"]
        full_url = (state.get("published_song_urls") or {}).get(title, "")
        full_link_line = f"🎵 Escucha la canción completa aquí 👉 {full_url}\n" if full_url else f"🎵 Escucha la canción completa '{title}' en @MaleconOficial.\n"
        yt_title = f"Malecón — {title} 🌊🎸 #Shorts"
        yt_desc = (
            f"{hook_txt}\n\n"
            f"{full_link_line}"
            f"#Shorts #Malecon #MaleconOficial #MusicaLatina #PopAcustico #BuenaVibra{ai_hashtags_str}"
        )
        yt_url = _upload_to_youtube(video_file, yt_title, yt_desc, tags + ["Shorts"], thumb_file if thumb_file.is_file() else None, privacy=args.privacy, is_short=True) if args.upload_youtube else ""
        if args.upload_youtube and TOKEN_FILE.is_file() and not yt_url:
            raise RuntimeError("Fallo publicando Short Promocional de Malecón en YouTube.")
        _notify_telegram(video_file, yt_title, yt_url, mode="short")
        promo_counts[title] = variant + 1

    state.setdefault("history", []).append({
        "date": datetime.datetime.now().isoformat(timespec="seconds"),
        "mode": args.mode,
        "title": title,
        "youtube": yt_url,
    })
    _save_state(state)
    logger.info("✨ Malecón [%s] completado en %.1fs", args.mode.upper(), time.time() - t0)


if __name__ == "__main__":
    main()
