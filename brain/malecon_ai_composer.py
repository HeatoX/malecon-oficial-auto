"""
COMPOSITOR PROFESIONAL DE CANCIONES VIRALES — MALECÓN
=====================================================
Usa Gemini AI como compositor élite de Latin Acoustic Pop (Fórmula #039 Vitamina Sol).
Regla de Oro:
- EL SONIDO ES 100% INMUTABLE: 112 BPM, D Major, ukelele alegre, guitarra de nylon,
  cajón, bongós, palmas, voz tenor juvenil sonriente estilo Camilo y segunda voz en coros.
- LAS LETRAS SON 100% VARIADAS Y VIRALES ("De Todo un Poco"):
  Historias cotidianas, amor en casa, comedia diaria, familia, mascotas, superación
  ("vida de rico"), amigos/barrio, coqueteo/despecho alegre y escapadas, sin encasillarse
  en hablar siempre de playa/arena/mar.
"""

import os
import sys
import json
import random
import requests

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

GEMINI_KEYS = [
    k for k in (
        os.getenv("GEMINI_API_KEY", "").strip(),
        os.getenv("GEMINI_API_KEY_1", "").strip(),
        os.getenv("GEMINI_API_KEY_2", "").strip(),
        os.getenv("GEMINI_API_KEY_3", "").strip(),
    ) if k
]

# Cargar dinámicamente también cualquier llave nueva en KidStoryBot/api_keys.json
try:
    _ks_keys_path = r"C:\Users\PABLO\Desktop\CANALYOUTUBE\KidStoryBot\api_keys.json"
    if os.path.exists(_ks_keys_path):
        with open(_ks_keys_path, "r", encoding="utf-8") as _fk:
            _kd = json.load(_fk)
        _extra = ([_kd.get("GEMINI_API_KEY")] if _kd.get("GEMINI_API_KEY") else []) + (_kd.get("GEMINI_BACKUP_KEYS") or [])
        for _k in reversed(_extra):
            if _k and _k not in GEMINI_KEYS:
                GEMINI_KEYS.insert(0, _k)
except Exception:
    pass

# ── 8 UNIVERSOS TEMÁTICOS VIRALES ("DE TODO UN POCO") ──
VIRAL_IDEA_SPARKS = [
    # 1. Amor Cotidiano y de Casa (Estilo Camilo - Vida de Rico / Ropa Cara)
    "bailar en la cocina descalzos mientras se nos quema la arepa del desayuno",
    "robarme toda la cobija a las tres de la mañana y aun así despertarme enamorado",
    "armar un mueble juntos sin leer las instrucciones y que nos sobren diez tornillos",
    "hacer mercado juntos un sábado y terminar comprando puros dulces y helado",
    "verte cantar con el cepillo de dientes frente al espejo del baño",
    "quedarnos sin internet toda la noche y descubrir que hablar contigo es mejor plan",
    "pintar la sala de nuestro primer apartamentico alquilado con música a todo volumen",
    "cuando llegas cansada del trabajo y te tengo listo tu café con pan tostado",

    # 2. Comedia Cotidiana y Caos Diario (Ultra-viral en TikTok / Reels)
    "empezar la dieta un lunes a las ocho y caer rendido ante unas empanadas a las diez",
    "el grupo de WhatsApp de la familia donde las tías mandan piolines desde las cinco de la mañana",
    "decir que voy saliendo ya mismo cuando todavía estoy en toalla buscando una media",
    "ir a comprar solo cilantro a la esquina y volver con bolsas llenas menos el cilantro",
    "intentar arreglar el lavamanos viendo un tutorial y terminar inundando toda la cocina",
    "poner cinco alarmas seguidas cada cinco minutos y negociar con el sueño",
    "cuando el peluquero me corta el pelo horrible pero le digo con una sonrisa que quedó perfecto",
    "buscar los lentes por toda la casa durante media hora y tenerlos puestos en la cabeza",

    # 3. Familia, Raíces y Gratitud
    "entregarle mi primer sueldo en un sobre a mi mamá por todo lo que luchó por mí",
    "el olor del café colado de la abuela que reúne a toda la familia los domingos",
    "aprender a cocinar la receta secreta del abuelo que nunca anotó en ningún papel",
    "llamar a mi mamá por videollamada desde lejos y que me muestre hasta las matas del patio",
    "el abrazo largo de aeropuerto cuando vuelves a casa después de mucho tiempo",
    "ver a mis viejos bailando en la sala como cuando tenían veinte años",

    # 4. Mascotas y Compañeros Fieles
    "un perrito callejero con una oreja caída que me siguió un lunes y ahora es dueño del sofá",
    "mi perro que esconde mi zapato izquierdo cada vez que me ve vestido para salir",
    "el gato de la casa que nos mira desde arriba del refrigerador como si pagara el arriendo",
    "salir a pasear al perro al parque y que él sea quien termina paseándome a mí",

    # 5. Optimismo, Fin de Mes y "Ricos de Alegría"
    "no tener millones en el banco pero sentirnos millonarios cenando arroz con huevo frito",
    "llegar al viernes de quincena contando moneditas pero con la sonrisa intacta",
    "cuando se cae el aguacero justo después de lavar el carro y nos ponemos a bailar bajo la lluvia",
    "dejar las facturas y los problemas cerrados en el buzón porque hoy solo se permite sonreír",
    "celebrar un pequeño logro con amigos brindando con vasos de plástico como si fuera champaña",

    # 6. Amigos, Barrio y Carretera
    "cantar a todo pulmón desafinados dentro del carro atrapados en pleno tráfico de las seis",
    "tocarte una serenata con tres acordes chuecos en la terraza aunque me salga un gallo",
    "el vecino de al lado que prende su equipo de sonido a las siete de la mañana los domingos",
    "el partido de fútbol en la cuadra donde el gordito es el dueño del balón",
    "la tienda de la esquina donde don José se sabe los chismes y fía con una sonrisa",
    "un viaje en carretera en un carrito viejo que suena por todos lados pero siempre llega",

    # 7. Coqueteo, Crush y Despecho Alegre
    "dejar pasar tres veces mi parada del autobús solo por seguir mirándote leer en el asiento de al lado",
    "mandarle por accidente un audio de dos minutos a la persona que me gusta y querer desaparecer",
    "pedirle azúcar prestada a la vecina nueva aunque tengo tres kilos llenos en la alacena",
    "celebrar bailando que por fin bloqueé a mi ex y me devolvieron la paz mental",
    "cuando me dejaste en visto a las nueve pero a las diez llegaste a tocarme la puerta",

    # 8. Sol, Vacaciones y Escapadas (Equilibrado como 1 de las 8 categorías)
    "escaparnos un viernes sin avisarle al jefe con dos mochilas y las ventanas abajo",
    "un carrito de mango biche con limón y sal al mediodía que sabe a infancia",
    "tomarnos un agüita de coco bien fría riéndonos de todo el calor",
    "caminar descalzos al atardecer sin mirar el reloj ni el teléfono celular",
]

REFERENCE_HITS = {
    "Vitamina Sol": {
        "escenario": "Despertar en casa/barrio: apagar la alarma del celular, olor a café colado, ropa tendida en el viento, saludar al vecino que riega las flores, dejar problemas en el buzón",
        "coro": "¡Dame dame vitamina, vitamina sol!\nQue con tu sonrisa cura el corazón\nUn chin de brisita, tu mano en la mía\nBailando descalzos al nacer el día",
        "estructura": "[intro] + verso 1 (3 líneas) + pre-coro (2 líneas) + coro (4 líneas) + verso 2 (3 líneas) + coro (4 líneas) + [guitar solo] + bridge (2 líneas) + outro (2 líneas)",
        "duracion": "2:22",
        "por_que_pego": "Historia 100% cotidiana (casa, café, alarma, vecino, buzón) cantada con el ritmo acústico alegre de ukelele, nylon, bongós y voz sonriente estilo Camilo"
    }
}

SYSTEM_PROMPT = """Eres el COMPOSITOR PRINCIPAL de hits virales para la banda MALECÓN (estilo Camilo, Morat acústico, Pedro Capó).

REGLA DE ORO #1 — SEPARACIÓN TOTAL ENTRE EL SONIDO Y LA TEMÁTICA DE LA LETRA:
- El SONIDO musical de Malecón siempre es acústico, luminoso y cálido (112 BPM, D Major, ukelele alegre, guitarra de nylon, cajón, bongós, palmas y voz tenor juvenil sonriente estilo Camilo).
- Pero las LETRAS tratan DE TODO UN POCO de la vida real cotidiana para ser masivamente virales en TikTok, Reels y YouTube:
  * Amor cotidiano en casa (cocinar, robar la cobija, armar muebles, ir al supermercado)
  * Comedia y caos diario (la dieta rota por una empanada, el grupo de WhatsApp familiar, llegar tarde, buscar los lentes puestos)
  * Familia y raíces (el primer sueldo para mamá, el café de la abuela, los domingos en familia)
  * Mascotas traviesas (el perro adoptado, el gato dueño de la casa)
  * Superación y alegría sencilla ("no tengo millones pero qué bien me siento", fin de mes con humor)
  * Amigos, tráfico, barrio y carretera (cantar en el trancón, serenata desafinada en la terraza)
  * Coqueteo, crush o despecho alegre (pasar de largo la parada del bus, mandar un audio por error)
- PROHIBIDO meter palabras de playa ("playa", "mar", "arena", "olas", "malecón", "caracoles", "palmeras") SI LA IDEA NO TRATA DE LA PLAYA. Mantén la letra 100% fiel al escenario real de la idea (la cocina, la sala, el autobús, la oficina, el barrio, la panadería, etc.).

REGLA DE ORO #2 — ESTRUCTURA MÉTRICA EXACTA DE #039 "VITAMINA SOL" (20 LÍNEAS CANTADAS, 8 A 10 SÍLABAS POR LÍNEA):
Para que a 112 BPM el cantante pronuncie el 100% de cada palabra y cada estrofa sin comerse ni una sola sílaba, CADA LÍNEA DEBE TENER ENTRE 8 Y 10 SÍLABAS (5 a 7 palabras, 25 a 36 caracteres por línea). Usa SIEMPRE esta estructura exacta:
[verse 1]
3 líneas de 8 a 10 sílabas cada una (25 a 36 caracteres por línea, contando la escena cotidiana con imágenes concretas)

[pre-chorus]
2 líneas melódicas de 8 a 10 sílabas que preparan la explosión del coro

[chorus]
4 líneas ultra-pegadizas de 8 a 10 sílabas cada una:
- La línea 1 DEBE ir entre signos de exclamación ¡...! e incluir el gancho/título.
- Las 4 líneas deben rimar con cadencia alegre y fácil de cantar a coro.

[verse 2]
3 líneas de 8 a 10 sílabas que desarrollan la historia con un giro simpático o emotivo

[chorus]
Las mismas 4 líneas exactas del primer [chorus]

[guitar solo]

[bridge]
2 líneas emotivas o divertidas de 8 a 10 sílabas que rematan el mensaje

[outro]
2 líneas finales de 8 a 10 sílabas cerrando con el gancho del título

REGLA DE ORO #3 — PUNTUACIÓN LIMPIA PARA SÍNTESIS VOCAL FLUIDA:
- NO pongas comas ni puntos al final de cada línea de los versos (igual que en #039 Vitamina Sol) para que el cantante no haga pausas artificiales.
- Usa signos de exclamación ¡...! en la primera línea del [chorus] para activar la sonrisa vocal y las armonías de segunda voz.
- Prohibido usar clichés gastados si no vienen al caso. Usa objetos reales y cotidianos (el celular, la sartén, el recibo de la luz, el espejo, el timbre, el sofá, la taza de café).
"""


class MaleconComposer:
    """Compositor profesional de canciones virales variadas usando Gemini AI."""

    def __init__(self):
        self._key_index = 0
        self._configure_gemini()

    def _configure_gemini(self):
        self._current_key = GEMINI_KEYS[self._key_index % len(GEMINI_KEYS)] if GEMINI_KEYS else ""

    def _call_gemini(self, prompt: str) -> str:
        if not self._current_key:
            raise RuntimeError("No hay GEMINI_API_KEY configurada")
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "generationConfig": {
                "temperature": 0.88,
                "maxOutputTokens": 4096,
            }
        }
        last_err = None
        for model_name in ("gemini-2.5-flash-lite", "gemini-2.5-flash", "gemini-flash-latest"):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={self._current_key}"
            resp = requests.post(url, json=payload, timeout=45)
            data = resp.json()
            if resp.status_code == 200:
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    text_parts = [p.get("text", "") for p in parts if isinstance(p, dict) and "text" in p]
                    full_text = "".join(text_parts).strip()
                    if full_text:
                        return full_text
            error_msg = data.get("error", {}).get("message", str(data))
            last_err = f"{resp.status_code}: {error_msg[:200]}"
            if resp.status_code in (402, 429, 403):
                break
        raise RuntimeError(last_err or "Error llamando a Gemini")

    def _rotate_key(self):
        self._key_index += 1
        self._configure_gemini()

    def get_random_viral_spark(self) -> str:
        """Elige una idea viral aleatoria de cualquiera de los 8 universos cotidianos."""
        return random.choice(VIRAL_IDEA_SPARKS)

    def _get_existing_titles(self) -> list:
        titles = []
        try:
            from brain.malecon_catalog import MALECON_SONGS
            titles.extend([s.get("title", "") for s in MALECON_SONGS if s.get("title")])
        except Exception:
            pass
        try:
            from brain import memory_manager
            titles.extend([s.get("title", "") for s in memory_manager.get_all_songs(band_filter="Malecón") if s.get("title")])
        except Exception:
            pass
        return list(dict.fromkeys(titles))

    def invent_random_idea_with_ai(self) -> dict:
        """
        Pide a Gemini AI que invente en tiempo real una IDEA y un TÍTULO 100% originales y virales
        (sin usar listas fijas), eligiendo un ángulo fresco de la vida cotidiana.
        """
        universes = [
            "Amor cotidiano en casa (pareja, desayuno, mudanza, convivencia divertida)",
            "Comedia y caos de la vida diaria (tráfico, dieta fallida, compras, alarmas, olvidos graciosos)",
            "Familia, raíces y gratitud (mamá, abuelos, hermanos, almuerzo de domingo, primer sueldo)",
            "Mascotas traviesas y fieles (perros adoptados, gatos dueños del hogar, travesuras)",
            "Optimismo y superación ('ricos de alegría' a fin de mes, celebrar pequeños triunfos)",
            "Amigos, vecindario y carretera (reuniones en terraza, vecinos pintorescos, viajes con amigos)",
            "Coqueteo, crush o despecho alegre (miradas en el bus, mensajes por error, superar a un ex bailando)",
        ]
        chosen_universe = random.choice(universes)
        existing = ", ".join(self._get_existing_titles()[:35])

        prompt = (
            f"Inventa una IDEA COTIDIANA 100% ORIGINAL, específica, divertida o emotiva y un TÍTULO corto (2 a 4 palabras) "
            f"para una nueva canción viral de Malecón dentro de esta categoría:\n"
            f"CATEGORÍA: {chosen_universe}\n\n"
            f"TÍTULOS YA USADOS (PROHIBIDO REPETIRLOS O PARECERSE): {existing}\n\n"
            f"REGLAS:\n"
            f"- NO uses temas de playa, mar ni arena.\n"
            f"- Debe ser una escena concreta que cualquiera viva en su día a día y diga en TikTok: '¡Eso me pasa a mí!'.\n"
            f"- Responde EXACTAMENTE en 2 líneas con este formato:\n"
            f"TITULO: [Título original de 2-4 palabras]\n"
            f"IDEA: [Descripción concreta de la situación en 1 sola frase de 12 a 22 palabras]"
        )

        for _ in range(len(GEMINI_KEYS)):
            try:
                raw = self._call_gemini(prompt)
                title_out, idea_out = "", ""
                for line in raw.splitlines():
                    cl = line.replace("**", "").strip()
                    if cl.upper().startswith("TITULO:"):
                        title_out = cl.split(":", 1)[1].strip().strip('"').strip("'")
                    elif cl.upper().startswith("IDEA:"):
                        idea_out = cl.split(":", 1)[1].strip().strip('"').strip("'")
                if idea_out:
                    return {"title": title_out, "idea": idea_out, "category": chosen_universe}
            except Exception:
                self._rotate_key()

        return {"title": "", "idea": self.get_random_viral_spark(), "category": chosen_universe}

    def compose_autonomous_viral_hit(self) -> dict:
        """
        Modo 100% Autónomo IA: Gemini inventa desde cero la idea cotidiana, el título comercial
        y la letra completa de 20 líneas sin depender de ninguna canción fija pre-escrita.
        """
        inspired = self.invent_random_idea_with_ai()
        return self.compose_from_idea(
            idea_or_phrase=inspired.get("idea") or self.get_random_viral_spark(),
            custom_title=inspired.get("title") or None
        )

    def _build_local_viral_song_from_idea(self, idea_or_phrase: str, custom_title: str = None) -> dict:
        """
        Generador determinista de respaldo (si las API keys de Gemini no responden) que adapta
        la idea cotidiana exacta del usuario a la estructura de 20 líneas de #039 Vitamina Sol,
        o selecciona una historia cotidiana no playera del cancionero inédito.
        """
        from brain.malecon_songbook import MALECON_SONGBOOK
        from brain.malecon_songbook_vol2 import MALECON_SONGBOOK_V2
        from brain import memory_manager

        idea_low = (idea_or_phrase or "").lower().strip()
        produced = set()
        try:
            produced = {s["title"].lower().strip() for s in memory_manager.get_all_songs(band_filter="Malecón")}
        except Exception:
            pass

        # 1. Buscar en los cancioneros variados (MALECON_SONGBOOK y V2) por coincidencia temática con la idea
        all_varied = list(MALECON_SONGBOOK) + list(MALECON_SONGBOOK_V2)
        idea_words = [w for w in idea_low.split() if len(w) >= 4]
        best_match = None
        best_score = 0
        for s in all_varied:
            haystack = (s.get("title", "") + " " + s.get("theme", "") + " " + s.get("lyrics", "")).lower()
            score = sum(2 if w in s.get("theme", "").lower() else 1 for w in idea_words if w in haystack)
            if s["title"].lower().strip() not in produced:
                score += 1
            if score > best_score and score >= 2:
                best_score = score
                best_match = s

        if best_match and not custom_title:
            return {
                "title": best_match["title"],
                "theme": best_match.get("theme", idea_or_phrase),
                "lyrics": best_match["lyrics"],
                "chars": len(best_match["lyrics"]),
            }

        # 2. Si el usuario dio una idea específica (ej. "bailar en la cocina descalzos preparando el desayuno"),
        # construir una letra a medida sobre esa idea con la métrica exacta de 20 líneas de Vitamina Sol
        if "cocina" in idea_low or "desayuno" in idea_low or "arepa" in idea_low or "café" in idea_low:
            title = custom_title.strip() if custom_title and custom_title.strip() else "Bailando en la Cocina"
            lyrics = """[verse 1]
Puse la sartén a fuego bien bajito
Mientras el café subía despacito
Me abrazaste por detrás sin avisar

[pre-chorus]
Que se queme el pan si me vas a besar
Contigo en la casa todo sabe a hogar

[chorus]
¡Bailando en la cocina sin mirar la hora!
Que tu risa linda todo lo mejora
Con medias distintas sobre la baldosa
Contigo la vida se pone sabrosa

[verse 2]
La harina voló por toda la meseta
Se nos olvidó seguir esa receta
El perro nos mira moviendo el rabito

[chorus]
¡Bailando en la cocina sin mirar la hora!
Que tu risa linda todo lo mejora
Con medias distintas sobre la baldosa
Contigo la vida se pone sabrosa

[guitar solo]

[bridge]
No hace falta lujo ni reservación
Si en esta cocina sobra el corazón

[outro]
Bailando en la cocina tú y yo nada más
Con un cafecito y un beso de paz"""
            return {
                "title": title,
                "theme": idea_or_phrase or "Amor cotidiano bailando en la cocina mientras preparamos el desayuno",
                "lyrics": lyrics,
                "chars": len(lyrics),
            }

        # 3. Priorizar temas cotidianos (no de playa) aún no producidos de MALECON_SONGBOOK / V2
        non_beach_unproduced = [
            s for s in all_varied
            if s["title"].lower().strip() not in produced
            and not any(k in (s["title"] + " " + s.get("theme", "")).lower() for k in ["playa", "mar", "olas", "caracoles", "arena"])
        ]
        if non_beach_unproduced:
            pick = random.choice(non_beach_unproduced)
            return {
                "title": custom_title.strip() if custom_title and custom_title.strip() else pick["title"],
                "theme": pick.get("theme", idea_or_phrase),
                "lyrics": pick["lyrics"],
                "chars": len(pick["lyrics"]),
            }

        pick = random.choice(all_varied)
        return {
            "title": custom_title.strip() if custom_title and custom_title.strip() else pick["title"],
            "theme": pick.get("theme", idea_or_phrase),
            "lyrics": pick["lyrics"],
            "chars": len(pick["lyrics"]),
        }

    def compose(self, title: str, theme: str, hook_technique: str = None) -> str:
        techniques = [
            "Pregunta-respuesta cotidiana y pegadiza",
            "Mantra alegre / declaración de vida",
            "Comedia situacional con objetos cotidianos reales",
            "Nostalgia luminosa de barrio o familia",
            "Metáfora gastronómica o casera divertida",
            "Himno optimista para reírse de los problemas diarios",
        ]
        if not hook_technique:
            hook_technique = random.choice(techniques)

        prompt = (
            f"Compón una canción viral COMPLETA para Malecón.\n\n"
            f"TÍTULO: {title}\n"
            f"TEMA / HISTORIA COTIDIANA: {theme}\n"
            f"TÉCNICA DE GANCHO PARA EL CORO: {hook_technique}\n\n"
            f"ESTRUCTURA OBLIGATORIA (#039 VITAMINA SOL — 20 LÍNEAS):\n"
            f"[verse 1]\n(3 líneas de 30-42 chars sin comas ni puntos al final)\n\n"
            f"[pre-chorus]\n(2 líneas de 30-42 chars)\n\n"
            f"[chorus]\n(4 líneas; la 1ra con ¡...! y el título)\n\n"
            f"[verse 2]\n(3 líneas de 30-42 chars desarrollando la historia)\n\n"
            f"[chorus]\n(las mismas 4 líneas del coro)\n\n"
            f"[guitar solo]\n\n"
            f"[bridge]\n(2 líneas emotivas o divertidas)\n\n"
            f"[outro]\n(2 líneas finales con el título)\n\n"
            f"IMPORTANTE: Si el tema NO es de playa, PROHIBIDO mencionar playa, arena, mar u olas. "
            f"Escribe SOLO la letra, sin explicaciones."
        )

        for _ in range(len(GEMINI_KEYS)):
            try:
                lyrics = self._call_gemini(prompt)
                if "```" in lyrics:
                    lyrics = lyrics.split("```")[1] if lyrics.count("```") >= 2 else lyrics
                    lyrics = lyrics.strip()
                    if lyrics.startswith("text") or lyrics.startswith("\n"):
                        lyrics = lyrics.lstrip("text").strip()
                print(f"🎼 [Compositor Gemini] Canción '{title}' compuesta ({len(lyrics)} chars)")
                return lyrics
            except Exception as e:
                print(f"[Compositor] Aviso con key #{self._key_index + 1}: {str(e)[:100]}")
                self._rotate_key()

        fb = self._build_local_viral_song_from_idea(theme, custom_title=title)
        return fb["lyrics"]

    def compose_from_idea(self, idea_or_phrase: str, custom_title: str = None) -> dict:
        if not idea_or_phrase or not idea_or_phrase.strip():
            idea_or_phrase = self.get_random_viral_spark()

        techniques = [
            "Pregunta-respuesta cotidiana y pegadiza",
            "Mantra alegre / declaración de vida",
            "Comedia situacional con detalles caseros reales",
            "Nostalgia luminosa de barrio o familia",
            "Metáfora gastronómica o casera divertida",
            "Himno optimista para reírse del caos diario",
        ]
        hook_technique = random.choice(techniques)
        title_instruction = (
            f"USA ESTE TÍTULO: {custom_title.strip()}"
            if custom_title and custom_title.strip()
            else "INVENTA UN TÍTULO FRESCO, CORTO (2 a 4 palabras) Y ULTRA-VIRAL que refleje exactamente esta historia cotidiana."
        )

        prompt = (
            f"El usuario te da esta IDEA / ESCENA COTIDIANA para una nueva canción viral de MALECÓN:\n"
            f"\"{idea_or_phrase}\"\n\n"
            f"{title_instruction}\n"
            f"TÉCNICA DE GANCHO PARA EL CORO: {hook_technique}\n\n"
            f"RESPONDE OBLIGATORIAMENTE CON ESTE FORMATO:\n"
            f"TITULO: [Título corto de 2-4 palabras]\n"
            f"TEMA: [Descripción de la historia en 1 frase]\n"
            f"LETRA:\n"
            f"[verse 1]\n"
            f"(3 líneas de 8 a 10 sílabas cada una, máx 36 caracteres por línea, situando la escena sin comas ni puntos al final)\n\n"
            f"[pre-chorus]\n"
            f"(2 líneas de 8 a 10 sílabas preparando el coro)\n\n"
            f"[chorus]\n"
            f"(4 líneas de 8 a 10 sílabas muy pegadizas; la 1ra con ¡...! incluyendo el título)\n\n"
            f"[verse 2]\n"
            f"(3 líneas de 8 a 10 sílabas con un giro divertido o tierno de la misma historia)\n\n"
            f"[chorus]\n"
            f"(repetir exactamente las 4 líneas del coro)\n\n"
            f"[guitar solo]\n\n"
            f"[bridge]\n"
            f"(2 líneas de 8 a 10 sílabas que rematan la emoción o el humor)\n\n"
            f"[outro]\n"
            f"(2 líneas finales de 8 a 10 sílabas cerrando con el título)\n\n"
            f"REGLAS ESTRICTAS:\n"
            f"- CADA LÍNEA DEBE SER CORTA Y CANTABLE (8 a 10 sílabas, 5 a 7 palabras, máximo 36 caracteres) para que el cantante no se coma ninguna palabra.\n"
            f"- PROHIBIDO meter playa, mar, olas, arena o brisa marina si la idea ocurre en la cocina, la casa, el bus, el trabajo o el barrio.\n"
            f"- Usa un lenguaje cercano, alegre, cálido y cotidiano (estilo Camilo / Morat acústico).\n"
            f"- Sin explicaciones adicionales."
        )

        for _ in range(len(GEMINI_KEYS)):
            try:
                raw = self._call_gemini(prompt)
                if "```" in raw:
                    raw = raw.split("```")[1] if raw.count("```") >= 2 else raw
                    raw = raw.strip()
                    if raw.startswith("text") or raw.startswith("\n"):
                        raw = raw.lstrip("text").strip()

                parsed_title = custom_title.strip() if custom_title and custom_title.strip() else ""
                parsed_theme = ""
                lyrics_lines = []
                lyrics_started = False

                for line in raw.split("\n"):
                    clean_line = line.replace("**", "").replace("__", "").replace("##", "").strip()
                    if not lyrics_started:
                        if clean_line.upper().startswith("TITULO:") and not parsed_title:
                            parsed_title = clean_line.split(":", 1)[1].strip().strip('"').strip("'")
                        elif clean_line.upper().startswith("TEMA:"):
                            parsed_theme = clean_line.split(":", 1)[1].strip()
                        elif clean_line.upper().startswith("LETRA"):
                            lyrics_started = True
                        elif "[" in clean_line and "]" in clean_line:
                            lyrics_started = True
                            idx = line.find("[")
                            lyrics_lines.append(line[idx:].strip())
                    else:
                        lyrics_lines.append(line)

                parsed_lyrics = "\n".join(lyrics_lines).strip()
                if len(parsed_lyrics) < 300 and "[" in raw:
                    first_bracket = raw.find("[")
                    parsed_lyrics = raw[first_bracket:].strip()

                if not parsed_lyrics:
                    parsed_lyrics = raw.strip()

                # Capitalizar la primera letra de cada verso manteniendo las etiquetas [verse 1] en minúscula
                cap_lines = []
                for l in parsed_lyrics.split("\n"):
                    s_l = l.strip()
                    if not s_l or s_l.startswith("["):
                        cap_lines.append(s_l)
                    elif s_l.startswith(("¡", "¿", "(")) and len(s_l) > 1:
                        cap_lines.append(s_l[0] + s_l[1].upper() + s_l[2:])
                    else:
                        cap_lines.append(s_l[0].upper() + s_l[1:])
                parsed_lyrics = "\n".join(cap_lines).strip()
                if not parsed_title:
                    clean_idea = "".join(c for c in idea_or_phrase if c.isalnum() or c in " ").strip()
                    parsed_title = (clean_idea[:25] or "Canción Malecón").title()
                if not parsed_theme:
                    parsed_theme = f"Historia cotidiana: {idea_or_phrase}"

                print(f"🎼 [Compositor Gemini] Nueva canción '{parsed_title}' compuesta ({len(parsed_lyrics)} chars)")
                return {
                    "title": parsed_title,
                    "theme": parsed_theme,
                    "lyrics": parsed_lyrics,
                    "chars": len(parsed_lyrics),
                }
            except Exception as e:
                print(f"[Compositor] Intento Gemini falló: {str(e)[:100]}")
                self._rotate_key()

        return self._build_local_viral_song_from_idea(idea_or_phrase, custom_title=custom_title)

    def compose_batch(self, songs: list) -> list:
        results = []
        for s in songs:
            try:
                lyrics = self.compose(s["title"], s["theme"])
                results.append({**s, "lyrics": lyrics})
            except Exception as e:
                print(f"❌ No se pudo componer '{s['title']}': {e}")
        return results


composer = MaleconComposer()


def generate_malecon_song_with_gemini() -> dict:
    """Entry point usado por cloud_malecon_runner.py cuando se agota el catálogo base."""
    return composer.compose_autonomous_viral_hit()
