"""Portadas para videos cortos: muestra las escenas, dibuja portadas por capas y revisa si se entienden en pequeño.

  portada.py revisar                                dice si falta algo por instalar (no instala nada)
  portada.py escenas <video> [--salida CARPETA]     hoja con escenas del video, para escoger
  portada.py escena  <video|foto> [segundo] [--salida CARPETA]   una escena grande con cuadrícula, para ubicar las capas
  portada.py armar   <portadas.json>                dibuja las portadas, la prueba en pequeño y los avisos
  portada.py poner   <video> <portada.jpg> [--salida ARCHIVO]    copia del video con la portada al comienzo

Trabaja en tu computador: no usa internet, no cambia el video original y no reemplaza copias del video.
Necesita Pillow y ffmpeg. El formato de portadas.json está en referencias/capas.md.
"""
import json, math, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

APARTE = Path.home() / ".creador-de-portadas"    # entorno propio, por si no se quiere tocar el Python del equipo
PY_APARTE = APARTE / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
try:
    from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps, ImageStat
    Image.MAX_IMAGE_PIXELS = 60_000_000
except ImportError:
    Image = None
    if PY_APARTE.exists() and not os.environ.get("PORTADAS_APARTE"):
        sys.exit(subprocess.run([str(PY_APARTE), *sys.argv], env={**os.environ, "PORTADAS_APARTE": "1"}).returncode)

FORMATOS = {"vertical": (1080, 1920), "horizontal": (1280, 720)}
FUENTES = {"anton": "Anton-400.woff2", "lilita": "LilitaOne-400.woff2", "archivo": "ArchivoBlack-400.woff2", "serif": "DMSerifDisplay-400.woff2"}
INICIO = 0.3      # segundos que dura la portada al comienzo del video
CHICO = 200       # ancho en píxeles con que se ve una portada en el perfil
LETRA_MIN = 11    # alto mínimo de una mayúscula a ese tamaño
LETRA_APOYO = 8   # la línea de contexto puede ser menor: se lee al abrir el video
MAX_CAPAS, MAX_OPCIONES, MAX_JSON = 40, 8, 1_000_000
MARCA = b"creador-de-portadas"    # va dentro de cada imagen hecha aquí, para no reemplazar las de la persona
# Solo videos de verdad: una lista de reproducción disfrazada de .mp4 podría hacer que ffmpeg abra otros archivos o internet
SOLO_VIDEO = ["-protocol_whitelist", "file", "-format_whitelist", "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi,mpegts,mpeg,flv,asf"]


class Falla(Exception):
    pass


def num(v, nombre, lo, hi, omision=None):
    """Número dentro de un rango; así un dato raro no dibuja disparates ni congela el equipo."""
    if v is None:
        v = omision
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise Falla(f"«{nombre}» debe ser un número.")
    return min(hi, max(lo, float(v)))


def color(c, nombre="color"):
    try:
        return ImageColor.getrgb(str(c))[:3]
    except ValueError:
        raise Falla(f"«{nombre}»: no conozco el color {str(c)[:30]!r}. Usa algo como #FFD400.")


def zona_de(z, nombre="zona"):
    if not isinstance(z, list) or len(z) != 4:
        raise Falla(f"«{nombre}» son cuatro números de 0 a 1: izquierda, arriba, derecha, abajo.")
    x0, y0, x1, y1 = (num(v, nombre, 0, 1) for v in z)
    if x1 - x0 < 0.02 or y1 - y0 < 0.02:
        raise Falla(f"«{nombre}» quedó vacía: la derecha va después de la izquierda y abajo después de arriba.")
    return x0, y0, x1, y1


# ---------- video ----------
def ffmpeg():
    f = shutil.which("ffmpeg")
    if f and Path(f).resolve().parent != Path.cwd().resolve():   # Windows busca primero en la carpeta abierta: ahí no se confía
        return f
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def abre(f):
    try:
        return bool(ImageFont.truetype(str(f), 40))
    except OSError:
        return False


def cmd_revisar():
    falta = [n for n, ok in (("Pillow (dibuja las portadas)", Image), ("ffmpeg (lee el video)", ffmpeg())) if not ok]
    if not falta:
        malas = [n for n, f in FUENTES.items() if not abre(Path(__file__).resolve().parent.parent / "fuentes" / f)]
        return print("Todo listo." if not malas else f"Funciona, pero este Python no abre las letras incluidas ({', '.join(malas)}). "
                     "Usa en «fuente» la ruta de una letra gruesa .ttf del equipo, o instala Pillow en su versión más nueva.")
    print("Falta: " + " y ".join(falta) + ".")
    print("Se instala en una carpeta aparte, sin tocar lo demás del equipo (unos 50 MB):")
    print(f'  "{sys.executable}" -m venv "{APARTE}"')
    print(f'  "{PY_APARTE}" -m pip install pillow imageio-ffmpeg')
    print(f"Para quitarlo después, basta con borrar la carpeta {APARTE}")
    sys.exit(1)


def correr(*args):
    r = subprocess.run([ffmpeg(), "-hide_banner", "-nostdin", *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
    if r.returncode:
        raise Falla("No pude leer o crear el video:\n" + "\n".join(r.stderr.strip().splitlines()[-4:]))
    return r


def local(f):
    """Ruta absoluta: así un nombre que empiece por «-» o parezca una dirección de internet se trata como archivo."""
    return Path(f).expanduser().resolve()


def sondear(v):
    v = local(v)
    if not v.is_file():
        raise Falla(f"No encuentro el video: {v}")
    t = subprocess.run([ffmpeg(), "-hide_banner", "-nostdin", *SOLO_VIDEO, "-i", str(v)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60).stderr
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t)
    linea = next((x for x in t.splitlines() if "Video:" in x and "attached pic" not in x), "")
    if not d or not linea:
        raise Falla(f"Este archivo no parece un video: {v}")
    fps = re.search(r"([\d.]+) fps", linea)
    return {"dur": int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]), "fps": float(fps[1]) if fps else 30.0,
            "audio": "Audio:" in t, "hdr": bool(re.search(r"arib-std-b67|smpte2084", linea))}


def a_color_normal(info):
    """Los celulares nuevos graban en HDR; sin esto, la portada sale lavada."""
    if not info["hdr"]:
        return ""
    if " zscale " not in correr("-filters").stdout:
        print("Aviso: el video es HDR y este ffmpeg no lo convierte; los colores pueden salir apagados.", file=sys.stderr)
        return ""
    return "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.6:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"


def cuadro(v, info, seg):
    seg = min(max(0.0, float(seg)), max(0.0, info["dur"] - 0.15))
    with tempfile.TemporaryDirectory() as tmp:
        sal = Path(tmp) / "c.png"
        correr("-y", "-loglevel", "error", "-ss", f"{seg:.3f}", *SOLO_VIDEO, "-i", local(v), "-frames:v", "1", "-vf", a_color_normal(info) + "format=rgb24", sal)
        if not sal.exists():
            raise Falla(f"No pude sacar la escena del segundo {seg:.1f}")
        return Image.open(sal).convert("RGB")


def foto(f):
    f = local(f)
    if not f.is_file():
        raise Falla(f"No encuentro la imagen: {f}")
    try:
        return ImageOps.exif_transpose(Image.open(f)).convert("RGBA")
    except (OSError, ValueError, Image.DecompressionBombError) as e:
        raise Falla(f"No pude abrir la imagen {f.name}: {e}")


def guardar(img, f, calidad):
    """Guarda la imagen. Solo reemplaza las que hizo este programa."""
    f = Path(f)
    if f.is_symlink() or f.exists():
        try:
            with Image.open(f) as vieja:
                propia = vieja.info.get("comment") == MARCA
        except (OSError, ValueError):
            propia = False
        if f.is_symlink() or not propia:
            raise Falla(f"Ya existe {f.name} y no la hizo este programa. Cambia «nombre» o usa otra carpeta.")
    img.save(f, quality=calidad, comment=MARCA)


def nitidez(img):
    g = img.convert("L"); g.thumbnail((480, 480))
    return round(ImageStat.Stat(g.filter(ImageFilter.FIND_EDGES).crop((2, 2, g.width - 2, g.height - 2))).var[0], 1)


def cmd_escenas(video, salida=None):
    v = Path(video); info = sondear(v)
    dest = Path(salida) if salida else Path("portadas") / v.stem
    dest.mkdir(parents=True, exist_ok=True)
    total = min(32, max(1, int(info["dur"] / 0.5)))
    segs = [round(info["dur"] * (i + 0.5) / total, 2) for i in range(total)]
    escenas, cols, cw = [], 8, 200
    for s in segs:
        img = cuadro(v, info, s); ancho, alto = img.size
        escenas.append((s, nitidez(img), img.resize((cw, max(1, int(cw * alto / ancho))))))
    ch = escenas[0][2].height
    hoja = Image.new("RGB", (cols * cw, -(-total // cols) * (ch + 24)), "#111")
    d, f = ImageDraw.Draw(hoja), fuente("archivo", 15)
    for i, (s, _, img) in enumerate(escenas):
        x, y = i % cols * cw, i // cols * (ch + 24)
        hoja.paste(img, (x, y + 24)); d.text((x + 5, y + 2), f"{s:.1f} s", fill="#FFD400", font=f)
    guardar(hoja, dest / "escenas.jpg", 84)
    print(json.dumps({"hoja": str(dest / "escenas.jpg"), "duracion": round(info["dur"], 1), "ancho": ancho, "alto": alto, "hdr": info["hdr"],
                      "mas_nitidas": [s for s, n, _ in sorted(escenas, key=lambda e: -e[1])[:10]]}, ensure_ascii=False))


def cmd_escena(archivo, seg=None, salida=None):
    a = Path(archivo); es_foto = a.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
    try:
        seg = float(seg or 0)
    except ValueError:
        raise Falla("El segundo debe ser un número, como 3.5")
    img = (foto(a) if es_foto else cuadro(a, sondear(a), seg)).convert("RGB")
    img.thumbnail((900, 1600)); d, f = ImageDraw.Draw(img, "RGBA"), fuente("archivo", 17)
    for i in range(1, 10):
        x, y = img.width * i // 10, img.height * i // 10; g = 3 if i == 5 else 1
        d.line((x, 0, x, img.height), fill=(255, 255, 255, 130), width=g); d.line((0, y, img.width, y), fill=(255, 255, 255, 130), width=g)
        for p in ((x + 3, 2), (3, y + 2)):
            d.text(p, f".{i}", font=f, fill="#FFD400", stroke_width=3, stroke_fill="#000")
    dest = Path(salida) if salida else Path("portadas") / a.stem
    dest.mkdir(parents=True, exist_ok=True)
    sal = dest / (f"cuadricula-{a.stem}.jpg" if es_foto else f"cuadricula-{seg:.1f}.jpg"); guardar(img, sal, 86)
    print(json.dumps({"escena": str(sal), "nota": "Las líneas van de 0 a 1 en cada sentido. Son las medidas de «zona» y «recorte»."}, ensure_ascii=False))


# ---------- letra ----------
def fuente(nombre, tam):
    nombre = str(nombre or "anton")
    propia = Path(__file__).resolve().parent.parent / "fuentes" / FUENTES.get(nombre, FUENTES["anton"])
    for f in ((None if nombre in FUENTES else nombre), propia, "/System/Library/Fonts/Supplemental/Impact.ttf", "impact.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        if f:
            try:
                return ImageFont.truetype(str(f), tam)
            except OSError:
                if f == nombre:
                    print(f"Aviso: no pude abrir la letra {nombre[:80]}; uso la de siempre.", file=sys.stderr)
    return ImageFont.load_default(tam)


def palabras_de(texto, mayus):
    """Filas de palabras; cada palabra es una lista de (trozo, resaltado). *así* va resaltado y | corta la línea."""
    filas, res = [], False
    for bloque in (texto.upper() if mayus else texto).split("|"):
        fila, palabra = [], []
        for c in bloque.strip() + " ":
            if c == "*":
                res = not res
            elif c.isspace():
                if palabra:
                    fila.append(palabra); palabra = []
            elif palabra and palabra[-1][1] == res:
                palabra[-1] = (palabra[-1][0] + c, res)
            else:
                palabra.append((c, res))
        if fila:
            filas.append(fila)
    return filas


def largo(f, w):
    return sum(f.getlength(t) for t, _ in w)


def ancho_de(f, linea):
    return sum(largo(f, w) for w in linea) + f.getlength(" ") * (len(linea) - 1)


def acomodar(filas, nombre, ancho, alto, inter, llenar):
    """[(letra, tamaño, línea)] con la letra más grande que cabe. Con «llenar», las líneas cortas crecen hasta el ancho."""
    for tam in range(620, 18, -6):
        f = fuente(nombre, tam); lineas = []
        for fila in filas:
            act = []
            for w in fila:
                if act and ancho_de(f, act + [w]) > ancho:
                    lineas.append(act); act = []
                act.append(w)
            lineas.append(act)
        if len(lineas) * tam * inter <= alto and max(ancho_de(f, l) for l in lineas) <= ancho:
            break
    tams = [tam] * len(lineas)
    while llenar:   # crece primero la línea más corta, mientras haya sitio
        crece = [i for i, l in enumerate(lineas) if tams[i] + 6 <= tam * 2.2 and ancho_de(fuente(nombre, tams[i] + 6), l) <= ancho]
        if not crece or (sum(tams) + 6) * inter > alto:
            break
        tams[min(crece, key=lambda i: ancho_de(fuente(nombre, tams[i]), lineas[i]))] += 6
    return [(fuente(nombre, s), s, l) for s, l in zip(tams, lineas)]


def luz(c):
    """Luminancia relativa, para comparar el contraste como lo hace la norma de accesibilidad."""
    return sum(k * (v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4) for k, v in zip((0.2126, 0.7152, 0.0722), (x / 255 for x in c[:3])))


def contraste(a, b):
    a, b = sorted((luz(a), luz(b)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def legible_sobre(c):
    return max(((17, 17, 17), (255, 255, 255)), key=lambda x: contraste(x, c))


# ---------- capas ----------
def recortar_zona(img, zona, prop=None):
    """Recorta la zona pedida. Con «prop» (ancho/alto) la agranda lo justo para llenar ese formato sin deformar."""
    x0, y0, x1, y1 = zona_de(zona) if zona else (0, 0, 1, 1)
    x0, x1, y0, y1 = x0 * img.width, x1 * img.width, y0 * img.height, y1 * img.height
    if prop:
        an, cx, cy = max(x1 - x0, (y1 - y0) * prop), (x0 + x1) / 2, (y0 + y1) / 2
        an = min(an, img.width, img.height * prop); al = an / prop
        x0 = min(max(0, cx - an / 2), img.width - an); y0 = min(max(0, cy - al / 2), img.height - al)
        x1, y1 = x0 + an, y0 + al
    return img.crop(tuple(round(v) for v in (x0, y0, max(x0 + 1, x1), max(y0 + 1, y1))))


def ajustar(img, c):
    """Espejo, desenfoque, color y luz. Respeta la transparencia."""
    if c.get("espejo"):
        img = ImageOps.mirror(img)
    alfa = img.getchannel("A") if img.mode == "RGBA" else None; rgb = img.convert("RGB")
    if c.get("desenfoque"):
        rgb = rgb.filter(ImageFilter.GaussianBlur(num(c["desenfoque"], "desenfoque", 0, 1) * rgb.width / 20))
    for clave, mejora in (("saturacion", ImageEnhance.Color), ("contraste", ImageEnhance.Contrast), ("brillo", ImageEnhance.Brightness)):
        if c.get(clave) is not None:
            rgb = mejora(rgb).enhance(num(c[clave], clave, 0, 3))
    if c.get("tinte"):
        rgb = Image.blend(rgb, Image.new("RGB", rgb.size, color(c["tinte"], "tinte")), num(c.get("fuerza_tinte"), "fuerza_tinte", 0, 1, 0.35))
    if alfa:
        rgb = rgb.convert("RGBA"); rgb.putalpha(alfa)
    return rgb


def quitar_fondo(img, tolerancia):
    """Máscara del sujeto: borra lo que se conecta con los bordes y es de un color parecido. Sirve en fondos lisos."""
    chica = img.convert("RGB"); chica.thumbnail((420, 420)); w, h = chica.size
    marca = (255, 0, 254); px = chica.load()
    for x, y in [(x, y) for x in range(0, w, 6) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 6) for x in (0, w - 1)]:
        if px[x, y] != marca:
            ImageDraw.floodfill(chica, (x, y), marca, thresh=tolerancia)
    dif = ImageChops.difference(chica, Image.new("RGB", (w, h), marca)).convert("L").point(lambda v: 255 if v else 0)
    return dif.filter(ImageFilter.MedianFilter(5)).resize(img.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(max(1, img.width / 500)))


def sombra_de(base, alfa, x, y, fuerza, lejos):
    som = Image.new("L", base.size); som.paste(alfa.point(lambda v: int(v * fuerza)), (int(x + lejos), int(y + lejos)))
    base.paste(Image.new("RGB", base.size), (0, 0), som.filter(ImageFilter.GaussianBlur(max(1, lejos * 1.3))))


def centro(c, W, H):
    return num(c.get("x"), "x", -0.5, 1.5, 0.5) * W, num(c.get("y"), "y", -0.5, 1.5, 0.5) * H


def capa_imagen(base, c, traer):
    W, H = base.size
    src = traer(c).convert("RGBA"); rec = c.get("recorte")
    if isinstance(rec, list):     # silueta a mano, con las medidas de la cuadrícula
        if not 3 <= len(rec) <= 200 or any(not isinstance(p, list) or len(p) != 2 for p in rec):
            raise Falla("«recorte» necesita de 3 a 200 puntos [x, y].")
        m = Image.new("L", src.size)
        ImageDraw.Draw(m).polygon([(num(x, "recorte", 0, 1) * src.width, num(y, "recorte", 0, 1) * src.height) for x, y in rec], fill=255)
        src.putalpha(ImageChops.multiply(src.getchannel("A"), m.filter(ImageFilter.GaussianBlur(max(1, src.width / 400)))))
        if not c.get("zona"):
            src = src.crop(m.getbbox() or (0, 0, *src.size))
    img = recortar_zona(src, c.get("zona"))
    if rec == "fondo":
        img.putalpha(ImageChops.multiply(img.getchannel("A"), quitar_fondo(img, num(c.get("tolerancia"), "tolerancia", 1, 200, 40))))
        img = img.crop(img.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox() or (0, 0, *img.size))
    an = max(8, round(num(c.get("ancho"), "ancho", 0.03, 2.5, 0.5) * W)); al = max(8, round(an * img.height / img.width))
    if al > H * 2.5:
        al = round(H * 2.5); an = max(8, round(al * img.width / img.height))
    img = ajustar(img.resize((an, al), Image.LANCZOS), c)
    forma = rec if rec in ("circulo", "redondeado") else None
    if forma:
        m = Image.new("L", (an, al)); d = ImageDraw.Draw(m)
        if forma == "circulo":
            lado = min(an, al); img = ImageOps.fit(img, (lado, lado)); m = Image.new("L", (lado, lado)); ImageDraw.Draw(m).ellipse((0, 0, lado - 1, lado - 1), fill=255)
        else:
            d.rounded_rectangle((0, 0, an - 1, al - 1), min(an, al) * 0.08, fill=255)
        img.putalpha(ImageChops.multiply(img.getchannel("A"), m))
    g = round(num(c.get("contorno"), "contorno", 0, 0.05, 0) * W)
    if g:   # borde tipo calcomanía alrededor de la silueta
        img = ImageOps.expand(img, g + 2, (0, 0, 0, 0)); alfa = img.getchannel("A")
        ancha = alfa.filter(ImageFilter.GaussianBlur(g / 2)).point(lambda v: min(255, v * 9) if v > 12 else 0)
        orla = Image.new("RGBA", img.size, color(c.get("color_contorno", "#FFFFFF"), "color_contorno") + (255,)); orla.putalpha(ancha)
        orla.alpha_composite(img); img = orla
    if c.get("bordes_suaves"):
        m = Image.new("L", img.size); b = int(min(img.size) * 0.08); m.paste(255, (b, b, img.width - b, img.height - b))
        img.putalpha(ImageChops.multiply(img.getchannel("A"), m.filter(ImageFilter.GaussianBlur(b * 0.6))))
    if c.get("giro"):
        img = img.rotate(num(c["giro"], "giro", -360, 360), Image.BICUBIC, expand=True)
    cx, cy = centro(c, W, H); x, y = round(cx - img.width / 2), round(cy - img.height / 2)
    if c.get("sombra", True) and not c.get("bordes_suaves"):
        sombra_de(base, img.getchannel("A"), x, y, 0.5, W * 0.012)
    base.paste(img.convert("RGB"), (x, y), img.getchannel("A"))


def capa_texto(base, c, info):
    W, H = base.size; texto = str(c.get("texto") or "")[:200]
    if c.get("fuente", "anton") == "anton":   # en esta letra, « y » parecen << y >>
        texto = texto.replace("«", "“").replace("»", "”")
    filas = palabras_de(texto, c.get("mayusculas", True))
    if not filas:
        raise Falla("Hay una capa de texto vacía.")
    ancho, alto = num(c.get("ancho"), "ancho", 0.05, 1, 0.86) * W, num(c.get("alto"), "alto", 0.02, 1, 0.3) * H
    inter = num(c.get("interlinea"), "interlinea", 0.8, 2, 1.12); nombre = c.get("fuente", "anton")
    col, res = color(c.get("color", "#FFFFFF")), color(c.get("resalte", "#FFD400"), "resalte")
    caja = color(c["caja"], "caja") if c.get("caja") else None
    borde = None if c.get("borde") is False or (caja and not c.get("borde")) else color(c.get("borde") or "#000000", "borde")
    lineas = acomodar(filas, nombre, ancho, alto, inter, c.get("llenar", False))
    grosor = [max(3, round(s * num(c.get("grosor"), "grosor", 0, 0.2, 0.06))) if borde else 0 for _, s, _ in lineas]
    m = int(max(s for _, s, _ in lineas) * 0.45) + max(grosor)
    an = int(max(ancho_de(f, l) for f, _, l in lineas)); al = int(sum(s * inter for _, s, _ in lineas))
    hoja = Image.new("RGBA", (an + 2 * m, al + 2 * m)); d = ImageDraw.Draw(hoja); y = m
    alinear = c.get("alinear", "centro")
    for paso in (("caja", "texto") if caja else ("texto",)):
        y = m
        for (f, s, l), g in zip(lineas, grosor):
            lx = m + {"izquierda": 0, "derecha": an - ancho_de(f, l)}.get(alinear, (an - ancho_de(f, l)) / 2)
            b = f.getbbox("H"); base_y = y + (s * inter - (b[3] - b[1])) / 2 - b[1]
            if paso == "caja":
                p = s * 0.16; d.rounded_rectangle((lx - p, base_y + b[1] - p, lx + ancho_de(f, l) + p, base_y + b[3] + p), s * 0.08, fill=caja + (255,))
            else:
                x = lx
                for w in l:
                    for t, r in w:
                        d.text((x, base_y), t, font=f, fill=(res if r else col) + (255,), stroke_width=g, stroke_fill=(borde or (0, 0, 0)) + (255,)); x += f.getlength(t)
                    x += f.getlength(" ")
            y += s * inter
    hoja = hoja.crop(hoja.getbbox()); giro = num(c.get("giro"), "giro", -90, 90, 0)
    if giro:
        hoja = hoja.rotate(giro, Image.BICUBIC, expand=True)
    cx, cy = centro(c, W, H); x, y = round(cx - hoja.width / 2), round(cy - hoja.height / 2)
    detras = base.crop((max(0, x), max(0, y), min(W, max(1, x + hoja.width)), min(H, max(1, y + hoja.height)))) if x < W and y < H and x + hoja.width > 0 and y + hoja.height > 0 else None
    if c.get("sombra", True):
        sombra_de(base, hoja.getchannel("A"), x, y, 0.55, W * 0.008)
    base.paste(hoja.convert("RGB"), (x, y), hoja.getchannel("A"))
    fondo = caja or borde or (tuple(int(v) for v in ImageStat.Stat(detras.convert("RGB")).mean) if detras else (0, 0, 0))
    usados = [k for k, hay in ((col, any(not r for *_, l in lineas for w in l for _, r in w)), (res, any(r for *_, l in lineas for w in l for _, r in w))) if hay]
    info.append({"texto": re.sub(r"[*|]", " ", texto).strip(), "caja": (x, y, x + hoja.width, y + hoja.height), "letra": min(s for _, s, _ in lineas),
                 "mayor": max(s for _, s, _ in lineas), "apoyo": bool(c.get("apoyo")), "contraste": min(contraste(k, fondo) for k in usados)})


def capa_forma(base, c):
    W, H = base.size; k = 2; capa = Image.new("L", (W * k, H * k)); d = ImageDraw.Draw(capa); cx, cy = (v * k for v in centro(c, W, H))
    f = c.get("forma", "rect"); g = max(2, round(num(c.get("grosor"), "grosor", 0, 0.1, 0.012) * W * k))
    an, al = num(c.get("ancho"), "ancho", 0.01, 3, 0.4) * W * k, num(c.get("alto"), "alto", 0.005, 3, 0.1) * H * k
    if f == "rect":
        caja = (cx - an / 2, cy - al / 2, cx + an / 2, cy + al / 2); r = num(c.get("radio"), "radio", 0, 0.5, 0) * min(an, al)
        d.rounded_rectangle(caja, r, fill=None if c.get("hueco") else 255, outline=255, width=g if c.get("hueco") else 1)
    elif f == "circulo":
        al = an if c.get("alto") is None else al
        d.ellipse((cx - an / 2, cy - al / 2, cx + an / 2, cy + al / 2), fill=None if c.get("hueco") else 255, outline=255, width=g if c.get("hueco") else 1)
    elif f == "flecha":
        if any(not isinstance(c.get(p), list) or len(c[p]) != 2 for p in ("de", "a")):
            raise Falla("La flecha necesita «de»: [x, y] y «a»: [x, y].")
        (x0, y0), (x1, y1) = [(num(c[p][0], p, -0.5, 1.5) * W * k, num(c[p][1], p, -0.5, 1.5) * H * k) for p in ("de", "a")]
        cu = num(c.get("curva"), "curva", -1, 1, 0.25); mx, my = (x0 + x1) / 2 - (y1 - y0) * cu, (y0 + y1) / 2 + (x1 - x0) * cu
        pts = [((1 - t) ** 2 * x0 + 2 * t * (1 - t) * mx + t * t * x1, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * my + t * t * y1) for t in (i / 40 for i in range(41))]
        ang = math.atan2(y1 - my, x1 - mx); p = g * 4.5
        for q in pts[:37]:
            d.ellipse((q[0] - g / 2, q[1] - g / 2, q[0] + g / 2, q[1] + g / 2), fill=255)
        d.line(pts[:37], fill=255, width=g)
        d.polygon([(x1, y1), (x1 - p * math.cos(ang - 0.5), y1 - p * math.sin(ang - 0.5)), (x1 - p * math.cos(ang + 0.5), y1 - p * math.sin(ang + 0.5))], fill=255)
    elif f == "rayos":
        n, r = 14, 3 * H * k
        for i in range(n):
            a = 2 * math.pi * i / n; d.polygon([(cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a)), (cx + r * math.cos(a + math.pi / n), cy + r * math.sin(a + math.pi / n))], fill=255)
    else:
        raise Falla(f"No conozco la forma {str(f)[:20]!r}: usa rect, circulo, flecha o rayos.")
    if c.get("giro"):
        capa = capa.rotate(num(c["giro"], "giro", -360, 360), Image.BICUBIC, center=(cx, cy))
    capa = capa.resize((W, H), Image.LANCZOS)
    if c.get("sombra", f == "flecha"):
        sombra_de(base, capa, 0, 0, 0.55, W * 0.008)
    op = num(c.get("opacidad"), "opacidad", 0, 1, 1)
    base.paste(Image.new("RGB", (W, H), color(c.get("color", "#FFD400"))), (0, 0), capa.point(lambda v: int(v * op)))


def capa_degradado(base, c):
    W, H = base.size; lado = c.get("desde", "arriba"); hasta, fuerza = num(c.get("hasta"), "hasta", 0.05, 1, 0.45), num(c.get("fuerza"), "fuerza", 0, 1, 0.8)
    if lado not in ("arriba", "abajo", "izquierda", "derecha"):
        raise Falla("«desde» puede ser arriba, abajo, izquierda o derecha.")
    n = H if lado in ("arriba", "abajo") else W; tira = Image.new("L", (1, n) if n == H and lado in ("arriba", "abajo") else (n, 1))
    for i in range(n):
        t = i / n if lado in ("arriba", "izquierda") else 1 - i / n
        v = int(255 * fuerza * (max(0, 1 - t / hasta) ** 1.2)); tira.putpixel((0, i) if tira.width == 1 else (i, 0), v)
    base.paste(Image.new("RGB", (W, H), color(c.get("color", "#000000"))), (0, 0), tira.resize((W, H)))


def capa_difuminar(base, c):
    W, H = base.size; x0, y0, x1, y1 = zona_de(c.get("zona")); m = Image.new("L", (W, H)); m.paste(255, (round(x0 * W), round(y0 * H), round(x1 * W), round(y1 * H)))
    base.paste(base.filter(ImageFilter.GaussianBlur(W / 26)), (0, 0), m.filter(ImageFilter.GaussianBlur(W / 70)))


def dibujar(op, W, H, traer):
    """Dibuja una portada y devuelve la imagen y lo que se escribió en ella."""
    fondo, capas = op.get("fondo") or {}, op.get("capas") or []
    if not isinstance(fondo, dict) or not isinstance(capas, list) or len(capas) > MAX_CAPAS or any(not isinstance(c, dict) for c in capas):
        raise Falla(f"«fondo» es un objeto y «capas» una lista de hasta {MAX_CAPAS}.")
    if "segundo" in fondo or "imagen" in fondo:
        base = recortar_zona(traer(fondo).convert("RGB"), fondo.get("zona"), W / H).resize((W, H), Image.LANCZOS); base = ajustar(base, fondo)
    else:
        a = color(fondo.get("color", "#15151A")); b = color(fondo["color2"], "color2") if fondo.get("color2") else a
        tira = Image.new("RGB", (1, H)); [tira.putpixel((0, y), tuple(int(p + (q - p) * y / H) for p, q in zip(a, b))) for y in range(H)]; base = tira.resize((W, H))
    textos = []
    for n, c in enumerate(capas, 1):
        try:
            t = c.get("tipo")
            if t == "imagen": capa_imagen(base, c, traer)
            elif t == "texto": capa_texto(base, c, textos)
            elif t == "forma": capa_forma(base, c)
            elif t == "degradado": capa_degradado(base, c)
            elif t == "difuminar": capa_difuminar(base, c)
            else: raise Falla(f"tipo desconocido {str(t)[:20]!r}: usa imagen, texto, forma, degradado o difuminar.")
        except Falla as e:
            raise Falla(f"Capa {n}: {e}")
    return base, textos


# ---------- control ----------
def perfil(img):
    """Lo que queda visible en la cuadrícula del perfil: 3:4 centrado en vertical, entera en horizontal."""
    W, H = img.size
    return (0, round(H / 2 - W * 2 / 3), W, round(H / 2 + W * 2 / 3)) if H > W else (0, 0, W, H)


def hueco(img):
    """Mayor rectángulo sin nada que ver, como fracción de lo visible en el perfil, y dónde queda."""
    v = img.crop(perfil(img)).convert("L"); cols, fils = (9, 12) if img.height > img.width else (16, 9)
    v = v.resize((cols * 12, fils * 12), Image.LANCZOS)
    vacio = [[ImageStat.Stat(v.crop((x * 12, y * 12, x * 12 + 12, y * 12 + 12))).stddev[0] < 5 for x in range(cols)] for y in range(fils)]
    mejor, alto = (0, 0), [0] * cols
    for y in range(fils):
        alto = [h + 1 if vacio[y][x] else 0 for x, h in enumerate(alto)]
        for a in range(cols):
            m = alto[a]
            for b in range(a, cols):
                m = min(m, alto[b])
                if not m:
                    break
                mejor = max(mejor, (m * (b - a + 1), y - m / 2 + 0.5))
    donde = mejor[1] / fils
    return mejor[0] / (cols * fils), "arriba" if donde < 0.38 else "abajo" if donde > 0.62 else "en el centro"


def controlar(img, textos):
    """Las fallas que más les quitan fuerza a las portadas, medidas sobre la imagen terminada."""
    W, H = img.size; avisos = []; x0, y0, x1, y1 = perfil(img); m = W * 0.02
    if not textos:
        avisos.append("No tiene título.")
    for t in textos:
        alto = t["letra"] * 0.73 * CHICO / W; nombre = f"«{t['texto'][:40]}»"; a, b, c, d = t["caja"]
        minimo = LETRA_APOYO if t["apoyo"] else LETRA_MIN
        if alto < minimo:
            avisos.append(f"{nombre} no se lee en el perfil (letra de {alto:.0f} px, mínimo {minimo}). Agrándalo, acórtalo o quítalo.")
        if a < m or c > W - m or b < y0 or d > y1:
            avisos.append(f"{nombre} queda cortado en el perfil. Déjalo entre y={y0 / H + 0.02:.2f} y y={y1 / H - 0.02:.2f}, sin tocar los lados.")
        if t["contraste"] < 3:
            avisos.append(f"{nombre} se confunde con su fondo. Cambia el color o ponle borde o caja.")
    for i, t in enumerate(textos):
        for u in textos[i + 1:]:
            an, al = min(t["caja"][2], u["caja"][2]) - max(t["caja"][0], u["caja"][0]), min(t["caja"][3], u["caja"][3]) - max(t["caja"][1], u["caja"][1])
            if an > W * 0.02 and al > H * 0.003:
                avisos.append(f"«{t['texto'][:25]}» y «{u['texto'][:25]}» se montan uno sobre otro.")
    if sum(t["apoyo"] for t in textos) > 1:
        avisos.append("Deja una sola línea de contexto.")
    n = sum(len(t["texto"].split()) for t in textos if not t["apoyo"])
    if n > 9:
        avisos.append(f"El título tiene {n} palabras; de un vistazo se leen hasta 9.")
    if textos and max(t["mayor"] for t in textos) * 0.73 * CHICO / W < 28 and max(t["caja"][2] - t["caja"][0] for t in textos) < W * 0.85:
        avisos.append("Ninguna palabra manda. Haz más alta la caja de la que lleva la idea, hasta que llene casi todo el ancho.")
    parte, donde = hueco(img)
    if parte > 0.22:
        avisos.append(f"Hay un hueco vacío {donde} ({parte:.0%} de lo que se ve en el perfil). Agranda la escena o el título.")
    return avisos


def parecidas(hechas):
    """Parejas de portadas con la misma composición; así las opciones no salen de la misma plantilla."""
    firma = [[(round((t["caja"][1] + t["caja"][3]) / 2 / img.height, 1), round((t["caja"][2] - t["caja"][0]) / img.width, 1)) for t in textos] for img, textos in hechas]
    chicas = [img.resize((9, 16)).convert("RGB") for img, _ in hechas]
    return [f"Las opciones {i + 1} y {j + 1} se parecen demasiado: cambia la escena y el lugar del título en una."
            for i in range(len(hechas)) for j in range(i + 1, len(hechas))
            if firma[i] == firma[j] or sum(ImageStat.Stat(ImageChops.difference(chicas[i], chicas[j])).mean) / 3 < 16]


def cmd_armar(archivo):
    a = Path(archivo)
    try:
        if a.stat().st_size > MAX_JSON:
            raise Falla("El archivo es demasiado grande para describir unas portadas.")
        spec = json.loads(a.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError) as e:
        raise Falla(f"No pude leer {a}: {e}")
    ops = spec.get("opciones") if isinstance(spec, dict) else None
    if not isinstance(ops, list) or not ops or len(ops) > MAX_OPCIONES or any(not isinstance(o, dict) for o in ops):
        raise Falla(f"El archivo necesita «opciones»: una lista de 1 a {MAX_OPCIONES} portadas.")
    formato, nombre = spec.get("formato", "vertical"), str(spec.get("nombre", "portada"))
    if formato not in FORMATOS:
        raise Falla("«formato» puede ser vertical u horizontal.")
    if not re.fullmatch(r"[a-z0-9-]{1,30}", nombre):
        raise Falla("«nombre» solo puede llevar minúsculas, números y guiones.")
    W, H = FORMATOS[formato]; video = a.parent / Path(spec["video"]).expanduser() if spec.get("video") else None; info, guardados = None, {}

    def traer(c):
        nonlocal info
        if c.get("imagen"):
            clave = ("i", str(c["imagen"]))
            if clave not in guardados:
                guardados[clave] = foto(a.parent / Path(str(c["imagen"])).expanduser())
        else:
            if not video or "segundo" not in c:
                raise Falla("Necesita «imagen», o «segundo» y el «video» arriba.")
            clave = ("s", round(num(c["segundo"], "segundo", 0, 1e6), 2)); info = info or sondear(video)
            if clave not in guardados:
                guardados[clave] = cuadro(video, info, clave[1])
        return guardados[clave]

    hechas, avisos = [], {}
    for k, op in enumerate(ops, 1):
        for c in [op.get("fondo")] + (op.get("capas") if isinstance(op.get("capas"), list) else []):   # la letra propia, desde la carpeta del archivo
            if isinstance(c, dict) and c.get("fuente") and c["fuente"] not in FUENTES:
                c["fuente"] = str(a.parent / Path(str(c["fuente"])).expanduser())
        try:
            img, textos = dibujar(op, W, H, traer)
        except Falla as e:
            raise Falla(f"Opción {k}. {e}")
        guardar(img, a.parent / f"{nombre}-{k}.jpg", 93); hechas.append((img, textos))
        av = controlar(img, textos)
        if av:
            avisos[str(k)] = av
    # Cómo se ven al tamaño del perfil
    pw, ph = (CHICO, CHICO * 4 // 3) if formato == "vertical" else (320, 180); cols = min(4, len(hechas)); filas = -(-len(hechas) // cols)
    prueba = Image.new("RGB", ((pw + 16) * cols + 16, (ph + 40) * filas + 8), "#1b1b1b"); d = ImageDraw.Draw(prueba)
    for i, (img, _) in enumerate(hechas):
        x, y = 16 + i % cols * (pw + 16), 34 + i // cols * (ph + 40)
        prueba.paste(img.crop(perfil(img)).resize((pw, ph), Image.LANCZOS), (x, y)); d.text((x, y - 26), str(i + 1), fill="#FFD400", font=fuente("archivo", 18))
    guardar(prueba, a.parent / f"{nombre}-en-pequeno.jpg", 90)
    print(json.dumps({"portadas": [str(a.parent / f"{nombre}-{k}.jpg") for k in range(1, len(ops) + 1)], "en_pequeno": str(a.parent / f"{nombre}-en-pequeno.jpg"),
                      "avisos": avisos, "entre_ellas": parecidas(hechas)}, ensure_ascii=False, indent=1))


def libre(f):
    """Nunca reemplaza un archivo: si existe, le agrega un número."""
    f, k = Path(f), 2
    base = f
    while f.exists():
        f = base.with_name(f"{base.stem}-{k}{base.suffix}"); k += 1
    return f


def cmd_poner(video, portada, salida=None):
    v = local(video); info = sondear(v); p = local(portada); foto(p)
    sal = libre(local(salida) if salida else v.with_name(v.stem + "-con-portada.mp4"))
    w, h = cuadro(v, info, 0).size; w, h = w - w % 2, h - h % 2; fps = info["fps"]
    filtro = (f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,fps={fps},format=yuv420p[c];"
              f"[1:v]{a_color_normal(info)}scale={w}:{h},setsar=1,fps={fps},format=yuv420p[v];[c][v]concat=n=2:v=1:a=0[o]")
    mapa = ["-map", "[o]"]
    if info["audio"]:
        filtro += f";[1:a:0]adelay=delays={int(INICIO * 1000)}:all=1[a]"; mapa += ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    correr("-n", "-loglevel", "error", "-loop", "1", "-t", INICIO, "-i", p, *SOLO_VIDEO, "-i", v, "-filter_complex", filtro, *mapa,
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-movflags", "+faststart", sal)
    print(json.dumps({"video": str(sal), "duracion": round(sondear(sal)["dur"], 1), "mb": round(sal.stat().st_size / 1e6, 1)}, ensure_ascii=False))


def main(a):
    salida = None
    if "--salida" in a:
        i = a.index("--salida")
        if i + 1 >= len(a):
            sys.exit("Falta el nombre después de --salida")
        salida = a[i + 1]; a = a[:i] + a[i + 2:]
    if a == ["revisar"]:
        return cmd_revisar()
    cuantos = {"escenas": (2,), "escena": (2, 3), "armar": (2,), "poner": (3,)}
    if not a or len(a) not in cuantos.get(a[0], ()):
        sys.exit(__doc__)
    if not Image or not ffmpeg():
        cmd_revisar()
    try:
        {"escenas": cmd_escenas, "escena": cmd_escena, "armar": cmd_armar, "poner": cmd_poner}[a[0]](*a[1:], **({"salida": salida} if salida and a[0] != "armar" else {}))
    except subprocess.TimeoutExpired:
        sys.exit("El video tardó demasiado en abrirse. Prueba con una copia más corta o en .mp4.")
    except Falla as e:
        sys.exit("".join(c if c.isprintable() or c == "\n" else "?" for c in str(e)))   # sin códigos de control de nombres ajenos


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
