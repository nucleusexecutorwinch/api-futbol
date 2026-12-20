"""Pruebas sin red: usan tests/fixtures, un recorte de openfootball (CC0)."""

import io
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

from apifutbol import FuenteError, cargar, marcador, partidos, tabla
from apifutbol.cli import main

FIXTURES = str(Path(__file__).parent / "fixtures")


class Pruebas(unittest.TestCase):
    def setUp(self):
        self.liga = cargar("laliga", "2024-25", base=FIXTURES)
        self.mx = cargar("ligamx", "2024-25", base=FIXTURES)

    def test_carga_por_alias(self):
        self.assertEqual(len(self.liga["matches"]), 30)
        self.assertEqual(cargar("es.1", "2024-25", base=FIXTURES), self.liga)

    def test_fuente_inexistente(self):
        with self.assertRaises(FuenteError):
            cargar("laliga", "1999-00", base=FIXTURES)

    def test_filtro_por_equipo_sin_tildes(self):
        barca = partidos(self.liga, equipo="barcelona")
        # FC Barcelona (3) + RCD Espanyol de Barcelona (3)
        self.assertEqual(len(barca), 6)
        self.assertEqual(len(partidos(self.liga, equipo="FC Barcelona")), 3)
        self.assertEqual(len(partidos(self.liga, equipo="real sociedad de futbol")), 3)

    def test_marcador_formatos(self):
        self.assertEqual(marcador({"score": {"ft": [1, 2]}}), (1, 2))
        self.assertEqual(marcador({"score": [0, 0]}), (0, 0))
        self.assertIsNone(marcador({"round": "Matchday 9"}))

    def test_tabla_laliga_tres_jornadas(self):
        t = tabla(self.liga)
        self.assertEqual(t[0]["equipo"], "FC Barcelona")
        self.assertEqual((t[0]["pj"], t[0]["pts"]), (3, 9))
        self.assertEqual(t[1]["equipo"], "Villarreal CF")
        self.assertEqual(t[1]["pts"], 7)
        self.assertEqual(sum(f["gf"] for f in t), sum(f["gc"] for f in t))
        self.assertEqual(sum(f["gf"] for f in t), 70)

    def test_liga_mx_por_torneo(self):
        ap = tabla(self.mx, torneo="apertura")
        cl = tabla(self.mx, torneo="clausura")
        self.assertEqual(len(ap[0:]), 18)
        self.assertTrue(all(f["pj"] in (1, 2) for f in ap))
        self.assertEqual(len(cl), 18)
        # la final de liguilla no entra en la tabla
        self.assertEqual(sum(f["pj"] for f in cl), 18)

    def test_cli_resultados(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["resultados", "laliga", "2024-25", "--fuente", FIXTURES,
                         "--equipo", "FC Barcelona", "--jornada", "1"])
        self.assertEqual(code, 0)
        self.assertIn("Valencia CF 1-2 FC Barcelona", out.getvalue())

    def test_cli_tabla_liga_mx_pide_torneo(self):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = main(["tabla", "ligamx", "2024-25", "--fuente", FIXTURES])
        self.assertEqual(code, 1)
        self.assertIn("--torneo", err.getvalue())


if __name__ == "__main__":
    unittest.main()
