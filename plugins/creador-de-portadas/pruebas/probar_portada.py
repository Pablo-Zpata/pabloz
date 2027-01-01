"""Pruebas de portada.py con videos y fotos de mentira. Necesita Pillow y ffmpeg.   python3 probar_portada.py"""
import hashlib, json, subprocess, sys, tempfile, unittest
from pathlib import Path
S = Path(__file__).resolve().parent.parent / "skills/portada/scripts"
sys.path.insert(0, str(S))
import portada as P  # noqa: E402

if not P.Image or not P.ffmpeg():
    P.cmd_revisar()


def correr(*a, **k):
    return subprocess.run([sys.executable, str(S / "portada.py"), *map(str, a)], capture_output=True, text=True, encoding="utf-8", timeout=90, **k)


class Portada(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.t = tempfile.TemporaryDirectory(); c.d = Path(c.t.name) / "mis vídeos ñ"; c.d.mkdir()
        c.v = c.d / "el vídeo.mp4"; c.mudo = c.d / "-mudo.mp4"
        P.correr("-f", "lavfi", "-i", "testsrc2=s=360x640:r=25:d=2", "-f", "lavfi", "-i", "sine=d=2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", c.v)
        P.correr("-i", c.v, "-an", "-c", "copy", c.mudo)
        f = P.Image.new("RGB", (800, 600), "#336699"); P.ImageDraw.Draw(f).ellipse((300, 200, 500, 400), fill="#FFEE00"); f.save(c.d / "foto.png")

    @classmethod
    def tearDownClass(c):
        c.t.cleanup()

    def armar(self, *opciones, **mas):
        f = self.d / "p.json"; f.write_text(json.dumps({"video": self.v.name, "opciones": opciones, **mas}), encoding="utf-8")
        return correr("armar", f)

    def bien(self, r):
        self.assertEqual(r.returncode, 0, r.stderr); return json.loads(r.stdout)

    def test_revisar(self):
        self.assertIn("Todo listo", correr("revisar").stdout); self.assertFalse(P.abre(self.d / "foto.png"))

    def test_escenas_y_cuadricula(self):
        self.assertTrue(Path(self.bien(correr("escenas", self.v, "--salida", self.d / "h"))["hoja"]).exists())
        for a in ((self.v, 1.2), (self.d / "foto.png",)):
            self.assertTrue(Path(self.bien(correr("escena", *a, "--salida", self.d / "h"))["escena"]).exists())

    def test_todas_las_capas(self):
        im = {"tipo": "imagen", "imagen": "foto.png"}
        r = self.bien(self.armar(
            {"fondo": {"segundo": 1, "zona": [0.2, 0.2, 0.8, 0.5], "espejo": True, "tinte": "#FF0000", "brillo": 0.8}, "capas": [
                {**im, "recorte": "fondo", "contorno": 0.01, "giro": 5}, {**im, "recorte": [[0.3, 0.3], [0.7, 0.3], [0.5, 0.7]], "x": 1.4}, {**im, "recorte": "circulo"},
                {**im, "recorte": "redondeado", "ancho": 9}, {**im, "bordes_suaves": True}, {"tipo": "degradado"}, {"tipo": "degradado", "desde": "derecha"},
                {"tipo": "difuminar", "zona": [0, 0.7, 1, 0.8]}, {"tipo": "forma", "forma": "flecha", "de": [0, 0], "a": [1, 1]}, {"tipo": "forma", "forma": "rayos"},
                {"tipo": "forma", "forma": "circulo", "hueco": True}, {"tipo": "forma", "giro": 20, "radio": 0.5},
                {"tipo": "texto", "texto": "¿Qué *pasó*|aquí?", "giro": 8, "llenar": True}, {"tipo": "texto", "texto": "Ñandú", "caja": "#fff", "color": "#000", "fuente": "serif", "y": 0.75}]},
            {"fondo": {"color": "#102030", "color2": "#90A0B0"}, "capas": [{"tipo": "texto", "texto": "Otra"}]}))
        for f in r["portadas"]:
            self.assertEqual(P.Image.open(f).size, (1080, 1920))
        self.assertTrue(Path(r["en_pequeno"]).exists())
        r = self.bien(self.armar({"fondo": {"segundo": 1}, "capas": [{"tipo": "texto", "texto": "Hola"}]}, formato="horizontal", nombre="h"))
        self.assertEqual(P.Image.open(r["portadas"][0]).size, (1280, 720))

    def test_zona_no_deforma(self):
        for z in ([0, 0, 0.1, 1], [0.9, 0.9, 1, 1], None):
            r = P.recortar_zona(P.Image.new("RGB", (1600, 900)), z, 1080 / 1920); self.assertAlmostEqual(r.width / r.height, 0.5625, delta=0.02)

    def test_recorte_deja_el_sujeto(self):
        m = P.quitar_fondo(P.Image.open(self.d / "foto.png"), 40)
        self.assertGreater(m.getpixel((400, 300)), 240); self.assertLess(m.getpixel((20, 20)), 10)

    def test_el_texto_cabe(self):
        for texto in ("electroencefalografista", "¿Cuánto te *cuesta* de verdad?", "ÁÉÍÓÚÜÑ ¿¡"):
            for llenar in (True, False):
                L = P.acomodar(P.palabras_de(texto, True), "anton", 900, 480, 1.12, llenar)
                self.assertLessEqual(max(P.ancho_de(f, l) for f, _, l in L), 900); self.assertLessEqual(sum(s for _, s, _ in L) * 1.12, 480)

    def test_resalte(self):
        self.assertEqual(P.palabras_de("¿*siete años* ya?|sí", False), [[[("¿", False), ("siete", True)], [("años", True)], [("ya?", False)]], [[("sí", False)]]])

    def avisos(self, *capas, **fondo):
        return " ".join(self.bien(self.armar({"fondo": fondo or {"segundo": 1}, "capas": list(capas)}))["avisos"].get("1", []))

    def test_avisa_las_fallas(self):
        t = lambda x, **k: {"tipo": "texto", "texto": x, **k}
        self.assertEqual(self.avisos(t("Ombligo", y=0.4, alto=0.3)), "")
        self.assertIn("No tiene título", self.avisos())
        self.assertIn("no se lee", self.avisos(t("nota al pie", alto=0.02)))
        self.assertIn("cortado", self.avisos(t("Arriba", y=0.06, alto=0.1)))
        self.assertIn("se confunde", self.avisos(t("Hola", borde=False, color="#222222", resalte="#222222"), color="#111111"))
        self.assertIn("se montan", self.avisos(t("Hola", y=0.5), t("Adiós", y=0.52)))
        self.assertIn("se montan", self.avisos(t("Arriba", y=0.35, alto=0.1, ancho=0.5), t("Caja", y=0.43, alto=0.12, caja="#FF0000")))
        self.assertIn("10 palabras", self.avisos(t("uno dos tres cuatro cinco seis siete ocho nueve diez")))
        self.assertIn("hueco vacío abajo", self.avisos(t("Hola", y=0.25, alto=0.2), color="#334455"))

    def test_avisa_plantilla_repetida(self):
        o = {"fondo": {"segundo": 1}, "capas": [{"tipo": "texto", "texto": "Hola"}]}
        self.assertEqual(len(self.bien(self.armar(o, o))["entre_ellas"]), 1)

    def test_poner_no_toca_el_original(self):
        antes = hashlib.md5(self.v.read_bytes()).hexdigest()
        for v in (self.v, self.mudo, self.v):
            r = self.bien(correr("poner", v, self.d / "foto.png")); self.assertAlmostEqual(r["duracion"], 2.3, delta=0.15)
        self.assertIn("con-portada-2", r["video"])
        self.assertEqual(antes, hashlib.md5(self.v.read_bytes()).hexdigest())

    def test_nombres_raros(self):   # un archivo que empieza por «-» no se toma como una orden de ffmpeg
        self.bien(correr("escenas", "./-mudo.mp4", "--salida", "h2", cwd=self.d)); self.bien(correr("escenas", "-mudo.mp4", "--salida", "h2", cwd=self.d))

    def test_video_falso(self):   # una lista que apunta a otro archivo, con nombre de video
        for texto in (f"ffconcat version 1.0\nfile '{self.mudo.name}'\n", f"#EXTM3U\n#EXTINF:2,\n{self.v.name}\n#EXT-X-ENDLIST\n"):
            (self.d / "falso.mp4").write_text(texto, encoding="utf-8")
            self.assertIn("no parece un video", correr("escena", self.d / "falso.mp4", 1, "--salida", self.d / "h3").stderr)

    def test_no_reemplaza_lo_ajeno(self):
        mia = self.d / "ajena-1.jpg"; P.Image.new("RGB", (9, 9)).save(mia); antes = mia.read_bytes(); o = {"fondo": {"segundo": 1}, "capas": [{"tipo": "texto", "texto": "Hola"}]}
        self.assertIn("Ya existe", self.armar(o, nombre="ajena").stderr); self.assertEqual(antes, mia.read_bytes())
        self.bien(self.armar(o, nombre="propia")); self.bien(self.armar(o, nombre="propia"))

    def test_errores_claros(self):
        t = {"tipo": "texto", "texto": "x"}; (self.d / "mal.json").write_text("[" * 100000)
        malos = [correr("escenas", "no.mp4"), correr("escenas", self.d / "foto.png"), correr("escena", self.v, "abc"), correr("armar", "no.json"), correr("armar", self.d / "mal.json"), correr("poner", self.v, "no.jpg"),
                 correr("escenas", "https://example.com/v.mp4"), self.armar(), self.armar("x"), self.armar(*[{}] * 9), self.armar({"capas": "x"}), self.armar({"capas": [t] * 41}), self.armar({"capas": [{"tipo": "raro"}]}),
                 self.armar({"capas": [{**t, "x": "a"}]}), self.armar({"capas": [{**t, "color": "nada"}]}), self.armar({"capas": [{**t, "texto": ""}]}), self.armar({"capas": [{"tipo": "imagen"}]}),
                 self.armar({"fondo": {"segundo": 1, "zona": [0.5, 0, 0.2, 1]}}), self.armar({"capas": [{"tipo": "forma", "forma": "flecha"}]}), self.armar({"capas": [t]}, nombre="../../fuera"), self.armar({"capas": [{**t, "y": float("nan")}]})]
        for i, r in enumerate(malos):
            self.assertNotEqual(r.returncode, 0, i); self.assertNotIn("Traceback", r.stderr, i); self.assertTrue(r.stderr.strip(), i)


if __name__ == "__main__":
    unittest.main()
