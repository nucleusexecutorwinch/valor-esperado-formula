import json
import math
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import ev  # noqa: E402


class Momios(unittest.TestCase):
    def test_americano(self):
        self.assertEqual(ev.americano_a_decimal("+150"), 2.5)
        self.assertEqual(ev.americano_a_decimal(-200), 1.5)
        self.assertEqual(ev.americano_a_decimal("+100"), ev.americano_a_decimal("-100"))
        self.assertEqual(ev.americano_a_decimal("+1,500"), 16.0)

    def test_americano_invalido(self):
        for malo in ("", "0", "+99", "-50", "110.5", "abc", "1,5"):
            with self.subTest(malo=malo), self.assertRaises(ValueError):
                ev.americano_a_decimal(malo)

    def test_decimal(self):
        self.assertEqual(ev.cuota_decimal("2.50", "decimal"), 2.5)
        for malo in ("1", "0.9", "2,50", "-2", "nan", "inf"):
            with self.subTest(malo=malo), self.assertRaises(ValueError):
                ev.leer_decimal(malo)


class ValorEsperado(unittest.TestCase):
    def test_mismos_numeros_que_la_pagina(self):
        # 100 a +150 con 36, 38, 40, 42 y 44%
        for p, esperado in ((0.36, -10), (0.38, -5), (0.40, 0), (0.42, 5), (0.44, 10)):
            self.assertAlmostEqual(ev.valor_esperado(p, 2.5), esperado)

    def test_menos_110_a_cara_o_cruz(self):
        cuota = ev.americano_a_decimal("-110")
        self.assertAlmostEqual(ev.valor_esperado(0.5, cuota, 110), -5)
        self.assertEqual(round(ev.valor_esperado(0.5, cuota), 2), -4.55)

    def test_equilibrio(self):
        self.assertAlmostEqual(ev.valor_esperado(ev.equilibrio(1.8), 1.8), 0)

    def test_entradas_invalidas(self):
        for args in ((-0.1, 2), (1.1, 2), (0.5, 1), (0.5, 2, 0), (0.5, 2, -5)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                ev.valor_esperado(*args)

    def test_tabla(self):
        self.assertAlmostEqual(ev.valor_esperado_tabla([(40, 1 / 6), (-10, 5 / 6)]), -10 / 6)
        with self.assertRaises(ValueError):
            ev.valor_esperado_tabla([(40, 0.5), (-10, 0.4)])


class Margen(unittest.TestCase):
    PARTIDO = [2.5, 3.3, 2.8]  # +150 / +230 / +180

    def test_margen_de_la_pagina(self):
        self.assertEqual(round(100 * ev.margen(self.PARTIDO), 2), 6.02)

    def test_proporcional_iguala_el_ev(self):
        for c, p in zip(self.PARTIDO, ev.sin_margen(self.PARTIDO)):
            self.assertEqual(round(ev.valor_esperado(p, c), 2), -5.68)

    def test_potencia(self):
        cuotas = [1.8, 3.6, 4.4]
        probs = ev.sin_margen(cuotas, "potencia")
        self.assertAlmostEqual(sum(probs), 1)
        evs = [ev.valor_esperado(p, c) for c, p in zip(cuotas, probs)]
        self.assertTrue(evs[0] > evs[1] > evs[2])
        k = [math.log(p) / math.log(1 / c) for c, p in zip(cuotas, probs)]
        self.assertAlmostEqual(min(k), max(k))

    def test_ev_con_margen(self):
        self.assertAlmostEqual(ev.ev_con_margen(ev.margen([21 / 11, 21 / 11])), -1 / 22)
        self.assertAlmostEqual(ev.ev_con_margen(0.05, 3), (1 / 1.05) ** 3 - 1)


@unittest.skipUnless(shutil.which("node"), "Node no está instalado")
class Paridad(unittest.TestCase):
    """El JavaScript de index.html debe dar lo mismo que ev.py."""

    def test_paridad(self):
        html = (RAIZ / "index.html").read_text(encoding="utf-8")
        nucleo = re.search(r"// inicio del núcleo(.*?)// fin del núcleo", html, re.S).group(1)
        codigo = nucleo + """
        const c = ['-125', '+260', '+340'].map(m => cuotaDecimal(m, 'americano'));
        let rechazados = 0;
        for (const m of ['', '+99', '110.5', '1,5']) {
          try { cuotaDecimal(m, 'americano'); } catch (e) { rechazados++; }
        }
        console.log(JSON.stringify({c, m: margen(c), a: sinMargen(c, 'proporcional'),
          b: sinMargen(c, 'potencia'), ev: valorEsperado(0.43, 2.2, 200), rechazados}));
        """
        salida = subprocess.run(["node", "-e", codigo], capture_output=True, text=True, check=True)
        js = json.loads(salida.stdout)
        cuotas = [ev.americano_a_decimal(m) for m in ("-125", "+260", "+340")]
        for x, y in zip(js["c"] + js["a"] + js["b"],
                        cuotas + ev.sin_margen(cuotas) + ev.sin_margen(cuotas, "potencia")):
            self.assertAlmostEqual(x, y)
        self.assertAlmostEqual(js["m"], ev.margen(cuotas))
        self.assertAlmostEqual(js["ev"], ev.valor_esperado(0.43, 2.2, 200))
        self.assertEqual(js["rechazados"], 4)


if __name__ == "__main__":
    unittest.main()
