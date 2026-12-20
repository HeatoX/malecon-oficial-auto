"""
GESTOR DE ROTACIÓN MULTI-TOKEN DE HUGGING FACE — TIEMPO REAL & CUOTA EXACTA
KAIJU PARK VIRTUAL BAND STUDIO

Permite registrar una lista de tokens de Hugging Face.
Calcula el tiempo REAL y EXACTO que le falta a cada token para desbloquearse
extrayendo los segundos restantes ("vs. XXXs left") y la cuenta regresiva
exacta ("Try again in HH:MM:SS") directamente de la API de Hugging Face ZeroGPU.
Prioriza automáticamente tokens listos para no detener la producción.
"""

import os
import sys
import re
import json
import time
import threading
import requests

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

TOKEN_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brain", "hf_tokens.json")


class HuggingFaceTokenManager:
    _instance = None
    _lock = threading.RLock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init_manager()
            return cls._instance

    def _init_manager(self):
        self.file_path = TOKEN_FILE
        self.tokens = []
        self.active_index = 0
        self.exhausted_at = {}
        self.token_meta = {}
        self._load()

    def _load(self):
        with self._lock:
            if os.path.exists(self.file_path):
                try:
                    with open(self.file_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        loaded_tokens = [t.strip() for t in data.get("tokens", []) if t.strip()]
                        if loaded_tokens:
                            self.tokens = loaded_tokens
                        self.active_index = data.get("active_index", 0)
                        self.exhausted_at = data.get("exhausted_at", {})
                        self.token_meta = data.get("token_meta", {})
                        if self.tokens and self.active_index >= len(self.tokens):
                            self.active_index = 0
                except Exception as e:
                    print(f"⚠️ Error cargando tokens (manteniendo tokens en memoria): {e}")

    def _save(self):
        with self._lock:
            os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
            tmp_path = self.file_path + ".tmp"
            try:
                with open(tmp_path, "w", encoding="utf-8") as f:
                    json.dump({
                        "tokens": self.tokens,
                        "active_index": self.active_index,
                        "token_meta": self.token_meta,
                        "exhausted_at": self.exhausted_at,
                        "description": "Pool rotativo de tokens de Hugging Face con seguimiento de cuota exacta y reseteo por token."
                    }, f, indent=2, ensure_ascii=False)
                os.replace(tmp_path, self.file_path)
            except Exception as e:
                print(f"⚠️ Error guardando tokens atómicamente: {e}")
                if os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except Exception:
                        pass

    def fetch_username(self, token: str) -> str:
        """Consulta la API de Hugging Face para obtener el usuario de la cuenta."""
        try:
            r = requests.get(
                "https://huggingface.co/api/whoami-v2",
                headers={"Authorization": f"Bearer {token}"},
                timeout=4
            )
            if r.status_code == 200:
                data = r.json()
                return data.get("name") or data.get("fullname") or "HF-User"
        except Exception:
            pass
        return ""

    def record_quota_error(self, token: str, error_msg: str = ""):
        """
        Analiza el mensaje de error de Hugging Face ZeroGPU y calcula el desbloqueo REAL:
        - 'Try again in HH:MM:SS' -> calcula el timestamp exacto de desbloqueo.
        - 'vs. XXXs left' -> guarda los segundos de GPU que le quedan al token.
        - 'runs limit' -> límite diario de runs (24h).
        """
        with self._lock:
            self._load()
            token = token.strip()
            now = time.time()
            unlock_at = now + 24 * 3600  # Default 24h
            gpu_left_s = 0

            # 1. Parsear tiempo exacto de espera (ej. "Try again in 22:50:42" o "Try again in 0:22:42")
            m_wait = re.search(r'try again in\s*(\d+):(\d+):?(\d*)', error_msg, re.IGNORECASE)
            if m_wait:
                h = int(m_wait.group(1))
                m = int(m_wait.group(2))
                s = int(m_wait.group(3)) if m_wait.group(3) else 0
                wait_sec = h * 3600 + m * 60 + s
                unlock_at = now + wait_sec

            # 2. Parsear segundos restantes de GPU (ej. "vs. 235s left")
            m_left = re.search(r'(\d+)s\s*left', error_msg, re.IGNORECASE)
            if m_left:
                gpu_left_s = int(m_left.group(1))

            # Actualizar metadatos
            meta = self.token_meta.get(token, {})
            meta["unlock_at"] = unlock_at
            meta["gpu_left_s"] = gpu_left_s
            meta["last_error"] = error_msg[:200]
            meta["last_checked"] = now
            if not meta.get("username"):
                meta["username"] = self.fetch_username(token)

            self.token_meta[token] = meta
            self.exhausted_at[token] = now
            self._save()

            masked = token[:6] + "..." + token[-4:] if len(token) > 10 else "***"
            remain_m = int((unlock_at - now) / 60)
            print(f"⏱️ [Token Manager] Token {masked} registrado con bloqueo real: desbloquea en {remain_m} min ({gpu_left_s}s GPU restantes).")

    def mark_token_exhausted(self, token: str, wait_seconds: float = None):
        """Compatibilidad hacia atrás: marca token como agotado con tiempo opcional."""
        with self._lock:
            self._load()
            token = token.strip()
            now = time.time()
            unlock_at = (now + wait_seconds) if wait_seconds is not None else (now + 24 * 3600)
            meta = self.token_meta.get(token, {})
            meta["unlock_at"] = unlock_at
            meta["last_checked"] = now
            self.token_meta[token] = meta
            self.exhausted_at[token] = now
            self._save()

    def get_token_status(self, token: str) -> dict:
        """Devuelve el estado en tiempo real de un token individual."""
        now = time.time()
        meta = self.token_meta.get(token, {})
        unlock_at = meta.get("unlock_at", 0)

        # Fallback a exhausted_at si no tiene unlock_at
        if unlock_at == 0 and token in self.exhausted_at:
            unlock_at = self.exhausted_at[token] + 24 * 3600

        remain_sec = max(0, int(unlock_at - now))
        is_ready = (remain_sec <= 0)
        status = "ready" if is_ready else "exhausted"

        gpu_left_s = 300 if is_ready else meta.get("gpu_left_s", 0)
        username = meta.get("username", "")

        return {
            "status": status,
            "is_ready": is_ready,
            "remain_sec": remain_sec,
            "gpu_left_s": gpu_left_s,
            "username": username,
            "unlock_at": unlock_at
        }

    def set_active_token(self, index: int) -> bool:
        """Permite seleccionar manualmente qué token está activo desde el panel."""
        with self._lock:
            self._load()
            if 0 <= index < len(self.tokens):
                self.active_index = index
                self._save()
                return True
            return False

    def auto_select_best_token(self) -> int:
        """Selecciona automáticamente el mejor token listo como activo."""
        with self._lock:
            self._load()
            if not self.tokens:
                return 0
            
            # Si el token actual ya está listo, mantenerlo
            current_tok = self.get_current_token()
            if current_tok and self.get_token_status(current_tok)["is_ready"]:
                return self.active_index

            # Buscar el primer token que esté listo
            for idx, tok in enumerate(self.tokens):
                st = self.get_token_status(tok)
                if st["is_ready"]:
                    self.active_index = idx
                    self._save()
                    print(f"🎯 [Token Manager] Token activo auto-seleccionado: #{idx + 1} ({tok[:6]}...{tok[-4:]} listo).")
                    return idx

            return self.active_index

    def add_token(self, token: str):
        with self._lock:
            token = token.strip()
            if token and token not in self.tokens:
                self.tokens.append(token)
                uname = self.fetch_username(token)
                self.token_meta[token] = {
                    "username": uname,
                    "unlock_at": 0,
                    "gpu_left_s": 300,
                    "last_checked": time.time(),
                    "last_error": ""
                }
                self._save()
                print(f"🔑 [Token Manager] Nuevo token registrado (@{uname}). Total disponibles: {len(self.tokens)}")
                return True
            return False

    def remove_token(self, index: int):
        with self._lock:
            if 0 <= index < len(self.tokens):
                removed = self.tokens.pop(index)
                if removed in self.exhausted_at:
                    del self.exhausted_at[removed]
                if removed in self.token_meta:
                    del self.token_meta[removed]
                if self.active_index >= len(self.tokens):
                    self.active_index = max(0, len(self.tokens) - 1)
                self._save()
                print(f"🗑️ [Token Manager] Token eliminado. Total restantes: {len(self.tokens)}")
                return True
            return False

    def get_current_token(self) -> str:
        self._load()
        if not self.tokens:
            return None
        return self.tokens[self.active_index % len(self.tokens)]

    def rotate_to_next(self) -> str:
        """Avanza al siguiente token en el pool cuando el actual agota cuota."""
        with self._lock:
            self._load()
            if not self.tokens:
                return None
            self.active_index = (self.active_index + 1) % len(self.tokens)
            self._save()
            next_tok = self.get_current_token()
            masked = next_tok[:6] + "..." + next_tok[-4:] if len(next_tok) > 10 else "***"
            print(f"🔄 [Token Manager] Cuota rotada. Activo token #{self.active_index + 1} de {len(self.tokens)} ({masked}).")
            return next_tok

    def get_token_count(self) -> int:
        self._load()
        return len(self.tokens)

    def get_prioritized_tokens(self) -> list:
        """
        Retorna la lista ordenada de tokens para YuE 2 / FLUX:
        1. Tokens LISTOS (is_ready == True), con el activo primero.
        2. Tokens en enfriamiento, ordenados por los que desbloquean más pronto.
        3. None (IP anónima / cuota directa de Hugging Face).
        """
        self._load()
        ready_tokens = []
        exhausted_tokens = []

        for idx, tok in enumerate(self.tokens):
            st = self.get_token_status(tok)
            if st["is_ready"]:
                ready_tokens.append((idx, tok, st))
            else:
                exhausted_tokens.append((idx, tok, st))

        # En ready_tokens, poner el activo primero si está listo
        ready_tokens.sort(key=lambda x: (0 if x[0] == self.active_index else 1, -x[2]["gpu_left_s"]))
        # En exhausted, ordenar por menor tiempo restante (desbloquean antes)
        exhausted_tokens.sort(key=lambda x: x[2]["remain_sec"])

        ordered = [t for _, t, _ in ready_tokens] + [t for _, t, _ in exhausted_tokens] + [None]
        return ordered

    def get_masked_list(self) -> list:
        """Genera la lista completa con tiempo real exacto para el dashboard."""
        self._load()
        res = []
        ready_count = 0

        for i, tok in enumerate(self.tokens):
            masked = tok[:6] + "..." + tok[-4:] if len(tok) > 10 else "***"
            st = self.get_token_status(tok)
            username = st.get("username") or ""
            remain_sec = st["remain_sec"]
            gpu_left_s = st["gpu_left_s"]

            if st["is_ready"]:
                ready_count += 1
                status = "ready"
                if gpu_left_s > 0 and gpu_left_s < 300:
                    unlock_text = f"✓ Listo ({gpu_left_s}s)"
                else:
                    unlock_text = "✓ Listo (300s)"
            else:
                status = "exhausted"
                hours = remain_sec // 3600
                mins = (remain_sec % 3600) // 60
                if hours > 0:
                    unlock_text = f"⏳ {hours}h {mins:02d}m"
                else:
                    unlock_text = f"⏳ {mins}m"

            res.append({
                "index": i,
                "masked": masked,
                "username": username,
                "is_active": (i == self.active_index),
                "status": status,
                "unlock_text": unlock_text,
                "remain_sec": remain_sec,
                "gpu_left_s": gpu_left_s
            })

        return res


token_manager = HuggingFaceTokenManager()
