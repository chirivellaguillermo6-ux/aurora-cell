import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import aurora_cell


class AuroraCellTest(unittest.TestCase):
    def test_rc_simulation_reaches_source_voltage(self):
        points = aurora_cell.simulate_rc(1000, 0.001, 5, 10)
        self.assertEqual(points[0]["voltage_v"], 0)
        self.assertAlmostEqual(points[-1]["voltage_v"], 5, places=3)

    def test_documented_flow_and_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = aurora_cell.connect(Path(tmp) / "test.sqlite3")
            project_id = aurora_cell.create_project(
                db, "RC", "¿Qué cambia?", "Mayor resistencia, carga más lenta."
            )
            dataset = aurora_cell.add_dataset(
                db, project_id, "sinteticos.csv", "tiempo_s,tension_v\n0,0\n1,3.16\n"
            )
            self.assertEqual(dataset["rows"], 2)
            self.assertEqual(len(dataset["sha256"]), 64)
            sim_a = aurora_cell.add_simulation(db, project_id, "A", 1000, 0.001, 5, 5)
            sim_b = aurora_cell.add_simulation(db, project_id, "B", 2000, 0.001, 5, 5)
            self.assertEqual(sim_a["summary"]["tau_s"], 1.0)
            self.assertEqual(sim_b["summary"]["tau_s"], 2.0)
            self.assertGreater(
                sim_a["summary"]["final_voltage_v"], sim_b["summary"]["final_voltage_v"]
            )
            report = aurora_cell.build_report(db, project_id)
            self.assertIn("SHA-256", report)
            self.assertIn("A: R=1000", report)
            self.assertIn("B: R=2000", report)
            self.assertIn("Proyecto creado:", report)
            self.assertIn("importado:", report)
            self.assertIn("ejecutada:", report)
            self.assertIn("## Comparación", report)
            self.assertIn("| A | 1.0 |", report)
            self.assertIn("| B | 2.0 |", report)
            self.assertIn("Carga más rápida (menor τ): A", report)
            self.assertIn("Diferencia de tensión final", report)
            # Repetibilidad: repetir desde los parámetros coincide, y un
            # punto alterado se detecta.
            self.assertIn(
                "Repetibilidad comprobada al generar el informe: sí", report
            )
            self.assertTrue(
                aurora_cell.verify_simulation(1000, 0.001, 5, 5, sim_a["points"])
            )
            tampered = [dict(p) for p in sim_a["points"]]
            tampered[-1]["voltage_v"] = 0
            self.assertFalse(
                aurora_cell.verify_simulation(1000, 0.001, 5, 5, tampered)
            )
            exported = aurora_cell.build_simulations_csv(db, project_id)
            lines = exported.strip().splitlines()
            self.assertEqual(
                lines[0],
                "condicion,resistencia_ohm,capacidad_farad,"
                "tension_fuente_v,tiempo_s,tension_v",
            )
            # 26 puntos por simulación (0 a 5 s) y dos condiciones.
            self.assertEqual(len(lines), 1 + 2 * 26)
            self.assertTrue(lines[1].startswith("A,1000"))
            self.assertTrue(lines[-1].startswith("B,2000"))
            final_a = float(lines[26].rsplit(",", 1)[1])
            final_b = float(lines[-1].rsplit(",", 1)[1])
            self.assertGreater(final_a, final_b)
            db.close()

    def test_research_scenarios_are_synthetic_and_traceable(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = aurora_cell.connect(Path(tmp) / "test.sqlite3")
            for key in ("placenta", "medula-osea-leucemia"):
                result = aurora_cell.create_research_scenario(db, key)
                self.assertEqual(result["dataset"]["rows"], 8)
                self.assertEqual(len(result["dataset"]["sha256"]), 64)
                self.assertIn("sintétic", result["caution"].lower())
                report = aurora_cell.build_report(db, result["id"])
                self.assertIn(result["name"], report)
                self.assertIn("Variables a registrar", report)
                self.assertIn("no es un resultado médico", report)
            with self.assertRaises(ValueError):
                aurora_cell.create_research_scenario(db, "no-existe")
            db.close()

    def test_lab_scenario_runs_end_to_end(self):
        points = aurora_cell.simulate_growth(1.0, 0.55, 10.0, 10.0)
        self.assertEqual(points[0]["value"], 1.0)
        self.assertLess(points[-1]["value"], 10.0)
        self.assertGreater(points[-1]["value"], 9.0)
        self.assertTrue(aurora_cell.verify_growth(1.0, 0.55, 10.0, 10.0, points))
        tampered = [dict(p) for p in points]
        tampered[-1]["value"] = 0
        self.assertFalse(aurora_cell.verify_growth(1.0, 0.55, 10.0, 10.0, tampered))
        with tempfile.TemporaryDirectory() as tmp:
            db = aurora_cell.connect(Path(tmp) / "test.sqlite3")
            result = aurora_cell.run_lab_scenario(db, "medula-osea-leucemia")
            self.assertEqual(result["faster"], "A")
            self.assertGreater(result["A"]["final_value"], result["B"]["final_value"])
            self.assertIn("Laboratorio de crecimiento celular", result["report"])
            self.assertIn("sí, coincide punto por punto", result["report"])
            self.assertIn("no es un resultado médico", result["report"])
            exported = aurora_cell.build_growth_csv(db, result["id"])
            lines = exported.strip().splitlines()
            self.assertEqual(
                lines[0],
                "condicion,escenario,valor_inicial,ritmo_por_dia,"
                "capacidad,tiempo_dias,valor_relativo_sintetico",
            )
            # 31 puntos por condición (0 a 10 días) y dos condiciones.
            self.assertEqual(len(lines), 1 + 2 * 31)
            self.assertTrue(lines[1].startswith("A,medula-osea-leucemia,"))
            self.assertTrue(lines[-1].startswith("B,medula-osea-leucemia,"))
            final_a = float(lines[31].rsplit(",", 1)[1])
            final_b = float(lines[-1].rsplit(",", 1)[1])
            self.assertGreater(final_a, final_b)
            db.close()


if __name__ == "__main__":
    unittest.main()
