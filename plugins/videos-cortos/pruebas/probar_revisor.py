"""Pruebas del revisor de guiones: python3 pruebas/probar_revisor.py (sin instalar nada)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent / "skills" / "guion"
REVISOR = RAIZ / "scripts" / "revisar_guion.py"
BUENA = ["Si se te pega el arroz al fondo de la olla, puede que lo estés revolviendo de más.",
         "Cuando lo mueves suelta almidón, y por eso queda como una masa que se agarra abajo.",
         "¿Y entonces qué haces? Revuélvelo una sola vez al principio y después déjalo quieto.",
         "Cuando veas que ya no tiene agua por encima, baja el fuego, tápalo y espera diez minutos sin abrir la olla, "
         "porque el vapor termina de cocinarlo."]


def guion(voz, n=1, titulo="El arroz que se pega", cabeza=None):
    cabeza = "**Duración:** 25 s\n**Punto A:** a\n**Punto B:** b\n**Hilo visual:** c\n" if cabeza is None else cabeza
    return f"## {n}. {titulo}\n{cabeza}\n| | |\n|---|---|\n" + "".join(f"| [VIDEO] | algo |\n| [VOZ] | {v} |\n" for v in voz)


def correr(texto, anterior=None):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "guion con espacios.md"
        f.write_text(texto, "utf-8")
        orden = [sys.executable, "-I", str(REVISOR), str(f)]
        if anterior:
            g = Path(d) / "antes.md"
            g.write_text(anterior, "utf-8")
            orden += ["--anterior", str(g)]
        r = subprocess.run(orden, capture_output=True, encoding="utf-8", timeout=20)
        return r.returncode, r.stdout + r.stderr


class Revisor(unittest.TestCase):
    def marca(self, texto, esperado, **k):
        codigo, salida = correr(texto, **k)
        self.assertEqual(codigo, 1, salida)
        self.assertIn(esperado, salida)

    def test_ejemplo_y_bueno_pasan(self):
        for t in ((RAIZ / "referencias" / "ejemplo.md").read_text("utf-8"), guion(BUENA)):
            codigo, salida = correr(t)
            self.assertEqual(codigo, 0, salida)

    def test_cortado(self):
        self.marca(guion(["Tu arroz.", "Se pega.", "Siempre igual.", "¿Por qué?"]), "suena cortado")

    def test_gastada_y_suelto(self):
        self.marca(guion(BUENA + ["Además, esto es increíble para cualquiera que cocine en su casa."]), "dato suelto")
        self.marca(guion(BUENA, titulo="El truco increíble"), "expresión gastada")

    def test_duracion(self):
        self.marca(guion(BUENA * 3), "queda largo")
        self.marca(guion(BUENA, cabeza="**Punto A:** a\n**Punto B:** b\n**Hilo visual:** c\n"), "falta la duración")

    def test_falta_hilo(self):
        self.marca(guion(BUENA, cabeza="**Duración:** 25 s\n**Punto A:** a\n**Punto B:**\n**Hilo visual:** c\n"), "falta Punto B")

    def test_marca_en_la_voz(self):
        self.marca(guion(BUENA[:3] + ["Baja el fuego, tápalo y espera diez minutos [CONFIRMAR] sin abrir la olla para nada, que ya casi está."]), "dentro de la voz")

    def test_llamado_vago(self):
        self.marca(guion(BUENA + ["Si te sirvió para tu cocina, compártelo."]), "llamado del final es vago")
        _, salida = correr(guion(BUENA + ["Mándaselo a quien siempre deja el arroz pegado en la olla."]))
        self.assertNotIn("vago", salida)

    def test_repetidos(self):
        self.marca(guion(BUENA) + "\n" + guion(BUENA, n=2), "empieza igual que otro")
        self.marca(guion(BUENA), "tanda anterior", anterior=guion(BUENA))

    def test_anuncio_de_15_segundos(self):
        voz = ["Si tu bicicleta suena al pedalear, la cadena está seca.",
               "La limpiamos y la engrasamos mientras esperas, y sales rodando sin ruido.",
               "Escríbenos por WhatsApp y aparta tu turno, que te respondemos el mismo día."]
        codigo, salida = correr(guion(voz, cabeza="**Duración:** 15 s\n**Punto A:** a\n**Punto B:** b\n**Hilo visual:** c\n"))
        self.assertEqual(codigo, 0, salida)

    def test_errores_claros(self):
        codigo, salida = correr("texto sin guiones")
        self.assertEqual(codigo, 2)
        self.assertIn("No encontré guiones", salida)

    def test_archivos_con_trampa(self):
        orden = "\x1b]0;hola\x07\x1b[2J\u202e"
        codigo, salida = correr(guion(BUENA + [f"Además {orden} esto es un dato suelto para cualquiera que cocine."]))
        self.assertEqual(codigo, 1, salida)
        for c in "\x1b\x07\u202e":
            self.assertNotIn(c, salida)
        for texto in (guion(BUENA, cabeza="**Duración:** " + "9" * 6000 + " s\n"), guion(BUENA, n="9" * 6000), "\0" * 1000):
            codigo, salida = correr(texto)
            self.assertIn(codigo, (1, 2))
            self.assertNotIn("Traceback", salida)

    def test_archivo_enorme(self):
        codigo, salida = correr(guion(BUENA) * 3000)
        self.assertEqual(codigo, 2)
        self.assertIn("1 MB", salida)

    def test_no_se_cuelga(self):
        largo = " " * 200_000
        for voz in (f"a{largo}b", "mand" * 50_000, "[confirmar" * 90_000, "!" * 200_000 + " hola"):
            correr(guion([voz]))


if __name__ == "__main__":
    unittest.main()
