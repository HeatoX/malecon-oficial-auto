"""
DIRECTOR MUSICAL Y CEREBRO DE RITMOS (Musical Director) - KAIJU PARK
Garantiza que NINGUNA canción suene igual a la anterior.
Genera variaciones de ritmos, tempos (138 a 176 BPM), afinaciones (Drop D, Drop C, E Standard),
patrones de batería (Skate-Punk, Half-Time Nu-Metal, Driving Anthem) y progresiones armónicas.
"""

import os
import sys
import random

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

# Perfiles musicales con identidades sonoras y rítmicas Pop-Punk / Skate-Punk 2000s (Green Day, Blink-182, The Offspring)
MUSICAL_PROFILES = [
    {
        "id": "skate_punk_velocity",
        "name": "Skate-Punk High Velocity (Blink-182 / Sum 41 Style)",
        "bpm": 158,
        "tuning": "Drop D",
        "feel": "Fast 4/4 skate punk blast, double-time snare, rapid palm-muted downpicking and explosive open chord chorus",
        "chords": {
            "D5": [73.42, 110.00, 146.83, 220.00],
            "A5": [110.00, 164.81, 220.00, 329.63],
            "B5": [123.47, 185.00, 246.94, 369.99],
            "G5": [98.00, 146.83, 196.00, 293.66]
        },
        "progression_verse": ["D5", "B5", "G5", "A5"],
        "progression_chorus": ["D5", "A5", "B5", "G5"],
        "progression_bridge": ["B5", "G5", "D5", "A5"],
        "melody_notes": [146.83, 164.81, 185.00, 220.00, 246.94, 293.66],
        "drum_style": "skate_blast"
    },
    {
        "id": "driving_punk_anthem",
        "name": "Driving Punk Anthem (Green Day / The Offspring Style)",
        "bpm": 164,
        "tuning": "E Standard",
        "feel": "Driving energetic punk rock pulse, aggressive powerchords, punchy ride cymbal and anthemic sing-along chorus",
        "chords": {
            "E5": [82.41, 123.47, 164.81, 246.94],
            "B5": [123.47, 185.00, 246.94, 369.99],
            "C#5": [138.59, 207.65, 277.18, 415.30],
            "A5": [110.00, 164.81, 220.00, 329.63]
        },
        "progression_verse": ["E5", "C#5", "A5", "B5"],
        "progression_chorus": ["E5", "B5", "C#5", "A5"],
        "progression_bridge": ["C#5", "A5", "E5", "B5"],
        "melody_notes": [164.81, 185.00, 207.65, 246.94, 277.18, 329.63],
        "drum_style": "driving_anthem"
    },
    {
        "id": "melodic_punk_explosion",
        "name": "Melodic Pop-Punk Anthem (Blink-182 / Simple Plan Style)",
        "bpm": 154,
        "tuning": "Drop D",
        "feel": "Tight melodic verse with driving bassline, exploding into massive stadium pop-punk chorus with soaring vocal harmonies",
        "chords": {
            "D5": [73.42, 110.00, 146.83, 220.00],
            "B5": [123.47, 185.00, 246.94, 369.99],
            "G5": [98.00, 146.83, 196.00, 293.66],
            "A5": [110.00, 164.81, 220.00, 329.63]
        },
        "progression_verse": ["B5", "G5", "D5", "A5"],
        "progression_chorus": ["D5", "A5", "B5", "G5"],
        "progression_bridge": ["G5", "A5", "B5", "A5"],
        "melody_notes": [146.83, 185.00, 220.00, 246.94, 293.66],
        "drum_style": "dynamic_build"
    },
    {
        "id": "fast_offspring_riot",
        "name": "Fast Rebellious Skate-Rock (The Offspring / Pennywise Style)",
        "bpm": 170,
        "tuning": "Drop D",
        "feel": "High-octane energetic punk, fast relentless drum gallop, furious distorted guitar riffing and gang vocal chants",
        "chords": {
            "D5": [73.42, 110.00, 146.83, 220.00],
            "F5": [87.31, 130.81, 174.61, 261.63],
            "C5": [65.41, 98.00, 130.81, 196.00],
            "G5": [98.00, 146.83, 196.00, 293.66]
        },
        "progression_verse": ["D5", "F5", "C5", "G5"],
        "progression_chorus": ["D5", "C5", "F5", "G5"],
        "progression_bridge": ["F5", "G5", "D5", "C5"],
        "melody_notes": [146.83, 174.61, 196.00, 220.00, 261.63],
        "drum_style": "fast_riot"
    }
]

class MusicalDirector:
    def __init__(self, db_path=None):
        self.db_path = db_path

    def select_unique_profile(self, song_number: int) -> dict:
        """Selecciona un perfil musical diferente garantizando variedad rítmica y tonal."""
        # Usar song_number para alternar de forma cíclica entre los 4 perfiles
        idx = (song_number - 1) % len(MUSICAL_PROFILES)
        chosen = MUSICAL_PROFILES[idx]
        print(f"🎼 [Director Musical] Seleccionado estilo para Canción #{song_number}:")
        print(f"   ▶ Estilo: {chosen['name']}")
        print(f"   ▶ Tempo: {chosen['bpm']} BPM | Afinación: {chosen['tuning']}")
        print(f"   ▶ Ritmo: {chosen['feel']}")
        return chosen

if __name__ == "__main__":
    md = MusicalDirector()
    for i in range(1, 5):
        p = md.select_unique_profile(i)
