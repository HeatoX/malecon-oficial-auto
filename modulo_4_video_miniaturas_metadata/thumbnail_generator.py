"""
GENERADOR DE PORTADAS DE ÁLBUM ESTILO CD — KAIJU PARK
Crea portadas profesionales únicas por canción (1280x720 para YouTube, 1400x1400 para CD).
Solo muestra: nombre de la banda + nombre de la canción + arte generado.
Estilo inspirado en portadas icónicas de Green Day, Blink-182, Sum 41.
"""

import os
import sys
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass


# ─────────────────────────────────────────────────────────────────
# CATÁLOGO DE TEMAS VISUALES POR CANCIÓN
# Cada canción tiene una paleta de colores y estilo únicos.
# ─────────────────────────────────────────────────────────────────
COVER_THEMES = {
    "Atomic Skateboard": {
        "bg_gradient": [(30, 40, 10), (60, 80, 15)],
        "accent": (120, 255, 50),       # verde radioactivo
        "title_color": (255, 255, 255),
        "band_color": (120, 255, 50),
        "vignette_strength": 0.7,
    },
    "Rooftop Static": {
        "bg_gradient": [(15, 10, 40), (40, 15, 60)],
        "accent": (100, 180, 255),       # azul eléctrico
        "title_color": (255, 255, 255),
        "band_color": (100, 180, 255),
        "vignette_strength": 0.65,
    },
    "Suburban Kaiju Anthem": {
        "bg_gradient": [(45, 10, 10), (80, 20, 20)],
        "accent": (255, 80, 60),         # rojo punk
        "title_color": (255, 255, 255),
        "band_color": (255, 80, 60),
        "vignette_strength": 0.7,
    },
    "Pacific Rim Riot": {
        "bg_gradient": [(10, 25, 45), (15, 45, 75)],
        "accent": (0, 200, 220),         # cyan oceánico
        "title_color": (255, 255, 255),
        "band_color": (0, 200, 220),
        "vignette_strength": 0.6,
    },
    "Never Grow Cold": {
        "bg_gradient": [(10, 10, 30), (25, 25, 60)],
        "accent": (180, 140, 255),       # púrpura nostálgico
        "title_color": (255, 255, 255),
        "band_color": (180, 140, 255),
        "vignette_strength": 0.7,
    },
    "Drop D Revolution": {
        "bg_gradient": [(40, 20, 5), (70, 35, 10)],
        "accent": (255, 170, 30),        # naranja fuego
        "title_color": (255, 255, 255),
        "band_color": (255, 170, 30),
        "vignette_strength": 0.65,
    },
    "Radioactive Youth": {
        "bg_gradient": [(20, 35, 10), (40, 60, 15)],
        "accent": (200, 255, 50),        # verde tóxico brillante
        "title_color": (255, 255, 255),
        "band_color": (200, 255, 50),
        "vignette_strength": 0.7,
    },
}

# Tema por defecto para canciones no catalogadas
DEFAULT_THEME = {
    "bg_gradient": [(20, 20, 30), (40, 40, 55)],
    "accent": (255, 220, 50),
    "title_color": (255, 255, 255),
    "band_color": (255, 220, 50),
    "vignette_strength": 0.65,
}


class ThumbnailGenerator:
    """Genera portadas de álbum profesionales estilo CD para Kaiju Park."""

    # Tipografías preferidas en orden de prioridad (Windows)
    BAND_FONTS = ["impact.ttf", "ROCKEB.TTF", "GOTHICB.TTF", "arialbd.ttf"]
    TITLE_FONTS = ["ROCKEB.TTF", "impact.ttf", "GOTHICB.TTF", "arialbd.ttf"]

    def __init__(self, cover_image_path: str = None):
        """
        Args:
            cover_image_path: Ruta a la imagen artística generada por IA.
                              Si es None, se usará un gradiente como fondo.
        """
        self.cover_image_path = cover_image_path

    # ─────────────── UTILIDADES INTERNAS ───────────────

    @staticmethod
    def _find_font(preferred_list: list, size: int) -> ImageFont.FreeTypeFont:
        """Busca la mejor fuente disponible en el sistema."""
        font_dirs = [
            r"C:\Windows\Fonts",
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts"),
        ]
        for name in preferred_list:
            for d in font_dirs:
                path = os.path.join(d, name)
                if os.path.exists(path):
                    return ImageFont.truetype(path, size)
        # Fallback: fuente por defecto de PIL
        return ImageFont.load_default()

    @staticmethod
    def _draw_text_with_shadow(draw, position, text, font, fill, shadow_color=(0, 0, 0),
                               shadow_offset=3, shadow_blur=0):
        """Dibuja texto con sombra para dar profundidad."""
        sx, sy = position[0] + shadow_offset, position[1] + shadow_offset
        # Sombra
        draw.text((sx, sy), text, font=font, fill=shadow_color)
        # Texto principal
        draw.text(position, text, font=font, fill=fill)

    @staticmethod
    def _apply_vignette(img: Image.Image, strength: float = 0.65) -> Image.Image:
        """Aplica una viñeta oscura en los bordes para focalizar la atención."""
        w, h = img.size
        vignette = Image.new("L", (w, h), 255)
        draw = ImageDraw.Draw(vignette)

        # Gradiente radial usando elipses concéntricas
        max_radius = int(math.sqrt(w * w + h * h) / 2)
        cx, cy = w // 2, h // 2
        for i in range(max_radius, 0, -2):
            ratio = i / max_radius
            # Más oscuro en los bordes, más claro en el centro
            brightness = int(255 * (1.0 - strength * (1.0 - ratio * ratio)))
            brightness = max(0, min(255, brightness))
            draw.ellipse(
                [cx - i, cy - i, cx + i, cy + i],
                fill=brightness
            )

        # Aplicar como máscara de luminosidad
        r, g, b = img.split()
        r = Image.composite(r, Image.new("L", img.size, 0), vignette)
        g = Image.composite(g, Image.new("L", img.size, 0), vignette)
        b = Image.composite(b, Image.new("L", img.size, 0), vignette)
        return Image.merge("RGB", (r, g, b))

    @staticmethod
    def _fit_text_size(draw, text, font_list, max_width, max_size, min_size=20):
        """Encuentra el tamaño máximo de fuente que cabe en max_width."""
        for size in range(max_size, min_size - 1, -2):
            font = ThumbnailGenerator._find_font(font_list, size)
            bbox = draw.textbbox((0, 0), text, font=font)
            tw = bbox[2] - bbox[0]
            if tw <= max_width:
                return font, tw
        return ThumbnailGenerator._find_font(font_list, min_size), max_width

    def _get_theme(self, title: str, band_name: str = "KAIJU PARK") -> dict:
        """Obtiene el tema visual para una canción."""
        import unicodedata
        bn = unicodedata.normalize('NFKD', str(band_name or '')).encode('ASCII', 'ignore').decode('utf-8').lower()
        if "malec" in bn:
            return {
                "bg_gradient": [(30, 20, 15), (60, 35, 20)],
                "accent": (255, 190, 70),       # Oro cálido atardecer
                "title_color": (255, 255, 255),
                "band_color": (255, 215, 80),   # Sol dorado
                "vignette_strength": 0.50,
            }
        return COVER_THEMES.get(title, DEFAULT_THEME)

    # ─────────────── GENERADOR PRINCIPAL ───────────────

    def _render_malecon_editorial_cover(self, title: str, output_path: str, size: tuple, art_path: str):
        """
        Renderiza portadas de álbum (1400x1400) y miniaturas YouTube (1280x720) de nivel editorial
        para MALECÓN: estética digna, limpia y sofisticada (estilo Sony Music Latin / Acoustic Sessions),
        tipografía serif clásica (Constantia / Georgia) + sans geométrica espaciada (Century Gothic),
        marco fino en oro champaña y sombras Gaussianas suaves.
        """
        target_w, target_h = size
        is_widescreen = (target_w > target_h)

        # Si es miniatura 16:9 y existe cover_art_16_9.jpg en la misma carpeta, usarla para no recortar
        if is_widescreen and art_path:
            wide_candidate = os.path.join(os.path.dirname(art_path), "cover_art_16_9.jpg")
            if os.path.exists(wide_candidate):
                art_path = wide_candidate

        if art_path and os.path.exists(art_path):
            img = Image.open(art_path).convert("RGB")
            iw, ih = img.size
            target_ratio = target_w / target_h
            img_ratio = iw / ih
            if img_ratio > target_ratio:
                new_w = int(ih * target_ratio)
                left = (iw - new_w) // 2
                img = img.crop((left, 0, left + new_w, ih))
            elif img_ratio < target_ratio:
                new_h = int(iw / target_ratio)
                top = (ih - new_h) // 2
                img = img.crop((0, top, iw, top + new_h))
            img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        else:
            img = Image.new("RGB", (target_w, target_h), (28, 20, 15))

        # Sutil realce de color y contraste cinematográfico cálido
        img = ImageEnhance.Color(img).enhance(1.08)
        img = ImageEnhance.Contrast(img).enhance(1.08)
        img = self._apply_vignette(img, 0.38)

        # Gradiente cálido oscuro suave en la franja inferior (y ligero velo superior para contraste del sello)
        overlay = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
        ov_draw = ImageDraw.Draw(overlay)

        top_grad_end = int(target_h * 0.18)
        for y in range(0, top_grad_end):
            ratio = 1.0 - (y / top_grad_end)
            alpha = int(110 * (ratio ** 1.6))
            ov_draw.line([(0, y), (target_w, y)], fill=(12, 8, 5, alpha))

        bot_grad_start = int(target_h * 0.48)
        for y in range(bot_grad_start, target_h):
            ratio = (y - bot_grad_start) / (target_h - bot_grad_start)
            alpha = int(235 * (ratio ** 1.7))
            ov_draw.line([(0, y), (target_w, y)], fill=(14, 9, 5, alpha))

        # Marco editorial interior en oro champaña sutil
        pad = int(min(target_w, target_h) * 0.038)
        ov_draw.rectangle(
            [pad, pad, target_w - pad, target_h - pad],
            outline=(245, 215, 155, 115),
            width=2
        )
        ov_draw.rectangle(
            [pad + 6, pad + 6, target_w - pad - 6, target_h - pad - 6],
            outline=(245, 215, 155, 45),
            width=1
        )

        base_rgba = Image.alpha_composite(img.convert("RGBA"), overlay)

        # Preparar capas para sombra Gaussiana suave y texto nítido
        shadow_layer = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
        sh_draw = ImageDraw.Draw(shadow_layer)
        txt_layer = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
        tx_draw = ImageDraw.Draw(txt_layer)

        editorial_band_fonts = ["CENTURY.TTF", "bahnschrift.ttf", "segoeuib.ttf", "arialbd.ttf"]
        editorial_title_fonts = ["constanb.ttf", "georgiab.ttf", "cambriab.ttf", "timesbd.ttf"]
        editorial_sub_fonts = ["CENTURY.TTF", "segoeuisl.ttf", "corbel.ttf", "arial.ttf"]

        max_text_w = target_w - (pad * 3)
        center_x = target_w // 2

        # 1. Encabezado espaciado: "M A L E C Ó N"
        tracked_band = "   ".join(list("MALECÓN"))
        band_font_size = int(target_h * (0.042 if is_widescreen else 0.036))
        band_font = self._find_font(editorial_band_fonts, band_font_size)
        b_bbox = tx_draw.textbbox((0, 0), tracked_band, font=band_font)
        b_tw, b_th = b_bbox[2] - b_bbox[0], b_bbox[3] - b_bbox[1]

        # 2. Título de la canción en Serif Editorial Clásico (Formato Título Elegante)
        clean_title = title.strip()
        title_max_size = int(target_h * (0.105 if is_widescreen else 0.078))
        title_font, t_tw = self._fit_text_size(
            tx_draw, clean_title, editorial_title_fonts, max_text_w,
            max_size=title_max_size, min_size=28
        )
        t_bbox = tx_draw.textbbox((0, 0), clean_title, font=title_font)
        t_th = t_bbox[3] - t_bbox[1]

        # 3. Subtítulo editorial inferior
        sub_text = "S E S I Ó N   A C Ú S T I C A   •   A U D I O   O F I C I A L"
        sub_font = self._find_font(editorial_sub_fonts, int(target_h * (0.022 if is_widescreen else 0.018)))
        s_bbox = tx_draw.textbbox((0, 0), sub_text, font=sub_font)
        s_tw, s_th = s_bbox[2] - s_bbox[0], s_bbox[3] - s_bbox[1]

        # Posicionamiento armónico en el tercio inferior
        bottom_margin = pad + int(target_h * 0.048)
        sub_y = target_h - bottom_margin - s_th
        title_y = sub_y - int(target_h * 0.032) - t_th
        band_y = title_y - int(target_h * 0.030) - b_th

        band_x = center_x - (b_tw // 2)
        title_x = center_x - (t_tw // 2)
        sub_x = center_x - (s_tw // 2)

        # Líneas ornamentales finas a los lados de M A L E C Ó N
        line_y = band_y + (b_th // 2) + 2
        orn_w = int(target_w * 0.065)
        gap = int(target_w * 0.022)
        gold_line_col = (242, 206, 138, 190)
        tx_draw.line([(band_x - gap - orn_w, line_y), (band_x - gap, line_y)], fill=gold_line_col, width=2)
        tx_draw.line([(band_x + b_tw + gap, line_y), (band_x + b_tw + gap + orn_w, line_y)], fill=gold_line_col, width=2)

        # Pequeño rombo central bajo el título
        diamond_y = title_y + t_th + int(target_h * 0.017)
        r_d = 4
        tx_draw.polygon(
            [(center_x, diamond_y - r_d), (center_x + r_d, diamond_y),
             (center_x, diamond_y + r_d), (center_x - r_d, diamond_y)],
            fill=(242, 206, 138, 210)
        )

        # Dibujar sombras suaves en shadow_layer
        for dx, dy in [(0, 4), (0, 2), (2, 4)]:
            sh_draw.text((band_x + dx, band_y + dy), tracked_band, font=band_font, fill=(0, 0, 0, 210))
            sh_draw.text((title_x + dx, title_y + dy), clean_title, font=title_font, fill=(0, 0, 0, 230))
            sh_draw.text((sub_x + dx, sub_y + dy), sub_text, font=sub_font, fill=(0, 0, 0, 190))

        shadow_blurred = shadow_layer.filter(ImageFilter.GaussianBlur(radius=6))

        # Dibujar textos principales nítidos
        tx_draw.text((band_x, band_y), tracked_band, font=band_font, fill=(246, 212, 142, 255))
        tx_draw.text((title_x, title_y), clean_title, font=title_font, fill=(255, 252, 245, 255))
        tx_draw.text((sub_x, sub_y), sub_text, font=sub_font, fill=(220, 195, 150, 225))

        final_rgba = Image.alpha_composite(base_rgba, shadow_blurred)
        final_rgba = Image.alpha_composite(final_rgba, txt_layer)
        final_rgb = final_rgba.convert("RGB")

        final_rgb.save(output_path, "JPEG", quality=96, subsampling=0)
        print(f"🎨 Portada editorial de Malecón guardada: {output_path}")
        return output_path

    def generate_album_cover(self, title: str, output_path: str,
                             size: tuple = (1280, 720),
                             cover_image_override: str = None,
                             band_name: str = "KAIJU PARK"):
        """
        Genera una portada de álbum profesional estilo CD.
        """
        target_w, target_h = size
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        art_path = cover_image_override or self.cover_image_path

        import unicodedata
        bn_norm = unicodedata.normalize('NFKD', str(band_name or '')).encode('ASCII', 'ignore').decode('utf-8').lower()
        if "malec" in bn_norm:
            return self._render_malecon_editorial_cover(title, output_path, size, art_path)

        theme = self._get_theme(title, band_name)
        if art_path and os.path.exists(art_path):
            img = Image.open(art_path).convert("RGB")
            # Crop inteligente al centro para mantener aspecto
            iw, ih = img.size
            target_ratio = target_w / target_h
            img_ratio = iw / ih
            if img_ratio > target_ratio:
                # Imagen más ancha — recortar lados
                new_w = int(ih * target_ratio)
                left = (iw - new_w) // 2
                img = img.crop((left, 0, left + new_w, ih))
            elif img_ratio < target_ratio:
                # Imagen más alta — recortar arriba/abajo
                new_h = int(iw / target_ratio)
                top = (ih - new_h) // 2
                img = img.crop((0, top, iw, top + new_h))
            img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        else:
            # Gradiente de respaldo si no hay imagen
            c1, c2 = theme["bg_gradient"]
            img = Image.new("RGB", (target_w, target_h))
            pixels = img.load()
            for y in range(target_h):
                ratio = y / target_h
                r = int(c1[0] + (c2[0] - c1[0]) * ratio)
                g = int(c1[1] + (c2[1] - c1[1]) * ratio)
                b = int(c1[2] + (c2[2] - c1[2]) * ratio)
                for x in range(target_w):
                    pixels[x, y] = (r, g, b)

        # ── 2. VIÑETA OSCURA EN BORDES ──
        img = self._apply_vignette(img, theme["vignette_strength"])

        # ── 3. AUMENTAR CONTRASTE LIGERAMENTE ──
        img = ImageEnhance.Contrast(img).enhance(1.15)

        # ── 4. OVERLAY OSCURO EN LA PARTE INFERIOR PARA TEXTO ──
        overlay = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
        ov_draw = ImageDraw.Draw(overlay)

        # Gradiente vertical de transparente a semi-opaco en el tercio inferior
        gradient_start = int(target_h * 0.40)
        for y in range(gradient_start, target_h):
            ratio = (y - gradient_start) / (target_h - gradient_start)
            alpha = int(220 * ratio * ratio)  # Curva cuadrática para suavidad
            ov_draw.line([(0, y), (target_w, y)], fill=(0, 0, 0, alpha))

        img = img.convert("RGBA")
        img = Image.alpha_composite(img, overlay)
        img = img.convert("RGB")

        # ── 5. TIPOGRAFÍA: SOLO BANDA + CANCIÓN ──
        draw = ImageDraw.Draw(img)
        margin = int(target_w * 0.06)
        max_text_w = target_w - margin * 2

        # Nombre de la banda
        band_text = (band_name or "KAIJU PARK").upper()
        band_font, band_tw = self._fit_text_size(
            draw, band_text, self.BAND_FONTS, max_text_w,
            max_size=int(target_h * 0.10), min_size=28
        )
        band_bbox = draw.textbbox((0, 0), band_text, font=band_font)
        band_th = band_bbox[3] - band_bbox[1]

        # Título de la canción
        song_text = title.upper()
        title_font, title_tw = self._fit_text_size(
            draw, song_text, self.TITLE_FONTS, max_text_w,
            max_size=int(target_h * 0.085), min_size=22
        )
        title_bbox = draw.textbbox((0, 0), song_text, font=title_font)
        title_th = title_bbox[3] - title_bbox[1]

        # Posicionar en la parte inferior con margen generoso
        spacing = int(target_h * 0.02)
        total_text_h = band_th + spacing + title_th
        text_bottom_margin = int(target_h * 0.12)
        band_y = target_h - text_bottom_margin - total_text_h
        title_y = band_y + band_th + spacing

        # Centrar horizontalmente
        band_x = (target_w - band_tw) // 2
        title_x = (target_w - title_tw) // 2

        # Dibujar con sombra
        self._draw_text_with_shadow(
            draw, (band_x, band_y), band_text, band_font,
            fill=theme["band_color"], shadow_offset=4
        )
        self._draw_text_with_shadow(
            draw, (title_x, title_y), song_text, title_font,
            fill=theme["title_color"], shadow_offset=3
        )

        # ── 6. LÍNEA DE ACENTO BAJO EL NOMBRE DE LA BANDA ──
        accent = theme["accent"]
        line_y = band_y + band_th + spacing // 3
        line_half_w = min(band_tw, title_tw) // 2 + 20
        center_x = target_w // 2
        draw.line(
            [(center_x - line_half_w, line_y), (center_x + line_half_w, line_y)],
            fill=(*accent, 180) if len(accent) == 3 else accent,
            width=3
        )

        # ── 7. GUARDAR ──
        img.save(output_path, "JPEG", quality=95)
        print(f"🎨 Portada de album guardada: {output_path}")
        return output_path

    # ─────────────── ATAJOS DE COMPATIBILIDAD ───────────────

    def generate_youtube_thumbnail(self, title: str, output_path: str, **kwargs):
        """Atajo compatible con la API anterior. Genera portada 1280x720."""
        cover_override = kwargs.get("cover_image_override", None)
        band_name = kwargs.get("band_name", "KAIJU PARK")
        return self.generate_album_cover(title, output_path, size=(1280, 720),
                                         cover_image_override=cover_override,
                                         band_name=band_name)

    def generate_cd_cover(self, title: str, output_path: str, **kwargs):
        """Genera portada cuadrada 1400x1400 para CD/streaming."""
        cover_override = kwargs.get("cover_image_override", None)
        band_name = kwargs.get("band_name", "KAIJU PARK")
        return self.generate_album_cover(title, output_path, size=(1400, 1400),
                                         cover_image_override=cover_override,
                                         band_name=band_name)


if __name__ == "__main__":
    CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
    ROOT_DIR = os.path.dirname(CURRENT_DIR)
    cover = os.path.join(ROOT_DIR, "assets", "cover_art.jpg")
    tg = ThumbnailGenerator(cover)
    out = os.path.join(ROOT_DIR, "output", "test_album_cover.jpg")
    tg.generate_youtube_thumbnail("Atomic Skateboard", out)
