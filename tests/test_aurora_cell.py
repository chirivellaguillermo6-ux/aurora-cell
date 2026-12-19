import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import agente_investigacion
import agente_laboratorio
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
            # Sello de integridad: el informe recién generado verifica, y
            # cambiar una letra del texto hace que deje de verificar.
            self.assertIn("## Huella de integridad del informe", report)
            self.assertTrue(aurora_cell.verify_report_seal(report))
            altered = report.replace("Mayor resistencia", "Menor resistencia", 1)
            self.assertFalse(aurora_cell.verify_report_seal(altered))
            self.assertFalse(aurora_cell.verify_report_seal("sin sello"))
            # Guardado en Windows (CRLF) no es una alteración: sigue válido.
            self.assertTrue(
                aurora_cell.verify_report_seal(report.replace("\n", "\r\n"))
            )
            # El comprobador para quien recibe el informe explica el sí y el no.
            ok = aurora_cell.check_report_seal(report)
            self.assertTrue(ok["valido"])
            self.assertIn("Sello correcto", ok["mensaje"])
            bad = aurora_cell.check_report_seal(altered)
            self.assertFalse(bad["valido"])
            self.assertIn("Sello incorrecto", bad["mensaje"])
            self.assertFalse(aurora_cell.check_report_seal("")["valido"])
            self.assertIn(
                "no lleva el sello",
                aurora_cell.check_report_seal("texto suelto")["mensaje"],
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

    def test_research_agent_answers_honestly(self):
        placenta = agente_investigacion.responder_agente(
            "¿Cómo funciona la placenta y qué simulamos primero?"
        )
        self.assertEqual(placenta["tema"], "placenta")
        self.assertIn("Lo que se sabe", placenta["respuesta"])
        self.assertIn("Lo que hoy no está demostrado", placenta["respuesta"])
        self.assertIn("No promete curas", placenta["respuesta"])
        self.assertGreater(
            placenta["practica"]["rate_a"], placenta["practica"]["rate_b"]
        )
        adn = agente_investigacion.responder_agente(
            "¿Se puede programar el ADN de una célula adaptativa?"
        )
        self.assertIn(adn["tema"], ("adn-programado", "celulas-sinteticas"))
        self.assertIn("siguiente_pregunta", adn)
        ruta = agente_investigacion.ruta_investigacion()
        self.assertEqual(len(ruta), 10)
        self.assertIn("placenta", ruta[3].lower())
        self.assertIn("Ada, tu agente investigador", aurora_cell.INDEX_HTML)
        self.assertIn("/api/agente", aurora_cell.INDEX_HTML)

    def test_research_agent_knows_dna_research_and_synonyms(self):
        casos = {
            "¿Qué son las tijeras moleculares para cortar el ADN?": "crispr",
            "¿Cómo se encienden y apagan genes sin cambiar las letras?": "epigenetica",
            "¿Qué pasa cuando hay errores al copiar el ADN?": "mutaciones",
            "¿Qué es el ADN y qué hacen los genes?": "adn-genes",
            "¿Para qué sirve el grupo control en un experimento?": "diseno-experimentos",
            "¿Cómo sé si un artículo científico es fiable?": "fuentes",
            "¿Qué significa el promedio y la variabilidad?": "estadistica",
            "¿Cómo se comparan secuencias en el ordenador?": "bioinformatica",
            "¿Qué son las células madre de la médula ósea?": "medula-osea",
        }
        for pregunta, tema in casos.items():
            with self.subTest(pregunta=pregunta):
                respuesta = agente_investigacion.responder_agente(pregunta)
                self.assertEqual(respuesta["tema"], tema)
                self.assertIn("Lo que se sabe", respuesta["respuesta"])
                self.assertIn("Siguiente pregunta pequeña", respuesta["respuesta"])
                self.assertIn("No promete curas", respuesta["respuesta"])

    def test_research_agent_admits_unknown_and_has_dna_route(self):
        desconocida = agente_investigacion.responder_agente(
            "¿Qué tiempo hará mañana en Catarroja?"
        )
        self.assertEqual(desconocida["tema"], "no-lo-se-todavia")
        self.assertIn("no voy a inventar", desconocida["respuesta"])
        self.assertIn("fuentes fiables", desconocida["respuesta"])
        ruta = agente_investigacion.ruta_aprendizaje()
        self.assertEqual(len(ruta), 4)
        self.assertIn("ADN", ruta[1]["nivel"])
        self.assertTrue(any("CRISPR" in paso for paso in ruta[1]["pasos"]))
        self.assertTrue(any("Estadística" in paso for paso in ruta[3]["pasos"]))

    def test_research_agent_knows_bone_marrow(self):
        casos = [
            "¿Qué es el tuétano?",
            "¿Dónde se hace la sangre?",
            "¿Qué son las células madre de la sangre?",
            "¿Cómo es un trasplante de médula?",
            "¿Por qué baja la hemoglobina?",
            "¿Qué es la hematopoyesis?",
        ]
        for pregunta in casos:
            with self.subTest(pregunta=pregunta):
                respuesta = agente_investigacion.responder_agente(pregunta)
                self.assertEqual(respuesta["tema"], "medula-osea")
                self.assertIn("hematopoyesis", respuesta["respuesta"])
                self.assertIn("glóbulos rojos", respuesta["respuesta"])
                self.assertIn("plaquetas", respuesta["respuesta"])
                self.assertIn("no diagnostica", respuesta["respuesta"])
                self.assertIn("No promete curas", respuesta["respuesta"])
        ruta = agente_investigacion.ruta_investigacion()
        self.assertTrue(any("médula ósea" in paso for paso in ruta))
        niveles = agente_investigacion.ruta_aprendizaje()
        self.assertTrue(
            any("Médula ósea" in paso for paso in niveles[2]["pasos"])
        )


    def test_leo_cooperates_with_ada_in_private_lab(self):
        for pregunta, tema in [
            ("¿Cómo funciona la placenta y qué simulamos primero?", "placenta"),
            ("¿Dónde se hace la sangre?", "medula-osea"),
            ("¿Qué son las tijeras moleculares para cortar el ADN?", "crispr"),
        ]:
            with self.subTest(pregunta=pregunta):
                sesion = agente_laboratorio.sesion_conjunta(pregunta)
                self.assertEqual(sesion["tema"], tema)
                self.assertIn("Ada, tu agente investigador", sesion["respuesta"])
                self.assertIn("Leo, tu agente de laboratorio", sesion["respuesta"])
                self.assertIn("Conclusión conjunta de Ada y Leo", sesion["respuesta"])
                self.assertIn("laboratorio individual y privado", sesion["respuesta"].lower())
                self.assertIn("no lo ven otros usuarios", sesion["respuesta"])
                self.assertIn("datos sintéticos", sesion["respuesta"])
                self.assertIn("No promete curas", sesion["respuesta"])
                leo = sesion["leo"]
                self.assertIn("control", leo["diseno"]["control_b"].lower())
                self.assertTrue(any("Qué falta" in c for c in leo["critica"]))
                self.assertTrue(any("Qué puede fallar" in c for c in leo["critica"]))
                self.assertGreater(
                    sesion["practica"]["rate_a"], sesion["practica"]["rate_b"]
                )
                self.assertIn("Siguiente pregunta pequeña", sesion["conclusion"])
        # Leo conoce todos los temas de Ada al nivel de cooperar.
        self.assertEqual(
            set(agente_laboratorio.CONOCIMIENTO_LEO),
            set(agente_investigacion.TEMAS) | {"no-lo-se-todavia"},
        )
        self.assertIn("Leo, tu agente de laboratorio", aurora_cell.INDEX_HTML)
        self.assertIn("laboratorio individual y privado", aurora_cell.INDEX_HTML.lower())
        self.assertIn("/api/agente/conjunta", aurora_cell.INDEX_HTML)


    def test_ada_and_leo_know_synthetic_dna_designed_genes_and_tissues(self):
        casos = [
            "Quiero crear su propio ADN dentro de una célula",
            "¿Se pueden hacer sus propios genes?",
            "¿Se puede crear un tejido artificial?",
            "¿Qué es una célula artificial?",
            "¿Qué es un genoma sintético y una célula mínima?",
            "¿Cómo funciona la ingeniería de tejidos?",
        ]
        for pregunta in casos:
            with self.subTest(pregunta=pregunta):
                respuesta = agente_investigacion.responder_agente(pregunta)
                self.assertEqual(respuesta["tema"], "adn-sintetico-genes")
                self.assertIn("genomas sintéticos bacterianos", respuesta["respuesta"])
                self.assertIn("célula mínima", respuesta["respuesta"])
                self.assertIn("ingeniería de tejidos", respuesta["respuesta"])
                self.assertIn("organoides", respuesta["respuesta"])
                self.assertIn("Lo que hoy no está demostrado", respuesta["respuesta"])
                self.assertIn("laboratorio autorizado", respuesta["respuesta"])
                self.assertIn("No promete curas", respuesta["respuesta"])
        sesion = agente_laboratorio.sesion_conjunta(
            "Quiero crear tejidos dentro de una célula para crear su propio ADN y hacer sus propios genes"
        )
        self.assertEqual(sesion["tema"], "adn-sintetico-genes")
        leo = sesion["leo"]
        self.assertIn("circuito genético", leo["texto"].lower())
        self.assertIn("tejido sintético", leo["texto"].lower())
        self.assertTrue(any("oxígeno" in c for c in leo["critica"]))
        self.assertTrue(any("parada de crecimiento" in c for c in leo["critica"]))
        self.assertIn("solo puedes decir", leo["lectura_resultados"])
        self.assertIn("No demuestra", leo["lectura_resultados"])
        circuito_on = agente_laboratorio.simular_circuito_genetico(True)
        circuito_off = agente_laboratorio.simular_circuito_genetico(False)
        self.assertGreater(circuito_on[-1]["valor"], circuito_off[-1]["valor"])
        tejido_a = agente_laboratorio.simular_crecimiento_tejido(0.48, 12)
        tejido_b = agente_laboratorio.simular_crecimiento_tejido(0.22, 12)
        self.assertGreater(tejido_a[-1]["valor"], tejido_b[-1]["valor"])
        self.assertGreater(
            leo["simulaciones"]["circuito_genetico"]["final_a"],
            leo["simulaciones"]["circuito_genetico"]["final_b"],
        )
        self.assertGreater(
            leo["simulaciones"]["tejido_sintetico"]["final_a"],
            leo["simulaciones"]["tejido_sintetico"]["final_b"],
        )
        ruta = agente_investigacion.ruta_investigacion()
        self.assertTrue(any("genomas sintéticos" in paso for paso in ruta))
        niveles = agente_investigacion.ruta_aprendizaje()
        self.assertTrue(
            any("ADN sintético" in paso for paso in niveles[3]["pasos"])
        )


    def test_ada_and_leo_cover_full_program_topics(self):
        casos = {
            "¿Cómo es una célula por dentro, de qué está compuesta y por qué?": "interior-celula",
            "¿Cuántos tipos de células hay y a qué se dedica cada una?": "tipos-celulas",
            "¿Qué son exactamente los 46 cromosomas?": "cromosomas",
            "¿Cómo crece una célula y cómo se divide?": "crecimiento-division",
            "¿Cómo se lee un gen y se fabrica una proteína?": "lectura-gen",
            "¿Cómo detectan las células una sustancia?": "sensores-celulares",
            "¿Qué es un circuito genético de dos señales?": "circuitos-geneticos",
            "¿Qué es un tejido?": "tejidos",
            "¿Qué se sabe de la placenta artificial?": "placenta-artificial",
            "¿Qué es la leucemia en general?": "leucemia-general",
            "¿Qué anomalías puede haber y cómo mejorar un experimento?": "anomalias-mejora",
            "¿Se pueden programar las células y hasta dónde se puede llegar?": "adn-programado",
        }
        self.assertEqual(len(agente_investigacion.TEMAS), 32)
        for pregunta, tema in casos.items():
            with self.subTest(pregunta=pregunta):
                sesion = agente_laboratorio.sesion_conjunta(pregunta)
                self.assertEqual(sesion["tema"], tema)
                self.assertIn("Lo que se sabe", sesion["respuesta"])
                self.assertIn("Lo que hoy no está demostrado", sesion["respuesta"])
                self.assertIn("No promete curas", sesion["respuesta"])
                self.assertTrue(sesion["leo"]["diseno"]["fallos_y_mejoras"])
                self.assertTrue(
                    any("Cómo mejorarlo" in c for c in sesion["leo"]["critica"])
                )
        cromosomas = agente_investigacion.responder_agente(
            "¿Qué son exactamente los 46 cromosomas?"
        )
        self.assertIn("46 cromosomas", cromosomas["respuesta"])
        self.assertIn("23 pares", cromosomas["respuesta"])
        leucemia = agente_investigacion.responder_agente(
            "¿Qué es la leucemia en general?"
        )
        self.assertIn("no diagnostica", leucemia["respuesta"])


    def test_anomaly_detector_flags_contrary_results_with_numbers(self):
        def growth_series(label, rate):
            return {"label": label,
                    "points": aurora_cell.simulate_growth(1.0, rate, 10.0, 10.0),
                    "time_key": "t_days", "value_key": "value",
                    "time_unit": " días"}

        # Normal: A con mayor ritmo va delante siempre, sin anomalías.
        normal = aurora_cell.find_anomalies(
            [growth_series("A", 0.55), growth_series("B", 0.35)],
            expected_leader="A", expected_reason="mayor ritmo de crecimiento",
        )
        self.assertEqual(normal, [])
        # Entrelazado: ritmos intercambiados dan el resultado espejo y
        # tampoco son anomalía si lo esperado sigue a los parámetros.
        swapped = aurora_cell.find_anomalies(
            [growth_series("A", 0.35), growth_series("B", 0.55)],
            expected_leader="B", expected_reason="mayor ritmo de crecimiento",
        )
        self.assertEqual(swapped, [])
        # Bajada contraria plantada: se detecta con sus números.
        altered = growth_series("A", 0.55)
        altered["points"] = [dict(p) for p in altered["points"]]
        altered["points"][16]["value"] = 5.0
        found = aurora_cell.find_anomalies(
            [altered, growth_series("B", 0.35)],
            expected_leader="A", expected_reason="mayor ritmo de crecimiento",
        )
        self.assertTrue(any(a["tipo"] == "bajada-contraria" for a in found))
        self.assertTrue(any("6.347793" in a["mensaje"] for a in found))
        # Resultado contrario: esperar A delante cuando B tiene más ritmo.
        contrary = aurora_cell.find_anomalies(
            [growth_series("A", 0.35), growth_series("B", 0.55)],
            expected_leader="A", expected_reason="mayor ritmo de crecimiento",
        )
        self.assertTrue(any(a["tipo"] == "resultado-contrario" for a in contrary))
        # Y el informe del laboratorio incluye la sección, sin anomalías.
        with tempfile.TemporaryDirectory() as tmp:
            db = aurora_cell.connect(Path(tmp) / "test.sqlite3")
            result = aurora_cell.run_lab_scenario(db, "placenta")
            self.assertIn("## Anomalías a estudiar", result["report"])
            self.assertIn("Sin anomalías", result["report"])
            db.close()


    def test_sensitivity_check_shows_if_conclusion_holds(self):
        check_a = aurora_cell.sensitivity_check_growth(1.0, 0.55, 10.0, 10.0)
        check_b = aurora_cell.sensitivity_check_growth(1.0, 0.35, 10.0, 10.0)
        self.assertAlmostEqual(check_a["final_base"], 9.645239, places=6)
        self.assertAlmostEqual(check_a["final_menos"], 9.400699, places=6)
        self.assertAlmostEqual(check_a["final_mas"], 9.792202, places=6)
        # Lo contrario a lo esperado: el mismo +10 % mueve menos a A,
        # que ya está cerca de la capacidad máxima, que a B.
        self.assertLess(check_a["delta_mas"], check_b["delta_mas"])
        # La conclusión A delante aguanta el peor cruce ±10 %.
        self.assertGreater(check_a["final_menos"], check_b["final_mas"])
        with self.assertRaises(ValueError):
            aurora_cell.sensitivity_check_growth(1.0, 0.55, 10.0, 10.0, 1.5)
        with tempfile.TemporaryDirectory() as tmp:
            db = aurora_cell.connect(Path(tmp) / "test.sqlite3")
            result = aurora_cell.run_lab_scenario(db, "placenta")
            self.assertIn("## ¿Y si cambia solo una cosa?", result["report"])
            self.assertIn("La conclusión aguanta", result["report"])
            self.assertIn("Lo contrario a lo esperado", result["report"])
            db.close()


if __name__ == "__main__":
    unittest.main()
