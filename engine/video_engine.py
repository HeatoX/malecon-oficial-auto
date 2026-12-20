"""
MOTOR DE VÍDEO CINEMATOGRÁFICO PROFESIONAL MTV 2000s & PACK DE 5 SHORTS SEMANALES
KAIJU PARK VIRTUAL BAND STUDIO

Características clave:
- Full Edge-to-Edge (Sin recuadros negros toscos en Shorts ni videos).
- Cada canción utiliza escenas cinematográficas ÚNICAS creadas para su historia y temática.
- Los 5 Shorts de la semana (Lunes a Viernes) usan imágenes y personajes DIFERENTES:
    * LUNES (Hook/Coro): Frontman Gila-99 & Portada Álbum CD
    * MARTES (Riff de Guitarra): Spike soleando en el halfpipe con pirotecnia
    * MIÉRCOLES (Verso/Lírica): Gila-99 cantando & Titis Riff en el bajo
    * JUEVES (Breakdown Rítmico): Quad-K desatado con sus 4 brazos en la batería
    * VIERNES (Clímax de Fin de Semana): Toda la banda en Shibuya & montaje rápido
- Tipografía flotante profesional estilo broadcast/Reels con sombreado y trazo nítido.
- Movimiento cinemático de cámara (Ken Burns zoom continuo) + Beat-punch en bombos.
"""

import os
import sys
import math
import wave
import subprocess
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass


def get_system_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    """Obtiene una tipografía profesional del sistema."""
    font_names = ["impact.ttf", "arialbd.ttf", "ROCKEB.TTF", "GOTHICB.TTF"] if bold else ["arial.ttf"]
    font_dirs = [r"C:\Windows\Fonts", os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts")]
    for fn in font_names:
        for fd in font_dirs:
            p = os.path.join(fd, fn)
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    pass
    return ImageFont.load_default()


class VideoEngine:
    def __init__(self, root_dir: str = None):
        self.root_dir = root_dir or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        self.ffmpeg_path = shutil.which("ffmpeg")
        if not self.ffmpeg_path:
            try:
                import imageio_ffmpeg
                self.ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
            except Exception:
                self.ffmpeg_path = None

        self.assets_dir = os.path.join(self.root_dir, "assets")
        self.char_dir = os.path.join(self.root_dir, "modulo_1_identidad_personajes", "assets")

    def _get_audio_envelope(self, wav_path: str, fps: int = 30) -> tuple:
        with wave.open(wav_path, 'rb') as wf:
            n_chan = wf.getnchannels()
            s_rate = wf.getframerate()
            n_frames = wf.getnframes()
            duration = n_frames / float(s_rate)
            raw = wf.readframes(n_frames)

        data = np.frombuffer(raw, dtype=np.int16)
        if n_chan == 2:
            data = data.reshape(-1, 2).mean(axis=1)

        spf = int(s_rate / fps)
        total_vframes = int(duration * fps)
        env = []
        for i in range(total_vframes):
            s = i * spf
            e = min(s + spf, len(data))
            if s < len(data):
                rms = np.sqrt(np.mean(data[s:e].astype(np.float32) ** 2))
                env.append(min(rms / 9500.0, 1.0))
            else:
                env.append(0.0)
        return env, duration, total_vframes

    def _load_song_scenes(self, title: str, target_w: int, target_h: int, is_vertical: bool = False, release_dir=None) -> dict:
        """
        Carga las escenas visuales específicas de la canción.
        Busca en assets/song_scenes/<slug>, en release_dir/instagram/ y en los assets canónicos.
        """
        slug = title.lower().replace(" ", "_")
        scene_dir = os.path.join(self.assets_dir, "song_scenes", slug)
        
        scenes = {}
        # 1. Escenas cinemáticas dedicadas de la canción
        if os.path.exists(scene_dir):
            files = sorted([f for f in os.listdir(scene_dir) if f.lower().endswith(('.jpg', '.png'))])
            for f in files:
                key = os.path.splitext(f)[0]
                scenes[key] = os.path.join(scene_dir, f)

        # 2. Fotos de Instagram de la carpeta de lanzamiento (dinámicas por canción)
        if release_dir and os.path.exists(release_dir):
            insta_dir = os.path.join(release_dir, "instagram")
            if os.path.exists(insta_dir):
                insta_files = sorted([f for f in os.listdir(insta_dir) if f.lower().endswith(('.jpg', '.png'))])
                prefix_map = {
                    "1_Gila": "gila_insta",
                    "2_Spike": "spike_insta",
                    "3_Titis": "titis_insta",
                    "4_Quad": "quad_insta",
                    "5_Kaiju": "band_insta",
                }
                for f in insta_files:
                    for prefix, key in prefix_map.items():
                        if f.startswith(prefix):
                            scenes[key] = os.path.join(insta_dir, f)
                            break
            cd_cov = os.path.join(release_dir, "PORTADA_ALBUM_CD_KAIJU_PARK.jpg")
            if os.path.exists(cd_cov):
                scenes["cd_cover"] = cd_cov

        # 3. Fallback a portada y personajes canónicos
        if "cover" not in scenes and "cd_cover" not in scenes:
            cover_candidate = os.path.join(self.assets_dir, "album_covers", f"{slug}.jpg")
            scenes["cover"] = cover_candidate if os.path.exists(cover_candidate) else os.path.join(self.assets_dir, "cover_art.jpg")
        if not any("gila" in k for k in scenes):
            scenes["gila"] = os.path.join(self.char_dir, "gila_99.jpg")
        if not any("spike" in k for k in scenes):
            scenes["spike"] = os.path.join(self.char_dir, "spike.jpg")
        if not any("titis" in k for k in scenes):
            scenes["titis"] = os.path.join(self.char_dir, "titis_riff.jpg")
        if not any("quad" in k for k in scenes):
            scenes["quad"] = os.path.join(self.char_dir, "quad_k.jpg")
        if not any("band" in k for k in scenes):
            scenes["band"] = os.path.join(self.assets_dir, "band_canonical.jpg")

        # Cargar y optimizar en memoria
        loaded = {}
        for k, p in scenes.items():
            if os.path.exists(p):
                img = Image.open(p).convert("RGB")
                ow, oh = img.size
                if is_vertical:
                    target_ratio = 9.0 / 16.0
                    current_ratio = ow / float(oh)
                    if current_ratio > target_ratio:
                        crop_w = int(oh * target_ratio)
                        crop_l = (ow - crop_w) // 2
                        img = img.crop((crop_l, 0, crop_l + crop_w, oh))
                    else:
                        crop_h = int(ow / target_ratio)
                        crop_t = (oh - crop_h) // 2
                        img = img.crop((0, crop_t, ow, crop_t + crop_h))
                else:
                    target_ratio = 16.0 / 9.0
                    current_ratio = ow / float(oh)
                    if current_ratio > target_ratio:
                        crop_w = int(oh * target_ratio)
                        crop_l = (ow - crop_w) // 2
                        img = img.crop((crop_l, 0, crop_l + crop_w, oh))
                    else:
                        crop_h = int(ow / target_ratio)
                        crop_t = (oh - crop_h) // 2
                        img = img.crop((0, crop_t, ow, crop_t + crop_h))
                loaded[k] = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
            else:
                loaded[k] = Image.new("RGB", (target_w, target_h), (10, 15, 25))

        return loaded

    def _draw_text_with_outline(self, draw, pos, text, font, fill_color, outline_color=(0, 0, 0), outline_width=3):
        """Dibuja texto con contorno nítido para máxima legibilidad sin recuadros negros."""
        x, y = pos
        for ox in range(-outline_width, outline_width + 1):
            for oy in range(-outline_width, outline_width + 1):
                if ox != 0 or oy != 0:
                    draw.text((x + ox, y + oy), text, font=font, fill=outline_color)
        draw.text((x, y), text, font=font, fill=fill_color)

    # ─────────────────────────────────────────────────────────────────
    # 1. VÍDEO OFICIAL MTV 16:9 (BROADCAST QUALITY)
    # ─────────────────────────────────────────────────────────────────

    def generate_youtube_video(self, audio_path: str, cover_image_path: str, title: str, output_video_path: str, fps: int = 30, release_dir=None):
        print(f"🎬 [MTV Video] Produciendo vídeo oficial cinematográfico 16:9 para '{title}'...")
        os.makedirs(os.path.dirname(output_video_path), exist_ok=True)
        if not self.ffmpeg_path:
            raise RuntimeError("FFmpeg no encontrado.")

        target_w, target_h = 1920, 1080
        envelope, duration, total_frames = self._get_audio_envelope(audio_path, fps=fps)
        scenes = self._load_song_scenes(title, target_w, target_h, is_vertical=False, release_dir=release_dir)
        scene_keys = list(scenes.keys())

        cmd = [
            self.ffmpeg_path, "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{target_w}x{target_h}", "-pix_fmt", "rgb24",
            "-r", str(fps), "-i", "-",
            "-i", audio_path,
            "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "320k",
            "-shortest", output_video_path
        ]

        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        font_large = get_system_font(42, bold=True)
        font_mid = get_system_font(28, bold=True)
        font_small = get_system_font(20, bold=False)

        # Mapa de corte por escena según energía y compás (cambio cada 2.5 a 4.0 segundos)
        cut_duration = 3.2 # segundos por escena

        try:
            for f_idx in range(total_frames):
                sec = f_idx / float(fps)
                energy = envelope[f_idx] if f_idx < len(envelope) else 0.1

                # Seleccionar escena del conjunto específico de la canción
                scene_idx = int(sec / cut_duration) % len(scene_keys)
                cur_key = scene_keys[scene_idx]
                base_frame = scenes[cur_key].copy()

                # Movimiento Ken Burns (Zoom continuo sutil 1.00 -> 1.05 dentro de cada toma)
                clip_time = sec % cut_duration
                zoom_prog = clip_time / cut_duration
                ken_burns_zoom = 1.0 + (zoom_prog * 0.04)

                # Beat-Punch dinámico sobre el bombo
                if energy > 0.55:
                    ken_burns_zoom += (energy - 0.55) * 0.04

                zw, zh = int(target_w * ken_burns_zoom), int(target_h * ken_burns_zoom)
                zoomed = base_frame.resize((zw, zh), Image.Resampling.BILINEAR)
                ox = (zw - target_w) // 2
                oy = (zh - target_h) // 2
                frame = zoomed.crop((ox, oy, ox + target_w, oy + target_h))

                # Viñeta oscura sutil cinematográfica en las 4 esquinas
                draw = ImageDraw.Draw(frame)

                # Visualizador de espectro elegante y fino en el pie (sin recuadros negros)
                num_bars = 56
                bar_w = 12
                start_x = (target_w - (num_bars * (bar_w + 4))) // 2
                base_y = target_h - 25
                for b in range(num_bars):
                    sin_mult = math.sin((b / num_bars) * math.pi)
                    h_bar = int(energy * 90 * sin_mult + math.sin(f_idx * 0.2 + b) * 6 + 3)
                    h_bar = max(3, min(h_bar, 110))
                    bx = start_x + b * (bar_w + 4)
                    # Barra con brillo degradado
                    draw.rectangle([bx, base_y - h_bar, bx + bar_w, base_y], fill=(120, 255, 50, 220))
                    draw.rectangle([bx, base_y - h_bar, bx + bar_w, base_y - h_bar + 3], fill=(255, 255, 255, 255))

                # CINTILLO OFICIAL MTV (Aparece al inicio y al final) — ESTILO CRISTAL TRANSLÚCIDO
                show_strap = (2.0 <= sec <= 13.0) or (sec >= duration - 9.0)
                if show_strap:
                    strap_x, strap_y = 60, target_h - 180
                    # Franja de acento izquierda
                    draw.rectangle([strap_x, strap_y, strap_x + 8, strap_y + 110], fill=(239, 68, 68))
                    # Textos flotantes con sombra nítida (sin caja negra opaca)
                    self._draw_text_with_outline(draw, (strap_x + 24, strap_y + 4), "KAIJU PARK", font_mid, (255, 255, 255), outline_width=3)
                    self._draw_text_with_outline(draw, (strap_x + 24, strap_y + 40), f'"{title.upper()}"', font_large, (250, 204, 21), outline_width=3)
                    self._draw_text_with_outline(draw, (strap_x + 24, strap_y + 88), "2000s Pop-Punk Masterpiece • 160 BPM", font_small, (200, 220, 255), outline_width=2)

                # Logo MTV sutil en esquina superior derecha con sombra
                self._draw_text_with_outline(draw, (target_w - 180, 45), "MTV ROCK", font_mid, (255, 255, 255), outline_width=3)

                proc.stdin.write(frame.tobytes())
                if f_idx % 450 == 0 and f_idx > 0:
                    print(f"   [Render 16:9] {f_idx}/{total_frames} frames ({int(f_idx/total_frames*100)}%)")
        finally:
            proc.stdin.close()
            proc.wait()
        print(f"✅ Vídeo oficial 16:9 generado con éxito: {output_video_path}")
        return output_video_path

    # ─────────────────────────────────────────────────────────────────
    # 2. PACK DE 5 SHORTS SEMANALES (LUNES A VIERNES) — TOTALMENTE DIFERENTES
    # ─────────────────────────────────────────────────────────────────

    def generate_weekly_shorts_pack(self, audio_path: str, cover_image_path: str, title: str, output_dir: str, release_dir: str = None) -> list:
        """
        Genera 5 Shorts semanales con escenas e imágenes DIFERENTES para cada día.
        Sin cajas negras: pantalla vertical completa con tipografía viral integrada.
        """
        print(f"📱 [Shorts Engine] Generando PACK DE 5 SHORTS SEMANALES DIVERSIFICADOS para '{title}'...")
        os.makedirs(output_dir, exist_ok=True)
        if not self.ffmpeg_path:
            raise RuntimeError("FFmpeg no encontrado.")

        r_dir = release_dir or os.path.dirname(output_dir)
        target_w, target_h = 1080, 1920
        fps = 30
        envelope, total_dur, _ = self._get_audio_envelope(audio_path, fps=fps)
        scenes = self._load_song_scenes(title, target_w, target_h, is_vertical=True, release_dir=r_dir)
        keys = list(scenes.keys())

        def get_day_keys(scenes_dict, day_name):
            all_k = list(scenes_dict.keys())
            d = day_name.upper().replace('É', 'E').replace('Á', 'A').replace('Í', 'I').replace('Ó', 'O').replace('Ú', 'U')
            if d == 'LUNES':
                primary = [k for k in all_k if 'gila' in k.lower()]
                secondary = [k for k in all_k if any(x in k.lower() for x in ['cover', 'storm', 'rail'])]
            elif d == 'MARTES':
                primary = [k for k in all_k if 'spike' in k.lower()]
                secondary = [k for k in all_k if any(x in k.lower() for x in ['riffs', 'shred', 'skate'])]
            elif d == 'MIERCOLES':
                primary = [k for k in all_k if 'titis' in k.lower()]
                secondary = [k for k in all_k if any(x in k.lower() for x in ['bass', 'wave', 'backstage'])]
            elif d == 'JUEVES':
                primary = [k for k in all_k if 'drum' in k.lower() or 'quad' in k.lower()]
                primary.sort(key=lambda x: 0 if 'drum' in x.lower() else 1)
                secondary = [k for k in all_k if 'record' in k.lower()]
            elif d == 'VIERNES':
                primary = [k for k in all_k if 'band' in k.lower() or 'shibuya' in k.lower()]
                secondary = [k for k in all_k if any(x in k.lower() for x in ['cover', 'cd'])]
            else:
                primary, secondary = all_k, []

            res = []
            for p in primary:
                if p not in res:
                    res.append(p)
            for s in secondary:
                if s not in res:
                    res.append(s)
            return res if res else all_k

        # Configuración semanal de los 5 Shorts: CADA UNO TIENE SU PROPIA ESCENA PRINCIPAL Y FRASE
        shorts_config = [
            {
                "dia": "LUNES",
                "filename": "01_LUNES_Hook_Estribillo.mp4",
                "start": min(45.0, total_dur * 0.28),
                "duration": 22.0,
                "tag": "🚨 NUEVO LANZAMIENTO // DROP DAY",
                "caption": f"♫ {title.upper()} - EL CORO",
                "sub": "STREAM ON YOUTUBE & SPOTIFY"
            },
            {
                "dia": "MARTES",
                "filename": "02_MARTES_Riff_De_Guitarra.mp4",
                "start": 0.0,
                "duration": 20.0,
                "tag": "🎸 RIFF DE GUITARRA EN DROP D",
                "caption": "SPIKE SHREDDING AL MÁXIMO",
                "sub": "160 BPM SKATE-PUNK RIFF"
            },
            {
                "dia": "MIÉRCOLES",
                "filename": "03_MIERCOLES_Verso_Historia.mp4",
                "start": min(20.0, total_dur * 0.12),
                "duration": 22.0,
                "tag": "🌊 TITIS RIFF // SUB-BASS GROWL",
                "caption": "SLAPPING BASS & REAL PUNK",
                "sub": "CONOCE LA HISTORIA DE LA BANDA"
            },
            {
                "dia": "JUEVES",
                "filename": "04_JUEVES_Breakdown_Bateria.mp4",
                "start": min(95.0, total_dur * 0.60),
                "duration": 22.0,
                "tag": "🦍 QUAD-K // 4 BRAZOS EN BATERÍA",
                "caption": "¡EXPLOSIÓN RÍTMICA 160 BPM!",
                "sub": "FOUR ARMS MOSHPIT BREAKDOWN"
            },
            {
                "dia": "VIERNES",
                "filename": "05_VIERNES_Climax_Final.mp4",
                "start": max(0.0, total_dur - 24.0),
                "duration": 22.0,
                "tag": "🚀 VIERNES // ANTHEM DEL FINDE",
                "caption": "¡FINAL ÉPICO! KAIJU PARK",
                "sub": "SUBE EL VOLUMEN AL 100%"
            },
        ]

        rendered_files = []
        font_tag = get_system_font(36, bold=True)
        font_caption = get_system_font(52, bold=True)
        font_sub = get_system_font(28, bold=True)

        for cfg in shorts_config:
            out_file = os.path.join(output_dir, cfg["filename"])
            assigned_keys = get_day_keys(scenes, cfg["dia"])
            print(f"   ▶ Generando Short {cfg['dia']}: {cfg['filename']} (Hero: {assigned_keys[0]})...")
            total_frames = int(cfg["duration"] * fps)
            start_frame_offset = int(cfg["start"] * fps)

            cmd = [
                self.ffmpeg_path, "-y",
                "-f", "rawvideo", "-vcodec", "rawvideo",
                "-s", f"{target_w}x{target_h}", "-pix_fmt", "rgb24",
                "-r", str(fps), "-i", "-",
                "-ss", str(cfg["start"]), "-t", str(cfg["duration"]),
                "-i", audio_path,
                "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "320k",
                "-shortest", out_file
            ]

            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            # Tiempo por corte en el short
            short_cut_dur = 3.5

            try:
                for f_idx in range(total_frames):
                    sec_in_clip = f_idx / float(fps)
                    global_frame = start_frame_offset + f_idx
                    energy = envelope[global_frame] if global_frame < len(envelope) else 0.2

                    # Seleccionar la escena dentro de las exclusivas de este día
                    k_idx = int(sec_in_clip / short_cut_dur) % len(assigned_keys)
                    scene_name = assigned_keys[k_idx]
                    base_img = scenes.get(scene_name, scenes[keys[0]]).copy()

                    # Zoom continuo elegante Ken Burns (1.00 -> 1.06)
                    clip_rel = (sec_in_clip % short_cut_dur) / short_cut_dur
                    z = 1.0 + (clip_rel * 0.05)
                    if energy > 0.5:
                        z += (energy - 0.5) * 0.05

                    zw, zh = int(target_w * z), int(target_h * z)
                    zoomed = base_img.resize((zw, zh), Image.Resampling.BILINEAR)
                    ox = (zw - target_w) // 2
                    oy = (zh - target_h) // 2
                    frame = zoomed.crop((ox, oy, ox + target_w, oy + target_h))

                    # Gradiente superior e inferior muy suave (sin recuadros negros opacos)
                    draw = ImageDraw.Draw(frame)

                    # TIPOGRAFÍA FLOTANTE VIRAL (Arriba)
                    tag_y = 130
                    self._draw_text_with_outline(draw, (60, tag_y), cfg["tag"], font_tag, (250, 204, 21), outline_width=4)
                    self._draw_text_with_outline(draw, (60, tag_y + 48), "KAIJU PARK • VIRTUAL PUNK", font_sub, (255, 255, 255), outline_width=3)

                    # SUBTÍTULO CINÉTICO INFERIOR (Abajo)
                    bottom_y = target_h - 380
                    self._draw_text_with_outline(draw, (60, bottom_y), cfg["caption"], font_caption, (255, 255, 255), outline_width=5)
                    self._draw_text_with_outline(draw, (60, bottom_y + 70), cfg["sub"], font_sub, (120, 255, 50), outline_width=3)

                    # Barra de progreso fina en el borde inferior
                    prog_ratio = sec_in_clip / float(cfg["duration"])
                    draw.rectangle([0, target_h - 12, target_w, target_h], fill=(0, 0, 0, 160))
                    draw.rectangle([0, target_h - 12, int(target_w * prog_ratio), target_h], fill=(239, 68, 68))

                    proc.stdin.write(frame.tobytes())
            finally:
                proc.stdin.close()
                proc.wait()
            rendered_files.append(out_file)

        # Plan de publicación semanal
        plan_doc = f"""======================================================================
KAIJU PARK — PLAN DE PUBLICACIÓN SEMANAL DE 5 SHORTS DIVERSIFICADOS
Canción: {title} | Duración: {int(total_dur // 60)}m {int(total_dur % 60):02d}s
======================================================================

Cada uno de estos 5 shorts cuenta con ESCENAS VISUALES DIFERENTES y audios reales
extraídos de momentos clave de la canción:

📅 LUNES: 01_LUNES_Hook_Estribillo.mp4 (El estribillo con Gila-99 y la portada de álbum)
📅 MARTES: 02_MARTES_Riff_De_Guitarra.mp4 (Spike soleando en el halfpipe con pirotecnia)
📅 MIÉRCOLES: 03_MIERCOLES_Verso_Historia.mp4 (Titis Riff en el bajo sobre olas radioactivas)
📅 JUEVES: 04_JUEVES_Breakdown_Bateria.mp4 (Quad-K con 4 brazos desatando la batería)
📅 VIERNES: 05_VIERNES_Climax_Final.mp4 (Toda la banda y clímax final del tema)
"""
        with open(os.path.join(output_dir, "PLAN_DE_PUBLICACION_SEMANAL.txt"), "w", encoding="utf-8") as f:
            f.write(plan_doc)

        print(f"✅ ¡Pack semanal de 5 Shorts completado sin recuadros negros en: {output_dir}")
        return rendered_files

    def generate_shorts_video(self, audio_path: str, cover_image_path: str, title: str, output_shorts_path: str, fps: int = 30, clip_duration: int = 25):
        """Compatibilidad hacia atrás."""
        pack = self.generate_weekly_shorts_pack(audio_path, cover_image_path, title, os.path.dirname(output_shorts_path))
        if pack and os.path.exists(pack[0]):
            shutil.copy2(pack[0], output_shorts_path)
        return output_shorts_path


if __name__ == "__main__":
    ve = VideoEngine()
    print("Video Engine Pro listo.")
