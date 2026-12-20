"""
CATÁLOGO Y GENERADOR DE CANCIONES — MALECÓN
Banda virtual de Latin Acoustic Pop / Feel-Good Indie Pop (Fórmula #039 Vitamina Sol).
Regla de Oro:
- SONIDO INMUTABLE: 112 BPM, D Major, guitarra acústica de nylon, ukelele alegre,
  cajón, bongós, palmas, bajo acústico cálido, voz tenor juvenil sonriente estilo Camilo
  (clonada al perfil de formantes de #039 Vitamina Sol) y segunda voz en los coros.
- LETRAS VARIADAS Y VIRALES ("De Todo un Poco"):
  Historias cotidianas de amor en casa, comedia diaria, familia, mascotas, superación,
  amigos/barrio, coqueteo/despecho alegre y escapadas.
"""

import os
import sys

# Perfil musical inmutable para Malecón (Fórmula Oficial #039 Vitamina Sol)
MALECON_PROFILE = {
    "band_name": "Malecón",
    "genre": "2024 Viral Latin Pop / Feel-Good Acoustic Indie Pop",
    "bpm": 112,
    "tuning": "D Major",
    "key": "D Major",
    "groove": "surf_pop_playero",
    "groove_name": "Latin Pop Viral (Acoustic Feel-Good - Fórmula Vitamina Sol)",
    "feel": "cheerful acoustic guitar strumming with bright nylon strings, playful joyful ukulele melody, light tropical cajón and bongo percussion with handclaps, warm bouncy acoustic bassline",
    "style_prompt": (
        "2024 Viral Latin Pop, Feel-Good Acoustic Indie Pop, 112 BPM, D Major, cheerful acoustic guitar strumming with bright nylon strings, playful joyful ukulele melody, light tropical cajón and bongo percussion with handclaps, warm bouncy acoustic bassline, youthful bright charismatic melodic male Latin tenor vocalist singing in Spanish with sweet smiling head-voice and warm passionate delivery like Camilo and Pedro Capó, sunny positive summer vacation vibes, ultra-catchy sing-along radio chorus, sparkling pristine acoustic pop production"
    ),
    "is_acoustic_latin": True
}

# Canciones pre-escritas listas para producción instantánea (combinando V2 + V1 cotidiano + Gemini)
from brain.malecon_songbook_vol2 import MALECON_SONGBOOK_V2
try:
    from brain.malecon_songbook import MALECON_SONGBOOK
except Exception:
    MALECON_SONGBOOK = []
try:
    from brain.malecon_songbook_gemini import MALECON_SONGBOOK_GEMINI
except Exception:
    MALECON_SONGBOOK_GEMINI = []

MALECON_SONGS = list(MALECON_SONGBOOK_V2)
for s in MALECON_SONGBOOK:
    if s["title"].lower().strip() not in {x["title"].lower().strip() for x in MALECON_SONGS}:
        MALECON_SONGS.append(s)
for s in MALECON_SONGBOOK_GEMINI:
    if s["title"].lower().strip() not in {x["title"].lower().strip() for x in MALECON_SONGS}:
        MALECON_SONGS.append(s)


def save_or_update_gemini_song(title: str, theme: str, lyrics: str) -> dict:
    t_clean = title.strip()
    theme_clean = theme.strip()
    lyrics_clean = lyrics.strip()
    song_obj = {"title": t_clean, "theme": theme_clean, "lyrics": lyrics_clean}

    # 1. Actualizar en memoria
    found = False
    for i, s in enumerate(MALECON_SONGS):
        if s["title"].lower().strip() == t_clean.lower():
            MALECON_SONGS[i] = {**s, **song_obj}
            found = True
            break
    if not found:
        MALECON_SONGS.insert(0, song_obj)

    # 2. Persistir en malecon_songbook_gemini.py
    gemini_file = os.path.join(os.path.dirname(__file__), "malecon_songbook_gemini.py")
    current_list = []
    try:
        from brain import malecon_songbook_gemini
        import importlib
        importlib.reload(malecon_songbook_gemini)
        current_list = list(malecon_songbook_gemini.MALECON_SONGBOOK_GEMINI)
    except Exception:
        pass

    c_found = False
    for i, s in enumerate(current_list):
        if s["title"].lower().strip() == t_clean.lower():
            current_list[i] = {"title": t_clean, "theme": theme_clean, "lyrics": lyrics_clean}
            c_found = True
            break
    if not c_found:
        current_list.append({"title": t_clean, "theme": theme_clean, "lyrics": lyrics_clean})

    try:
        with open(gemini_file, "w", encoding="utf-8") as f:
            f.write('"""\nCANCIONERO OFICIAL ÉLITE — MALECÓN (Generado por Gemini AI)\n"""\n\n')
            f.write('MALECON_SONGBOOK_GEMINI = [\n')
            for s in current_list:
                t_esc = s["title"].replace('\\', '\\\\').replace('"', '\\"')
                th_esc = s.get("theme", "").replace('\\', '\\\\').replace('"', '\\"')
                lyrics_esc = s["lyrics"].replace('\\', '\\\\').replace('"""', '\\"\\"\\"')
                f.write('    {\n')
                f.write(f'        "title": "{t_esc}",\n')
                f.write(f'        "theme": "{th_esc}",\n')
                f.write(f'        "lyrics": """{lyrics_esc}"""\n')
                f.write('    },\n')
            f.write(']\n')
    except Exception as e:
        print(f"⚠️ Error guardando en {gemini_file}: {e}")

    return song_obj


def get_malecon_song(title: str = None, song_number: int = 1) -> dict:
    """
    Retorna una canción del catálogo de Malecón garantizando:
    - Sonido, ritmo, instrumentos y voz 100% inmutables (Fórmula #039 Vitamina Sol, 112 BPM, D Major).
    - Letras variadas y cotidianas ("de todo un poco").
    """
    import unicodedata
    import re
    from brain import memory_manager

    if isinstance(title, int):
        song_number = title
        title = None

    def _simplify(s: str) -> str:
        if not s:
            return ""
        norm = unicodedata.normalize('NFKD', str(s)).encode('ASCII', 'ignore').decode('utf-8').lower()
        return re.sub(r"[^a-z0-9]", "", norm)

    produced = set()
    try:
        produced = {_simplify(s["title"]) for s in memory_manager.get_all_songs(band_filter="Malecón")}
    except Exception:
        pass

    target_song = None

    # Caso 1: El usuario pidió una canción específica por título
    if title and str(title).strip():
        t_clean = _simplify(str(title).strip())
        target_song = next((s for s in MALECON_SONGS if _simplify(s["title"]) == t_clean), None)

        try:
            from brain import malecon_songbook_gemini
            import importlib
            importlib.reload(malecon_songbook_gemini)
            for gs in malecon_songbook_gemini.MALECON_SONGBOOK_GEMINI:
                if _simplify(gs.get("title", "")) == t_clean:
                    if target_song:
                        target_song = {**target_song, **gs}
                    else:
                        target_song = gs
                        MALECON_SONGS.append(gs)
                    break
        except Exception:
            pass

        # Si aún no existe, componerla al instante con Gemini respetando la temática cotidiana del título
        if not target_song:
            try:
                from brain.malecon_ai_composer import composer
                theme = f"Historia cotidiana viral, alegre, cercana y emotiva sobre {str(title).strip()}"
                comp = composer.compose_from_idea(str(title).strip(), custom_title=str(title).strip())
                target_song = {
                    "title": comp.get("title") or str(title).strip(),
                    "theme": comp.get("theme") or theme,
                    "lyrics": comp["lyrics"]
                }
                save_or_update_gemini_song(target_song["title"], target_song["theme"], target_song["lyrics"])
                print(f"✅ [Malecon Catalog] Canción solicitada '{target_song['title']}' compuesta al instante.")
            except Exception as e:
                print(f"⚠️ [Malecon Catalog] Error componiendo canción solicitada '{title}': {e}")

    # Caso 2: El usuario no especificó título -> Componer una canción 100% NUEVA y ORIGINAL con Gemini AI
    if not target_song:
        try:
            from brain.malecon_ai_composer import composer
            comp = composer.compose_autonomous_viral_hit()
            if comp and comp.get("lyrics"):
                target_song = {
                    "title": comp["title"],
                    "theme": comp["theme"],
                    "lyrics": comp["lyrics"]
                }
                save_or_update_gemini_song(target_song["title"], target_song["theme"], target_song["lyrics"])
                print(f"✨ [Malecon AI Composer] Nueva canción original compuesta desde cero: '{target_song['title']}'")
        except Exception as e:
            print(f"⚠️ [Malecon Catalog] Aviso componiendo canción autónoma: {e}")

    # Caso 3: Respaldo del catálogo si no hubo conexión
    if not target_song:
        try:
            from brain import malecon_songbook_gemini
            import importlib
            importlib.reload(malecon_songbook_gemini)
            gemini_map = {_simplify(gs.get("title", "")): gs for gs in malecon_songbook_gemini.MALECON_SONGBOOK_GEMINI}
        except Exception:
            gemini_map = {}

        unproduced = []
        for s in MALECON_SONGS:
            s_clean = _simplify(s["title"])
            if s_clean not in produced:
                merged = {**s, **gemini_map[s_clean]} if s_clean in gemini_map else s
                unproduced.append(merged)

        non_beach = [
            s for s in unproduced
            if not any(k in (s["title"] + " " + s.get("theme", "")).lower() for k in ["caracoles", "hamaca", "orilla", "sombrilla"])
        ]
        if non_beach:
            target_song = non_beach[0]
        elif unproduced:
            target_song = unproduced[0]

    if not target_song:
        target_song = MALECON_SONGS[0]

    return {
        "title": target_song["title"],
        "theme": target_song.get("theme", "Pop Acústico Cotidiano Viral"),
        "lyrics": target_song["lyrics"],
        "bpm": 112,
        "key": "D Major",
        "groove": MALECON_PROFILE["groove"],
        "groove_name": MALECON_PROFILE["groove_name"],
        "feel": MALECON_PROFILE["feel"],
        "style_prompt": MALECON_PROFILE["style_prompt"],
        "band": "Malecón",
        "is_acoustic_latin": True
    }
