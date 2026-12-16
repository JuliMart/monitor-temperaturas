"""Tests unitarios para monitor.py."""

from datetime import datetime
import unittest

from monitor import calcular_resumen, detectar_eventos


def dt(hora: str) -> datetime:
    """Construye un datetime del 2026-12-15 a partir de HH:MM."""
    return datetime.strptime(f"2026-12-15 {hora}:00", "%Y-%m-%d %H:%M:%S")


def equipo_ejemplo(equipo_id: str = "EQ_TEST", limite_c: float = 8.0) -> dict:
    return {
        "equipo_id": equipo_id,
        "local": "Local Prueba",
        "nombre": "Equipo Prueba",
        "tipo": "refrigerado" if limite_c > 0 else "congelado",
        "limite_c": limite_c,
    }


class TestDetectarEventos(unittest.TestCase):
    def test_lectura_igual_al_limite_no_abre_y_si_cierra(self) -> None:
        eq = equipo_ejemplo(limite_c=8.0)
        lecturas = [
            (dt("09:00"), 8.0),   # igual al límite: no debe abrir
            (dt("09:05"), 8.1),   # sobre el límite: abre
            (dt("09:10"), 9.5),   # sigue sobre
            (dt("09:15"), 8.0),   # igual al límite: debe cerrar
            (dt("09:20"), 7.9),
        ]

        eventos = detectar_eventos(eq, lecturas)

        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0]["inicio"], dt("09:05"))
        self.assertEqual(eventos[0]["fin"], dt("09:15"))
        self.assertEqual(eventos[0]["duracion_min"], 10)

    def test_evento_abierto_al_final_del_dia(self) -> None:
        eq = equipo_ejemplo(limite_c=8.0)
        lecturas = [
            (dt("23:40"), 5.0),
            (dt("23:45"), 8.5),
            (dt("23:50"), 9.0),
            (dt("23:55"), 9.2),
        ]

        eventos = detectar_eventos(eq, lecturas)

        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0]["inicio"], dt("23:45"))
        self.assertIsNone(eventos[0]["fin"])
        self.assertIsNone(eventos[0]["duracion_min"])

    def test_limites_negativos(self) -> None:
        eq = equipo_ejemplo(equipo_id="EQ_CONG", limite_c=-15.0)
        lecturas = [
            (dt("13:00"), -19.0),
            (dt("13:05"), -15.0),  # igual a -15.0: no abre
            (dt("13:10"), -14.9),  # mayor que -15.0: abre
            (dt("13:15"), -12.0),
            (dt("13:20"), -15.0),  # igual a -15.0: cierra
            (dt("13:25"), -18.5),
        ]

        eventos = detectar_eventos(eq, lecturas)

        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0]["inicio"], dt("13:10"))
        self.assertEqual(eventos[0]["fin"], dt("13:20"))
        self.assertEqual(eventos[0]["duracion_min"], 10)

    def test_multiples_eventos_en_un_equipo(self) -> None:
        eq = equipo_ejemplo(limite_c=8.0)
        lecturas = [
            (dt("08:00"), 4.0),
            (dt("08:05"), 8.5),
            (dt("08:10"), 7.5),
            (dt("12:00"), 9.0),
            (dt("12:05"), 9.5),
            (dt("12:15"), 6.0),
        ]

        eventos = detectar_eventos(eq, lecturas)

        self.assertEqual(len(eventos), 2)
        self.assertEqual(eventos[0]["duracion_min"], 5)
        self.assertEqual(eventos[1]["duracion_min"], 15)


class TestCalcularResumen(unittest.TestCase):
    def test_estadisticas_y_marca_evento(self) -> None:
        equipos = {
            "EQ_A": equipo_ejemplo("EQ_A", limite_c=-15.0),
            "EQ_B": equipo_ejemplo("EQ_B", limite_c=8.0),
        }
        lecturas = {
            "EQ_A": [
                (dt("00:00"), -20.0),
                (dt("00:05"), -18.0),
                (dt("00:10"), -16.0),
            ],
            "EQ_B": [
                (dt("00:00"), 4.0),
                (dt("00:05"), 10.0),
                (dt("00:10"), 7.0),
            ],
        }

        resultado = calcular_resumen(equipos, lecturas)
        res_a, res_b = resultado["equipos"]

        self.assertEqual(res_a["minima_c"], -20.0)
        self.assertEqual(res_a["maxima_c"], -16.0)
        self.assertEqual(res_a["ultima_c"], -16.0)
        self.assertEqual(res_a["promedio_c"], -18.0)
        self.assertFalse(res_a["tiene_evento"])

        self.assertEqual(res_b["minima_c"], 4.0)
        self.assertEqual(res_b["maxima_c"], 10.0)
        self.assertEqual(res_b["ultima_c"], 7.0)
        self.assertEqual(res_b["promedio_c"], 7.0)
        self.assertTrue(res_b["tiene_evento"])

        self.assertEqual(len(resultado["eventos"]), 1)
        self.assertEqual(resultado["eventos"][0]["equipo_id"], "EQ_B")


if __name__ == "__main__":
    unittest.main()
