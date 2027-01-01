#!/usr/bin/env python3
"""Revisa que unos guiones en español no suenen a fórmula ni a inteligencia artificial.

  python3 revisar_guion.py guiones.md [--anterior guiones-de-antes.md]

Lee los guiones (un «## N. Título» por cada uno, con la voz en filas | [VOZ] | texto |) y lista lo que conviene
reescribir. Solo cuenta cosas: no sabe si un guion es bueno. No cambia archivos, no instala nada y no usa internet.

Sale con 0 si no marcó nada, con 1 si marcó algo y con 2 si no pudo leer los guiones.
"""
import argparse
import re
import statistics as st
import sys
import unicodedata
from collections import Counter
from pathlib import Path

GASTADAS = ["sorprendente", "increible", "lo que nadie te", "preparate", "te va a volar", "alucinante", "sin mas preambulos"]
LLAMADOS = {
    "mandar o compartir": r"\b(mandal\w*|mandasel\w*|envial\w*|enviasel\w*|compart[ea]\w*)\b",
    "guardar": r"\bguard(a|alo|ala|ate|en|enlo)\b",
    "seguir": r"\b(siguenos|sigueme|siganos|siganme|sigue (esta|la|el|a|para))\b",
}
VAGO = (r"\bcompartelo\b(?! con (quien|el que|la que|tu|ese|esa))"
        r"|\b(mand|envi|compart)\w* (a|con) (alguien|un amigo|una amiga|tus amigos)\b(?! (que|a quien))")
HILO = ["Punto A", "Punto B", "Hilo visual"]
MARCA = r"\[(confirmar|validar)[^\[\]]{0,200}\]"   # notas que no se dicen en voz alta
SUELTO = r"^(ademas|tambien|otro dato|otra cosa|dato curioso|y otro dato|por otro lado|por cierto)\b"
PAUSA = r"\.\.\.|…"
TOPE = 1_000_000   # bytes: una tanda de guiones pesa mucho menos


def plano(t):
    """En minúsculas y sin tildes, para comparar."""
    return unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()


def palabras(t):
    return re.findall(r"\w+", plano(t))


def frases(t):
    return [f for f in re.split(r"(?<=[.!?…])\s+", t) if palabras(f)]


def rango_palabras(segundos):
    """Palabras que caben hablando a un ritmo normal (de 2 a 3,3 por segundo)."""
    return round(segundos * 2), round(segundos * 3.3)


def limpio(t):
    """Sin caracteres de control ni invisibles: un archivo ajeno no puede darle órdenes a la terminal."""
    return "".join(c for c in t if c in "\n\t" or unicodedata.category(c) not in ("Cc", "Cf"))


def abrir(archivo):
    ruta = Path(archivo)
    if not ruta.is_file():
        raise ValueError("no es un archivo")
    with open(ruta, "rb") as f:
        datos = f.read(TOPE + 1)
    if len(datos) > TOPE:
        raise ValueError("pesa más de 1 MB; eso no parece una tanda de guiones")
    texto = limpio(datos.decode("utf-8-sig").replace("\r\n", "\n"))
    return re.sub(r"[^\S\n]+", " ", texto)   # los espacios seguidos no cambian nada y hacen lenta la búsqueda


def leer(archivo):
    texto = abrir(archivo)
    guiones = []
    for bloque in re.split(r"^##[ \t]+", texto, flags=re.M)[1:]:
        m = re.match(r"(\d{1,4})\.[ \t]+(.+)", bloque)
        voz = re.findall(r"^\| ?\[VOZ\] ?\| ?(.+?) ?\| ?$", bloque, re.M)
        if not (m and voz):
            continue
        d = re.search(r"\*\*Duración:\*\*[^\d\n]{0,40}(\d{1,4})(?!\d)(?: ?(?:a|-|–) ?(\d{1,4})(?!\d))?", bloque)
        guiones.append({
            "n": int(m.group(1)),
            "titulo": m.group(2).strip(),
            "voz": voz,
            "segundos": (int(d.group(1)), int(d.group(2) or d.group(1))) if d else None,
            "faltan": [c for c in HILO if not re.search(rf"\*\*{c}:\*\*[ \t]*\S", bloque)],
        })
    return guiones


def lista(numeros):
    return ", ".join(map(str, numeros))


def inicio(g):
    return " ".join(palabras(g["voz"][0])[:2])


def revisar_conjunto(guiones, anteriores):
    """Lo que se repite entre los guiones de la misma tanda o de la anterior."""
    avisos = []
    if len(guiones) > 1:
        tope = max(1, round(len(guiones) / 7))
        con_no = [g["n"] for g in guiones if re.search(r"\b(no|nunca|jamas|tampoco)\b", plano(g["titulo"]))]
        if len(con_no) > tope:
            avisos.append(f"Títulos que desmienten con un «no»: guiones {lista(con_no)}. Deja {tope} como máximo.")
        for nombre, patron in LLAMADOS.items():
            con = [g["n"] for g in guiones if re.search(patron, plano(g["voz"][-1]))]
            if len(con) > max(2, 2 * tope):
                avisos.append(f"El mismo llamado al final ({nombre}): guiones {lista(con)}. Deja {max(2, 2 * tope)} como máximo.")
    cuenta, viejos = Counter(map(inicio, guiones)), set(map(inicio, anteriores))
    for g in guiones:
        if cuenta[inicio(g)] > 1:
            avisos.append(f"Guion {g['n']}: empieza igual que otro de esta tanda («{inicio(g)}»).")
        elif inicio(g) in viejos:
            avisos.append(f"Guion {g['n']}: empieza igual que uno de la tanda anterior («{inicio(g)}»).")
    return avisos


def revisar_guion(g):
    todo, avisos = " ".join(g["voz"]), []
    partes = frases(todo)
    largos = [len(palabras(f)) for f in partes]
    anuncio = bool(g["segundos"] and g["segundos"][1] <= 20)   # en un anuncio corto caben frases más cortas
    if re.search(MARCA, plano(todo)):
        avisos.append("hay una marca [CONFIRMAR] dentro de la voz; pásala a «Por confirmar».")
    if g["faltan"]:
        avisos.append(f"falta {', '.join(g['faltan'])}.")
    if re.search(VAGO, plano(g["voz"][-1])):
        avisos.append("el llamado del final es vago; nombra a quién mandárselo y por qué.")
    sueltas = [f for f in partes if re.search(SUELTO, re.sub(r"^\W+", "", plano(f)))]
    if sueltas:
        avisos.append(f"dato suelto que rompe el hilo («{sueltas[0][:60]}»).")
    cortas = sum(k < 6 for k in largos)
    if cortas > 2 or (not anuncio and st.mean(largos) < 9):
        avisos.append(f"suena cortado: {cortas} frases de menos de 6 palabras y {st.mean(largos):.0f} palabras por frase; "
                      "une las ideas como al hablar.")
    if len(re.findall(PAUSA, todo)) > 1:
        avisos.append("usa puntos suspensivos para crear misterio; di la frase completa.")
    if len(largos) > 3 and st.pstdev(largos) < 3:
        avisos.append(f"las frases miden casi lo mismo ({min(largos)} a {max(largos)} palabras).")
    if g["segundos"]:
        minimo, maximo = rango_palabras(g["segundos"][0])[0], rango_palabras(g["segundos"][1])[1]
        total = len(palabras(todo))
        if not minimo <= total <= maximo:
            que = "largo" if total > maximo else "corto"
            avisos.append(f"queda {que} para su duración: {total} palabras; caben entre {minimo} y {maximo}.")
    else:
        avisos.append("falta la duración (por ejemplo, **Duración:** 35 s).")
    if "?" not in todo and not anuncio:
        avisos.append("no hace ninguna pregunta.")
    for x in GASTADAS:
        if x in plano(todo + " " + g["titulo"]):
            avisos.append(f"usa una expresión gastada («{x}»).")
    return [f"Guion {g['n']}: {a}" for a in avisos]


def main():
    for salida in (sys.stdout, sys.stderr):
        salida.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Revisa que unos guiones en español no suenen a fórmula.")
    p.add_argument("archivo", help="archivo .md con los guiones")
    p.add_argument("--anterior", help="archivo .md con los guiones de la tanda anterior")
    a = p.parse_args()
    try:
        guiones = leer(a.archivo)
        anteriores = leer(a.anterior) if a.anterior else []
    except (OSError, ValueError) as e:   # ValueError incluye el texto que no es UTF-8
        print(limpio(f"No pude leer el archivo: {e}"), file=sys.stderr)
        return 2
    if not guiones:
        print("No encontré guiones: cada uno va con «## 1. Título» y su voz en filas | [VOZ] | texto |.", file=sys.stderr)
        return 2
    avisos = revisar_conjunto(guiones, anteriores)
    for g in guiones:
        avisos += revisar_guion(g)
    print(f"Guiones revisados: {len(guiones)}. " + (f"Puntos por mejorar: {len(avisos)}." if avisos else "Nada que corregir."))
    for x in avisos:
        print("-", x)
    return 1 if avisos else 0


if __name__ == "__main__":
    sys.exit(main())
