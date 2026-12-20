"""
ESTUDIO DE GENERACIÓN DE IMÁGENES POR IA — KAIJU PARK
Genera fotos hiperrealistas ÚNICAS de los personajes para cada canción.
Cada lanzamiento obtiene imágenes FRESCAS generadas por IA usando los prompts
canónicos de cada personaje + actividad contextualizada al tema de la canción.
Usa FLUX.1-schnell y SDXL-Lightning con rotación de tokens HuggingFace.
"""

import os
import sys
import time
import shutil
import random
from gradio_client import Client

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GALLERY_DIR = os.path.join(ROOT_DIR, "assets", "instagram_gallery")
os.makedirs(GALLERY_DIR, exist_ok=True)

from character_prompts.prompt_manager import get_base_prompt, build_scene_prompt

# ── Descripciones canónicas INTACTAS e INALTERABLES de los personajes ──
CHARACTERS = {
    "gila": get_base_prompt("gila_99"),
    "spike": get_base_prompt("spike"),
    "titis": get_base_prompt("titis_riff"),
    "quadk": get_base_prompt("quad_k"),
    "band": get_base_prompt("banda_completa")
}

# ── Presets para generación manual desde el dashboard ──
PRESETS = {
    "gila_curb": {
        "title": "Gila-99 en la acera con café",
        "prompt": (
            f"An authentic candid Instagram street photo of {CHARACTERS['gila']}. "
            "He is sitting casually on a street sidewalk curb in an urban alley in Tokyo, "
            "holding a takeaway iced coffee cup in his clawed hand. Golden hour sunlight "
            "casting warm glows. Shot on smartphone 35mm lens style, authentic social media "
            "photo of a rockstar living everyday life, cinematic realistic lighting, sharp "
            "details, gritty urban aesthetic."
        ),
    },
    "spike_skate": {
        "title": "Spike haciendo kickflip en skatepark",
        "prompt": (
            f"An Instagram photo of {CHARACTERS['spike']}. He is mid-air doing an "
            "impressive skateboard kickflip trick in an urban skatepark bowl during late "
            "afternoon. Graffiti art on the concrete ramp behind him. Motion blur on the "
            "spinning skateboard wheels. Taken from a low wide angle perspective, dynamic "
            "energetic lighting, sun flare, authentic skater punk culture vibe."
        ),
    },
    "titis_backstage": {
        "title": "Titis Riff en backstage con bajo",
        "prompt": (
            f"An authentic Instagram candid photo of {CHARACTERS['titis']}. He is leaning "
            "against a brick wall backstage in a dimly lit concert venue corridor lit by "
            "purple and cyan neon signs, checking his phone with a cool relaxed posture. "
            "Realistic smartphone photo texture, subtle lens flare, music venue backstage aesthetic."
        ),
    },
    "quadk_records": {
        "title": "Quad-K en tienda de vinilos",
        "prompt": (
            f"An authentic Instagram lifestyle photo of {CHARACTERS['quadk']} and headphones "
            "around his neck. He is in a colorful vintage vinyl record shop in Tokyo, holding "
            "four different classic vinyl punk records in his four huge hands, grinning happily "
            "at the camera. Rows of vinyl album crates and retro concert posters on the wall. "
            "Warm indoor store lighting, authentic smartphone snapshot."
        ),
    },
    "band_tokyo": {
        "title": "Banda Kaiju Park en Tokio de noche",
        "prompt": (
            f"An authentic candid Instagram group photo of {CHARACTERS['band']} walking "
            "together through the neon-lit streets of Shibuya Tokyo at night. Crowded city "
            "background, glowing neon kanji signs, wet pavement reflections. Looks like a "
            "spontaneous smartphone selfie taken by a friend on tour, realistic lighting."
        ),
    },
    "album_cover_punk": {
        "title": "Portada de Álbum Punk (Estilo CD)",
        "prompt": (
            "Epic CD album cover art for 2000s punk rock band Kaiju Park. Giant monster "
            "silhouettes standing against an electric apocalyptic sunset skyline with "
            "lightning bolts, radioactive green and neon orange colors, gritty punk rock "
            "aesthetics, no text, masterpiece quality."
        ),
    },
}

# ── ACTIVIDADES ÚNICAS POR PERSONAJE PARA CADA CANCIÓN ──
# Pool de actividades diferentes para que cada canción tenga imágenes frescas
ACTIVITY_POOLS = {
    "gila_99": [
        "singing intensely into a vintage microphone on a dark concert stage with red spotlights",
        "screaming lyrics at a rooftop concert overlooking a neon-lit city skyline at night",
        "recording vocals in a professional studio booth with headphones and pop filter",
        "performing an acoustic set sitting on an amp in an intimate underground punk venue",
        "crowd surfing over a sea of hands at a massive outdoor festival",
        "walking through rain-soaked city streets at night holding a boombox on his shoulder",
        "standing in front of a wall of concert posters and graffiti, arms crossed defiantly",
        "sitting on the edge of a skatepark halfpipe watching the sunset",
        "leaning against a tour van covered in band stickers in a parking lot",
        "performing on a floating stage over water with fireworks in the background",
        "standing on top of a wrecked car in a junkyard, singing with passion",
        "in a retro diner booth, drinking coffee and writing lyrics on a napkin",
    ],
    "spike": [
        "shredding an epic guitar solo on stage with pyrotechnics exploding behind him",
        "doing a kickflip on a skateboard while holding his guitar in a skatepark",
        "playing guitar on the roof of a moving tour bus driving driving through a desert highway",
        "sitting on a fire escape playing acoustic guitar under string lights at night",
        "smashing a guitar on stage in punk rock fury with sparks flying",
        "tuning his guitar backstage in a mirror-lined dressing room",
        "playing guitar in an abandoned warehouse with dramatic smoke and colored lights",
        "performing a guitar duel with another creature on a bridge at sunset",
        "sitting cross-legged in a music shop testing vintage electric guitars",
        "playing an unplugged set in a Tokyo alleyway surrounded by curious onlookers",
        "mid-air jump with guitar during a live performance, crowd below",
        "playing guitar solos under cherry blossom trees in a Japanese garden",
    ],
    "titis_riff": [
        "slapping bass in a smoky underground jazz club with blue and purple neon",
        "walking through Tokyo fish market carrying his bass guitar case",
        "performing a bass solo on a pier overlooking the ocean at sunset",
        "in a recording studio control room adjusting bass amp settings",
        "sitting on subway train bench playing bass guitar for commuters",
        "headbanging while playing bass on a stage with strobe lights",
        "chilling in a hammock backstage strumming bass between sets",
        "standing in ankle-deep water on a beach playing bass at golden hour",
        "in a neon-lit arcade playing bass with game screens glowing behind him",
        "performing bass lines in a rainy outdoor concert, water splashing",
        "leaning against a giant speaker stack in a warehouse rehearsal space",
        "playing bass in a skate bowl while skaters grind around him",
    ],
    "quad_k": [
        "playing a thunderous drum solo with all four arms on a massive drum kit on stage",
        "spinning drumsticks in all four hands simultaneously backstage",
        "setting up his drum kit in a giant arena before a show",
        "playing drums on the street with buckets and trash cans in a city square",
        "meditating zen-style with drumsticks in all four hands in a Japanese temple garden",
        "hitting cymbals so hard they crack during an intense breakdown on stage",
        "carrying four snare drums through a crowded music festival",
        "playing drums on a rooftop with city lights twinkling behind him",
        "signing autographs with two hands while spinning sticks with the other two",
        "in a drum shop surrounded by hundreds of drums testing them all at once",
        "playing tribal drums around a bonfire at a beach party",
        "doing a drum battle on stage with spotlights from above",
    ],
    "banda_completa": [
        "all four members performing together on a massive stage with pyrotechnics and spotlights",
        "the whole band posing for a group photo in front of their tour bus",
        "all members walking down a neon-lit Tokyo street at night in formation",
        "the band performing in a small packed punk venue with crowd going wild",
        "group photo of the band sitting on a rooftop ledge overlooking the city",
        "the band backstage in a green room celebrating after a show with confetti",
        "all four members standing in an epic pose on a cliff overlooking the ocean",
        "the band in a recording studio control room listening to playback",
        "group shot of the band in a vintage diner booth after a late night show",
        "the band performing at a massive outdoor music festival main stage",
        "all members in a skatepark with their instruments, action shot",
        "the band emerging from fog on stage with dramatic backlighting",
    ],
}


class KaijuImageStudio:
    """Genera imágenes por IA para Kaiju Park: Instagram, portadas, escenas para video."""

    def __init__(self):
        self.gallery_dir = GALLERY_DIR
        self._fail_count = 0
        self._max_consecutive_fails = 3
        self._last_fail_time = 0
        # Track used activities per character to avoid repeats within the session
        self._used_activities = {k: [] for k in ACTIVITY_POOLS}

    def _get_client(self, space_id: str) -> Client:
        """Crea un Gradio Client con token HF opcional para cuota extra."""
        try:
            from engine.token_manager import token_manager
            token = token_manager.get_current_token()
            if token:
                return Client(space_id, token=token)
        except Exception:
            pass
        return Client(space_id)

    def _should_skip(self) -> bool:
        """Si ya fallaron muchas imágenes consecutivas, dejar de intentar, pero resetear tras 60s."""
        if self._fail_count >= self._max_consecutive_fails:
            if time.time() - getattr(self, '_last_fail_time', 0) > 60:
                print("🔄 Enfriamiento completado: reanudando intentos de generación de imagen")
                self._fail_count = 0
                return False
            return True
        return False

    def _pick_activity(self, character_key: str, theme: str = "") -> str:
        """Picks a fresh activity for the character, trying to avoid recent repeats.
        If a song theme is provided, it tries to pick activities that vibe with the theme."""
        pool = ACTIVITY_POOLS.get(character_key, [])
        if not pool:
            return theme or ""
        
        used = self._used_activities.get(character_key, [])
        available = [a for a in pool if a not in used]
        if not available:
            # Reset if all used
            self._used_activities[character_key] = []
            available = pool[:]
        
        choice = random.choice(available)
        self._used_activities[character_key].append(choice)
        
        # Append song theme context if available
        if theme:
            choice = f"{choice}. The mood and setting evoke the song theme: {theme}"
        return choice

    def generate(self, prompt: str, aspect_ratio: str = "1:1", filename: str = None) -> str:
        """
        Genera una imagen usando FLUX.1-schnell o SDXL-Lightning.
        Guarda el archivo en assets/instagram_gallery/ y retorna la ruta absoluta.
        """
        if aspect_ratio == "1:1":
            w, h = 1024, 1024
        elif aspect_ratio == "16:9":
            w, h = 1280, 720
        elif aspect_ratio == "9:16":
            w, h = 720, 1280
        else:
            w, h = 1024, 1024

        temp_img_path = None

        # Intento 1: FLUX.1-schnell
        try:
            print("🎨 Conectando a FLUX.1-schnell...")
            client = self._get_client("black-forest-labs/FLUX.1-schnell")
            res = client.predict(
                prompt=prompt,
                seed=0,
                randomize_seed=True,
                width=w,
                height=h,
                num_inference_steps=4,
                api_name="/infer"
            )
            if isinstance(res, (tuple, list)) and len(res) > 0:
                item = res[0]
                if isinstance(item, dict) and "path" in item:
                    temp_img_path = item["path"]
                elif isinstance(item, str):
                    temp_img_path = item
            elif isinstance(res, str):
                temp_img_path = res
            if temp_img_path and os.path.exists(str(temp_img_path)):
                print(f"✅ Imagen generada con FLUX.1-schnell")
        except Exception as e:
            print(f"⚠️ FLUX no disponible ({e}). Intentando SDXL-Lightning...")

        # Intento 2: SDXL-Lightning (Fallback)
        if not temp_img_path or not os.path.exists(str(temp_img_path)):
            try:
                print("⚡ Conectando a SDXL-Lightning...")
                client = self._get_client("ByteDance/SDXL-Lightning")
                res = client.predict(
                    prompt=prompt,
                    ckpt="4-Step",
                    api_name="/generate_image"
                )
                if isinstance(res, str) and os.path.exists(res):
                    temp_img_path = res
                    print(f"✅ Imagen generada con SDXL-Lightning")
            except Exception as e2:
                print(f"❌ Error con SDXL-Lightning: {e2}")

        if not temp_img_path or not os.path.exists(str(temp_img_path)):
            raise RuntimeError("No se pudo generar la imagen con ningún modelo disponible.")

        # Guardar en galería
        if not filename:
            filename = f"kaiju_{int(time.time())}.jpg"
        if not filename.endswith(".jpg"):
            filename += ".jpg"

        dest_path = os.path.join(self.gallery_dir, filename)
        shutil.copy2(temp_img_path, dest_path)
        print(f"🖼️ Imagen guardada: {dest_path}")
        self._fail_count = 0
        return dest_path

    def _generate_to_path(self, prompt: str, dest_path: str, aspect_ratio: str = "1:1") -> bool:
        """Genera una imagen directamente a una ruta de destino.
        Retorna True si tuvo éxito, False si falló."""
        if self._should_skip():
            print(f"⏭️ Saltando generación (demasiados fallos consecutivos)")
            return False
        try:
            if aspect_ratio == "1:1":
                w, h = 1024, 1024
            elif aspect_ratio == "16:9":
                w, h = 1280, 720
            elif aspect_ratio == "9:16":
                w, h = 720, 1280
            else:
                w, h = 1024, 1024

            temp_img_path = None
            # FLUX.1-schnell con rotación automática de tokens
            for _flx_try in range(4):
                try:
                    client = self._get_client("black-forest-labs/FLUX.1-schnell")
                    res = client.predict(
                        prompt=prompt,
                        seed=0,
                        randomize_seed=True,
                        width=w,
                        height=h,
                        num_inference_steps=4,
                        api_name="/infer"
                    )
                    if isinstance(res, (tuple, list)) and len(res) > 0:
                        item = res[0]
                        if isinstance(item, dict) and "path" in item:
                            temp_img_path = item["path"]
                        elif isinstance(item, str):
                            temp_img_path = item
                    elif isinstance(res, str):
                        temp_img_path = res
                    if temp_img_path and os.path.exists(str(temp_img_path)):
                        break
                except Exception:
                    try:
                        from engine.token_manager import token_manager
                        token_manager.rotate_to_next()
                    except Exception:
                        pass

            # Fallback SDXL
            if not temp_img_path or not os.path.exists(str(temp_img_path)):
                try:
                    client = self._get_client("ByteDance/SDXL-Lightning")
                    res = client.predict(prompt=prompt, ckpt="4-Step", api_name="/generate_image")
                    if isinstance(res, str) and os.path.exists(res):
                        temp_img_path = res
                except Exception:
                    pass

            if temp_img_path and os.path.exists(str(temp_img_path)):
                os.makedirs(os.path.dirname(dest_path) or ".", exist_ok=True)
                shutil.copy2(temp_img_path, dest_path)
                self._fail_count = 0
                return True
            else:
                self._fail_count += 1
                self._last_fail_time = time.time()
                return False
        except Exception as e:
            print(f"❌ Error generando imagen: {e}")
            self._fail_count += 1
            self._last_fail_time = time.time()
            return False

    def generate_song_artwork(self, title: str, theme: str, release_dir: str, progress_callback=None, band=None) -> dict:
        """
        Genera un paquete visual completo y ÚNICO para cada canción nueva.
        CADA canción obtiene imágenes FRESCAS generadas por IA:
        - 5 fotos Instagram (una por personaje + banda) con actividad contextualizada al tema
        - 6 escenas cinematográficas para videos/shorts (generadas por IA)
        - 1 portada artística principal para CD/thumbnail (generada por IA)

        Si la cuota se agota, usa fallbacks de imágenes existentes.

        Args:
            title: Nombre de la canción
            theme: Descripción temática de la canción
            release_dir: Carpeta de lanzamiento
            progress_callback: Función opcional callback(step, total, message)

        Returns:
            dict con keys: "instagram" (list), "scenes" (list), "cover_art" (str|None)
        """
        slug = title.lower().replace(" ", "_")
        scenes_dir = os.path.join(ROOT_DIR, "assets", "song_scenes", slug)
        os.makedirs(scenes_dir, exist_ok=True)

        results = {"instagram": [], "scenes": [], "cover_art": None}
        self._fail_count = 0
        total_images = 1  # 1 portada artística principal (escenas de vídeo e Instagram desactivadas por usuario)
        current_step = 0

        def report(msg):
            nonlocal current_step
            current_step += 1
            print(f"🎨 [{current_step}/{total_images}] {msg}")
            if progress_callback:
                try:
                    progress_callback(current_step, total_images, msg)
                except Exception:
                    pass

        # ── 1. PORTADA ARTÍSTICA ÚNICA (generada por IA, 1:1 y 16:9) ──
        import unicodedata
        def _norm(s):
            return unicodedata.normalize('NFKD', str(s or '')).encode('ASCII', 'ignore').decode('utf-8').lower()

        import re
        band_norm = _norm(band)
        full_context_norm = _norm(f"{theme} {title} {band}")
        malecon_keywords = [
            "malecon", "calma", "latin", "cafecito", "sabrosito", "bonito", "riquito",
            "vitamina sol", "playa", "brisa marina", "vereda", "papelon con limon", "chanclas"
        ]
        is_acoustic_latin = ("malec" in band_norm) or (
            band_norm != "kaiju park" and any(re.search(rf"\b{re.escape(k)}\b", full_context_norm) for k in malecon_keywords)
        )
        if is_acoustic_latin:
            cover_prompt = self._build_malecon_scenic_prompt(title, theme)
        else:
            cover_prompt = (
                f"Epic professional CD album cover art for the pop-punk song '{title}' by band Kaiju Park. "
                f"Theme: {theme}. "
                "Iconic 2000s pop-punk and skate-punk album cover aesthetic like Blink-182 Enema of the State, "
                "Green Day Dookie and American Idiot, The Offspring Americana, and Sum 41 All Killer No Filler. "
                "Vibrant bold colors, gritty urban skatepark or concert stage vibe, monster band members with punk rock instruments, "
                "high contrast, dynamic energetic composition, no text on the image, masterpiece quality photography."
            )
        cover_dest = os.path.join(release_dir, "cover_art_ai.jpg")
        report(f"Portada de álbum (1:1): {title}")
        cover_success = self._generate_to_path(cover_prompt, cover_dest, aspect_ratio="1:1")

        # Si es Malecón, generar también versión panorámica 16:9 nativa para la miniatura de YouTube
        if is_acoustic_latin:
            wide_dest = os.path.join(release_dir, "cover_art_16_9.jpg")
            self._generate_to_path(cover_prompt, wide_dest, aspect_ratio="16:9")

        if cover_success:
            results["cover_art"] = cover_dest
            print(f"   ✅ Portada de álbum única generada con éxito")
        else:
            fallback_cover = os.path.join(ROOT_DIR, "assets", "cover_art.jpg")
            if os.path.exists(fallback_cover):
                shutil.copy2(fallback_cover, cover_dest)
                results["cover_art"] = cover_dest
            else:
                results["cover_art"] = cover_dest if os.path.exists(cover_dest) else None
            print(f"   ⚠️ Usando portada fallback")

        n_ig = len(results["instagram"])
        n_sc = len(results["scenes"])
        has_cover = "✅" if results["cover_art"] else "❌"
        print(f"📊 [Image Studio] Paquete visual ÚNICO listo para '{title}': {n_ig} fotos IG, {n_sc} escenas, portada: {has_cover}")
        return results

    def _build_malecon_scenic_prompt(self, title: str, theme: str) -> str:
        """
        Construye un prompt fotográfico editorial de altísimo nivel para Malecón,
        100% LIBRE DE PERSONAS (bodegón poético + instrumentos acústicos + paisaje/arquitectura).
        """
        import unicodedata
        t_norm = unicodedata.normalize('NFKD', f"{title} {theme}").encode('ASCII', 'ignore').decode('utf-8').lower()

        if "mango" in t_norm or "fruta" in t_norm:
            scene_core = (
                "An editorial luxury still-life on a sunlit rustic wooden street cart on a coastal colonial street at golden hour: "
                "a clear glass bowl filled with fresh crisp sliced green mangoes sprinkled with sea salt and fresh lime wedges, "
                "glistening in the warm tropical sunlight, resting beside a handcrafted Spanish cedar nylon-string acoustic guitar and a wooden ukulele. "
                "Warm colorful Caribbean colonial street facades and swaying coconut palms in the soft blurred background."
            )
        elif "papelon" in t_norm or "limon" in t_norm:
            scene_core = (
                "An editorial luxury still-life on a weathered rustic driftwood table on a pristine Caribbean beach at golden hour: "
                "a tall crystal glass pitcher and two frosted glasses filled with refreshing amber iced sugarcane lemonade (papelon con limon) "
                "with fresh green lime slices, ice cubes, and mint leaves, glistening with condensation in the warm sunlight. "
                "Resting gracefully against the table is a handcrafted Spanish cedar nylon-string acoustic guitar. "
                "In the background, gentle turquoise ocean waves, soft white sand, and swaying coconut palm leaves bathed in golden sunbeams."
            )
        elif "paraguas" in t_norm or "lluvia" in t_norm or "aguacero" in t_norm:
            scene_core = (
                "A poetic cinematic still-life scene at a charming vintage wooden bus stop on a colonial cobblestone street during a warm golden sunset rain shower: "
                "a classic crimson red umbrella resting open on a rustic wooden bench right next to a warm handcrafted Spanish nylon-string acoustic guitar in a leather-trimmed case. "
                "Glistening raindrops falling softly, wet cobblestones reflecting warm amber vintage streetlamps and lush tropical bougainvillea flowers, "
                "cozy romantic nostalgic atmosphere."
            )
        elif "vecina" in t_norm or "tercero" in t_norm or "balcon" in t_norm:
            scene_core = (
                "An enchanting architectural still-life photograph of a sunlit colonial Caribbean courtyard and a charming third-floor wrought-iron balcony "
                "adorned with terracotta pots of blooming bougainvillea and soft white linen curtains gently billowing in the morning breeze. "
                "In the foreground on the warm terracotta patio below, a handcrafted Spanish cedar acoustic guitar and a small wooden ukulele rest on a vintage wicker chair. "
                "Golden morning sunlight casting delicate leaf shadows on warm ochre walls."
            )
        elif "vela" in t_norm or "vereda" in t_norm or "apagon" in t_norm:
            scene_core = (
                "A magical intimate night still-life on a picturesque colonial Caribbean cobblestone sidewalk (vereda): "
                "dozens of warm glowing wax candles in glass jars and vintage lanterns illuminating a rustic wooden table with ivory domino tiles, "
                "a handcrafted Spanish nylon-string acoustic guitar, and a wooden Peruvian cajon drum. "
                "Warm amber candlelight glowing against colorful weathered colonial doors and tropical plants under a deep indigo starry night sky."
            )
        elif "cafe" in t_norm or "manana" in t_norm or "domingo" in t_norm:
            scene_core = (
                "An editorial morning still-life on a sunlit wooden seaside terrace overlooking a calm turquoise bay: "
                "two artisan handmade terracotta cups of steaming dark roast coffee on a rustic wooden table beside a handcrafted Spanish nylon-string acoustic guitar, "
                "warm golden sunrise light streaming through tropical palm fronds, peaceful coastal serenity."
            )
        elif "radio" in t_norm or "abuela" in t_norm or "bolero" in t_norm:
            scene_core = (
                "A nostalgic, poetic editorial still-life on a warm sunlit colonial Caribbean porch at golden sunset: "
                "an antique 1950s walnut wooden vacuum-tube radio with a warm glowing amber dial resting on a vintage wooden side table with a delicate crochet runner, "
                "right beside a handcrafted Spanish cedar nylon-string acoustic guitar and a terracotta pot of blooming hibiscus flowers. "
                "Warm golden late-afternoon sunbeams streaming through wooden louvered shutters."
            )
        elif "calma" in t_norm or "arena" in t_norm or "brisa" in t_norm or "sol" in t_norm:
            scene_core = (
                "A breathtaking editorial coastal still-life on a wooden oceanfront boardwalk (malecon) at magical golden sunset: "
                "a handcrafted Spanish nylon-string acoustic guitar and a small wooden ukulele resting against a weathered wooden railing, "
                "warm glowing lantern on the deck, gentle turquoise and amber ocean waves below, silhouettes of palm trees against a peach, gold, and violet sunset sky."
            )
        elif "chancla" in t_norm or "playa" in t_norm or "chapuzon" in t_norm:
            scene_core = (
                "An editorial sun-drenched still-life on pristine white Caribbean sand at high noon: "
                "a pair of colorful flip-flops abandoned on the sand next to a handcrafted Spanish nylon-string acoustic guitar, "
                "a small cooler with ice-cold drinks, beach towel and sunglasses, turquoise crystal-clear ocean in the background, "
                "vibrant tropical summer colors, carefree vacation atmosphere."
            )
        elif "tiendita" in t_norm or "esquina" in t_norm or "bodega" in t_norm:
            scene_core = (
                "A charming nostalgic editorial photograph of a colorful traditional corner bodega shop in a Caribbean colonial town: "
                "rustic wooden shelves filled with candies and snacks, vintage Coca-Cola signs, a small counter with a handwritten credit notebook, "
                "warm golden afternoon light filtering through the open door, a nylon-string acoustic guitar leaning against the counter, "
                "authentic Latin American barrio atmosphere."
            )
        elif "visto" in t_norm or "whatsapp" in t_norm or "telefono" in t_norm or "mensaje" in t_norm:
            scene_core = (
                "A stylish modern editorial still-life on a sunlit cafe table with a vintage aesthetic: "
                "a smartphone with a blue chat notification screen laying on a rustic wooden table beside an espresso cup, "
                "a nylon-string acoustic guitar leaning on the chair, warm bokeh of city lights through the window, "
                "contemporary Latin urban lifestyle photography."
            )
        elif "playlist" in t_norm or "medianoche" in t_norm or "noche" in t_norm or "desvelo" in t_norm:
            scene_core = (
                "A moody cinematic still-life in a cozy bedroom at midnight bathed in soft warm lamp light: "
                "vintage headphones resting on a pillow beside a nylon-string acoustic guitar, "
                "a phone screen glowing softly showing a music playlist, warm amber bedside lamp, "
                "intimate nostalgic late-night atmosphere with deep shadows and warm tones."
            )
        elif "tambor" in t_norm or "vecino" in t_norm or "ruido" in t_norm:
            scene_core = (
                "A vibrant editorial photograph of a lively Caribbean apartment balcony at golden hour: "
                "a handmade wooden conga drum and a Peruvian cajon on colorful mosaic tiles, "
                "a nylon-string acoustic guitar leaning against the railing, tropical plants, "
                "warm sunset light over colorful colonial rooftops, festive community atmosphere."
            )
        elif "empanada" in t_norm or "arepa" in t_norm or "queso" in t_norm or "comida" in t_norm or "cocina" in t_norm:
            scene_core = (
                "A mouthwatering editorial food photography still-life on a rustic wooden kitchen table: "
                "fresh golden-fried empanadas and warm arepas with melting white cheese on a colorful ceramic plate, "
                "a small wooden ukulele and a nylon-string guitar leaning nearby, "
                "warm morning sunlight through a kitchen window, authentic Venezuelan home cooking atmosphere."
            )
        elif "wifi" in t_norm or "internet" in t_norm or "señal" in t_norm:
            scene_core = (
                "A humorous editorial still-life on a rooftop terrace in a Caribbean town at sunset: "
                "a smartphone held up high searching for wifi signal against a colorful sunset sky, "
                "a nylon-string acoustic guitar and a small speaker on a folding chair, "
                "colorful antennas and satellite dishes on neighboring rooftops, warm golden light."
            )
        elif "lunes" in t_norm or "alarma" in t_norm or "trabajo" in t_norm:
            scene_core = (
                "A warm editorial morning still-life at a kitchen counter at dawn: "
                "a steaming cup of dark coffee in a handmade ceramic mug beside an alarm clock showing 5:00 AM, "
                "a nylon-string acoustic guitar leaning against the counter, soft blue pre-dawn light through the window, "
                "cozy hopeful Monday morning atmosphere."
            )
        elif "foto" in t_norm or "borrosa" in t_norm or "camara" in t_norm:
            scene_core = (
                "An artistic editorial still-life with intentional motion blur aesthetic: "
                "a vintage Polaroid camera and scattered printed photos on a rustic wooden table, "
                "some photos slightly blurry capturing candid happy moments, a nylon-string acoustic guitar, "
                "warm afternoon sunlight creating nostalgic golden atmosphere, film photography aesthetic."
            )
        elif "rico" in t_norm or "quererte" in t_norm or "abrazo" in t_norm or "beso" in t_norm:
            scene_core = (
                "A romantic editorial still-life in a warm sunlit kitchen at golden morning hour: "
                "two steaming coffee cups side by side on a rustic wooden counter, a small bouquet of wildflowers, "
                "a nylon-string acoustic guitar leaning against the wall, soft golden sunbeams and floating dust particles, "
                "intimate cozy domestic love atmosphere."
            )
        else:
            scene_core = (
                "A refined editorial still-life on a picturesque coastal promenade (malecon) at golden sunset: "
                "a handcrafted Spanish cedar nylon-string acoustic guitar, a wooden cajon, and warm glowing lanterns on a rustic wooden deck "
                "overlooking calm turquoise ocean waters and tropical palms under a warm amber and rose-gold sky."
            )

        return (
            f"Award-winning luxury music album cover photography, Leica 50mm f/1.4 prime lens, shallow depth of field, rich natural color grading. "
            f"{scene_core} "
            "STRICTLY NO PEOPLE, NO HUMANS, NO FACES, NO HANDS, NO FIGURES, UNINHABITED STILL-LIFE SCENE ONLY. "
            "CRITICAL: Absolutely no text, no words, no letters, no watermarks, pure clean fine-art photography."
        )

    def _copy_canonical_fallback(self, char_key: str, dest: str, insta_dir: str, results: dict):
        """Fallback: copia la imagen canónica estática si la generación AI falla."""
        canonical_map = {
            "gila_99": "1_Gila99_Cafe_En_La_Acera.jpg",
            "spike": "2_Spike_Kickflip_Skatepark.jpg",
            "titis_riff": "3_TitisRiff_Backstage_Bajo.jpg",
            "quad_k": "4_QuadK_Tienda_De_Vinilos.jpg",
            "banda_completa": "5_KaijuPark_Banda_En_Shibuya.jpg",
        }
        canonical_name = canonical_map.get(char_key)
        if canonical_name:
            src = os.path.join(self.gallery_dir, canonical_name)
            if os.path.exists(src):
                shutil.copy2(src, dest)
                results["instagram"].append(dest)
                return
        # If no canonical exists, try any image from the gallery
        gallery_imgs = [f for f in os.listdir(self.gallery_dir) if f.endswith('.jpg')]
        if gallery_imgs:
            src = os.path.join(self.gallery_dir, gallery_imgs[0])
            shutil.copy2(src, dest)
            results["instagram"].append(dest)

    def _copy_scene_fallback(self, char_key: str, dest: str, results: dict):
        """Fallback: copia la escena canónica estática si la generación AI falla."""
        canonical_scene_map = {
            "gila_99": os.path.join(ROOT_DIR, "modulo_1_identidad_personajes", "assets", "gila_99.jpg"),
            "spike": os.path.join(ROOT_DIR, "modulo_1_identidad_personajes", "assets", "spike.jpg"),
            "titis_riff": os.path.join(ROOT_DIR, "modulo_1_identidad_personajes", "assets", "titis_riff.jpg"),
            "quad_k": os.path.join(ROOT_DIR, "modulo_1_identidad_personajes", "assets", "quad_k.jpg"),
            "banda_completa": os.path.join(ROOT_DIR, "assets", "band_canonical.jpg"),
        }
        src = canonical_scene_map.get(char_key)
        if src and os.path.exists(src):
            shutil.copy2(src, dest)
            results["scenes"].append(dest)
        else:
            # Try instagram gallery
            fallback = os.path.join(self.gallery_dir, "5_KaijuPark_Banda_En_Shibuya.jpg")
            if os.path.exists(fallback):
                shutil.copy2(fallback, dest)
                results["scenes"].append(dest)

    def get_gallery_images(self) -> list:
        """Lista todas las imágenes en la galería de Instagram ordenadas por fecha reciente."""
        if not os.path.exists(self.gallery_dir):
            return []
        files = [f for f in os.listdir(self.gallery_dir)
                 if f.lower().endswith((".jpg", ".png", ".webp"))]
        files.sort(key=lambda f: os.path.getmtime(os.path.join(self.gallery_dir, f)), reverse=True)
        return files


if __name__ == "__main__":
    studio = KaijuImageStudio()
    print("Presets disponibles:")
    for k, v in PRESETS.items():
        print(f"  - {k}: {v['title']}")
