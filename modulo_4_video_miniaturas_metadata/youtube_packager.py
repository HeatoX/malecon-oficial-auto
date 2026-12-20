"""
EMPAQUETADOR OFICIAL PARA YOUTUBE - KAIJU PARK
Organiza la carpeta 'musica para subir a youtube' con todos los activos necesarios
listos para arrastrar y publicar directamente en YouTube y YouTube Shorts.
"""

import os
import sys
import shutil

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)

class YouTubePackager:
    def __init__(self, root_dir: str = ROOT_DIR):
        self.root_dir = root_dir
        self.dest_main = os.path.join(self.root_dir, "musica para subir a youtube")
        os.makedirs(self.dest_main, exist_ok=True)

    def package_song_for_upload(self, song_data: dict, video_16_9_path: str, video_shorts_path: str,
                                audio_wav_path: str, thumbnail_path: str, lyrics_text: str):
        song_num = song_data.get("song_number", 1)
        title = song_data.get("title", "Atomic Skateboard")
        folder_name = f"Lanzamiento_{song_num:03d}_{title.replace(' ', '_')}"
        target_dir = os.path.join(self.dest_main, folder_name)
        os.makedirs(target_dir, exist_ok=True)

        print(f"📦 [YouTube Packager] Empaquetando lanzamiento en: {target_dir}")

        # 1. Copiar Vídeo YouTube 16:9
        dest_video = os.path.join(target_dir, "1_VIDEO_OFICIAL_YOUTUBE_16_9.mp4")
        if os.path.exists(video_16_9_path):
            shutil.copy2(video_16_9_path, dest_video)

        # 2. Copiar Vídeo Shorts 9:16
        dest_shorts = os.path.join(target_dir, "2_VIDEO_SHORTS_TIKTOK_9_16.mp4")
        if os.path.exists(video_shorts_path):
            shutil.copy2(video_shorts_path, dest_shorts)

        # 3. Copiar Miniatura de Alto CTR
        dest_thumb = os.path.join(target_dir, "3_MINIATURA_YOUTUBE_ALTO_CTR.jpg")
        if os.path.exists(thumbnail_path):
            shutil.copy2(thumbnail_path, dest_thumb)

        # 4. Copiar Audio Master WAV
        dest_audio = os.path.join(target_dir, "4_AUDIO_MASTER_ESTUDIO.wav")
        if os.path.exists(audio_wav_path):
            shutil.copy2(audio_wav_path, dest_audio)

        # 5. Guardar Letra en Inglés
        dest_lyrics = os.path.join(target_dir, "5_LETRA_COMPLETA_EN_INGLES.txt")
        with open(dest_lyrics, "w", encoding="utf-8") as f:
            f.write(f"KAIJU PARK — {title.upper()}\n")
            f.write("Official English Lyrics (Pop-Punk / Nu-Metal 2000s)\n")
            f.write("=" * 60 + "\n\n")
            f.write(lyrics_text)

        # 6. Generar documento listo para Copiar y Pegar en YouTube Studio
        dest_copy_paste = os.path.join(target_dir, "6_COPIAR_Y_PEGAR_TITULO_Y_DESCRIPCION.txt")
        copy_paste_content = f"""========================================================================
📋 KAIJU PARK — DATOS LISTOS PARA COPIAR Y PEGAR EN YOUTUBE STUDIO
========================================================================

▶ TÍTULO DEL VÍDEO (Copiar y pegar en la casilla de Título):
Kaiju Park - {title} (Official 2000s Pop-Punk Video) [155 BPM]

------------------------------------------------------------------------

▶ DESCRIPCIÓN COMPLETA (Copiar y pegar en la casilla de Descripción):
Kaiju Park performing their original single "{title}". 
High-energy 2000s Pop-Punk & Nu-Metal inspired by Blink-182, Green Day, Sum 41, and Simple Plan.

⏱️ MARCAS DE TIEMPO / CHAPTERS:
0:00 - Intro (Drop D Riff & Skate Intro)
0:12 - Verse 1 (Tokyo Morning Run)
0:37 - Pre-Chorus
0:49 - Chorus 1 (Atomic Skateboard Anthem)
1:14 - Re-Intro
1:26 - Verse 2 (Shibuya Bridge Jump)
1:51 - Chorus 2
2:03 - Spike's Guitar Solo & Breakdown
2:22 - Final Explosive Chorus
2:34 - Outro (2003 Legacy)

🦖 INTEGRANTES DE LA BANDA:
• Gila-99 — Voz Líder / Frontman Kaiju
• Spike — Guitarra Solista & Rítmica (Mesa Boogie Drop D)
• Titis-Riff — Bajo Eléctrico 5 Cuerdas (Ampeg SVT)
• Quad-K — Batería de 4 Brazos (Double-Kick 155 BPM)

⚖️ DECLARACIÓN DE CONTENIDO DE IA (YouTube Studio):
Este vídeo contiene audio e imágenes creados y asistidos mediante Inteligencia Artificial por el enjambre de agentes autónomos de Kaiju Park. Todos los derechos comerciales pertenecen al creador.

#KaijuPark #PopPunk #Blink182 #GreenDay #Sum41 #SimplePlan #NuMetal #2000sRock #SkatePunk #AtomicSkateboard

------------------------------------------------------------------------

▶ ETIQUETAS / TAGS (Copiar y pegar en la casilla de Etiquetas de YouTube):
Kaiju Park, {title}, pop punk, 2000s pop punk, blink 182 style, green day style, sum 41 style, simple plan style, skate punk, 155 bpm punk, virtual band, kaiju rock, atomic skateboard, new punk music 2026, pop punk anthem, nu metal 2000s, Travis Barker drum beat, Travis barker style drums, energetic rock

========================================================================
"""
        with open(dest_copy_paste, "w", encoding="utf-8") as f:
            f.write(copy_paste_content)

        print(f"✅ Paquete completo para YouTube listo en: {target_dir}")
        return target_dir

if __name__ == "__main__":
    yp = YouTubePackager()
    print("YouTube Packager listo en:", yp.dest_main)
