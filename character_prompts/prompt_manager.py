"""
GESTOR CANÓNICO DE PROMPTS DE PERSONAJES — KAIJU PARK
Mantiene los prompts base oficiales 100% INTACTOS e inalterables.
Solo permite añadir la actividad o situación que los personajes están realizando.
"""

import os
import sys

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

PROMPTS_DIR = os.path.dirname(os.path.abspath(__file__))

def get_base_prompt(character: str) -> str:
    """
    Retorna el prompt base oficial inalterable de un personaje o de la banda.
    character: 'gila_99', 'spike', 'titis_riff', 'quad_k', 'banda_completa'
    """
    char_folder = character.lower().strip()
    file_path = os.path.join(PROMPTS_DIR, char_folder, "prompt_base.txt")
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"No existe el archivo de prompt canónico en: {file_path}")
    
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read().strip()

def build_scene_prompt(character: str, activity_text: str = "") -> str:
    """
    Construye el prompt final combinando el prompt base canónico SIN MODIFICAR
    y añadiendo únicamente la actividad o acción extra que están realizando.
    """
    base = get_base_prompt(character)
    if not activity_text or not activity_text.strip():
        return base
    
    clean_activity = activity_text.strip()
    return f"{base} In this scene: {clean_activity}"

if __name__ == "__main__":
    for c in ["gila_99", "spike", "titis_riff", "quad_k", "banda_completa"]:
        p = get_base_prompt(c)
        print(f"✅ {c}: {len(p)} caracteres cargados con éxito.")
