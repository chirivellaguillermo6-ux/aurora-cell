"""Aurora Cell: prototipo local construido desde la documentación del proyecto.

Implementa el recorrido documentado: proyecto, pregunta e hipótesis, importación
CSV sintética, simulación RC A/B, revisión e informe con procedencia.
Solo usa la biblioteca estándar de Python.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
import sqlite3
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from agente_investigacion import responder_agente, ruta_investigacion
from agente_laboratorio import sesion_conjunta

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "aurora_cell.sqlite3"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db = sqlite3.connect(db_path)
    db.row_factory = sqlite3.Row
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            question TEXT NOT NULL,
            hypothesis TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS datasets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL REFERENCES projects(id),
            filename TEXT NOT NULL,
            sha256 TEXT NOT NULL,
            rows_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS simulations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL REFERENCES projects(id),
            label TEXT NOT NULL,
            resistance_ohm REAL NOT NULL,
            capacitance_farad REAL NOT NULL,
            source_voltage REAL NOT NULL,
            duration_s REAL NOT NULL,
            points_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL REFERENCES projects(id),
            note TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS growth_simulations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL REFERENCES projects(id),
            label TEXT NOT NULL,
            scenario TEXT NOT NULL,
            initial_value REAL NOT NULL,
            growth_rate REAL NOT NULL,
            capacity REAL NOT NULL,
            duration_days REAL NOT NULL,
            points_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )
    return db


def simulate_rc(resistance_ohm: float, capacitance_farad: float,
                source_voltage: float, duration_s: float, steps: int = 25):
    if resistance_ohm <= 0 or capacitance_farad <= 0 or duration_s <= 0:
        raise ValueError("Resistencia, capacidad y duración deben ser positivas")
    tau = resistance_ohm * capacitance_farad
    points = []
    for i in range(steps + 1):
        t = duration_s * i / steps
        voltage = source_voltage * (1 - math.exp(-t / tau))
        points.append({"t_s": round(t, 6), "voltage_v": round(voltage, 6)})
    return points


def verify_simulation(resistance_ohm, capacitance_farad, source_voltage,
                      duration_s, stored_points):
    """Repite la simulación desde sus parámetros y comprueba el resultado.

    Devuelve True solo si la repetición coincide punto por punto con los
    puntos guardados: así el informe no solo afirma que un resultado puede
    repetirse, lo comprueba en cada generación.
    """
    if not stored_points:
        return False
    try:
        repeated = simulate_rc(
            resistance_ohm, capacitance_farad, source_voltage, duration_s,
            steps=max(len(stored_points) - 1, 1),
        )
    except ValueError:
        return False
    return repeated == stored_points


def summarize_simulation(resistance_ohm, capacitance_farad, source_voltage, points):
    """Resumen comparable de una simulación: rapidez y resultado final."""
    final = points[-1]["voltage_v"] if points else 0
    return {
        "tau_s": round(resistance_ohm * capacitance_farad, 6),
        "final_voltage_v": final,
        "percent_of_source": round(100 * final / source_voltage, 2) if source_voltage else 0,
    }


# --- Laboratorio de crecimiento celular (modelo logístico, sintético) ---
# Herramienta ejecutable para comparar condiciones A/B de crecimiento con
# unidades relativas inventadas: sirve para practicar el método completo
# (parámetros, comparación, repetibilidad, informe) antes de trabajar con
# datos reales autorizados. No describe tejido ni pacientes reales.

def simulate_growth(initial_value, growth_rate, capacity, duration_days,
                    steps: int = 30):
    """Crecimiento logístico: rápido al principio, se frena al acercarse
    a la capacidad máxima del medio."""
    if initial_value <= 0 or growth_rate <= 0 or capacity <= initial_value \
            or duration_days <= 0:
        raise ValueError(
            "Valor inicial, ritmo y duración deben ser positivos y la "
            "capacidad debe superar el valor inicial"
        )
    points = []
    for i in range(steps + 1):
        t = duration_days * i / steps
        value = capacity / (
            1 + ((capacity - initial_value) / initial_value)
            * math.exp(-growth_rate * t)
        )
        points.append({"t_days": round(t, 6), "value": round(value, 6)})
    return points


def verify_growth(initial_value, growth_rate, capacity, duration_days,
                  stored_points):
    if not stored_points:
        return False
    try:
        repeated = simulate_growth(
            initial_value, growth_rate, capacity, duration_days,
            steps=max(len(stored_points) - 1, 1),
        )
    except ValueError:
        return False
    return repeated == stored_points


def summarize_growth(capacity, points):
    final = points[-1]["value"] if points else 0
    half = next((p["t_days"] for p in points if p["value"] >= capacity / 2), None)
    return {
        "final_value": final,
        "percent_of_capacity": round(100 * final / capacity, 2) if capacity else 0,
        "days_to_half_capacity": half,
    }


def sensitivity_check_growth(initial_value, growth_rate, capacity,
                             duration_days, variation=0.10):
    """¿Y si cambia solo una cosa? Repite el crecimiento variando solo el
    ritmo un ±10 % (o el porcentaje pedido) y dejando todo lo demás igual.

    Sirve para saber si una conclusión aguanta un cambio pequeño de un
    parámetro o si se cae en cuanto algo se mueve: si el resultado apenas
    cambia, la conclusión es firme; si cambia mucho, hay que estudiar ese
    parámetro antes de concluir. También enseña lo contrario a lo que uno
    espera: el mismo +10 % no mueve igual a quien ya está cerca de la
    capacidad máxima (se frena contra el tope) que a quien aún va lejos.
    """
    if not 0 < variation < 1:
        raise ValueError("La variación debe estar entre 0 y 1 (por ejemplo 0.10)")
    finals = {}
    for name, factor in (("menos", 1 - variation), ("base", 1.0),
                         ("mas", 1 + variation)):
        points = simulate_growth(
            initial_value, growth_rate * factor, capacity, duration_days
        )
        finals[name] = points[-1]["value"]
    return {
        "variation_percent": round(100 * variation, 2),
        "rate_menos": round(growth_rate * (1 - variation), 6),
        "rate_base": growth_rate,
        "rate_mas": round(growth_rate * (1 + variation), 6),
        "final_menos": finals["menos"],
        "final_base": finals["base"],
        "final_mas": finals["mas"],
        "delta_menos": round(finals["base"] - finals["menos"], 6),
        "delta_mas": round(finals["mas"] - finals["base"], 6),
        "percent_mas": round(
            100 * (finals["mas"] - finals["base"]) / finals["base"], 2
        ) if finals["base"] else 0,
    }


def find_anomalies(series, expected_leader=None, expected_reason=""):
    """Señala lo que sale al contrario de lo esperado, con números.

    Regla de trabajo de Miguel (17-12-2026): lo raro que sale a la parte
    contraria es lo que más hay que estudiar, porque ahí puede haber algo
    bueno que sacar. Aquí se detecta, sin concluir nada: (1) una serie que
    baja cuando debería subir o mantenerse, (2) un cambio de quién va
    delante entre las dos primeras condiciones y (3) un resultado final
    contrario al que anuncian los parámetros. Cada anomalía lleva sus
    números para estudiar el porqué —efecto real, azar, método de cálculo,
    parámetro no guardado o error de registro— antes de sacar conclusiones.
    """
    anomalies = []
    for item in series:
        points, value_key = item["points"], item["value_key"]
        for previous, current in zip(points, points[1:]):
            drop = previous[value_key] - current[value_key]
            if drop > 1e-9:
                anomalies.append({
                    "tipo": "bajada-contraria",
                    "mensaje": (
                        f"{item['label']} baja de {previous[value_key]} a "
                        f"{current[value_key]}{item.get('unit', '')} en "
                        f"t={current[item['time_key']]}{item.get('time_unit', '')} "
                        f"(caída de {round(drop, 6)}{item.get('unit', '')}), "
                        "cuando se esperaba que subiera o se mantuviera."
                    ),
                })
    if len(series) >= 2:
        first, second = series[0], series[1]
        leader = None
        for p_first, p_second in zip(first["points"], second["points"]):
            diff = p_first[first["value_key"]] - p_second[second["value_key"]]
            current_leader = (
                first["label"] if diff > 1e-9
                else second["label"] if diff < -1e-9 else None
            )
            if current_leader and leader and current_leader != leader:
                anomalies.append({
                    "tipo": "cambio-de-lider",
                    "mensaje": (
                        f"Cambia quién va delante: {leader} iba por delante y "
                        f"en t={p_first[first['time_key']]}"
                        f"{first.get('time_unit', '')} pasa a ir delante "
                        f"{current_leader} ({p_first[first['value_key']]} frente "
                        f"a {p_second[second['value_key']]}{first.get('unit', '')})."
                    ),
                })
            if current_leader:
                leader = current_leader
        if expected_leader:
            finals = {
                item["label"]: item["points"][-1][item["value_key"]]
                for item in series if item["points"]
            }
            best = max(finals.values()) if finals else None
            if expected_leader in finals and finals[expected_leader] < best - 1e-9:
                winner = max(finals, key=finals.get)
                anomalies.append({
                    "tipo": "resultado-contrario",
                    "mensaje": (
                        f"Resultado contrario a los parámetros: se esperaba que "
                        f"terminara delante {expected_leader} ({expected_reason}), "
                        f"pero terminó delante {winner} "
                        f"({finals[winner]} frente a {finals[expected_leader]}"
                        f"{series[0].get('unit', '')})."
                    ),
                })
    return anomalies


def parse_csv(text: str):
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError("El CSV necesita una fila de encabezado")
    rows = [dict(row) for row in reader]
    if not rows:
        raise ValueError("El CSV no contiene filas de datos")
    return rows


# Escenarios de investigación para explorar con datos SINTÉTICOS.
# Son plantillas para ordenar preguntas, variables, comparaciones y
# revisiones; no contienen datos de pacientes ni afirman resultados
# médicos. Sirven para preparar, con investigadores, cómo se estudiaría
# una línea antes de trabajar con datos reales y autorizados.
RESEARCH_SCENARIOS = {
    "placenta": {
        "name": "Exploración sintética: placenta y células madre",
        "question": (
            "¿Cómo ordenar y comparar condiciones relacionadas con placenta "
            "y cordón umbilical sin perder la procedencia de cada resultado?"
        ),
        "hypothesis": (
            "Si cada condición registra sus variables, la versión de los "
            "datos y su revisión, un equipo podrá repetir la comparación y "
            "detectar qué cambió entre ejecuciones."
        ),
        "variables": [
            "condición (A/B)", "tiempo", "valor relativo sintético",
            "lote sintético", "versión de los datos", "nota de revisión",
        ],
        "filename": "placenta-sintetico.csv",
        "csv": (
            "condicion,tiempo_dias,valor_relativo_sintetico,lote_sintetico\n"
            "A,0,1.00,L1\nA,1,1.18,L1\nA,2,1.39,L1\nA,3,1.62,L1\n"
            "B,0,1.00,L2\nB,1,1.09,L2\nB,2,1.21,L2\nB,3,1.34,L2\n"
        ),
        "caution": (
            "Datos sintéticos, inventados para practicar el método. No "
            "describen tejido real ni ningún resultado clínico."
        ),
    },
    "medula-osea-leucemia": {
        "name": "Exploración sintética: médula ósea y leucemia",
        "question": (
            "¿Cómo comparar escenarios sintéticos de crecimiento celular "
            "relacionados con la médula ósea y la leucemia manteniendo la "
            "trazabilidad completa para revisarlos con investigadores?"
        ),
        "hypothesis": (
            "Si cada escenario guarda parámetros, versión de los datos y "
            "revisión, las diferencias entre condiciones podrán repetirse y "
            "comprobarse antes de sacar ninguna conclusión."
        ),
        "variables": [
            "condición (A/B)", "tiempo", "valor relativo sintético",
            "lote sintético", "versión de los datos", "nota de revisión",
        ],
        "filename": "medula-osea-leucemia-sintetico.csv",
        "csv": (
            "condicion,tiempo_dias,valor_relativo_sintetico,lote_sintetico\n"
            "A,0,1.00,M1\nA,1,1.25,M1\nA,2,1.55,M1\nA,3,1.90,M1\n"
            "B,0,1.00,M2\nB,1,1.12,M2\nB,2,1.27,M2\nB,3,1.44,M2\n"
        ),
        "caution": (
            "La leucemia afecta a la sangre y a la médula ósea (el interior "
            "de los huesos), que no debe confundirse con la médula espinal. "
            "Datos inventados para practicar el método; no describen a "
            "ningún paciente ni ningún tratamiento. Son datos sintéticos."
        ),
    },
}


def create_research_scenario(db, key):
    """Crea un proyecto de exploración con su CSV sintético ya importado."""
    scenario = RESEARCH_SCENARIOS.get(key)
    if scenario is None:
        raise ValueError("Escenario de investigación no conocido")
    hypothesis = (
        scenario["hypothesis"]
        + " Variables a registrar: " + ", ".join(scenario["variables"]) + ". "
        + scenario["caution"]
    )
    project_id = create_project(
        db, scenario["name"], scenario["question"], hypothesis
    )
    dataset = add_dataset(db, project_id, scenario["filename"], scenario["csv"])
    return {
        "id": project_id,
        "scenario": key,
        "name": scenario["name"],
        "question": scenario["question"],
        "variables": scenario["variables"],
        "dataset": dataset,
        "caution": scenario["caution"],
    }


def add_growth_simulation(db, project_id, label, scenario, initial_value,
                          growth_rate, capacity, duration_days):
    points = simulate_growth(initial_value, growth_rate, capacity, duration_days)
    cur = db.execute(
        """INSERT INTO growth_simulations
           (project_id, label, scenario, initial_value, growth_rate, capacity,
            duration_days, points_json, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (project_id, label, scenario, initial_value, growth_rate, capacity,
         duration_days, json.dumps(points), now()),
    )
    db.commit()
    return {
        "id": cur.lastrowid,
        "label": label,
        "scenario": scenario,
        "points": points,
        "summary": summarize_growth(capacity, points),
    }


def run_lab_scenario(db, key, rate_a=0.55, rate_b=0.35, initial_value=1.0,
                     capacity=10.0, duration_days=10.0):
    """Laboratorio completo en un paso, con datos sintéticos.

    Crea el escenario de investigación, ejecuta las condiciones A y B de
    crecimiento, guarda una revisión y devuelve el informe con la
    comparación y la repetibilidad comprobada. Es la herramienta en
    funcionamiento, no solo una plantilla.
    """
    created = create_research_scenario(db, key)
    project_id = created["id"]
    sim_a = add_growth_simulation(
        db, project_id, "A", key, initial_value, rate_a, capacity, duration_days
    )
    sim_b = add_growth_simulation(
        db, project_id, "B", key, initial_value, rate_b, capacity, duration_days
    )
    faster = "A" if rate_a > rate_b else ("B" if rate_b > rate_a else "ninguna")
    db.execute(
        "INSERT INTO reviews(project_id, note, created_at) VALUES (?, ?, ?)",
        (project_id,
         f"Laboratorio sintético ejecutado: condición {faster} con mayor ritmo "
         f"de crecimiento (A={rate_a}/día, B={rate_b}/día). Comparar el informe "
         "antes de sacar conclusiones; datos inventados, sin pacientes.",
         now()),
    )
    db.commit()
    return {
        "id": project_id,
        "scenario": key,
        "name": created["name"],
        "dataset": created["dataset"],
        "A": sim_a["summary"],
        "B": sim_b["summary"],
        "faster": faster,
        "caution": created["caution"],
        "report": build_report(db, project_id),
    }


def create_project(db, name, question, hypothesis):
    cur = db.execute(
        "INSERT INTO projects(name, question, hypothesis, created_at) VALUES (?, ?, ?, ?)",
        (name.strip(), question.strip(), hypothesis.strip(), now()),
    )
    db.commit()
    return cur.lastrowid


def add_dataset(db, project_id, filename, csv_text):
    rows = parse_csv(csv_text)
    digest = hashlib.sha256(csv_text.encode("utf-8")).hexdigest()
    cur = db.execute(
        "INSERT INTO datasets(project_id, filename, sha256, rows_json, created_at) VALUES (?, ?, ?, ?, ?)",
        (project_id, filename, digest, json.dumps(rows, ensure_ascii=False), now()),
    )
    db.commit()
    return {"id": cur.lastrowid, "sha256": digest, "rows": len(rows)}


def add_simulation(db, project_id, label, resistance, capacitance, voltage, duration):
    points = simulate_rc(resistance, capacitance, voltage, duration)
    cur = db.execute(
        """INSERT INTO simulations
           (project_id, label, resistance_ohm, capacitance_farad, source_voltage,
            duration_s, points_json, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (project_id, label, resistance, capacitance, voltage, duration,
         json.dumps(points), now()),
    )
    db.commit()
    return {
        "id": cur.lastrowid,
        "label": label,
        "points": points,
        "summary": summarize_simulation(resistance, capacitance, voltage, points),
    }


def build_report(db, project_id):
    project = db.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    if project is None:
        raise ValueError("Proyecto no encontrado")
    datasets = db.execute(
        "SELECT * FROM datasets WHERE project_id = ? ORDER BY id", (project_id,)
    ).fetchall()
    simulations = db.execute(
        "SELECT * FROM simulations WHERE project_id = ? ORDER BY id", (project_id,)
    ).fetchall()
    reviews = db.execute(
        "SELECT * FROM reviews WHERE project_id = ? ORDER BY id", (project_id,)
    ).fetchall()

    lines = [
        f"# Informe Aurora Cell: {project['name']}",
        "",
        f"- Generado: {now()}",
        f"- Proyecto creado: {project['created_at']}",
        f"- Pregunta: {project['question']}",
        f"- Hipótesis: {project['hypothesis']}",
        "",
        "## Datos y procedencia",
    ]
    if datasets:
        for item in datasets:
            rows = json.loads(item["rows_json"])
            lines.append(
                f"- {item['filename']}: {len(rows)} filas, SHA-256 `{item['sha256']}`, "
                f"importado: {item['created_at']}"
            )
    else:
        lines.append("- Sin conjuntos de datos importados.")
    lines += ["", "## Simulaciones"]
    for sim in simulations:
        points = json.loads(sim["points_json"])
        final = points[-1]["voltage_v"] if points else 0
        reproducible = verify_simulation(
            sim["resistance_ohm"], sim["capacitance_farad"],
            sim["source_voltage"], sim["duration_s"], points,
        )
        check = (
            "sí, la repetición coincide punto por punto"
            if reproducible else "NO, la repetición no coincide con lo guardado"
        )
        lines.append(
            f"- {sim['label']}: R={sim['resistance_ohm']} Ω, "
            f"C={sim['capacitance_farad']} F, fuente={sim['source_voltage']} V, "
            f"duración={sim['duration_s']} s, tensión final={final} V, "
            f"ejecutada: {sim['created_at']}. "
            f"Repetibilidad comprobada al generar el informe: {check}."
        )
    if not simulations:
        lines.append("- Sin simulaciones.")
    if len(simulations) >= 2:
        summaries = [
            (
                sim["label"],
                summarize_simulation(
                    sim["resistance_ohm"], sim["capacitance_farad"],
                    sim["source_voltage"], json.loads(sim["points_json"]),
                ),
            )
            for sim in simulations
        ]
        lines += [
            "",
            "## Comparación",
            "",
            "| Condición | Constante de tiempo τ (s) | Tensión final (V) | % de la fuente |",
            "| --- | ---: | ---: | ---: |",
        ]
        for label, summary in summaries:
            lines.append(
                f"| {label} | {summary['tau_s']} | {summary['final_voltage_v']} "
                f"| {summary['percent_of_source']} % |"
            )
        fastest = min(summaries, key=lambda item: item[1]["tau_s"])
        highest = max(summaries, key=lambda item: item[1]["final_voltage_v"])
        difference = round(
            max(s["final_voltage_v"] for _, s in summaries)
            - min(s["final_voltage_v"] for _, s in summaries),
            6,
        )
        lines += [
            "",
            f"- Carga más rápida (menor τ): {fastest[0]} (τ={fastest[1]['tau_s']} s).",
            f"- Mayor tensión final: {highest[0]} ({highest[1]['final_voltage_v']} V).",
            f"- Diferencia de tensión final entre la mayor y la menor: {difference} V.",
        ]
    growth = db.execute(
        "SELECT * FROM growth_simulations WHERE project_id = ? ORDER BY id",
        (project_id,),
    ).fetchall()
    if growth:
        lines += [
            "",
            "## Laboratorio de crecimiento celular (sintético)",
            "",
            "| Condición | Ritmo (/día) | Valor final | % de la capacidad | "
            "Días hasta la mitad | Repetibilidad |",
            "| --- | ---: | ---: | ---: | ---: | --- |",
        ]
        for sim in growth:
            points = json.loads(sim["points_json"])
            summary = summarize_growth(sim["capacity"], points)
            reproducible = verify_growth(
                sim["initial_value"], sim["growth_rate"], sim["capacity"],
                sim["duration_days"], points,
            )
            half = summary["days_to_half_capacity"]
            lines.append(
                f"| {sim['label']} | {sim['growth_rate']} | "
                f"{summary['final_value']} | "
                f"{summary['percent_of_capacity']} % | "
                f"{half if half is not None else '—'} | "
                f"{'sí, coincide punto por punto' if reproducible else 'NO coincide'} |"
            )
        lines += [
            "",
            "Unidades relativas inventadas para practicar el método; "
            "no describen tejido ni pacientes reales.",
            "",
            "## ¿Y si cambia solo una cosa? (sensibilidad ±10 %)",
            "",
            "Cada condición se repite cambiando solo su ritmo un 10 % "
            "menos y un 10 % más, con todo lo demás igual. Así se ve si "
            "la conclusión aguanta un cambio pequeño o si depende de un "
            "número exacto:",
            "",
            "| Condición | Ritmo −10 % | Final −10 % | Final base | "
            "Final +10 % | Cuánto se mueve al subir |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
        sensitivity = {}
        for sim in growth:
            check = sensitivity_check_growth(
                sim["initial_value"], sim["growth_rate"], sim["capacity"],
                sim["duration_days"],
            )
            sensitivity[sim["label"]] = check
            lines.append(
                f"| {sim['label']} | {check['rate_menos']} | "
                f"{check['final_menos']} | {check['final_base']} | "
                f"{check['final_mas']} | +{check['delta_mas']} "
                f"({check['percent_mas']} %) |"
            )
        if len(growth) >= 2:
            labels = [sim["label"] for sim in growth[:2]]
            leader = max(labels, key=lambda l: sensitivity[l]["final_base"])
            other = labels[1] if leader == labels[0] else labels[0]
            worst_leader = sensitivity[leader]["final_menos"]
            best_other = sensitivity[other]["final_mas"]
            if worst_leader > best_other:
                lines += [
                    "",
                    f"- La conclusión aguanta: incluso en el peor cruce "
                    f"({leader} con un 10 % menos de ritmo: {worst_leader}; "
                    f"{other} con un 10 % más: {best_other}), {leader} "
                    f"sigue delante por {round(worst_leader - best_other, 6)}. "
                    "No depende de un número exacto.",
                ]
            else:
                lines += [
                    "",
                    f"- Ojo: en el peor cruce ({leader} con un 10 % menos: "
                    f"{worst_leader}; {other} con un 10 % más: {best_other}) "
                    "la conclusión se daría la vuelta. Antes de concluir, "
                    "hay que estudiar mejor ese ritmo: ahí está lo que más "
                    "hay que mirar.",
                ]
            moved_less = min(labels, key=lambda l: sensitivity[l]["delta_mas"])
            moved_more = max(labels, key=lambda l: sensitivity[l]["delta_mas"])
            if moved_less != moved_more:
                lines.append(
                    f"- Lo contrario a lo esperado: el mismo +10 % de ritmo "
                    f"mueve a {moved_less} solo "
                    f"+{sensitivity[moved_less]['delta_mas']} "
                    f"({sensitivity[moved_less]['percent_mas']} %) y a "
                    f"{moved_more} +{sensitivity[moved_more]['delta_mas']} "
                    f"({sensitivity[moved_more]['percent_mas']} %). Quien ya "
                    "está cerca de la capacidad máxima se frena contra el "
                    "tope: por eso un cambio igual no produce un efecto "
                    "igual, y conviene mirar en qué punto de la curva está "
                    "cada condición antes de comparar cambios."
                )
    # Anomalías a estudiar: lo que salga al contrario de lo esperado se
    # señala con números en el propio informe, para estudiar el porqué
    # antes de concluir (regla de Miguel, 17-12-2026).
    anomalies = []
    if simulations:
        taus = {
            sim["label"]: sim["resistance_ohm"] * sim["capacitance_farad"]
            for sim in simulations
        }
        fastest_label = min(taus, key=taus.get)
        anomalies += find_anomalies(
            [{"label": sim["label"], "points": json.loads(sim["points_json"]),
              "time_key": "t_s", "value_key": "voltage_v",
              "unit": " V", "time_unit": " s"} for sim in simulations],
            expected_leader=(
                fastest_label
                if list(taus.values()).count(min(taus.values())) == 1 else None
            ),
            expected_reason="menor constante de tiempo τ",
        )
    if growth:
        rates = {sim["label"]: sim["growth_rate"] for sim in growth}
        fastest_label = max(rates, key=rates.get)
        anomalies += find_anomalies(
            [{"label": sim["label"], "points": json.loads(sim["points_json"]),
              "time_key": "t_days", "value_key": "value",
              "unit": "", "time_unit": " días"} for sim in growth],
            expected_leader=(
                fastest_label
                if list(rates.values()).count(max(rates.values())) == 1 else None
            ),
            expected_reason="mayor ritmo de crecimiento",
        )
    if simulations or growth:
        lines += ["", "## Anomalías a estudiar", ""]
        if anomalies:
            lines += [f"- ⚠ {item['mensaje']}" for item in anomalies]
            lines += [
                "",
                "Antes de concluir, estudiar el porqué entrelazado: repetir "
                "la misma prueba de varias formas y separar efecto real, "
                "azar, método de cálculo, parámetro no guardado o error de "
                "registro. Lo que sale al contrario es lo que más hay que "
                "estudiar: ahí puede haber algo bueno que sacar.",
            ]
        else:
            lines.append(
                "- Sin anomalías: ninguna serie bajó cuando debía subir, no "
                "cambió quién va delante y el resultado final coincide con "
                "lo que anuncian los parámetros. Si apareciera una, "
                "quedaría señalada aquí con sus números para estudiar el "
                "porqué antes de concluir."
            )
    lines += ["", "## Revisión"]
    lines += [
        f"- {review['note']} (registrada: {review['created_at']})" for review in reviews
    ] or ["- Sin notas de revisión."]
    lines += ["", "Datos de demostración sintéticos; no es un resultado médico."]
    body = "\n".join(lines) + "\n"
    # Sello de integridad: huella del propio informe, para que quien lo
    # reciba pueda comprobar que el texto no se ha cambiado después de
    # generarlo. La huella cubre todo el texto anterior a esta sección.
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    return body + (
        "\n## Huella de integridad del informe\n\n"
        f"- SHA-256 del texto anterior a esta sección: `{digest}`\n"
        "- Si alguien cambia una sola letra del informe, esta huella deja "
        "de coincidir: así se detecta que el archivo recibido no es el "
        "que se generó.\n"
    )


def verify_report_seal(report_text):
    """Comprueba el sello de integridad de un informe generado.

    Recalcula el SHA-256 del texto anterior a la sección de la huella y
    lo compara con el guardado. Devuelve False si falta el sello o si el
    texto fue alterado después de generar el informe.
    """
    # Un informe guardado en Windows puede llegar con saltos CRLF: eso no
    # es una alteración del contenido, así que se normaliza antes de sellar.
    report_text = report_text.replace("\r\n", "\n")
    marker = "\n## Huella de integridad del informe\n"
    body, separator, seal = report_text.partition(marker)
    if not separator:
        return False
    match = re.search(r"`([0-9a-f]{64})`", seal)
    if match is None:
        return False
    actual = hashlib.sha256(body.encode("utf-8")).hexdigest()
    return actual == match.group(1)


def check_report_seal(report_text):
    """Comprueba el sello y lo explica en español sencillo.

    Pensado para quien recibe un informe: pega el texto y obtiene un sí o
    un no claro, sin necesidad de saber programar ni de conocer SHA-256.
    """
    if not isinstance(report_text, str) or not report_text.strip():
        return {"valido": False,
                "mensaje": "Pega primero el texto completo del informe."}
    if "## Huella de integridad del informe" not in report_text:
        return {"valido": False,
                "mensaje": "Este texto no lleva el sello de integridad de "
                           "Aurora Cell, así que no se puede comprobar."}
    if verify_report_seal(report_text):
        return {"valido": True,
                "mensaje": "Sello correcto: el informe es exactamente el "
                           "que se generó; nadie ha cambiado ni una letra."}
    return {"valido": False,
            "mensaje": "Sello incorrecto: el texto no coincide con su "
                       "huella. Algo se cambió después de generarlo, o "
                       "falta parte del informe."}


def build_simulations_csv(db, project_id):
    """Exporta todas las simulaciones del proyecto a CSV reutilizable.

    Una fila por punto, con los parámetros de cada condición, para abrirlo
    en una hoja de cálculo o graficarlo sin copiar datos a mano.
    """
    simulations = db.execute(
        "SELECT * FROM simulations WHERE project_id = ? ORDER BY id", (project_id,)
    ).fetchall()
    if not simulations:
        raise ValueError("Sin simulaciones que exportar")
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(
        ["condicion", "resistencia_ohm", "capacidad_farad",
         "tension_fuente_v", "tiempo_s", "tension_v"]
    )
    for sim in simulations:
        for point in json.loads(sim["points_json"]):
            writer.writerow(
                [sim["label"], sim["resistance_ohm"], sim["capacitance_farad"],
                 sim["source_voltage"], point["t_s"], point["voltage_v"]]
            )
    return output.getvalue()


def build_growth_csv(db, project_id):
    """Exporta el laboratorio de crecimiento A/B a CSV reutilizable.

    Una fila por punto, con escenario y parámetros de cada condición, para
    abrirlo en una hoja de cálculo, graficarlo o compararlo sin copiar la
    tabla del informe a mano. Unidades relativas sintéticas.
    """
    simulations = db.execute(
        "SELECT * FROM growth_simulations WHERE project_id = ? ORDER BY id",
        (project_id,),
    ).fetchall()
    if not simulations:
        raise ValueError("Sin simulaciones de crecimiento que exportar")
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(
        ["condicion", "escenario", "valor_inicial", "ritmo_por_dia",
         "capacidad", "tiempo_dias", "valor_relativo_sintetico"]
    )
    for sim in simulations:
        for point in json.loads(sim["points_json"]):
            writer.writerow(
                [sim["label"], sim["scenario"], sim["initial_value"],
                 sim["growth_rate"], sim["capacity"], point["t_days"],
                 point["value"]]
            )
    return output.getvalue()


INDEX_HTML = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Aurora Cell</title>
<style>
body{font-family:system-ui,sans-serif;max-width:920px;margin:2rem auto;padding:0 1rem;line-height:1.5;color:#17202a}
section{border:1px solid #ccd6dd;border-radius:14px;padding:1rem;margin:1rem 0}
label{display:block;margin:.6rem 0}input,textarea{width:100%;box-sizing:border-box;padding:.65rem;font:inherit}
button{padding:.7rem 1rem;border:0;border-radius:10px;background:#146c43;color:white;font:inherit;cursor:pointer}
pre{white-space:pre-wrap;background:#f4f6f7;padding:1rem;border-radius:10px;overflow:auto}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem}
</style></head><body>
<h1>Aurora Cell</h1>
<p>Investigación computacional local y trazable. Recorrido de demostración con datos sintéticos.</p>
<section><h2>Tu laboratorio individual y privado: Ada y Leo</h2>
<p>Este es tu apartado privado para trabajar solo: lo que hagas aquí no lo ven otros usuarios ni tú ves lo de ellos. Solo datos sintéticos, sin datos personales ni de salud.</p>
<p><strong>Ada, tu agente investigador</strong>, aporta el conocimiento: células, ADN, placenta, médula ósea, organoides, sensores y reparación de tejidos, en español sencillo, separando lo que se sabe, lo que se prueba, la hipótesis y lo que hoy no está demostrado. <strong>Leo, tu agente de laboratorio</strong>, coopera con Ada: convierte ese conocimiento en práctica A/B con variables y controles, lee los resultados contigo y te hace la crítica honesta de qué falta y qué puede fallar. Ninguno promete curas, vida artificial ni humanoides.</p>
<label>Tu pregunta <textarea id="agentq" rows="3">¿Cómo funciona la placenta y qué podríamos simular primero?</textarea></label>
<button onclick="askAgent()">Preguntar a Ada</button>
<button onclick="askTogether()">Sesión conjunta Ada + Leo</button>
<button onclick="agentRoute()">Ver ruta de investigación</button>
<pre id="agentout">Escribe una pregunta y pulsa «Preguntar a Ada» o «Sesión conjunta Ada + Leo».</pre></section>
<section><h2>1. Proyecto</h2>
<label>Nombre <input id="name" value="Circuito RC de demostración"></label>
<label>Pregunta <input id="question" value="¿Cómo cambia la carga del condensador al variar la resistencia?"></label>
<label>Hipótesis <textarea id="hypothesis">Con mayor resistencia, el condensador tardará más en cargarse.</textarea></label>
<button onclick="createProject()">Crear proyecto</button></section>
<section><h2>1b. Escenarios de investigación para explorar</h2>
<p>Plantillas con datos <strong>sintéticos</strong> para preparar, con investigadores, cómo se estudiarían estas líneas: pregunta, hipótesis, variables, comparación A/B y revisión, todo con procedencia. No contienen datos de pacientes ni prometen resultados médicos.</p>
<div class="grid">
<div><h3>Placenta y células madre</h3><p>Ordenar y comparar condiciones relacionadas con placenta y cordón umbilical sin perder qué versión produjo cada resultado.</p>
<button onclick="createScenario('placenta')">Crear escenario placenta</button></div>
<div><h3>Médula ósea y leucemia</h3><p>Comparar escenarios sintéticos de crecimiento celular con trazabilidad completa. La leucemia afecta a la sangre y a la médula ósea, no a la médula espinal.</p>
<button onclick="createScenario('medula-osea-leucemia')">Crear escenario médula ósea</button></div>
</div>
<h3>Laboratorio completo en un paso</h3>
<p>Ejecuta el laboratorio entero: crea el escenario, importa su CSV sintético con huella, simula el crecimiento celular en dos condiciones A/B, guarda la revisión y genera el informe con comparación y repetibilidad comprobada. Unidades relativas inventadas; sin pacientes.</p>
<label>Ritmo de crecimiento A (/día) <input id="ratea" type="number" step="0.05" value="0.55"></label>
<label>Ritmo de crecimiento B (/día) <input id="rateb" type="number" step="0.05" value="0.35"></label>
<label>Duración (días) <input id="labdays" type="number" value="10"></label>
<button onclick="runLab('placenta')">Ejecutar laboratorio placenta</button>
<button onclick="runLab('medula-osea-leucemia')">Ejecutar laboratorio médula ósea</button>
<button onclick="downloadGrowthCsv()">Descargar crecimiento A/B en CSV</button>
</section>
<section><h2>2. Datos CSV sintéticos</h2>
<textarea id="csv" rows="5">tiempo_s,tension_v
0,0
0.5,1.97
1,3.16
2,4.32</textarea>
<button onclick="importCsv()">Importar CSV</button></section>
<section><h2>3. Comparar simulaciones RC</h2><div class="grid">
<div><h3>Condición A</h3><label>Resistencia Ω <input id="ra" type="number" value="1000"></label></div>
<div><h3>Condición B</h3><label>Resistencia Ω <input id="rb" type="number" value="2000"></label></div></div>
<label>Capacidad F <input id="cap" type="number" step="0.0001" value="0.001"></label>
<label>Tensión de fuente V <input id="volt" type="number" value="5"></label>
<label>Duración s <input id="dur" type="number" value="5"></label>
<button onclick="simulate()">Ejecutar A y B</button></section>
<section><h2>4. Revisión e informe</h2>
<label>Nota de revisión <textarea id="review">Se compararon A y B con la misma capacidad, fuente y duración.</textarea></label>
<button onclick="report()">Guardar revisión y generar informe</button>
<button onclick="downloadCsv()">Descargar simulaciones en CSV</button>
<pre id="out">Crea primero el proyecto.</pre></section>
<section><h2>5. Comprobar el sello de un informe recibido</h2>
<p>Si alguien te pasa un informe de Aurora Cell, pega aquí su texto completo y pulsa el botón: en un segundo sabrás si es exactamente el que se generó o si alguien cambió algo por el camino. No hace falta saber programar.</p>
<label>Texto completo del informe <textarea id="sealtext" rows="6" placeholder="Pega aquí el informe completo, incluida la huella del final"></textarea></label>
<button onclick="verifyReport()">Comprobar el sello</button>
<pre id="sealout">Todavía no se ha comprobado ningún informe.</pre></section>
<script>
let projectId=null;
async function post(path,data){const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});const j=await r.json();if(!r.ok)throw new Error(j.error||r.status);return j}
function show(x){document.getElementById('out').textContent=typeof x==='string'?x:JSON.stringify(x,null,2)}
async function askAgent(){try{const j=await post('/api/agente',{pregunta:agentq.value});document.getElementById('agentout').textContent=j.respuesta;ratea.value=j.practica.rate_a;rateb.value=j.practica.rate_b;labdays.value=j.practica.duration_days}catch(e){document.getElementById('agentout').textContent=e.message}}
async function askTogether(){try{const j=await post('/api/agente/conjunta',{pregunta:agentq.value});document.getElementById('agentout').textContent=j.respuesta;ratea.value=j.practica.rate_a;rateb.value=j.practica.rate_b;labdays.value=j.practica.duration_days}catch(e){document.getElementById('agentout').textContent=e.message}}
async function agentRoute(){try{const r=await fetch('/api/agente/ruta');const j=await r.json();document.getElementById('agentout').textContent=j.ruta.map((p,i)=>(i+1)+'. '+p).join('\n')}catch(e){document.getElementById('agentout').textContent=e.message}}
async function createProject(){try{const j=await post('/api/projects',{name:name.value,question:question.value,hypothesis:hypothesis.value});projectId=j.id;show('Proyecto creado: '+projectId)}catch(e){show(e.message)}}
async function createScenario(key){try{const j=await post('/api/scenarios',{scenario:key});projectId=j.id;show(j)}catch(e){show(e.message)}}
async function runLab(key){try{const j=await post('/api/lab',{scenario:key,rate_a:+ratea.value,rate_b:+rateb.value,duration_days:+labdays.value});projectId=j.id;show(j.report)}catch(e){show(e.message)}}
async function importCsv(){try{show(await post('/api/datasets',{project_id:projectId,filename:'datos-sinteticos.csv',csv:csv.value}))}catch(e){show(e.message)}}
async function simulate(){try{const base={project_id:projectId,capacitance:+cap.value,voltage:+volt.value,duration:+dur.value};const a=await post('/api/simulations',{...base,label:'A',resistance:+ra.value});const b=await post('/api/simulations',{...base,label:'B',resistance:+rb.value});show({A:a.summary,B:b.summary})}catch(e){show(e.message)}}
async function report(){try{await post('/api/reviews',{project_id:projectId,note:review.value});const r=await fetch('/api/report?project_id='+projectId);show(await r.text())}catch(e){show(e.message)}}
async function verifyReport(){try{const j=await post('/api/verify-report',{report:sealtext.value});document.getElementById('sealout').textContent=(j.valido?'✓ ':'✗ ')+j.mensaje}catch(e){document.getElementById('sealout').textContent=e.message}}
function downloadCsv(){if(!projectId){show('Crea primero el proyecto.');return}window.location='/api/simulations.csv?project_id='+projectId}
function downloadGrowthCsv(){if(!projectId){show('Ejecuta primero un laboratorio.');return}window.location='/api/growth.csv?project_id='+projectId}
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            body = INDEX_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/api/agente/ruta":
            self.send_json({"ruta": ruta_investigacion()})
            return
        if parsed.path == "/api/report":
            from urllib.parse import parse_qs
            project_id = int(parse_qs(parsed.query)["project_id"][0])
            with connect() as db:
                body = build_report(db, project_id).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/markdown; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/api/simulations.csv":
            from urllib.parse import parse_qs
            try:
                project_id = int(parse_qs(parsed.query)["project_id"][0])
                with connect() as db:
                    body = build_simulations_csv(db, project_id).encode("utf-8")
            except Exception as exc:
                self.send_json({"error": str(exc)}, 400)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header(
                "Content-Disposition",
                'attachment; filename="aurora-cell-simulaciones.csv"',
            )
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/api/growth.csv":
            from urllib.parse import parse_qs
            try:
                project_id = int(parse_qs(parsed.query)["project_id"][0])
                with connect() as db:
                    body = build_growth_csv(db, project_id).encode("utf-8")
            except Exception as exc:
                self.send_json({"error": str(exc)}, 400)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header(
                "Content-Disposition",
                'attachment; filename="aurora-cell-crecimiento-ab.csv"',
            )
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_json({"error": "Ruta no encontrada"}, 404)

    def do_POST(self):
        try:
            data = self.read_json()
            with connect() as db:
                if self.path == "/api/verify-report":
                    result = check_report_seal(data.get("report", ""))
                elif self.path == "/api/agente":
                    result = responder_agente(data.get("pregunta", ""))
                elif self.path == "/api/agente/conjunta":
                    result = sesion_conjunta(data.get("pregunta", ""))
                elif self.path == "/api/projects":
                    result = {"id": create_project(db, data["name"], data["question"], data["hypothesis"])}
                elif self.path == "/api/scenarios":
                    result = create_research_scenario(db, data["scenario"])
                elif self.path == "/api/lab":
                    result = run_lab_scenario(
                        db, data["scenario"],
                        rate_a=float(data.get("rate_a", 0.55)),
                        rate_b=float(data.get("rate_b", 0.35)),
                        duration_days=float(data.get("duration_days", 10)),
                    )
                elif self.path == "/api/datasets":
                    result = add_dataset(db, int(data["project_id"]), data["filename"], data["csv"])
                elif self.path == "/api/simulations":
                    result = add_simulation(
                        db, int(data["project_id"]), data["label"], float(data["resistance"]),
                        float(data["capacitance"]), float(data["voltage"]), float(data["duration"]),
                    )
                elif self.path == "/api/reviews":
                    cur = db.execute(
                        "INSERT INTO reviews(project_id, note, created_at) VALUES (?, ?, ?)",
                        (int(data["project_id"]), data["note"].strip(), now()),
                    )
                    db.commit()
                    result = {"id": cur.lastrowid}
                else:
                    self.send_json({"error": "Ruta no encontrada"}, 404)
                    return
            self.send_json(result)
        except Exception as exc:  # respuesta sencilla para la interfaz local
            self.send_json({"error": str(exc)}, 400)

    def log_message(self, format, *args):
        return


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("Aurora Cell en http://127.0.0.1:8765")
    server.serve_forever()


if __name__ == "__main__":
    main()
