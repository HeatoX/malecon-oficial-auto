"""Bot Analista Musical Semanal — MALECÓN (@MaleconOficial).

Consulta métricas reales de YouTube Data API v3, clasifica las canciones por vibra
(playero, cafecito_manana, amor_romance, fiesta_barrio, nostalgia_familia) y ajusta
los pesos de selección para que las próximas canciones y Shorts potencien lo que más
engancha a la audiencia.
"""

from __future__ import annotations

import datetime
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List

import requests

logger = logging.getLogger("Malecon.GrowthAnalyst")

ROOT = Path(__file__).resolve().parents[1]
TOKEN_FILE = ROOT / "brain" / "youtube_token_malecon.json"
STATE_FILE = ROOT / "brain" / "malecon_rotation_state.json"

VIBE_KEYWORDS: Dict[str, List[str]] = {
    "playero_mar": ["playa", "mar", "arena", "coco", "chanclas", "sal", "hamaca", "sol", "caracol", "brisa", "malecón", "malecon"],
    "cafecito_manana": ["café", "cafecito", "mañana", "domingo", "alarma", "despertar", "desayuno"],
    "amor_romance": ["quererte", "beso", "abrazo", "amor", "corazón", "bonita", "contigo", "canto"],
    "fiesta_barrio": ["tambor", "fiesta", "bailar", "vecino", "esquina", "tiendita", "mango", "sabor"],
    "nostalgia_familia": ["abuela", "radio", "foto", "maiquetía", "recuerdo", "casa", "viejo"],
}


def classify_malecon_vibe(text: str) -> str:
    low = (text or "").lower()
    for vibe, kws in VIBE_KEYWORDS.items():
        if any(k in low for k in kws):
            return vibe
    return "playero_mar"


def should_run_weekly_analysis(state: Dict[str, Any], min_days: int = 6) -> bool:
    ins = state.get("analytics_insights") or {}
    upd = ins.get("updated_at")
    if not upd:
        return True
    try:
        return (datetime.datetime.now() - datetime.datetime.fromisoformat(upd)).days >= min_days
    except Exception:
        return True


def run_malecon_growth_analysis(state: Dict[str, Any], notify_telegram: bool = True) -> Dict[str, Any]:
    if not TOKEN_FILE.is_file():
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
        items = ch.get("items") or []
        if not items:
            return {}
        uploads_pl = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
        pl = yt.playlistItems().list(part="contentDetails", playlistId=uploads_pl, maxResults=35).execute()
        vids = [it["contentDetails"]["videoId"] for it in (pl.get("items") or [])]
        if not vids:
            return {}

        stats = yt.videos().list(part="snippet,statistics", id=",".join(vids)).execute().get("items") or []
        vibe_scores: Dict[str, List[float]] = {}
        ranked = []
        for it in stats:
            title = it["snippet"]["title"]
            st = it.get("statistics") or {}
            views = int(st.get("viewCount") or 0)
            likes = int(st.get("likeCount") or 0)
            comments = int(st.get("commentCount") or 0)
            score = round(views + likes * 12 + comments * 25, 2)
            vibe = classify_malecon_vibe(title)
            vibe_scores.setdefault(vibe, []).append(score)
            ranked.append({"id": it["id"], "title": title[:70], "vibe": vibe, "views": views, "likes": likes, "score": score})

        ranked.sort(key=lambda x: x["score"], reverse=True)
        avg_v = {k: sum(v) / len(v) for k, v in vibe_scores.items() if v}
        g_avg = max(1.0, sum(avg_v.values()) / max(1, len(avg_v)))
        weights = {k: round(max(0.6, min(2.4, sc / g_avg)), 2) for k, sc in avg_v.items()}

        insights = {
            "updated_at": datetime.datetime.now().isoformat(timespec="seconds"),
            "videos_analyzed": len(ranked),
            "vibe_weights": weights,
            "top_videos": ranked[:5],
        }
        state["analytics_insights"] = insights

        if notify_telegram and ranked:
            tok = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
            cid = os.getenv("TELEGRAM_CHAT_ID", "").strip()
            if tok and cid:
                top = ranked[0]
                msg = (
                    f"🎸📊 *ANALISTA MUSICAL — MALECÓN*\n"
                    f"• Videos analizados: {len(ranked)}\n"
                    f"• Top canción/Short: _{top['title']}_ ({top['views']} vistas | {top['likes']} ❤️)\n"
                    f"• Vibras ganadoras: `{weights}`"
                )
                try:
                    requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", json={"chat_id": cid, "text": msg, "parse_mode": "Markdown"}, timeout=20)
                except Exception:
                    pass
        logger.info("🎸📊 [Malecón Analyst] %d videos analizados. Pesos: %s", len(ranked), weights)
        return insights
    except Exception as exc:
        logger.warning("[Malecón Analyst] Omitido: %s", exc)
        return {}
