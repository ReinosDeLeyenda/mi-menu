# render.py
import os
import sys
import datetime
import urllib.request
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle
)
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ALIGN_MAP = {"left": TA_LEFT, "center": TA_CENTER, "right": TA_RIGHT}
PREFIJO_SALSA = "SALSA PARA LAS CARNES \u2026..."

# ---------------------------------------------------------------
# Carpeta de datos del usuario (multiplataforma)
# ---------------------------------------------------------------
def _obtener_carpeta_datos():
    """Devuelve la carpeta donde guardar fuentes descargadas."""
    if sys.platform == "win32":
        base = os.environ.get("APPDATA", os.path.expanduser("~"))
    elif sys.platform == "darwin":
        base = os.path.expanduser("~/Library/Application Support")
    else:
        base = os.environ.get("XDG_DATA_HOME", os.path.expanduser("~/.local/share"))
    
    carpeta = os.path.join(base, "mi-menu", "fonts")
    os.makedirs(carpeta, exist_ok=True)
    return carpeta

# ---------------------------------------------------------------
# Descarga e instalación de fuentes (una sola vez)
# ---------------------------------------------------------------
FUENTES_FALTANTES = []

# Fuentes gratuitas de Google Fonts que se parecen a las del PDF original
FUENTES_A_DESCARGAR = {
    # nombre amigable : (nombre de archivo, URL)
    "MonotypeCorsiva": (
        "PinyonScript-Regular.ttf",
        "https://github.com/google/fonts/raw/main/ofl/pinyonscript/PinyonScript-Regular.ttf",
    ),
    "SitkaHeading": (
        "Lora-Regular.ttf",
        "https://github.com/google/fonts/raw/main/ofl/lora/Lora%5Bwght%5D.ttf",
    ),
}

def _descargar_fuente(nombre, archivo, url):
    """Descarga una fuente a la carpeta de datos si no existe."""
    carpeta = _obtener_carpeta_datos()
    destino = os.path.join(carpeta, archivo)
    if os.path.exists(destino):
        return destino
    try:
        print(f"Descargando fuente {nombre}...")
        urllib.request.urlretrieve(url, destino)
        return destino
    except Exception as e:
        print(f"[AVISO] No se pudo descargar {nombre}: {e}")
        return None

def _registrar_fuentes_sistema():
    """Registra las fuentes TTF del sistema (Windows)."""
    global FUENTES_FALTANTES
    if sys.platform != "win32":
        return
    fuentes_dir = "C:\\Windows\\Fonts"
    if not os.path.exists(fuentes_dir):
        return
    fuentes_map = {
        "Arial": "arial.ttf",
        "Arial-Bold": "arialbd.ttf",
        "Arial-Italic": "ariali.ttf",
        "Arial-BoldItalic": "arialbi.ttf",
        "Arial-Black": "ariblk.ttf",
        "TimesNewRoman": "times.ttf",
        "TimesNewRoman-Bold": "timesbd.ttf",
        "TimesNewRoman-Italic": "timesi.ttf",
        "TimesNewRoman-BoldItalic": "timesbi.ttf",
    }
    for nombre, archivo in fuentes_map.items():
        ruta = os.path.join(fuentes_dir, archivo)
        if os.path.exists(ruta):
            try:
                pdfmetrics.registerFont(TTFont(nombre, ruta))
            except Exception:
                pass
        else:
            if nombre not in FUENTES_FALTANTES:
                FUENTES_FALTANTES.append(nombre)

def _registrar_fuentes_descargadas():
    """Descarga (si hace falta) y registra las fuentes que falten del sistema."""
    for nombre, (archivo, url) in FUENTES_A_DESCARGAR.items():
        # Si ya está en el sistema, no descargamos
        try:
            pdfmetrics.getFont(nombre)
            continue
        except Exception:
            pass
        # Descargar y registrar
        ruta = _descargar_fuente(nombre, archivo, url)
        if ruta:
            try:
                pdfmetrics.registerFont(TTFont(nombre, ruta))
                # Variantes con estilos (Bold/Italic) apuntan al mismo archivo
                for variante in [f"{nombre}-Bold", f"{nombre}-Italic", f"{nombre}-BoldItalic"]:
                    try:
                        pdfmetrics.registerFont(TTFont(variante, ruta))
                    except Exception:
                        pass
            except Exception as e:
                print(f"[AVISO] No se pudo registrar {nombre}: {e}")

# Registrar fuentes al importar
_registrar_fuentes_sistema()
_registrar_fuentes_descargadas()

# ---------------------------------------------------------------
# Comprobación y fallback
# ---------------------------------------------------------------
def _comprobar_fuente(nombre):
    try:
        pdfmetrics.getFont(nombre)
        return True
    except Exception:
        return False

def _fallback(nombre):
    """Devuelve un fallback seguro si la fuente no existe."""
    if _comprobar_fuente(nombre):
        return nombre
    if "-BoldOblique" in nombre or "-BoldItalic" in nombre:
        return "Helvetica-BoldOblique"
    if "-Bold" in nombre:
        return "Helvetica-Bold"
    if "-Oblique" in nombre or "-Italic" in nombre:
        return "Helvetica-Oblique"
    return "Helvetica"

def obtener_fuentes_faltantes():
    """Devuelve la lista de fuentes que no se han podido registrar."""
    return list(FUENTES_FALTANTES)

def nombre_fuente(cfg):
    base = cfg.get("font", "Helvetica")
    bold = cfg.get("bold", False)
    ital = cfg.get("italic", False)
    if base == "Helvetica":
        if bold and ital: return "Helvetica-BoldOblique"
        if bold: return "Helvetica-Bold"
        if ital: return "Helvetica-Oblique"
        return "Helvetica"
    if base == "Times":
        if bold and ital: return "Times-BoldItalic"
        if bold: return "Times-Bold"
        if ital: return "Times-Italic"
        return "Times-Roman"
    if base == "Courier":
        if bold and ital: return "Courier-BoldOblique"
        if bold: return "Courier-Bold"
        if ital: return "Courier-Oblique"
        return "Courier"
    if base in ["Arial", "TimesNewRoman", "MonotypeCorsiva", "SitkaHeading"]:
        if bold and ital: return _fallback(f"{base}-BoldItalic")
        if bold: return _fallback(f"{base}-Bold")
        if ital: return _fallback(f"{base}-Italic")
        return _fallback(base)
    if "-" in base:
        partes = base.split("-")
        if partes[0] in ["Arial", "TimesNewRoman", "MonotypeCorsiva", "SitkaHeading"]:
            return _fallback(base)
    return "Helvetica"

def _color(hexstr, default="#000000"):
    try:
        return HexColor(hexstr or default)
    except Exception:
        return HexColor(default)

def build_style(cfg, space_before=0, space_after=2):
    nombre = nombre_fuente(cfg)
    usar_underline_tag = False
    if "Corsiva" in nombre or "Monotype" in nombre:
        usar_underline_tag = True
    return ParagraphStyle(
        name="dyn",
        fontName=nombre,
        fontSize=cfg.get("size", 11),
        alignment=ALIGN_MAP.get(cfg.get("align", "center"), TA_CENTER),
        textColor=_color(cfg.get("color", "#000000")),
        underline=bool(cfg.get("underline", False)) and not usar_underline_tag,
        spaceBefore=space_before,
        spaceAfter=space_after,
        leading=cfg.get("size", 11) * 1.25,
    )

def aplicar_underline_si_necesario(texto, cfg):
    if not cfg.get("underline", False):
        return texto
    nombre = nombre_fuente(cfg)
    if "Corsiva" in nombre or "Monotype" in nombre:
        return f"<u>{texto}</u>"
    return texto

def _fecha_auto():
    return datetime.date.today().strftime("%d/%m/%Y")

def _texto_salsa(tf, blq):
    nombre = (blq.get("salsa_nombre") or "").strip().upper()
    if not nombre:
        return ""
    return f"{PREFIJO_SALSA} {nombre}"

def _get_tf(data, textos):
    tf = data["textos_fijos"].copy()
    if textos:
        tf.update(textos)
    return tf

def _resolver_ruta_imagen(img_path):
    if not img_path:
        return None
    candidatas = [
        img_path,
        os.path.abspath(img_path),
        os.path.join(os.getcwd(), img_path),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), img_path),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png"),
        os.path.join(os.getcwd(), "logo.png"),
    ]
    if hasattr(sys, '_MEIPASS'):
        candidatas.append(os.path.join(sys._MEIPASS, img_path))
        candidatas.append(os.path.join(sys._MEIPASS, "logo.png"))
    for ruta in candidatas:
        if ruta and os.path.exists(ruta):
            return ruta
    return None

def _cargar_logo(img_path, max_width_cm=4, max_height_cm=2.5):
    ruta = _resolver_ruta_imagen(img_path)
    if not ruta:
        return None
    try:
        img = RLImage(ruta, width=max_width_cm * cm, height=max_height_cm * cm)
        img.hAlign = "CENTER"
        return img
    except Exception:
        return None

def generar_pdf(data, tipo, path, pagesize=None, landscape=False, ajustar_hoja=True, textos=None):
    from reportlab.lib.pagesizes import A4, A5, LETTER, LEGAL, landscape as rl_landscape
    if pagesize is None:
        pagesize = A4
    if landscape:
        pagesize = rl_landscape(pagesize)
    if ajustar_hoja:
        lm = rm = 1.2 * cm
        tm = bm = 0.8 * cm
    else:
        lm = rm = 1.6 * cm
        tm = 1.0 * cm
        bm = 0.8 * cm
    doc = SimpleDocTemplate(
        path, pagesize=pagesize,
        leftMargin=lm, rightMargin=rm,
        topMargin=tm, bottomMargin=bm,
    )
    op = data["opciones"]
    p = data["precios"]
    tf = _get_tf(data, textos)
    blq = data["platos"][tipo]
    s_tit = build_style(op["fuente_menu"], space_after=2)
    s_med = build_style(op["fuente_medio_menu"], space_after=8)
    s_sec = build_style(op["fuente_titulo_platos"], space_before=8, space_after=4)
    s_pl = build_style(op["fuente_platos"], space_after=1)
    s_sal = build_style(op["fuente_salsa"], space_before=10, space_after=3)
    s_bi = build_style(op["fuente_bebidas_incluidas"], space_before=4, space_after=2)
    s_be = build_style(op["fuente_bebidas_extras"], space_before=2, space_after=2)
    s_n1 = build_style(op["fuente_notas1"], space_before=2, space_after=2)
    s_fec = build_style(op["fuente_fecha"], space_before=4)
    s_n2 = build_style(op["fuente_notas2"], space_before=4)
    story = []
    logo = _cargar_logo(data.get("imagen", ""))
    if logo:
        story.append(logo)
    story.append(Paragraph(f"MENU {p['menu']} EUROS", s_tit))
    story.append(Paragraph(f"MEDIO MENU {p['medio_menu']} EUROS", s_med))
    def seccion(titulo, platos):
        titulo_render = aplicar_underline_si_necesario(titulo, op["fuente_titulo_platos"])
        story.append(Paragraph(titulo_render, s_sec))
        for pl in platos:
            story.append(Paragraph(pl.upper(), s_pl))
    seccion(tf["plato1"], blq["plato1"])
    seccion(tf["plato2"], blq["plato2"])
    seccion(tf["pescados"], blq["pescados"])
    seccion(tf["postres"], blq["postres"])
    story.append(Paragraph(_texto_salsa(tf, blq), s_sal))
    story.append(Paragraph(tf["bebidas_incluidas"], s_bi))
    story.append(Paragraph(tf["bebidas_suplemento"], s_be))
    notas1 = tf.get("notas1", "").strip()
    if notas1:
        story.append(Paragraph(notas1, s_n1))
    fecha = data.get("fecha") or _fecha_auto()
    texto_notas2 = tf.get("notas2", "").strip()
    alineacion_notas2 = s_n2.alignment
    alineacion_fecha = s_fec.alignment
    if fecha and texto_notas2 and alineacion_notas2 == 2 and alineacion_fecha == 2:
        texto_notas2 = ""
    p_notas2 = Paragraph(texto_notas2, s_n2) if texto_notas2 else Paragraph("", s_n2)
    p_fecha = Paragraph(fecha, s_fec) if fecha else Paragraph("", s_fec)
    from reportlab.platypus import Flowable
    class _PieLibre(Flowable):
        def wrap(self, availWidth, availHeight):
            self.availWidth = availWidth
            self.availHeight = availHeight
            return (availWidth, 0)
        def draw(self):
            h_notas = 0
            if texto_notas2:
                w, h = p_notas2.wrap(self.availWidth, self.availHeight)
                if alineacion_notas2 == 0: x_notas = 0
                elif alineacion_notas2 == 1: x_notas = (self.availWidth - w) / 2
                else: x_notas = self.availWidth - w
                p_notas2.drawOn(self.canv, x_notas, -h)
                h_notas = h
            if fecha:
                w, h = p_fecha.wrap(self.availWidth, self.availHeight)
                if alineacion_fecha == 0: x_fecha = 0
                elif alineacion_fecha == 1: x_fecha = (self.availWidth - w) / 2
                else: x_fecha = self.availWidth - w
                if texto_notas2 and alineacion_notas2 == alineacion_fecha:
                    p_fecha.drawOn(self.canv, x_fecha, -(h_notas + h))
                else:
                    p_fecha.drawOn(self.canv, x_fecha, -h)
    story.append(Spacer(1, 6))
    story.append(_PieLibre())
    doc.build(story)
    return path

def css_style(cfg, extra=""):
    base = cfg.get("font", "Helvetica")
    family = {
        "Helvetica": "Arial,Helvetica,sans-serif",
        "Times": "'Times New Roman',serif",
        "Courier": "'Courier New',monospace",
        "Arial": "Arial,sans-serif",
        "TimesNewRoman": "'Times New Roman',serif",
        "MonotypeCorsiva": "'Pinyon Script',cursive",
        "SitkaHeading": "Lora,serif",
    }.get(base, "Arial")
    weight = "bold" if cfg.get("bold") else "normal"
    italic = "italic" if cfg.get("italic") else "normal"
    align = cfg.get("align", "center")
    size = cfg.get("size", 11)
    color = cfg.get("color", "#000000")
    deco = "underline" if cfg.get("underline") else "none"
    return (f"font-family:{family};font-size:{size}pt;font-weight:{weight};"
            f"font-style:{italic};text-align:{align};color:{color};"
            f"text-decoration:{deco};margin:2px 0;{extra}")

def generar_html(data, tipo, path, textos=None):
    p = data["precios"]
    tf = _get_tf(data, textos)
    blq = data["platos"][tipo]
    op = data["opciones"]
    fecha = data.get("fecha") or _fecha_auto()
    salsa = _texto_salsa(tf, blq)
    notas1 = tf.get("notas1", "").strip()
    notas2 = tf.get("notas2", "").strip()
    img = data.get("imagen", "")
    img_tag = ""
    ruta_img = _resolver_ruta_imagen(img)
    if ruta_img:
        import base64
        with open(ruta_img, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        ext = os.path.splitext(ruta_img)[1].lstrip(".").replace("jpg", "jpeg")
        img_tag = (f'<img src="data:image/{ext};base64,{b64}" '
                   f'alt="logo" style="max-height:110px">')
    def bloques(items, st):
        return "".join(f'<div style="{st}">{x.upper()}</div>' for x in items)
    vino_style = css_style(op["fuente_notas2"])
    n1_html = f'<div style="{css_style(op["fuente_notas1"])}">{notas1}</div>' if notas1 else ''
    n2_html = f'<div style="{vino_style}">{notas2}</div>' if notas2 else ''
    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>Menu del dia</title>
<style>
html,body{{margin:0;padding:0;background:#f0f0f0}}
.page{{width:210mm;min-height:297mm;margin:0 auto;background:white;
padding:12mm 12mm;box-sizing:border-box;display:flex;flex-direction:column;
font-family:Arial,Helvetica,sans-serif;color:#111;border:1px solid #999}}
.logo{{text-align:center;margin-bottom:4px}}
.spacer{{flex:1}}
.pie{{display:flex;justify-content:space-between;align-items:flex-end}}
</style></head><body><div class="page">
<div class="logo">{img_tag}</div>
<div style="{css_style(op['fuente_menu'])}">MENU {p['menu']} EUROS</div>
<div style="{css_style(op['fuente_medio_menu'])}">MEDIO MENU {p['medio_menu']} EUROS</div>
<div style="{css_style(op['fuente_titulo_platos'], 'margin-top:10px')}">{tf['plato1']}</div>
{bloques(blq['plato1'], css_style(op['fuente_platos']))}
<div style="{css_style(op['fuente_titulo_platos'], 'margin-top:10px')}">{tf['plato2']}</div>
{bloques(blq['plato2'], css_style(op['fuente_platos']))}
<div style="{css_style(op['fuente_titulo_platos'], 'margin-top:10px')}">{tf['pescados']}</div>
{bloques(blq['pescados'], css_style(op['fuente_platos']))}
<div style="{css_style(op['fuente_titulo_platos'], 'margin-top:10px')}">{tf['postres']}</div>
{bloques(blq['postres'], css_style(op['fuente_platos']))}
<div style="{css_style(op['fuente_salsa'], 'margin-top:12px')}">{salsa}</div>
<div style="{css_style(op['fuente_bebidas_incluidas'])}">{tf['bebidas_incluidas']}</div>
<div style="{css_style(op['fuente_bebidas_extras'])}">{tf['bebidas_suplemento']}</div>
{n1_html}
<div class="spacer"></div>
<div class="pie">
  {n2_html}
  <div style="{css_style(op['fuente_fecha'])}">{fecha}</div>
</div>
</div></body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path

def generar_md(data, tipo, path, textos=None):
    p = data["precios"]
    tf = _get_tf(data, textos)
    blq = data["platos"][tipo]
    fecha = data.get("fecha") or _fecha_auto()
    salsa = _texto_salsa(tf, blq)
    notas1 = tf.get("notas1", "").strip()
    notas2 = tf.get("notas2", "").strip()
    lines = [f"# MENU {p['menu']} EUROS",
             f"## MEDIO MENU {p['medio_menu']} EUROS", ""]
    for sec in ["plato1", "plato2", "pescados", "postres"]:
        lines.append(f"### {tf[sec]}")
        lines += [f"- {x.upper()}" for x in blq[sec]]
        lines.append("")
    if salsa:
        lines.append(f"**{salsa}**")
        lines.append("")
    lines += [tf["bebidas_incluidas"], "", tf["bebidas_suplemento"], ""]
    if notas1:
        lines.append(notas1)
        lines.append("")
    lines.append("")
    if notas2:
        lines.append(notas2)
    lines.append(f"*{fecha}*")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path