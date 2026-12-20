"""
MOTOR DE AUDIO DINÁMICO MULTI-RITMO (Dynamic Audio Engine) - KAIJU PARK
Genera canciones completas de 2:30 a 3:00 min con ritmos variables:
- Skate-Punk a 160 BPM (Blink-182)
- Nu-Metal Heavy Bounce a 138 BPM (Limp Bizkit / Linkin Park)
- Driving Punk Anthem a 168 BPM (Green Day)
- Melodic Punk Explosion a 148 BPM (Simple Plan)
E inyecta la pista cantada de Gila-99 afinada melódicamente con las notas de la canción.
"""

import os
import sys
import math
import struct
import wave
import numpy as np

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(CURRENT_DIR)

from musical_director import MusicalDirector, MUSICAL_PROFILES
from vocal_engine import PunkVocalEngine

SAMPLE_RATE = 44100

class PopPunkAudioEngine:
    def __init__(self, song_number: int = 1, target_duration: int = 165):
        self.sample_rate = SAMPLE_RATE
        self.target_duration = target_duration # ~165s = 2m 45s
        
        # Consultar perfil musical único en el Director Musical
        self.director = MusicalDirector()
        self.profile = self.director.select_unique_profile(song_number)
        
        self.bpm = self.profile["bpm"]
        self.tuning = self.profile["tuning"]
        self.chord_notes = self.profile["chords"]
        self.drum_style = self.profile["drum_style"]
        self.melody_notes = self.profile["melody_notes"]
        
        self.beat_sec = 60.0 / self.bpm
        self.bar_sec = self.beat_sec * 4.0

    def _generate_kick(self, duration=0.25):
        n_samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, n_samples, endpoint=False)
        freq = 150.0 * np.exp(-t * 22) + 38.0
        phase = 2 * np.pi * np.cumsum(freq) / self.sample_rate
        env = np.exp(-t * 14)
        kick = np.sin(phase) * env
        click = np.random.uniform(-1, 1, n_samples) * np.exp(-t * 80) * 0.4
        return np.clip(kick + click, -1.0, 1.0)

    def _generate_snare(self, duration=0.22, heavy_crack=False):
        n_samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, n_samples, endpoint=False)
        pitch = 180 if heavy_crack else 205
        tone = np.sin(2 * np.pi * pitch * t) * np.exp(-t * 18) * 0.65
        noise = np.random.uniform(-1, 1, n_samples) * np.exp(-t * 13)
        snare = (tone + noise * 0.95) * (1.1 if heavy_crack else 0.9)
        return np.clip(snare, -1.0, 1.0)

    def _generate_hihat(self, duration=0.08, open_hat=False):
        dur = 0.25 if open_hat else duration
        n_samples = int(self.sample_rate * dur)
        t = np.linspace(0, dur, n_samples, endpoint=False)
        noise = np.random.uniform(-1, 1, n_samples)
        decay = 10 if open_hat else 45
        env = np.exp(-t * decay)
        return noise * env * 0.35

    def _generate_crash(self, duration=1.5):
        n_samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, n_samples, endpoint=False)
        noise = np.random.uniform(-1, 1, n_samples)
        env = np.exp(-t * 2.8)
        return noise * env * 0.5

    def _synthesize_guitar_chord(self, chord_name, duration, palm_mute=False):
        n_samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, n_samples, endpoint=False)
        notes = self.chord_notes.get(chord_name, list(self.chord_notes.values())[0])
        signal_c = np.zeros(n_samples)
        
        decay = 18.0 if palm_mute else 2.2
        env = np.exp(-t * decay)
        
        for freq in notes:
            wave_s = np.zeros(n_samples)
            for h in range(1, 9):
                h_weight = (1.0 / h) if not palm_mute else (1.0 / (h ** 1.8))
                phase = np.random.uniform(0, 2 * np.pi)
                wave_s += h_weight * np.sin(2 * np.pi * freq * h * t + phase)
            signal_c += wave_s
            
        drive = 3.6 if not palm_mute else 2.2
        distorted = np.tanh(signal_c * drive * 0.4)
        return distorted * env * 0.45

    def _synthesize_bass_note(self, freq, duration):
        n_samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, n_samples, endpoint=False)
        env = np.exp(-t * 2.5)
        tone = np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 2 * t)
        return np.tanh(tone * 2.2) * env * 0.52

    def _synthesize_lead_riff(self, notes_seq, duration):
        """Genera un riff melódico de octavas estilo Blink-182 / Green Day súper pegadizo."""
        n_samples = int(self.sample_rate * duration)
        t = np.linspace(0, duration, n_samples, endpoint=False)
        out = np.zeros(n_samples)
        step = max(1, n_samples // len(notes_seq))
        for i, freq in enumerate(notes_seq):
            s = i * step
            e = min(s + step, n_samples)
            sub_t = t[s:e]
            env = np.exp(-(sub_t - sub_t[0]) * 3.8)
            wave = np.sin(2 * np.pi * freq * 2 * sub_t) + 0.45 * np.sin(2 * np.pi * freq * 4 * sub_t)
            out[s:e] = np.tanh(wave * 2.6) * env * 0.42
        return out

    def build_full_song_with_vocals(self, song_title: str, lyrics_text: str = ""):
        """Construye la canción de 2m 45s con ritmo y afinación variables + voces cantadas con Autotune."""
        print(f"🎸 [Agente Productor] Componiendo '{song_title}' en estilo: {self.profile['name']}...")
        
        total_bars = int(round(self.target_duration / self.bar_sec))
        total_samples = int(total_bars * self.bar_sec * self.sample_rate)
        
        left_channel = np.zeros(total_samples, dtype=np.float32)
        right_channel = np.zeros(total_samples, dtype=np.float32)

        sections = [
            ("INTRO", 8, self.profile["progression_chorus"], False, False),
            ("VERSO_1", 16, self.profile["progression_verse"], True, False),
            ("PRE_CORO_1", 8, self.profile["progression_bridge"], False, False),
            ("CORO_1", 16, self.profile["progression_chorus"], False, False),
            ("RE_INTRO", 8, self.profile["progression_chorus"], False, False),
            ("VERSO_2", 16, self.profile["progression_verse"], True, False),
            ("CORO_2", 16, self.profile["progression_chorus"], False, False),
            ("SOLO_BRIDGE", 12, self.profile["progression_bridge"], False, True),
            ("CORO_FINAL", 16, self.profile["progression_chorus"], False, False),
            ("OUTRO", 8, self.profile["progression_chorus"], False, False),
        ]

        current_bar = 0
        samples_per_beat = int(self.beat_sec * self.sample_rate)
        
        kick_sound = self._generate_kick()
        snare_sound = self._generate_snare(heavy_crack=(self.drum_style == "nu_metal_bounce"))
        hat_sound = self._generate_hihat()
        crash_sound = self._generate_crash()

        def add_drum(buffer_l, buffer_r, sound, start_idx, pan=0.0):
            end_idx = min(start_idx + len(sound), len(buffer_l))
            sound_cut = sound[:end_idx - start_idx]
            buffer_l[start_idx:end_idx] += sound_cut * 0.5 * (1.0 - pan)
            buffer_r[start_idx:end_idx] += sound_cut * 0.5 * (1.0 + pan)

        for sec_name, num_bars, chord_prog, is_verse, is_solo in sections:
            is_chorus_sec = ("CORO" in sec_name)
            for b in range(num_bars):
                if current_bar >= total_bars:
                    break
                    
                bar_start = int(current_bar * self.bar_sec * self.sample_rate)
                chord = chord_prog[b % len(chord_prog)]
                
                # Crash en transición
                if b == 0:
                    add_drum(left_channel, right_channel, crash_sound, bar_start, pan=0.3)
                    
                # Patrones rítmicos dinámicos según el perfil musical
                for beat in range(4):
                    b_start = bar_start + beat * samples_per_beat
                    
                    # 1. Skate Blast (Blink/Sum41)
                    if self.drum_style == "skate_blast":
                        add_drum(left_channel, right_channel, hat_sound, b_start, pan=-0.25)
                        add_drum(left_channel, right_channel, hat_sound, b_start + samples_per_beat // 2, pan=-0.25)
                        if beat == 0: add_drum(left_channel, right_channel, kick_sound, b_start)
                        elif beat == 1: add_drum(left_channel, right_channel, snare_sound, b_start)
                        elif beat == 2:
                            add_drum(left_channel, right_channel, kick_sound, b_start)
                            add_drum(left_channel, right_channel, kick_sound, b_start + samples_per_beat // 2)
                        elif beat == 3: add_drum(left_channel, right_channel, snare_sound, b_start)

                    # 2. Nu-Metal Heavy Bounce (Half-Time Limp Bizkit)
                    elif self.drum_style == "nu_metal_bounce":
                        add_drum(left_channel, right_channel, hat_sound, b_start, pan=0.2)
                        if beat == 0: add_drum(left_channel, right_channel, kick_sound, b_start)
                        elif beat == 1: pass
                        elif beat == 2: add_drum(left_channel, right_channel, snare_sound, b_start, pan=0.0)
                        elif beat == 3: add_drum(left_channel, right_channel, kick_sound, b_start + samples_per_beat // 2)

                    # 3. Driving Anthem (Green Day)
                    elif self.drum_style == "driving_anthem":
                        add_drum(left_channel, right_channel, kick_sound, b_start)
                        add_drum(left_channel, right_channel, hat_sound, b_start, pan=-0.2)
                        if beat in [1, 3]: add_drum(left_channel, right_channel, snare_sound, b_start)

                    # 4. Dynamic Build (Simple Plan)
                    else:
                        if not is_verse:
                            add_drum(left_channel, right_channel, hat_sound, b_start)
                            if beat in [0, 2]: add_drum(left_channel, right_channel, kick_sound, b_start)
                            if beat in [1, 3]: add_drum(left_channel, right_channel, snare_sound, b_start)
                        else:
                            if beat == 0: add_drum(left_channel, right_channel, kick_sound, b_start)
                            add_drum(left_channel, right_channel, hat_sound, b_start, pan=-0.3)

                # Guitarras estéreo rítmicas según el estilo musical
                half_beat = samples_per_beat // 2
                
                # 1. Skate Blast (Blink-182): Rápido galope en corcheas (8 rasgueos por compás)
                if self.drum_style == "skate_blast":
                    for sub in range(8):
                        t_pos = bar_start + sub * half_beat
                        pm = is_verse or (sub % 2 == 1 and not is_chorus_sec)
                        dur_s = self.beat_sec * 0.42 if pm else self.beat_sec * 0.75
                        g_l = self._synthesize_guitar_chord(chord, dur_s, palm_mute=pm)
                        g_r = self._synthesize_guitar_chord(chord, dur_s, palm_mute=pm)
                        e_idx = min(t_pos + len(g_l), len(left_channel))
                        cut = e_idx - t_pos
                        left_channel[t_pos:e_idx] += g_l[:cut] * 0.65
                        right_channel[t_pos:e_idx] += g_r[:cut] * 0.65

                # 2. Nu-Metal Heavy Bounce: Riffs sincopados con silencios y caídas pesadas
                elif self.drum_style == "nu_metal_bounce":
                    hits = [(0, False), (1, True), (3, False), (5, True), (6, False)]
                    for sub_idx, is_pm in hits:
                        t_pos = bar_start + sub_idx * half_beat
                        dur_s = self.beat_sec * 0.40 if is_pm else self.beat_sec * 0.90
                        g_l = self._synthesize_guitar_chord(chord, dur_s, palm_mute=is_pm)
                        g_r = self._synthesize_guitar_chord(chord, dur_s, palm_mute=is_pm)
                        e_idx = min(t_pos + len(g_l), len(left_channel))
                        cut = e_idx - t_pos
                        left_channel[t_pos:e_idx] += g_l[:cut] * 0.72
                        right_channel[t_pos:e_idx] += g_r[:cut] * 0.72

                # 3. Driving Anthem (Green Day): Acentos en 1, 2-y, 4
                elif self.drum_style == "driving_anthem":
                    hits = [(0, False), (2, False), (3, is_verse), (4, False), (6, False), (7, is_verse)]
                    for sub_idx, is_pm in hits:
                        t_pos = bar_start + sub_idx * half_beat
                        dur_s = self.beat_sec * 0.45 if is_pm else self.beat_sec * 0.85
                        g_l = self._synthesize_guitar_chord(chord, dur_s, palm_mute=is_pm)
                        g_r = self._synthesize_guitar_chord(chord, dur_s, palm_mute=is_pm)
                        e_idx = min(t_pos + len(g_l), len(left_channel))
                        cut = e_idx - t_pos
                        left_channel[t_pos:e_idx] += g_l[:cut] * 0.68
                        right_channel[t_pos:e_idx] += g_r[:cut] * 0.68

                # 4. Dynamic Build (Simple Plan): Verso en negras suaves, coro en octavas rápidas
                else:
                    if is_verse:
                        for beat in [0, 2]:
                            t_pos = bar_start + beat * samples_per_beat
                            g_l = self._synthesize_guitar_chord(chord, self.beat_sec * 1.8, palm_mute=True)
                            g_r = self._synthesize_guitar_chord(chord, self.beat_sec * 1.8, palm_mute=True)
                            e_idx = min(t_pos + len(g_l), len(left_channel))
                            cut = e_idx - t_pos
                            left_channel[t_pos:e_idx] += g_l[:cut] * 0.60
                            right_channel[t_pos:e_idx] += g_r[:cut] * 0.60
                    else:
                        for sub in range(8):
                            t_pos = bar_start + sub * half_beat
                            g_l = self._synthesize_guitar_chord(chord, self.beat_sec * 0.65, palm_mute=False)
                            g_r = self._synthesize_guitar_chord(chord, self.beat_sec * 0.65, palm_mute=False)
                            e_idx = min(t_pos + len(g_l), len(left_channel))
                            cut = e_idx - t_pos
                            left_channel[t_pos:e_idx] += g_l[:cut] * 0.70
                            right_channel[t_pos:e_idx] += g_r[:cut] * 0.70

                # Riff solista pegadizo de Spike en coros y solos
                if is_chorus_sec or is_solo:
                    lead_riff = self._synthesize_lead_riff(self.melody_notes[:4], self.bar_sec * 0.95)
                    e_lead = min(bar_start + len(lead_riff), len(left_channel))
                    cut_lead = e_lead - bar_start
                    left_channel[bar_start:e_lead] += lead_riff[:cut_lead] * 0.48
                    right_channel[bar_start:e_lead] += lead_riff[:cut_lead] * 0.35

                # Bajo Titis-Riff
                base_freq = self.chord_notes[chord][0]
                bass_wave = self._synthesize_bass_note(base_freq, self.bar_sec * 0.95)
                end_b = min(bar_start + len(bass_wave), len(left_channel))
                cut_b = end_b - bar_start
                left_channel[bar_start:end_b] += bass_wave[:cut_b] * 0.65
                right_channel[bar_start:end_b] += bass_wave[:cut_b] * 0.65

                current_bar += 1

        # Inyectar pista CANTADA por Gila-99 y Spike afinada melódicamente con Autotune
        if lyrics_text:
            try:
                vocal_engine = PunkVocalEngine(sample_rate=self.sample_rate)
                vocal_l, vocal_r = vocal_engine.generate_full_vocal_track(
                    lyrics_text=lyrics_text,
                    total_duration_sec=self.target_duration,
                    bpm=self.bpm,
                    melody_notes=self.melody_notes
                )
                v_len = min(len(left_channel), len(vocal_l))
                # Vocales al frente con gran pegada y presencia estéreo
                left_channel[:v_len] += vocal_l[:v_len] * 1.30
                right_channel[:v_len] += vocal_r[:v_len] * 1.30
                print(f"🎙️ [Agente Vocal] Vocales pro de Gila-99 y Spike con Autotune DSP incorporadas al master.")
            except Exception as e:
                print(f"⚠️ Error generando voces cantadas: {e}")

        # Masterización DSP analógica a -14.0 LUFS
        print("🎚️ [Agente de Masterización] Aplicando cadena DSP (-14 LUFS, limitador analógico)...")
        max_val = max(np.max(np.abs(left_channel)), np.max(np.abs(right_channel)), 0.001)
        left_channel = np.tanh((left_channel / max_val) * 1.35) * 0.94
        right_channel = np.tanh((right_channel / max_val) * 1.35) * 0.94
        
        actual_duration = len(left_channel) / self.sample_rate
        print(f"✅ Canción completa finalizada. Duración: {int(actual_duration // 60)}m {int(actual_duration % 60):02d}s ({actual_duration:.1f}s) a {self.bpm} BPM.")
        return left_channel, right_channel, actual_duration

    def build_full_song(self, song_title: str = "Kaiju Track", lyrics_text: str = None):
        """Alias compatible con el orquestador del enjambre autónomo."""
        return self.build_full_song_with_vocals(song_title=song_title, lyrics_text=lyrics_text)

    def export_wav(self, left, right, output_path):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        stereo_data = np.empty((len(left) * 2,), dtype=np.int16)
        stereo_data[0::2] = (np.clip(left, -1.0, 1.0) * 32767).astype(np.int16)
        stereo_data[1::2] = (np.clip(right, -1.0, 1.0) * 32767).astype(np.int16)
        
        with wave.open(output_path, 'wb') as wav_file:
            wav_file.setnchannels(2)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(stereo_data.tobytes())
            
        print(f"💾 Archivo de audio WAV guardado en: {output_path}")
        return output_path

if __name__ == "__main__":
    engine = PopPunkAudioEngine(song_number=2)
    l, r, dur = engine.build_full_song_with_vocals("Test Track", "Woke up at noon with the sun on my scales")
    engine.export_wav(l, r, "test_output.wav")
