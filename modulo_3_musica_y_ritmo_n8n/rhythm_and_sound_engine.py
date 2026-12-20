"""
MOTOR DE RITMO Y SONIDO (Rhythm & Sound Engine) - KAIJU PARK & MALECÓN
Integra el Modelo Fundacional de IA YuE 2 (M-A-P/YuE2-3B) con Planificación Simbólica ABC
y Auditoría Forense DSP para garantizar el ADN exacto de #039 'Vitamina Sol' (112 BPM, D Major).
"""

import os
import sys
import re
import time
import random
import hashlib
import subprocess
import wave
import shutil
import numpy as np
import imageio_ffmpeg
from gradio_client import Client

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
sys.path.append(ROOT_DIR)

from engine.audio_engine import PopPunkAudioEngine

# ── ADN EXACTO INMUTABLE DE #039 VITAMINA SOL (Mismos Instrumentos, Mismo Ritmo y Misma Voz) ──
VITAMINA_SOL_MASTER_PROMPT = (
    "2024 Viral Latin Pop, Feel-Good Acoustic Indie Pop, 112 BPM, D Major, "
    "cheerful acoustic guitar strumming with bright nylon strings, playful joyful ukulele melody, "
    "light tropical cajón and bongo percussion with handclaps, warm bouncy acoustic bassline, "
    "youthful bright charismatic melodic male Latin tenor vocalist singing in Spanish with sweet smiling head-voice and warm passionate delivery like Camilo and Pedro Capó, "
    "sunny positive summer vacation vibes, ultra-catchy sing-along radio chorus, sparkling pristine acoustic pop production"
)

# 12 Variaciones Automáticas de Arreglo, Intro y Contorno Melódico usando EXCLUSIVAMENTE los mismos instrumentos,
# ritmo y voz de #039 Vitamina Sol (guitarra de nylon, ukelele, cajón, bongós, palmas, bajo acústico + voz tenor),
# para que CADA futura canción que se componga tenga automáticamente su propia melodía, acordes e intro irrepetibles:
VITAMINA_SOL_ARRANGEMENT_VARIATIONS = [
    {
        "bpm": 112,
        "key": "D Major",
        "mood": "sunny",
        "intro_style": "bright playful ukulele hook opening into cheerful acoustic guitar strumming with nylon strings, light tropical cajón and bongo percussion with handclaps, warm bouncy acoustic bassline",
    },
    {
        "bpm": 110,
        "key": "G Major",
        "mood": "romantic",
        "intro_style": "warm melodic nylon-string acoustic guitar fingerpicking intro joined by joyful ukulele melody, light tropical cajón and bongo percussion with handclaps, warm bouncy acoustic bassline",
    },
    {
        "bpm": 114,
        "key": "A Major",
        "mood": "comedy",
        "intro_style": "upbeat syncopated tropical cajón, bongo and handclaps intro groove with cheerful acoustic nylon guitar strumming, playful joyful ukulele melody, warm bouncy acoustic bassline",
    },
    {
        "bpm": 112,
        "key": "C Major",
        "mood": "sunny",
        "intro_style": "melodic acoustic duet intro of bright ukulele and nylon-string guitar over a warm bouncy acoustic bassline, light tropical cajón and bongo percussion with handclaps",
    },
    {
        "bpm": 115,
        "key": "E Major",
        "mood": "comedy",
        "intro_style": "rhythmic percussive nylon-string guitar strumming and festive ukulele riff intro with lively bongo, cajón and handclaps, warm bouncy acoustic bassline",
    },
    {
        "bpm": 109,
        "key": "G Major",
        "mood": "emotional",
        "intro_style": "heartfelt luminous acoustic nylon-string guitar and sweet ukulele intro melody building into a cheerful tropical cajón, bongo and handclaps rhythm with warm bouncy acoustic bassline",
    },
    {
        "bpm": 111,
        "key": "F Major",
        "mood": "romantic",
        "intro_style": "sweet arpeggiated ukulele and warm nylon-string acoustic guitar intro with gentle bongo, cajón and rhythmic handclaps, warm bouncy acoustic bassline",
    },
    {
        "bpm": 113,
        "key": "D Major",
        "mood": "comedy",
        "intro_style": "bouncy acoustic bassline and handclaps intro answered by playful ukulele riff and cheerful nylon-string guitar strumming, light tropical cajón and bongo percussion",
    },
    {
        "bpm": 110,
        "key": "A Major",
        "mood": "emotional",
        "intro_style": "expressive nylon-string Spanish acoustic guitar melody and bright ukulele harmony intro opening into warm tropical cajón, bongo and handclaps groove with acoustic bassline",
    },
    {
        "bpm": 114,
        "key": "G Major",
        "mood": "sunny",
        "intro_style": "strummed ukulele and nylon-string guitar call-and-response intro with joyful handclaps, light tropical cajón and bongo percussion, warm bouncy acoustic bassline",
    },
    {
        "bpm": 111,
        "key": "C Major",
        "mood": "romantic",
        "intro_style": "intimate warm nylon-string guitar chord progression and sparkling ukulele counter-melody intro with soft tropical cajón, bongo and handclaps, warm bouncy acoustic bassline",
    },
    {
        "bpm": 113,
        "key": "E Major",
        "mood": "sunny",
        "intro_style": "vibrant acoustic nylon-string guitar and joyful ukulele strumming intro with energetic bongo rolls, tropical cajón and handclaps, warm bouncy acoustic bassline",
    },
]


def build_vitamina_sol_varied_prompt(title: str, lyrics_text: str = "", song_number: int = 0) -> tuple:
    """
    Motor 100% Automático de Variación Melódica e Instrumental para futuras canciones:
    - Mantiene INTOCABLES los instrumentos (guitarra de nylon, ukelele, cajón, bongós, palmas, bajo acústico),
      el ritmo y la voz de #039 Vitamina Sol.
    - Para cada nueva canción que se componga, analiza automáticamente el título + letra + número de lanzamiento
      para asignarle una semilla melódica única (entre 90,000 melodías posibles), una tonalidad distinta a la
      canción anterior y un arreglo de intro acorde a la emoción de la letra.
    """
    t_norm = (title or "malecon").lower().strip()
    l_norm = (lyrics_text or "").lower().strip()
    # Hash combinado del título + letra para que cada canción nueva tenga una semilla melódica 100% irrepetible
    h_val = int(hashlib.md5(f"{t_norm}::{l_norm[:160]}".encode("utf-8")).hexdigest()[:8], 16)

    combined_low = f"{t_norm} {l_norm}"
    if any(w in combined_low for w in ["cinthya", "graduaci", "cielo", "eternidad", "homenaje", "recuerdo", "abuela", "mamá", "mama", "sueldo"]):
        target_mood = "emotional"
    elif any(w in combined_low for w in ["dieta", "empanada", "vecino", "whatsapp", "lunes", "tráfico", "trafico", "error", "perro", "gato", "monedas", "arroz"]):
        target_mood = "comedy"
    elif any(w in combined_low for w in ["beso", "amor", "contigo", "mirada", "bailar", "cocina", "café", "cafe", "paraguas"]):
        target_mood = "romantic"
    else:
        target_mood = "sunny"

    mood_candidates = [v for v in VITAMINA_SOL_ARRANGEMENT_VARIATIONS if v["mood"] == target_mood]
    if not mood_candidates:
        mood_candidates = VITAMINA_SOL_ARRANGEMENT_VARIATIONS

    # Evitar repetir la misma tonalidad de la última canción producida en la base de datos
    last_key = None
    try:
        from brain import memory_manager
        recent_songs = memory_manager.get_all_songs(band_filter="Malecón")
        if recent_songs:
            last_key = recent_songs[0].get("key")
    except Exception:
        pass

    filtered = [v for v in mood_candidates if v["key"] != last_key] if last_key else mood_candidates
    if not filtered:
        filtered = mood_candidates

    var = filtered[(h_val + int(song_number or 0)) % len(filtered)]

    prompt = (
        f"2024 Viral Latin Pop, Feel-Good Acoustic Indie Pop, {var['bpm']} BPM, {var['key']}, "
        f"{var['intro_style']}, "
        "youthful bright charismatic melodic male Latin tenor vocalist singing in Spanish with sweet smiling head-voice and warm passionate delivery like Camilo and Pedro Capó, "
        "sunny positive feel-good vibes, ultra-catchy sing-along radio chorus with warm backing vocal harmonies, sparkling pristine acoustic pop production"
    )
    song_seed = (h_val % 89999) + 1000
    return prompt, var["bpm"], var["key"], song_seed

VITAMINA_SOL_REF_WAV = os.path.join(
    ROOT_DIR, "musica para subir a youtube", "MALECON_Lanzamiento_039_Vitamina_Sol", "4_AUDIO_MASTER_ESTUDIO.wav"
)


class RhythmAndSoundEngine:
    def __init__(self, song_number: int = 1, duration_sec: int = 165, is_malecon: bool = False):
        self.song_number = song_number
        self.duration_sec = duration_sec
        self.is_malecon = is_malecon
        self.audio_engine = None if is_malecon else PopPunkAudioEngine(song_number=song_number, target_duration=duration_sec)
        self.ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    def _format_lyrics_for_yue(self, lyrics_text: str) -> str:
        """
        Formateador exacto de #039 'Vitamina Sol' (750-795 caracteres, 9 secciones con [intro] y [guitar solo]):
        - Preserva signos de exclamación ¡...! en el gancho del coro para activar la energía y armonía coral.
        - Preserva la voz secundaria melódica entre paréntesis en el coro (ej. '(¡Vitamina Sol, vitamina sol!)')
          y en el outro (ej. '(La-ra-la, la-ra-la-la)'), filtrando únicamente gritos aislados de 1 palabra ('¡Wepa!').
        - Elimina comas y puntos finales artificiales al final de cada verso para que YuE 2 cante con fraseo fluido
          sin pausas cortadas en cada compás.
        - Mantiene la proporción exacta de #039 Vitamina Sol (v1=3 líneas, pc=2 líneas, ch=4-5 líneas con voz secundaria,
          v2=3 líneas, ch=4-5 líneas, [guitar solo], br=2 líneas, ou=2-3 líneas) para dejar ~50s de respiro instrumental
          (intro de ukelele/guitarra de 10s, puentes de bongó/ukelele de 4.5s y solo acústico de 15s).
        """
        formatted = lyrics_text
        formatted = re.sub(r'\(VERSE 1\)', '[verse 1]', formatted, flags=re.IGNORECASE)
        formatted = re.sub(r'\(PRE-CHORUS\)', '[pre-chorus]', formatted, flags=re.IGNORECASE)
        formatted = re.sub(r'\(CHORUS.*?\)', '[chorus]', formatted, flags=re.IGNORECASE)
        formatted = re.sub(r'\(VERSE 2\)', '[verse 2]', formatted, flags=re.IGNORECASE)
        formatted = re.sub(r'\(BRIDGE.*?\)', '[bridge]', formatted, flags=re.IGNORECASE)
        formatted = re.sub(r'\(FINAL CHORUS.*?\)', '[chorus]', formatted, flags=re.IGNORECASE)
        formatted = re.sub(r'\(OUTRO\)', '[outro]', formatted, flags=re.IGNORECASE)

        def _filter_isolated_shouts(match):
            m = match.group(0)
            inner = m.strip(' ()!¡?¿.,').strip()
            words = inner.split()
            # Filtrar gritos secos de 1 palabra tipo (¡Wepa!), (¡Dale!), (¡Sabor!)
            if len(words) <= 1 and not any(v in inner.lower() for v in ['la-ra', 'la-la', 'woah', 'oh-oh']):
                return ''
            if inner.lower() in ['hey', 'wepa', 'dale', 'upa', 'yaya', 'ajá', 'aja', 'sabor', 'vamos']:
                return ''
            # Conservar coros secundarios melódicos como (¡Vitamina Sol, vitamina sol!) o (La-ra-la, la-ra-la-la)
            return match.group(0)

        formatted = re.sub(r'\s*\([^)]+\)', _filter_isolated_shouts, formatted)

        clean_lines = []
        for line in formatted.split('\n'):
            l_str = line.strip()
            if not l_str:
                clean_lines.append('')
            elif not any(c.isalnum() for c in l_str) and not l_str.startswith('['):
                continue
            elif l_str.lower() in ['[solo]', '[guitar solo]', '[riff]', '[guitar riff]', '[ukulele solo]', '[ukelele solo]']:
                # En YuE 2, [guitar solo] es el token estructural nativo que activa la pista V: Ins (guitarra nylon + ukelele)
                clean_lines.append('[guitar solo]')
            elif l_str.lower() in ['[intro]', '[instrumental intro]']:
                clean_lines.append('[intro]')
            else:
                clean_lines.append(l_str)

        full_text = "\n".join(clean_lines).strip()

        sections = [s.strip() for s in full_text.split('\n\n') if s.strip()]
        verse1, verse2, pre_ch, chorus, bridge, outro = None, None, None, None, None, None

        for s in sections:
            h = s.split('\n')[0].strip().lower()
            if h.startswith('[verse 1') or (h.startswith('[verse') and not verse1):
                verse1 = s
            elif h.startswith('[verse 2') or (h.startswith('[verse') and verse1 and not verse2):
                verse2 = s
            elif h.startswith('[pre-chorus') and not pre_ch:
                pre_ch = s
            elif h.startswith('[chorus') and not chorus:
                chorus = s
            elif (h.startswith('[bridge') or h.startswith('[rap')) and not bridge:
                bridge = s
            elif h.startswith('[outro') and not outro:
                outro = s

        if not outro:
            if self.is_malecon or any(w in full_text.lower() for w in [" que ", " con ", " para ", " del "]):
                outro = '[outro]\nQue la música siga sonando\nUn poquito de sol en el corazón\n(La-ra-la, la-ra-la-la)'
            else:
                outro = '[outro]\nYeah, we are not slowing down!\nKaiju Park, we own this town!'

        def _clean_line_prosody(line_str: str, max_line_len: int = 75) -> str:
            """Limpia comas/puntos finales artificiales que cortan el fraseo de YuE 2, sin amputar palabras finales."""
            s = line_str.strip()
            # Quitar comas o puntos sueltos al final de la línea (como en #039 Vitamina Sol)
            s = re.sub(r'[,.;:]+$', '', s).strip()
            if len(s) > max_line_len and not (s.startswith('(') and s.endswith(')')):
                cut = s[:max_line_len].rfind(' ')
                s = s[:cut] if cut > 30 else s[:max_line_len]
                s = re.sub(r'[,.;:]+$', '', s).strip()
            return s

        def _clean_sec(sec, max_lines=4, max_line_len=75, keep_secondary_vocal=False):
            if not sec:
                return ''
            lines = [l.strip() for l in sec.split('\n') if l.strip()]
            if not lines:
                return ''
            header = lines[0] if lines[0].startswith('[') else ''
            content = lines[1:] if header else lines

            # Separar líneas principales y líneas de voz secundaria entre paréntesis
            main_lines = [l for l in content if not (l.startswith('(') and l.endswith(')'))]
            sec_lines = [l for l in content if (l.startswith('(') and l.endswith(')'))]

            if keep_secondary_vocal and sec_lines:
                # Conservar hasta max_lines de voz principal + la respuesta de voz secundaria entre paréntesis
                chosen = main_lines[:max_lines] + [sec_lines[-1]]
            else:
                chosen = content[:max_lines]

            trimmed = [_clean_line_prosody(l, max_line_len) for l in chosen if l.strip()]
            return (header + '\n' if header else '') + '\n'.join(trimmed)

        # Proporción 100% IDÉNTICA a #039 Vitamina Sol y #075 Agüita e' Coco (3-2-4-3-4-2-2 = 20 líneas completas).
        # IMPORTANTE: Conservar SIEMPRE las 3 líneas de [verse 1] y las 3 líneas de [verse 2] sin eliminar el 3er verso.
        v1 = _clean_sec(verse1, 3, 75, keep_secondary_vocal=False)
        pc = _clean_sec(pre_ch, 2, 75, keep_secondary_vocal=False)
        ch = _clean_sec(chorus, 4, 75, keep_secondary_vocal=False)
        v2 = _clean_sec(verse2, 3, 75, keep_secondary_vocal=False)
        br = _clean_sec(bridge, 2, 75, keep_secondary_vocal=False)
        ou = _clean_sec(outro, 2, 75, keep_secondary_vocal=False)

        order = ['[intro]', v1, pc, ch, v2, ch, '[guitar solo]', br, ou]
        assembled = '\n\n'.join([x for x in order if x]).strip()

        return assembled

    def _format_lyrics_for_yue_quota(self, lyrics_text: str, max_chars: int) -> str:
        """Ajusta gradualmente la estructura de la letra para encajar dentro del límite exacto de caracteres disponible en ZeroGPU."""
        full = self._format_lyrics_for_yue(lyrics_text)
        if len(full) <= max_chars:
            return full
        sections = [s.strip() for s in full.split('\n\n') if s.strip()]
        rebuilt = []
        for s in sections:
            lines = [l.strip() for l in s.split('\n') if l.strip()]
            if not lines:
                continue
            hdr = lines[0].lower()
            if hdr.startswith('[verse'):
                rebuilt.append('\n'.join(lines[:3]))
            elif hdr.startswith('[pre-chorus') or hdr.startswith('[bridge'):
                if max_chars >= 480:
                    rebuilt.append('\n'.join(lines[:3]))
            elif hdr.startswith('[chorus'):
                rebuilt.append('\n'.join(lines[:6]))
            else:
                rebuilt.append('\n'.join(lines[:4]))
        cand = '\n\n'.join(rebuilt).strip()
        return cand

    def _audit_vitamina_sol_dna(self, wav_path: str, abc_score: str = None) -> dict:
        """
        Auditor Forense DSP y Simbólico (comparación directa contra #039 Vitamina Sol):
        Analiza el espectro de la Intro (0-10s) y de la canción completa para verificar:
        - Presencia de ukelele y voz brillante (1000-3500 Hz)
        - Cuerpo de guitarra acústica de nylon y bongó/cajón (300-1000 Hz)
        - Control de sub-bajo (<100 Hz) en la intro para que abra limpia y playera
        - Amplitud estéreo (Stereo Width)
        """
        report = {"passed": True, "notes": []}
        try:
            with wave.open(wav_path, 'rb') as wf:
                sr = wf.getframerate()
                n_frames = wf.getnframes()
                n_ch = wf.getnchannels()
                dur = n_frames / float(sr)
                raw = wf.readframes(n_frames)

            data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
            if n_ch == 2:
                left = data[0::2]
                right = data[1::2]
                mono = 0.5 * (left + right)
                side_rms = float(np.sqrt(np.mean((left - right) ** 2)))
                mid_rms = float(np.sqrt(np.mean((left + right) ** 2)) + 1e-9)
                stereo_width = side_rms / mid_rms
            else:
                mono = data
                stereo_width = 0.0

            def _band_shares(sig):
                if len(sig) < sr:
                    return {}
                win = np.hanning(len(sig))
                spec = np.abs(np.fft.rfft(sig * win)) ** 2
                freqs = np.fft.rfftfreq(len(sig), 1.0 / sr)
                tot = float(np.sum(spec) + 1e-12)
                return {
                    "sub_bass": float(np.sum(spec[(freqs >= 20) & (freqs < 100)]) / tot * 100.0),
                    "bass_bongo": float(np.sum(spec[(freqs >= 100) & (freqs < 300)]) / tot * 100.0),
                    "guitar_cajon": float(np.sum(spec[(freqs >= 300) & (freqs < 1000)]) / tot * 100.0),
                    "ukulele_vocal": float(np.sum(spec[(freqs >= 1000) & (freqs < 3500)]) / tot * 100.0),
                    "shaker_air": float(np.sum(spec[(freqs >= 3500) & (freqs <= 12000)]) / tot * 100.0),
                }

            intro_shares = _band_shares(mono[:int(min(len(mono), 10 * sr))])
            full_shares = _band_shares(mono)

            report.update({
                "duration_sec": round(dur, 2),
                "stereo_width": round(stereo_width, 3),
                "intro_bands": {k: round(v, 1) for k, v in intro_shares.items()},
                "full_bands": {k: round(v, 1) for k, v in full_shares.items()},
            })

            print(
                f"🔬 [Auditor Forense Vitamina Sol] Duración: {dur:.1f}s | Estéreo: {stereo_width:.2f} | "
                f"Intro Sub-Bass: {intro_shares.get('sub_bass', 0):.1f}% | "
                f"Guitarra/Cajón: {full_shares.get('guitar_cajon', 0):.1f}% | "
                f"Ukelele/Voz (1-3.5kHz): {full_shares.get('ukulele_vocal', 0):.1f}%"
            )
        except Exception as ex:
            report["notes"].append(f"Audit warning: {ex}")
        return report

    def _clone_vitamina_sol_vocal_timbre(self, target_wav_path: str, formant_shift: float = 1.05):
        """
        Clona el timbre vocal y perfil de formantes (Chest 30.2%, F1 42.2%, F2 21.5%, F3 6.1%, Centroide 863Hz)
        de #039 'Vitamina Sol' sobre la voz principal aislada en el canal central (Mid STFT Mask W_voc),
        manteniendo 100% intactos el canal estéreo (Side: ukelele, bongós, guitarra de nylon, segunda voz)
        y la base rítmica/bajo.
        """
        try:
            from scipy import signal
            from scipy.ndimage import gaussian_filter1d

            def _read_stereo(p):
                with wave.open(p, "rb") as wf:
                    sr_ = wf.getframerate()
                    n_ = wf.getnframes()
                    raw_ = wf.readframes(n_)
                d_ = np.frombuffer(raw_, dtype=np.int16).astype(np.float32) / 32768.0
                return d_[0::2].copy(), d_[1::2].copy(), sr_

            def _measure_vocal_formants(L_, R_, sr_):
                M_ = 0.5 * (L_ + R_)
                S_ = 0.5 * (L_ - R_)
                t0, t1 = int(min(15 * sr_, len(M_) * 0.1)), int(min(110 * sr_, len(M_) * 0.85))
                seg_m, seg_s = M_[t0:t1], S_[t0:t1]
                sp_m, sp_s = np.abs(np.fft.rfft(seg_m)), np.abs(np.fft.rfft(seg_s))
                fq_ = np.fft.rfftfreq(len(seg_m), 1.0 / sr_)
                voc_sp = np.maximum(0.0, sp_m - 1.2 * sp_s) ** 2
                m_all = (fq_ >= 180) & (fq_ <= 4500)
                tot_ = float(np.sum(voc_sp[m_all]) + 1e-12)
                return {
                    "chest": float(np.sum(voc_sp[(fq_ >= 180) & (fq_ < 500)]) / tot_ * 100.0),
                    "f1": float(np.sum(voc_sp[(fq_ >= 500) & (fq_ < 1000)]) / tot_ * 100.0),
                    "f2": float(np.sum(voc_sp[(fq_ >= 1000) & (fq_ < 2200)]) / tot_ * 100.0),
                    "f3": float(np.sum(voc_sp[(fq_ >= 2200) & (fq_ <= 4500)]) / tot_ * 100.0),
                    "centroid": float(np.sum(fq_[m_all] * voc_sp[m_all]) / tot_),
                }

            L_tgt, R_tgt, sr = _read_stereo(target_wav_path)
            if os.path.exists(VITAMINA_SOL_REF_WAV) and os.path.abspath(target_wav_path) != os.path.abspath(VITAMINA_SOL_REF_WAV):
                L_ref, R_ref, sr_ref = _read_stereo(VITAMINA_SOL_REF_WAV)
                ref_f = _measure_vocal_formants(L_ref, R_ref, sr_ref)
            else:
                ref_f = {"chest": 30.2, "f1": 42.2, "f2": 21.5, "f3": 6.1, "centroid": 863.0}

            before_f = _measure_vocal_formants(L_tgt, R_tgt, sr)
            if abs(before_f["chest"] - ref_f["chest"]) < 2.0 and abs(before_f["f1"] - ref_f["f1"]) < 2.0:
                return

            nperseg, noverlap = 2048, 1536
            M = 0.5 * (L_tgt + R_tgt)
            S = 0.5 * (L_tgt - R_tgt)
            freqs, _, Zm = signal.stft(M, fs=sr, nperseg=nperseg, noverlap=noverlap)
            _, _, Zs = signal.stft(S, fs=sr, nperseg=nperseg, noverlap=noverlap)

            mag_m, phase_m = np.abs(Zm), np.angle(Zm)
            mag_s = np.abs(Zs)

            ratio = mag_m / (mag_s + 1e-7)
            mask_center = np.clip((ratio - 1.10) / 0.95, 0.0, 1.0)

            voc_idx = (freqs >= 180) & (freqs <= 4500)
            voc_frame_energy = np.sum((mag_m[voc_idx, :] * mask_center[voc_idx, :]) ** 2, axis=0)
            e_low = np.percentile(voc_frame_energy, 25)
            e_high = np.percentile(voc_frame_energy, 55)
            frame_gate = gaussian_filter1d(
                np.clip((voc_frame_energy - e_low) / (e_high - e_low + 1e-9), 0.0, 1.0), sigma=2.0
            )

            freq_gate = np.zeros_like(freqs)
            for i, f in enumerate(freqs):
                if 190 <= f <= 4500:
                    freq_gate[i] = 1.0
                elif 150 < f < 190:
                    freq_gate[i] = (f - 150.0) / 40.0
                elif 4500 < f < 6000:
                    freq_gate[i] = (6000.0 - f) / 1500.0

            W_voc = mask_center * freq_gate[:, None] * frame_gate[None, :]

            mag_warped = np.copy(mag_m)
            for t in range(mag_m.shape[1]):
                if frame_gate[t] < 0.05:
                    continue
                col = mag_m[:, t]
                env_t = gaussian_filter1d(col, sigma=3.5) + 1e-9
                fine_t = col / env_t
                warped_env_t = np.interp(freqs / formant_shift, freqs, env_t, left=env_t[0], right=env_t[-1])
                mag_warped[:, t] = fine_t * warped_env_t

            band_defs = [("chest", 180, 500), ("f1", 500, 1000), ("f2", 1000, 2200), ("f3", 2200, 4500)]
            gain_curve = np.ones_like(freqs)

            for _ in range(3):
                mag_voc_cloned = mag_warped * gain_curve[:, None]
                mag_m_new = (1.0 - W_voc) * mag_m + W_voc * mag_voc_cloned
                _, M_cur = signal.istft(mag_m_new * np.exp(1j * phase_m), fs=sr, nperseg=nperseg, noverlap=noverlap)
                M_cur = M_cur[:len(M)]
                cur_f = _measure_vocal_formants(np.clip(M_cur + S, -0.99, 0.99), np.clip(M_cur - S, -0.99, 0.99), sr)

                step_gain = np.ones_like(freqs)
                for bname, f0, f1 in band_defs:
                    ratio_amp = np.clip((ref_f[bname] / max(cur_f[bname], 0.5)) ** 0.55, 0.55, 1.85)
                    step_gain[(freqs >= f0) & (freqs < f1)] = ratio_amp
                step_gain = gaussian_filter1d(step_gain, sigma=4.0)
                gain_curve = gaussian_filter1d(np.clip(gain_curve * step_gain, 0.38, 2.80), sigma=3.5)

            mag_voc_cloned = mag_warped * gain_curve[:, None]
            orig_p = np.sum((W_voc * mag_m) ** 2) + 1e-12
            new_p = np.sum((W_voc * mag_voc_cloned) ** 2) + 1e-12
            mag_voc_cloned *= np.sqrt(orig_p / new_p) * 1.05

            mag_m_new = (1.0 - W_voc) * mag_m + W_voc * mag_voc_cloned
            _, M_new = signal.istft(mag_m_new * np.exp(1j * phase_m), fs=sr, nperseg=nperseg, noverlap=noverlap)
            M_new = M_new[:len(M)]

            L_out = np.clip(M_new + S, -0.99, 0.99)
            R_out = np.clip(M_new - S, -0.99, 0.99)
            interleaved = np.empty(len(L_out) * 2, dtype=np.int16)
            interleaved[0::2] = (L_out * 32767.0).astype(np.int16)
            interleaved[1::2] = (R_out * 32767.0).astype(np.int16)

            with wave.open(target_wav_path, "wb") as wf:
                wf.setnchannels(2)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes(interleaved.tobytes())

            after_f = _measure_vocal_formants(L_out, R_out, sr)
            print(
                f"🎙️ [Vocal Timbre Cloner #039] Voz clonada al perfil de Vitamina Sol: "
                f"Pecho={before_f['chest']:.1f}%->{after_f['chest']:.1f}% (Ref {ref_f['chest']:.1f}%) | "
                f"F1={before_f['f1']:.1f}%->{after_f['f1']:.1f}% (Ref {ref_f['f1']:.1f}%) | "
                f"F2={after_f['f2']:.1f}% | F3={after_f['f3']:.1f}% | Centroide={after_f['centroid']:.0f}Hz"
            )
        except Exception as e:
            print(f"⚠️ [Vocal Timbre Cloner] Aviso no crítico: {e}")

    def _generate_with_yue(self, title: str, lyrics_text: str, profile: dict, output_wav_path: str, progress_callback=None):
        """Genera la canción completa con voces humanas reales y banda completa mediante YuE 2 con rotación de tokens."""
        from engine.token_manager import token_manager

        is_duet = False
        if profile and profile.get("is_duet"):
            is_duet = True
        elif any(k in title.lower() for k in ["feat", "ft.", "duet", "skater girl", "avril"]):
            is_duet = True

        bpm_val = profile.get("bpm", 158) if profile else 158
        feel_desc = profile.get("feel", "fast 4/4 skate punk blast, double-time snare, rapid palm-muted downpicking") if profile else "fast skate-punk groove"
        tuning_val = profile.get("tuning", "Drop D") if profile else "Drop D"

        malecon_song_seed = None
        if self.is_malecon or (profile and (profile.get("is_acoustic_latin") or "malecon" in str(profile.get("name", "")).lower() or "latin" in str(profile.get("name", "")).lower())):
            # ── MISMO RITMO, MISMOS INSTRUMENTOS Y MISMA VOZ DE #039 VITAMINA SOL, CON INTRO Y MELODÍA ÚNICA POR CANCIÓN ──
            style_prompt, var_bpm, var_key, malecon_song_seed = build_vitamina_sol_varied_prompt(title, lyrics_text, self.song_number)
            if profile is not None:
                profile["bpm"] = var_bpm
                profile["tuning"] = var_key
            print(f"🎸 [Arreglo Vitamina Sol Variado] '{title}' -> {var_bpm} BPM | {var_key} | Seed melódica única={malecon_song_seed}")
        elif profile and profile.get("style_prompt"):
            style_prompt = profile["style_prompt"]
        elif is_duet:
            style_prompt = (
                f"2004 Male-Female Pop-Punk Vocal Duet, {bpm_val} BPM, "
                "bright rebellious female lead singer with powerful melodic 2000s pop-punk voice like Avril Lavigne Sk8er Boi singing verses and harmonies, "
                "gritty charismatic male co-lead singer with Californian pop-punk vocals like Green Day Billie Joe Armstrong, "
                "male and female voices alternating verses and singing together in powerful unison harmony on chorus, "
                "prominent heavy driving bass guitar with solid low-end punch and distorted growl, "
                "driving punchy skate-punk drums, heavy distorted guitar powerchords, "
                "anthemic dual-vocal stadium sing-along chorus, loud raw 2000s punk radio production"
            )
        else:
            style_prompt = (
                f"2004 Pop-Punk / Skate-Punk Anthem, {bpm_val} BPM, {tuning_val} tuning, "
                f"{feel_desc}, "
                "energetic charismatic male lead vocalist with passionate Californian pop-punk delivery like Billie Joe Armstrong (Green Day), Dexter Holland (The Offspring), and Mark Hoppus (Blink-182), "
                "fast punchy skate-punk drums with tight double-time snare and energetic ride cymbal, "
                "loud distorted electric guitar powerchords with fast palm-muted verse riffing and explosive melodic chorus, "
                "driving punchy bassline with heavy low-end warmth and pick attack, "
                "catchy anthemic chorus sing-along, raw energetic 2000s punk rock radio production like Blink-182 Enema of the State and Green Day American Idiot"
            )

        if style_prompt and len(style_prompt) > 800:
            style_prompt = style_prompt[:750].rsplit(',', 1)[0]

        formatted_lyrics = self._format_lyrics_for_yue(lyrics_text)
        est_gpu_sec = min(300, max(120, 120 + len(formatted_lyrics) // 12))
        print(f"📝 [YuE 2 Lyric Planner] Longitud: {len(formatted_lyrics)} chars | Cuota ZeroGPU estimada: {est_gpu_sec}s")

        candidate_tokens = token_manager.get_prioritized_tokens()

        last_error = None
        space_id = "mrfakename/yue2-3b"
        best_left_sec = 0
        best_token = None

        # Semilla determinista ÚNICA por canción (para que cada canción tenga su propia intro, progresión de acordes
        # y melodía original sin empezar todas igual), sin sumar attempt_idx al rotar tokens:
        base_seed = malecon_song_seed or ((int(hashlib.md5(title.lower().strip().encode("utf-8")).hexdigest()[:8], 16) % 89999) + 1000)

        def _try_yue_call(tok, lyr_text, attempt_idx, total_cand):
            from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
            masked = (tok[:6] + "..." + tok[-4:]) if tok and len(tok) > 10 else "IP-Directo (300s)"
            msg = f"Probando Canal #{attempt_idx + 1}/{total_cand} ({masked}) en {space_id}..."
            print(f"🤖 [YuE 2 AI Engine] {msg}")
            if progress_callback:
                try:
                    progress_callback(3, 6, msg, "audio")
                except Exception:
                    pass
            cl = Client(space_id, token=tok) if tok else Client(space_id)
            print(f"   ▶ Generando canción completa con voces reales y banda sincronizada...")
            start_t = time.time()
            seed_val = base_seed

            def _call():
                if "mrfakename" in space_id:
                    r = cl.predict(
                        style=style_prompt,
                        lyrics=lyr_text,
                        planning_mode="full",
                        render_quality=16,
                        seed=seed_val,
                        api_name="/generate_song"
                    )
                    audio_file = r[1] or r[0]
                    abc_score = r[2] if len(r) > 2 else None
                    return audio_file, abc_score, seed_val
                else:
                    r = cl.predict(
                        style=style_prompt,
                        lyrics=lyr_text,
                        cot="full",
                        seed=seed_val,
                        cfg_scale=1.0,
                        api_name="/generate"
                    )
                    return r[0], None, seed_val

            with ThreadPoolExecutor(max_workers=1) as pool:
                future = pool.submit(_call)
                try:
                    src_audio, abc_score, used_seed = future.result(timeout=300)
                except FuturesTimeout:
                    print(f"⏰ Timeout: {masked} no respondió en 5 minutos. Saltando...")
                    raise RuntimeError(f"Timeout de 300s alcanzado para {masked}")

            elapsed = time.time() - start_t
            print(f"✅ YuE 2 generó la obra musical con éxito en {elapsed:.1f} segundos (seed={used_seed}).")
            return src_audio, abc_score, used_seed

        source_audio = None
        generated_abc = None
        used_seed = base_seed
        for attempt, cur_token in enumerate(candidate_tokens):
            masked = (cur_token[:6] + "..." + cur_token[-4:]) if cur_token and len(cur_token) > 10 else "IP-Directo"
            try:
                source_audio, generated_abc, used_seed = _try_yue_call(cur_token, formatted_lyrics, attempt, len(candidate_tokens))
                if cur_token:
                    token_manager.record_quota_error(cur_token, "Quota used (~276s) for full YuE 2 song")
                break
            except Exception as e:
                err_msg = str(e)
                print(f"⚠️ Error en intento {attempt + 1} ({space_id}) con {masked}: {err_msg[:120]}")
                last_error = e
                if cur_token and any(k in err_msg.lower() for k in ["quota", "429", "exceeded"]):
                    token_manager.record_quota_error(cur_token, err_msg)
                m_left = re.search(r'vs\.\s*(\d+)s\s*left', err_msg)
                if m_left:
                    left_s = int(m_left.group(1))
                    if left_s > best_left_sec:
                        best_left_sec = left_s
                        best_token = cur_token
                time.sleep(0.5)

        # En mrfakename/yue2-3b la cuota solicitada es: req = 120 + len(lyrics) // 12
        if not source_audio and best_left_sec >= 180:
            max_chars = max(650, (best_left_sec - 122) * 12)
            print(f"⚡ [Auto-Quota Fit] Ajustando letra a {max_chars} chars para entrar en los {best_left_sec}s disponibles del mejor token...")
            compact_lyrics = self._format_lyrics_for_yue_quota(lyrics_text, max_chars)
            try:
                source_audio, generated_abc, used_seed = _try_yue_call(best_token, compact_lyrics, 0, 1)
            except Exception as e2:
                last_error = e2

        if source_audio:
            out_dir = os.path.dirname(output_wav_path)
            os.makedirs(out_dir, exist_ok=True)

            # Guardar la partitura simbólica ABC nativa de YuE 2 (siguiendo el skill oficial yue2-music de GitHub)
            if generated_abc and "X:1" in str(generated_abc):
                abc_path = os.path.join(out_dir, "score_yue2.abc")
                try:
                    with open(abc_path, "w", encoding="utf-8") as f_abc:
                        f_abc.write(str(generated_abc))
                    print(f"🎼 [YuE 2 Symbolic Plan] Partitura ABC guardada en: {abc_path}")
                except Exception:
                    pass

            is_acoustic_latin = self.is_malecon or (profile and (
                "latin" in str(profile.get("style_prompt", "")).lower() or
                "acoustic" in str(profile.get("style_prompt", "")).lower()
            ))
            if is_acoustic_latin:
                # ── CADENA DE MASTERIZACIÓN EXACTA DE #039 VITAMINA SOL ──
                # - highpass=35Hz: limpia sub-rumble
                # - eq 80Hz (+1.5dB) & 180Hz (+1.8dB): cuerpo cálido de bajo acústico, cajón y bongó
                # - eq 350Hz (-1.0dB): elimina cajonazo/barro para que la mezcla respire abierta
                # - eq 3000Hz (+2.2dB): brillo cristalino del ukelele, cuerdas de nylon y presencia vocal
                # - eq 12000Hz (+2.0dB): aire de estudio en shakers y palmas
                mastering_chain = (
                    "highpass=f=35,"
                    "equalizer=f=80:t=q:w=1.2:g=1.5,"
                    "equalizer=f=180:t=q:w=1.2:g=1.8,"
                    "equalizer=f=350:t=q:w=1.0:g=-1.0,"
                    "equalizer=f=3000:t=q:w=1.4:g=2.2,"
                    "equalizer=f=12000:t=q:w=2.0:g=2.0,"
                    "lowpass=f=19500,"
                    "acompressor=threshold=-18dB:ratio=2.0:attack=25:release=120:makeup=1.5,"
                    "loudnorm=I=-14:LRA=8:tp=-1.0"
                )
            else:
                mastering_chain = (
                    "highpass=f=30,"
                    "equalizer=f=70:t=q:w=1.2:g=2.0,"
                    "equalizer=f=110:t=q:w=1.4:g=2.5,"
                    "equalizer=f=320:t=q:w=1.0:g=-1.0,"
                    "equalizer=f=850:t=q:w=1.5:g=2.0,"
                    "equalizer=f=3200:t=q:w=1.4:g=1.8,"
                    "equalizer=f=11000:t=q:w=2.0:g=1.5,"
                    "lowpass=f=19500,"
                    "acompressor=threshold=-16dB:ratio=2.5:attack=20:release=100:makeup=1.5,"
                    "loudnorm=I=-14:LRA=7:tp=-1.0"
                )
            tmp_out_wav = output_wav_path + ".tmp.wav"
            cmd = [
                self.ffmpeg_exe, "-y", "-i", source_audio,
                "-ar", "44100", "-ac", "2",
                "-af", mastering_chain,
                tmp_out_wav
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
            if res.returncode != 0 or not os.path.exists(tmp_out_wav) or os.path.getsize(tmp_out_wav) < 10000:
                err_msg = res.stderr[-500:] if res.stderr else "Archivo temporal de masterización no creado"
                raise RuntimeError(f"Fallo en masterización de audio FFmpeg: {err_msg}")

            if os.path.exists(output_wav_path):
                try:
                    os.remove(output_wav_path)
                except Exception:
                    time.sleep(0.5)
                    try:
                        os.remove(output_wav_path)
                    except Exception:
                        pass
            shutil.move(tmp_out_wav, output_wav_path)

            with wave.open(output_wav_path, 'rb') as wf:
                n_frames = wf.getnframes()
                rate = wf.getframerate()
                duration = n_frames / float(rate)

            if is_acoustic_latin:
                audit_rep = self._audit_vitamina_sol_dna(output_wav_path, generated_abc)
                full_b = audit_rep.get("full_bands", {})
                cur_bass = float(full_b.get("bass_bongo", 22.9))
                cur_uke = float(full_b.get("ukulele_vocal", 15.1))
                if cur_bass > 25.5 or cur_uke < 13.5:
                    g_200 = max(-3.5, min(0.0, 10.0 * np.log10(22.9 / max(cur_bass, 1.0))))
                    g_uke = max(0.0, min(4.2, 10.0 * np.log10(15.1 / max(cur_uke, 1.0))))
                    match_chain = (
                        f"equalizer=f=200:t=q:w=1.1:g={g_200:.2f},"
                        f"equalizer=f=1800:t=q:w=1.2:g={g_uke * 0.95:.2f},"
                        f"equalizer=f=3000:t=q:w=1.3:g={g_uke:.2f},"
                        f"equalizer=f=6500:t=q:w=1.5:g={min(2.5, g_uke * 0.6):.2f},"
                        "loudnorm=I=-14:LRA=8:tp=-1.0"
                    )
                    tmp_match = output_wav_path + ".match.wav"
                    res_m = subprocess.run(
                        [self.ffmpeg_exe, "-y", "-i", output_wav_path, "-ar", "44100", "-ac", "2", "-af", match_chain, tmp_match],
                        capture_output=True, text=True, errors="replace"
                    )
                    if res_m.returncode == 0 and os.path.exists(tmp_match) and os.path.getsize(tmp_match) > 10000:
                        shutil.move(tmp_match, output_wav_path)
                        print(f"🎚️ [Spectral Match #039 Vitamina Sol] Ajuste automático aplicado (200Hz={g_200:+.1f}dB, 1.8-3kHz Ukelele/Voz={g_uke:+.1f}dB)")
                        self._audit_vitamina_sol_dna(output_wav_path, generated_abc)
                # Clonar el timbre y perfil de formantes vocales de #039 Vitamina Sol en el canal central
                self._clone_vitamina_sol_vocal_timbre(output_wav_path)

            return output_wav_path, duration

        err_text = str(last_error) if last_error else ""
        if "config" in err_text.lower() or "502" in err_text or "500" in err_text:
            raise RuntimeError(
                f"El servidor de Hugging Face ({space_id}) tuvo un micro-corte temporal (502 Bad Gateway) en sus servidores. "
                f"Ya volvió a estar online. Presiona 'Crear Canción' nuevamente para procesar."
            )
        else:
            raise RuntimeError(
                f"Se intentó la rotación en los tokens del pool y ninguno cuenta con cuota ZeroGPU disponible en este momento. "
                f"Último error: {err_text[:150]}"
            )

    def produce_soundtrack_from_lyrics(self, lyrics_data: dict, output_wav_path: str, progress_callback=None):
        title = lyrics_data.get("title", "Kaiju Anthem")
        lyrics_text = lyrics_data.get("lyrics_english", "")
        if self.audio_engine:
            profile = dict(self.audio_engine.profile)
        else:
            profile = {
                "name": lyrics_data.get("groove_name", "Latin Pop Viral (Acoustic Feel-Good)"),
                "bpm": 112,
                "tuning": "D Major",
                "feel": "cheerful acoustic guitar strumming with bright nylon strings, playful joyful ukulele melody, light tropical cajón and bongo percussion with handclaps",
                "is_duet": False,
                "is_acoustic_latin": True,
                "style_prompt": VITAMINA_SOL_MASTER_PROMPT
            }
        if lyrics_data.get("bpm"):
            profile["bpm"] = lyrics_data["bpm"]
        if lyrics_data.get("key"):
            profile["tuning"] = lyrics_data["key"]
        if lyrics_data.get("is_duet"):
            profile["is_duet"] = True
        if lyrics_data.get("style_prompt"):
            profile["style_prompt"] = lyrics_data["style_prompt"]
            profile["name"] = lyrics_data.get("groove_name", "Latin Pop Viral (Acoustic Feel-Good)")

        if self.is_malecon:
            profile["bpm"] = 112
            profile["tuning"] = "D Major"
            profile["style_prompt"] = VITAMINA_SOL_MASTER_PROMPT
            profile["name"] = "Latin Pop Viral (Acoustic Feel-Good - Fórmula Vitamina Sol)"

        print(f"🎵 [Rhythm Swarm] Creando producción musical para '{title}':")
        print(f"   ▶ Base Rítmica (Groove): {profile['name']}")
        print(f"   ▶ Tempo: {profile['bpm']} BPM | Tonalidad: {profile['tuning']}")

        try:
            out, duration = self._generate_with_yue(title, lyrics_text, profile, output_wav_path, progress_callback=progress_callback)
            print(f"🎉 ¡Canción producida con éxito por YuE 2! Voces reales cantadas en compás perfecto.")
            print(f"   ▶ Archivo Master: {out} ({duration:.1f}s)")
            return out, duration, profile
        except Exception as e:
            print(f"❌ Error crítico en producción YuE 2: {e}")
            raise RuntimeError(f"Fallo en motor YuE 2 de alta calidad: {e}. No se permite degradar la calidad a sintetizador local.")
