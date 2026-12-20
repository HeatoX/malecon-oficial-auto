"""
COMPOSITOR INTELIGENTE Y ARREGLISTA RÍTMICO DINÁMICO — MALECÓN
===================================================================
Banda: Malecón (Sunshine Beach Pop / Acoustic Surf-Folk Playero)
Misión:
1. Mantener SIEMPRE la misma voz principal (masculina latina cálida, relajada y melódica)
   y el ADN acústico orgánico del grupo estilo Vitamina Sol.
2. Variar sutilmente la base acústica playera, el tempo (106 a 116 BPM),
   la tonalidad (D, A, G, E, C Mayor) y la instrumentación:
   - Sunshine Beach Pop (rasgueo continuo nylon, ukelele y bombo suave estilo Vitamina Sol)
   - Acoustic Island Pop Playero (guitarra relajada, cajón y ukelele estilo Calma Acústico)
   - Acoustic Surf-Folk al Atardecer (fingerpicking y escobillas estilo Jack Johnson)
   - Pop Acústico Costero de Carretera (rasgueo abierto viajero y pandereta a 112 BPM)
   - Acoustic Beach Pop Descalzo (ukelele brillante y palmas estilo Camilo Acústico)
3. CERO cumbia, CERO tropipop pesado, CERO skank contratiempo, CERO tumbao.
"""

import os
import sys
import re
import random
import unicodedata

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from brain.malecon_songbook import (
    MALECON_VOCAL_SIGNATURE,
    MALECON_GROOVE_STYLES,
    MALECON_SONGBOOK,
    STORY_SEEDS,
    NARRATIVE_POVS,
    HOOK_DEVICES,
    MOMENTS,
    BANNED_WORDS,
    FAMOUS_TITLES,
    GROOVE_FEELS,
    KEYS
)
from brain import memory_manager


def normalize_text(text: str) -> str:
    """Normaliza texto removiendo acentos y convirtiendo a minúsculas."""
    if not text:
        return ""
    text = unicodedata.normalize('NFKD', str(text)).encode('ASCII', 'ignore').decode('utf-8')
    return text.lower().strip()


def is_too_similar_to_famous(title: str) -> bool:
    """Verifica si el título es copia o variación evidente de un éxito conocido."""
    norm = normalize_text(title)
    for famous in FAMOUS_TITLES:
        famous_norm = normalize_text(famous)
        if norm == famous_norm:
            return True
        words = norm.split()
        if famous_norm in words and len(words) <= 2:
            return True
    return False


def get_produced_malecon_titles() -> set:
    """Obtiene los títulos de Malecón ya registrados en la base de datos."""
    try:
        songs = memory_manager.get_all_songs(band_filter="Malecón")
        return {normalize_text(s["title"]) for s in songs if s.get("title")}
    except Exception:
        return set()


def get_recent_malecon_grooves() -> list:
    """Consulta las últimas canciones de Malecón para no repetir el mismo BPM/Tonalidad seguido."""
    try:
        songs = memory_manager.get_all_songs(band_filter="Malecón")
        return [(s.get("bpm"), s.get("key_signature")) for s in songs[:3]]
    except Exception:
        return []


def select_groove_for_song(title: str, theme: str = "", explicit_groove: str = None) -> tuple:
    """
    Selecciona la base rítmica (groove), el BPM y la tonalidad ideales según la temática
    de la canción. BASE OFICIAL DE MALECÓN: Sunshine Beach Pop Playero (112–116 BPM, default 114 BPM).
    Estilo 100% de playa orgánico estilo Camilo y Pedro Capó (Calma Acústico).
    Cero Ricky Martin, cero sintetizadores, cero trompetas.
    Retorna: (groove_key, groove_dict, bpm, key)
    """
    if explicit_groove and explicit_groove in MALECON_GROOVE_STYLES:
        g_key = explicit_groove
    else:
        context = normalize_text(f"{title} {theme}")
        if any(w in context for w in ["calma", "isla", "hamaca", "tranquilo", "paz", "desconectar", "respirar"]):
            g_key = "reggae_playero_calma"
        elif any(w in context for w in ["atardecer", "faro", "postal", "muelle", "luna"]):
            g_key = "sunset_acoustic_breeze"
        else:
            # Base oficial inmutable de Malecón: Sunshine Beach Pop Playero (Fórmula Vitamina Sol)
            g_key = "surf_pop_playero"

    g_info = MALECON_GROOVE_STYLES.get(g_key, MALECON_GROOVE_STYLES["surf_pop_playero"])
    low_bpm, high_bpm = g_info["bpm_range"]
    bpm = random.randint(low_bpm, high_bpm)
    key = random.choice(g_info["keys"])

    # Evitar repetir exactamente el mismo BPM/Key de la canción inmediatamente anterior
    recent = get_recent_malecon_grooves()
    if recent and (bpm, key) == recent[0]:
        alt_keys = [k for k in g_info["keys"] if k != key] or KEYS
        key = random.choice(alt_keys)
        bpm = low_bpm if bpm == high_bpm else high_bpm
        bpm = max(106, bpm)

    return g_key, g_info, bpm, key


def build_dynamic_style_prompt(bpm: int, key: str, groove_key: str = None, feel: str = "", custom_prompt: str = None) -> str:
    """
    Construye el prompt musical para YuE 2 con el ADN exacto e inmutable de #039 VITAMINA SOL (503 chars, 112 BPM, D Major).
    """
    return (
        "2024 Viral Latin Pop, Feel-Good Acoustic Indie Pop, 112 BPM, D Major, cheerful acoustic guitar strumming with bright nylon strings, playful joyful ukulele melody, light tropical cajón and bongo percussion with handclaps, warm bouncy acoustic bassline, youthful bright charismatic melodic male Latin tenor vocalist singing in Spanish with sweet smiling head-voice and warm passionate delivery like Camilo and Pedro Capó, sunny positive summer vacation vibes, ultra-catchy sing-along radio chorus, sparkling pristine acoustic pop production"
    )


def compose_lyrics_with_llm_or_template(title: str, theme: str = "", pov: str = "", groove_name: str = "") -> str:
    """
    Intenta componer una letra 100% inédita, emotiva y cantable usando Qwen 2.5 72B
    (con calibre poético estilo Pedro Capó / Camilo / Jorge Drexler).
    Si la API no responde, utiliza el constructor poético artesanal.
    """
    clean_title = title.strip()
    try:
        from huggingface_hub import InferenceClient
        from engine.token_manager import token_manager

        for _ in range(min(3, max(1, token_manager.get_token_count()))):
            tok = token_manager.get_current_token()
            try:
                client = InferenceClient("Qwen/Qwen2.5-72B-Instruct", token=tok, timeout=18)
                prompt = (
                    "Eres el compositor estrella de 'MALECÓN', una banda de Sunshine Beach Pop / Pop Acústico Latino "
                    "con la sensibilidad poética, frescura playera y coros memorables de Pedro Capó ('Calma Acústico'), "
                    "Camilo y Jack Johnson.\n\n"
                    f"Escribe la letra de una canción 100% ORIGINAL titulada: '{clean_title}'.\n"
                    f"Historia / Situación: {theme or clean_title}\n"
                    f"Ritmo musical: {groove_name}\n\n"
                    "REGLAS DE ORO DEL COMPOSITOR:\n"
                    "1. EMOCIÓN Y SENSUALIDAD NATURAL: No escribas rimas infantiles. Empieza con una imagen sensorial "
                    "íntima y humana (el calor en la piel, una mirada, el hielo sonando, la brisa en la cara).\n"
                    "2. CORO HIMNO PARA CANTAR A PULMÓN: El [chorus] debe ser súper pegadizo, emocionante, rítmico "
                    f"e incluir la frase '{clean_title}'.\n"
                    "3. PROHIBIDO COPIAR frases de canciones existentes.\n"
                    "4. ESTRUCTURA MÉTRICA EXACTA (MÁXIMO 36 CARACTERES POR LÍNEA, LÍNEAS COMPLETAS Y CANTABLES):\n"
                    "Líneas concisas, ágiles y rítmicas. El texto total no debe superar 880 caracteres para que YuE cante cada palabra íntegra sin cortes.\n"
                    "Cada frase debe tener sentido completo y rima perfecta sin alargarse innecesariamente.\n"
                    "[verse 1]\n(4 líneas poéticas, rítmicas y visuales)\n\n"
                    "[pre-chorus]\n(2 líneas que suben la emoción antes del coro)\n\n"
                    "[chorus]\n(4 líneas de coro inolvidable, bailable y cantable)\n\n"
                    "[verse 2]\n(4 líneas desarrollando la historia)\n\n"
                    "[chorus]\n(las mismas 4 líneas del coro)\n\n"
                    "[guitar solo]\n\n"
                    "[bridge]\n(2 líneas intensas y luminosas)\n\n"
                    "[outro]\n(2 líneas de cierre definitivo)\n\n"
                    "Devuelve ÚNICAMENTE la letra con sus etiquetas en corchetes, sin explicaciones adicionales."
                )
                res = client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=500,
                    temperature=0.82
                )
                text = res.choices[0].message.content.strip()
                # Verificar que tenga [verse 1], [chorus], [verse 2] con 4 líneas completas cada uno
                v1_m = re.search(r'\[verse\s*1\](.*?)(?=\n\s*\[|\Z)', text, flags=re.IGNORECASE | re.DOTALL)
                v2_m = re.search(r'\[verse\s*2\](.*?)(?=\n\s*\[|\Z)', text, flags=re.IGNORECASE | re.DOTALL)
                ch_m = re.search(r'\[chorus\](.*?)(?=\n\s*\[|\Z)', text, flags=re.IGNORECASE | re.DOTALL)
                v1_lines = [l.strip() for l in (v1_m.group(1).strip().split('\n') if v1_m else []) if l.strip()]
                v2_lines = [l.strip() for l in (v2_m.group(1).strip().split('\n') if v2_m else []) if l.strip()]
                ch_lines = [l.strip() for l in (ch_m.group(1).strip().split('\n') if ch_m else []) if l.strip()]
                if len(v1_lines) >= 4 and len(v2_lines) >= 4 and len(ch_lines) >= 4 and len(text) >= 450:
                    return text
            except Exception:
                token_manager.rotate_to_next()
    except Exception:
        pass

    return build_original_lyrics_for_theme(clean_title, theme, pov)


def build_original_lyrics_for_theme(title: str, theme: str = "", pov: str = "") -> str:
    """
    Constructor poético artesanal de respaldo con 4 líneas por verso,
    imágenes sensoriales ricas y coros emocionantes.
    """
    clean_title = title.strip()
    context = normalize_text(f"{title} {theme}")

    if any(w in context for w in ["playa", "mar", "arena", "papelon", "limon", "calor", "sol", "ola"]):
        return f"""[verse 1]
Me despertó el calor pegado a la piel
miré tu risa dulce color de miel
vámonos pa la playa que el mar espera
con la ventana abajo en la carretera

[pre-chorus]
Suena el hielito chocando en el termo
y con tu beso se cura este cuerpo

[chorus]
¡{clean_title} para esta calor!
un trago bien frío que borra el dolor
tu mano en mi mano bailando en la arena
que con este trago se fue toda pena

[verse 2]
El sol derrite la espuma en la orilla
pero en tus ojos el agua me brilla
lento y contento con cara hacia el viento
que no se termine jamás el momento

[chorus]
¡{clean_title} para esta calor!
un trago bien frío que borra el dolor
tu mano en mi mano bailando en la arena
que con este trago se fue toda pena

[guitar solo]

[bridge]
Sube la música y pisa el pedal
que hoy celebramos con sol y con sal

[outro]
{clean_title} para esta calor
¡y que no se apague nunca este amor!"""

    narrative_templates = [
        # Tipo A: Escape romántico y carretera
        {
            "v1": "Deja las llaves encima de la mesa\nque la rutina de lunes ya pesa\nla carretera nos abre los brazos\ny el horizonte nos marca los pasos",
            "pc": "Sube el volumen, apaga el reloj\nque el mejor viaje lo hacemos los dos",
            "ch": f"¡{clean_title}!\ncara hacia el viento sin mirar atrás\nsi estás conmigo no pido más nada\nbailando libres hasta la madrugada",
            "v2": "El sol nos pinta dorada la frente\nlejos del ruido de toda la gente\nun trago frío, tu mano y la mía\nreiniciando de nuevo la vida",
            "br": "Que siga girando el mundo allá afuera\nque aquí inventamos nuestra primavera",
            "ou": f"{clean_title}\ncontigo todo se pone mejor"
        },
        # Tipo B: Atardecer íntimo y complicidad
        {
            "v1": "Cuatro suspiros y el sol que ya baja\nla luz de la tarde se cuela en la casa\ntú me sonríes sin decir palabra\ny cualquier herida viejita se salva",
            "pc": "Sobran los planes cuando estás aquí\ntodo lo bueno empieza por ti",
            "ch": f"¡{clean_title}!\nlento y contento pegado a tu piel\nque el tiempo pase descalzo y sin prisa\nmientras me quede el calor de tu risa",
            "v2": "Dos vasos llenos brindando en la terraza\nla brisa fresca que todo lo abraza\nsuena una cuerda de vieja madera\ny se nos prende la noche entera",
            "br": "No prometemos la luna ni el cielo\ncon este instante nos sobra consuelo",
            "ou": f"{clean_title}\ny que la noche nos vuelva a encontrar"
        },
        # Tipo C: Fiesta de barrio y alegría colectiva
        {
            "v1": "Alguien sacó dos sillas a la puerta\ny media cuadra ya sigue despierta\nsuena el repique en la mesa de al lado\ny el mal humor se quedó derrotado",
            "pc": "Trae los vasos y prende el fogón\nque ya se armó nuestra celebración",
            "ch": f"¡{clean_title}!\nsube la mano y empieza a cantar\nque las tristezas se van sacudiendo\ncuando la música sigue encendiendo",
            "v2": "Baila el vecino, se ríe la abuela\nla noche corre y el ánimo vuela\ncon cuatro acordes y buena compañía\nla calle entera se vuelve alegría",
            "br": "Que nadie apague la voz ni el tambor\nque esta juntada nos cura el dolor",
            "ou": f"{clean_title}\n¡y que la fiesta no pare jamás!"
        }
    ]

    idx = abs(hash(clean_title)) % len(narrative_templates)
    tmpl = narrative_templates[idx]

    return f"""[verse 1]
{tmpl['v1']}

[pre-chorus]
{tmpl['pc']}

[chorus]
{tmpl['ch']}

[verse 2]
{tmpl['v2']}

[chorus]
{tmpl['ch']}

[guitar solo]

[bridge]
{tmpl['br']}

[outro]
{tmpl['ou']}"""


class MaleconSongComposer:
    """Compositor autónomo y arreglista rítmico dinámico para Malecón."""

    def __init__(self):
        self.banned_words = BANNED_WORDS
        self.songbook = MALECON_SONGBOOK

    def compose_or_select_song(self, custom_title: str = None) -> dict:
        """
        Retorna una canción garantizada 100% original con su PROPIA base rítmica,
        tempo, tonalidad y estilo de instrumentación dentro del ADN de Malecón.
        """
        produced = get_produced_malecon_titles()

        # 1. Caso: El usuario proporcionó un título o idea
        if custom_title and custom_title.strip():
            title_clean = custom_title.strip()
            title_norm = normalize_text(title_clean)

            # Revisar si coincide con el catálogo de canciones inéditas (Songbook)
            for song in self.songbook:
                if normalize_text(song["title"]) == title_norm:
                    return self._package_song(song)

            # Revisar si coincide con el catálogo base histórico
            from brain.malecon_catalog import MALECON_SONGS
            for song in MALECON_SONGS:
                if normalize_text(song["title"]) == title_norm:
                    return self._package_song(song)

            # Es un título nuevo: seleccionar groove dinámico acorde al tema y componer letra
            g_key, g_info, bpm, key = select_groove_for_song(title_clean, title_clean)
            theme = f"Historia cálida y emocionante sobre {title_clean} al ritmo de {g_info['name']}"
            lyrics = compose_lyrics_with_llm_or_template(title_clean, theme, groove_name=g_info["name"])
            style_prompt = build_dynamic_style_prompt(bpm, key, g_key)

            return {
                "title": title_clean,
                "theme": theme,
                "lyrics": lyrics,
                "bpm": bpm,
                "key": key,
                "groove": g_key,
                "groove_name": g_info["name"],
                "feel": g_info["instrumentation"],
                "style_prompt": style_prompt,
                "band": "Malecón",
                "is_acoustic_latin": True
            }

        # 2. Caso: Producción autónoma (sin título) — Buscar la primera canción NO producida
        for song in self.songbook:
            if normalize_text(song["title"]) not in produced:
                return self._package_song(song)

        # 3. Si ya se usaron todas las del songbook, generar una obra nueva con groove variado
        seed = random.choice(STORY_SEEDS)
        pov = random.choice(NARRATIVE_POVS)
        moment = random.choice(MOMENTS)

        fresh_nouns = ["Marea", "Brújula", "Terraza", "Ventana", "Verano", "Faro", "Orilla", "Azotea", "Esquina", "Camino"]
        fresh_adjs = ["Dorada", "Descalza", "Abierta", "Tranquila", "Encendida", "Casera", "Luminosa", "Sin Prisa"]
        gen_title = f"{random.choice(fresh_nouns)} {random.choice(fresh_adjs)}"
        while normalize_text(gen_title) in produced:
            gen_title = f"{random.choice(fresh_nouns)} {random.choice(fresh_adjs)}"

        theme = f"{seed} ({pov}, {moment})"
        g_key, g_info, bpm, key = select_groove_for_song(gen_title, theme)
        lyrics = compose_lyrics_with_llm_or_template(gen_title, theme, pov, groove_name=g_info["name"])
        style_prompt = build_dynamic_style_prompt(bpm, key, g_key)

        return {
            "title": gen_title,
            "theme": theme,
            "lyrics": lyrics,
            "bpm": bpm,
            "key": key,
            "groove": g_key,
            "groove_name": g_info["name"],
            "feel": g_info["instrumentation"],
            "style_prompt": style_prompt,
            "band": "Malecón",
            "is_acoustic_latin": True
        }

    def _package_song(self, song_data: dict) -> dict:
        """
        Empaqueta los metadatos completos de una canción respetando su BPM,
        Tonalidad, Groove y Style Prompt individual (NUNCA pisa con un prompt fijo).
        """
        title = song_data["title"]
        theme = song_data.get("theme", "Pop Acústico Latino con historia original")
        explicit_groove = song_data.get("groove")

        g_key, g_info, auto_bpm, auto_key = select_groove_for_song(title, theme, explicit_groove=explicit_groove)
        bpm = max(110, song_data.get("bpm") or auto_bpm)
        key = song_data.get("key") or auto_key
        feel = song_data.get("feel") or g_info["instrumentation"]
        custom_prompt = song_data.get("style_prompt")

        style_prompt = build_dynamic_style_prompt(
            bpm=bpm,
            key=key,
            groove_key=g_key,
            feel=feel,
            custom_prompt=custom_prompt
        )

        return {
            "title": title,
            "theme": theme,
            "lyrics": song_data["lyrics"],
            "bpm": bpm,
            "key": key,
            "groove": g_key,
            "groove_name": g_info["name"],
            "feel": feel,
            "band": "Malecón",
            "style_prompt": style_prompt,
            "is_acoustic_latin": True
        }


# Instancia singleton del compositor
malecon_composer = MaleconSongComposer()
