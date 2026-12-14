"""Leo, agente de laboratorio de Aurora Cell.

Compañero local y privado de Ada para Miguel: Ada aporta el conocimiento
(células, ADN, ADN sintético y genes diseñados, placenta, médula ósea, tejidos) y Leo lo convierte en práctica de
laboratorio con datos sintéticos: diseño A/B, variables y controles,
lectura de resultados, crítica honesta («qué falta, qué puede fallar») y
siguiente paso pequeño.

Esto es el laboratorio individual y privado de Miguel: lo que haga aquí no
lo ven otros usuarios ni él ve lo de ellos. Solo datos sintéticos, sin
datos personales ni de salud. No promete curas, vida artificial ni
humanoides; cualquier trabajo real con células o tejidos exigiría un
laboratorio autorizado, permisos y revisión ética y legal.
"""

from __future__ import annotations

from agente_investigacion import LIMITES, responder_agente

PRIVACIDAD = (
    "Laboratorio individual y privado de Miguel: lo que hagas aquí no lo "
    "ven otros usuarios ni tú ves lo de ellos. Trabajamos solo con datos "
    "sintéticos, sin datos personales ni de salud."
)

# Lo que Leo sabe de cada tema al nivel necesario para cooperar con Ada:
# no duplica su conocimiento, sabe qué pedirle y cómo convertirlo en
# experimento. Clave = tema de Ada.
CONOCIMIENTO_LEO = {
    "celula-viva": "medir crecimiento cambiando una sola condición, como los nutrientes",
    "celulas-sinteticas": "probar si una respuesta programada se enciende solo con su señal",
    "adn-programado": "comprobar interruptores genéticos y su parada de seguridad",
    "adn-sintetico-genes": "simular un circuito genético encendido/apagado y el crecimiento de un tejido sintético A/B",
    "placenta": "simular intercambio de oxígeno y nutrientes sin perder el control",
    "organoides": "comparar crecimiento ordenado según el aporte recibido",
    "sensores": "medir qué sensor detecta antes un cambio y con qué errores",
    "reparacion": "comprobar si la reparación se detiene al llegar a su capacidad",
    "bioetica": "revisar riesgos y límites antes de dar el siguiente paso",
    "metodo-cientifico": "convertir una duda en pregunta pequeña con hipótesis previa",
    "diseno-experimentos": "fijar control, una variable, réplicas y evitar sesgos",
    "estadistica": "mirar promedios, dispersión y si la diferencia puede ser azar",
    "fuentes": "comparar método, muestras y límites de cada fuente",
    "adn-genes": "seguir cómo una instrucción del ADN llega a proteína",
    "mutaciones": "simular qué pasa si se pierde un freno de crecimiento",
    "epigenetica": "comparar gen encendido frente a gen apagado",
    "crispr": "contar aciertos y errores de edición antes de concluir",
    "celulas-madre": "guiar la diferenciación con señales claras y medibles",
    "diferenciacion": "variar la intensidad de la señal y mirar el destino celular",
    "bioinformatica": "guardar datos y versiones para repetir el análisis igual",
    "medula-osea": "simular producción de sangre equilibrada frente a desordenada",
    "interior-celula": "medir qué función celular limita el crecimiento: energía, limpieza o membrana",
    "tipos-celulas": "comparar programas de genes que dan trabajos celulares distintos",
    "cromosomas": "simular reparto ordenado de cromosomas frente a reparto con errores",
    "crecimiento-division": "comprobar frenos del ciclo celular y errores al dividirse",
    "lectura-gen": "seguir el paso del gen al ARN y a la proteína en simulación",
    "sensores-celulares": "medir sensibilidad, falsas alarmas y retraso de un sensor celular",
    "circuitos-geneticos": "probar circuitos de una o dos señales, fugas y retroalimentación",
    "tejidos": "comparar tejido sintético con soporte y oxígeno frente a sin ellos",
    "placenta-artificial": "simular control de oxígeno, nutrientes, residuos y temperatura a la vez",
    "leucemia-general": "simular una población que pierde frenos y desplaza a la normal, solo como idea general",
    "anomalias-mejora": "cazar anomalías repitiendo, revisando procedencia y cambiando una sola cosa",
    "no-lo-se-todavia": "buscar fuentes fiables antes de diseñar nada",
}

CRITICA_BASE = [
    "Qué falta: repetir la simulación cambiando solo un ritmo cada vez, para saber qué causó la diferencia.",
    "Qué puede fallar: concluir de más; los datos son inventados y solo enseñan el método, no cómo es una célula real.",
    "Qué vigilar: que A y B partan del mismo valor y duren los mismos días; si no, la comparación no vale.",
]

# Crítica y mejoras concretas por tema: Leo no se queda en lo general.
CRITICA_TEMA = {
    "interior-celula": [
        "Qué puede fallar: culpar a una sola pieza cuando el límite puede ser energía, limpieza o membrana a la vez.",
        "Cómo mejorarlo: cambia una función cada vez y mide crecimiento y residuos, no solo el valor final.",
    ],
    "tipos-celulas": [
        "Qué puede fallar: creer que distinto trabajo significa distinto ADN; casi todas comparten el mismo.",
        "Cómo mejorarlo: compara qué genes están encendidos en cada población sintética.",
    ],
    "cromosomas": [
        "Qué puede fallar: confundir 46 cromosomas con 46 genes; cada cromosoma lleva muchos genes.",
        "Cómo mejorarlo: registra copias de más o de menos antes de concluir sobre el crecimiento.",
    ],
    "crecimiento-division": [
        "Qué puede fallar: celebrar que crece rápido sin mirar errores acumulados ni parada.",
        "Cómo mejorarlo: mide también errores y si la población se detiene al llegar a su capacidad.",
    ],
    "lectura-gen": [
        "Qué puede fallar: suponer que más ARN siempre significa más proteína útil; puede faltar energía o plegarse mal.",
        "Cómo mejorarlo: mide gen leído, proteína final y energía gastada por separado.",
    ],
    "sensores-celulares": [
        "Qué puede fallar: un sensor muy sensible da falsas alarmas; uno prudente llega tarde.",
        "Cómo mejorarlo: prueba varios umbrales y cuenta aciertos, falsas alarmas y retraso.",
    ],
    "circuitos-geneticos": [
        "Qué puede fallar: fugas cuando debería estar apagado y piezas que se estorban entre sí.",
        "Cómo mejorarlo: exige dos señales, añade parada de seguridad y mide la fuga en B.",
    ],
    "tejidos": [
        "Qué puede fallar: el centro del tejido se queda sin oxígeno aunque la superficie crezca bien.",
        "Cómo mejorarlo: compara soporte, grosor y aporte de oxígeno cambiando uno cada vez.",
    ],
    "placenta-artificial": [
        "Qué puede fallar: controlar solo el oxígeno y olvidar nutrientes, residuos, temperatura e infecciones.",
        "Cómo mejorarlo: simula el control completo y anota qué valor se desestabiliza primero.",
    ],
    "leucemia-general": [
        "Qué puede fallar: concluir algo sobre una persona desde una población inventada; eso no vale.",
        "Cómo mejorarlo: úsalo solo para entender frenos y maduración en general, sin diagnosticar a nadie.",
    ],
    "anomalias-mejora": [
        "Qué puede fallar: borrar el dato raro o cambiar dos cosas al repetir, y ya no saber qué pasó.",
        "Cómo mejorarlo: repite igual, revisa procedencia y registro, y luego cambia una sola cosa.",
    ],
    "placenta": [
        "Cómo mejorarlo: simula oxígeno y nutrientes por separado antes de juntarlos.",
    ],
    "medula-osea": [
        "Cómo mejorarlo: mide equilibrio entre glóbulos rojos, blancos y plaquetas, no solo crecimiento total.",
    ],
    "bioetica": [
        "Cómo mejorarlo: escribe riesgos, consentimiento, seguridad y parada antes de diseñar la práctica.",
    ],
    "diferenciacion": [
        "Cómo mejorarlo: varía intensidad y momento de la señal por separado y cuenta destinos.",
    ],
    "organoides": [
        "Cómo mejorarlo: registra tamaño, oxígeno y orden interno, no solo si crece.",
    ],
    "celula-viva": ["Cómo mejorarlo: registra nutrientes, temperatura y residuos; si falta uno, el crecimiento no cuenta toda la historia."],
    "celulas-sinteticas": ["Cómo mejorarlo: comprueba que solo responde a su señal y que tiene parada de seguridad."],
    "adn-programado": ["Qué puede fallar: el interruptor se enciende sin señal o no se apaga.", "Cómo mejorarlo: mide la fuga en B y exige señal más parada de seguridad."],
    "adn-sintetico-genes": ["Cómo mejorarlo: separa circuito y tejido, y mide oxígeno antes de concluir."],
    "sensores": ["Cómo mejorarlo: cuenta aciertos, falsas alarmas y retraso en cada umbral."],
    "reparacion": ["Cómo mejorarlo: mide dónde repara, cuánto crece y cuándo para."],
    "metodo-cientifico": ["Cómo mejorarlo: escribe la hipótesis antes de ver el resultado."],
    "diseno-experimentos": ["Cómo mejorarlo: control claro, una variable y repeticiones suficientes."],
    "estadistica": ["Cómo mejorarlo: mira promedio, dispersión y tamaño del efecto, no solo un número."],
    "fuentes": ["Cómo mejorarlo: compara método, muestras, fecha y límites de cada fuente."],
    "adn-genes": ["Cómo mejorarlo: distingue gen, ARN y proteína antes de concluir."],
    "mutaciones": ["Cómo mejorarlo: separa mutación sin efecto de mutación que cambia una proteína."],
    "epigenetica": ["Cómo mejorarlo: comprueba si el gen se encendió sin cambiar las letras del ADN."],
    "crispr": ["Cómo mejorarlo: cuenta cortes correctos y cortes donde no debía."],
    "celulas-madre": ["Cómo mejorarlo: mide cuántas se especializan y cuántas quedan desordenadas."],
    "bioinformatica": ["Cómo mejorarlo: guarda datos, versión del programa y parámetros para repetir igual."],
}


def _crecimiento_logistico(valor_inicial: float, ritmo: float, capacidad: float, dias: int) -> list[dict]:
    """Curva sencilla y repetible para practicar con datos inventados."""
    valor = valor_inicial
    puntos = [{"dia": 0, "valor": round(valor, 6)}]
    for dia in range(1, dias + 1):
        valor += ritmo * valor * (1 - valor / capacidad)
        valor = min(valor, capacidad)
        puntos.append({"dia": dia, "valor": round(valor, 6)})
    return puntos


def simular_circuito_genetico(encendido: bool, dias: int = 10) -> list[dict]:
    """Simula la proteína de un gen diseñado encendido o apagado.

    Es un modelo de juguete con unidades relativas inventadas: encendido
    produce más; apagado deja solo una pequeña fuga. No describe una
    célula real ni sirve para diseñar ADN real.
    """
    ritmo = 0.55 if encendido else 0.08
    return _crecimiento_logistico(0.05, ritmo, 1.0, dias)


def simular_crecimiento_tejido(ritmo: float, dias: int = 12) -> list[dict]:
    """Simula el crecimiento relativo de un tejido sintético inventado."""
    return _crecimiento_logistico(0.10, ritmo, 1.0, dias)


def revisar_practica(respuesta_ada: dict) -> dict:
    """Leo convierte la respuesta de Ada en práctica y revisión honesta."""
    practica = respuesta_ada["practica"]
    tema = respuesta_ada["tema"]
    saber = CONOCIMIENTO_LEO.get(
        tema, "pedirle a Ada el conocimiento y convertirlo en experimento"
    )
    diseno = {
        "pregunta": practica["pregunta"],
        "hipotesis": respuesta_ada["hipotesis"],
        "variable_que_cambia": practica["variable"],
        "condicion_a": (
            f"A: ritmo {practica['rate_a']}/día durante "
            f"{practica['duration_days']} días."
        ),
        "control_b": (
            f"B (control): ritmo {practica['rate_b']}/día durante "
            f"{practica['duration_days']} días, todo lo demás igual que en A."
        ),
        "que_medir": (
            "Valor final de cada condición, porcentaje de la capacidad, "
            "días hasta la mitad y si la repetición coincide punto por punto."
        ),
        "fallos_y_mejoras": list(CRITICA_TEMA.get(tema, [])),
        "repeticiones": (
            "Repite la simulación al menos dos veces y descarga el CSV de "
            "crecimiento A/B para comparar sin copiar números a mano."
        ),
    }
    critica = list(CRITICA_BASE) + list(CRITICA_TEMA.get(tema, []))
    simulaciones = None
    if tema == "adn-sintetico-genes":
        circuito_a = simular_circuito_genetico(True, 10)
        circuito_b = simular_circuito_genetico(False, 10)
        tejido_a = simular_crecimiento_tejido(practica["rate_a"], practica["duration_days"])
        tejido_b = simular_crecimiento_tejido(practica["rate_b"], practica["duration_days"])
        simulaciones = {
            "circuito_genetico": {
                "encendido_a": circuito_a,
                "apagado_b": circuito_b,
                "final_a": circuito_a[-1]["valor"],
                "final_b": circuito_b[-1]["valor"],
            },
            "tejido_sintetico": {
                "a": tejido_a,
                "b_control": tejido_b,
                "final_a": tejido_a[-1]["valor"],
                "final_b": tejido_b[-1]["valor"],
            },
        }
        diseno["circuito_genetico"] = (
            "Circuito genético sencillo: en A la señal enciende el gen "
            f"diseñado y la proteína relativa llega a {circuito_a[-1]['valor']}; "
            f"en B queda apagado, con solo una pequeña fuga, y llega a "
            f"{circuito_b[-1]['valor']} en 10 días inventados."
        )
        diseno["tejido_sintetico"] = (
            "Tejido sintético A/B: con el gen encendido, el tamaño relativo "
            f"llega a {tejido_a[-1]['valor']}; en el control B, apagado, a "
            f"{tejido_b[-1]['valor']} en {practica['duration_days']} días inventados."
        )
        critica.extend([
            "Qué falta: oxígeno, nutrientes, vasos, retirada de residuos y una parada de crecimiento; sin eso no hay tejido completo.",
            "Qué puede fallar: que el gen se encienda cuando no debe, que la célula gaste demasiada energía o que el tejido crezca desordenado.",
            "Seguridad: esto no da instrucciones para crear ADN, células o tejidos reales; solo practica el método en el ordenador.",
        ])
    if tema in ("placenta", "medula-osea", "celulas-sinteticas", "adn-programado", "adn-sintetico-genes"):
        critica.append(
            "Qué falta de verdad: un laboratorio real y autorizado; aquí solo "
            "practicamos el método con datos sintéticos."
        )
    lectura = (
        "Cómo leer el resultado: si A acaba por encima de B, solo puedes "
        "decir que en esta simulación, con estos ritmos inventados, A creció "
        "más. No demuestra nada sobre células reales ni sobre ninguna "
        "enfermedad. Anota la revisión con lo que salió, también si salió mal."
    )
    if tema == "adn-sintetico-genes":
        lectura = (
            "Cómo leer el resultado: si el circuito A encendido produce más "
            "proteína y el tejido sintético A crece más que el control B, "
            "solo puedes decir que en este modelo inventado encender el gen "
            "aumentó esas dos medidas. No demuestra que se pueda crear una "
            "célula artificial, un tejido real o un humanoide, ni que sea "
            "seguro. Anota la revisión, repite cambiando solo la señal y "
            "concluye sin pasarte de lo que muestran los datos sintéticos."
        )
    texto = "\n\n".join(
        [
            f"Leo, tu agente de laboratorio. De este tema sé {saber}; el "
            "conocimiento fino se lo pido a Ada y yo lo convierto en práctica.",
            f"Práctica que propongo: {practica['nombre']}.",
            f"Pregunta: {diseno['pregunta']}",
            f"Hipótesis de partida: {diseno['hipotesis']}",
            f"Variable que cambia (solo una): {diseno['variable_que_cambia']}.",
            diseno["condicion_a"] + " " + diseno["control_b"],
            f"Qué medir: {diseno['que_medir']}",
            diseno["repeticiones"],
            *(
                [diseno["circuito_genetico"], diseno["tejido_sintetico"]]
                if simulaciones
                else []
            ),
            "Mi crítica honesta:\n- " + "\n- ".join(critica),
            lectura,
        ]
    )
    return {
        "agente": "Leo",
        "tema": tema,
        "saber_para_cooperar": saber,
        "diseno": diseno,
        "critica": critica,
        "lectura_resultados": lectura,
        "practica": practica,
        "simulaciones": simulaciones,
        "texto": texto,
    }


def sesion_conjunta(pregunta: str) -> dict:
    """Sesión conjunta Ada + Leo para una pregunta de Miguel.

    Ada responde el conocimiento, Leo propone la práctica y la revisa con
    crítica honesta, y juntos dejan una conclusión y la siguiente pregunta
    pequeña. Todo en español sencillo y con datos sintéticos.
    """
    ada = responder_agente(pregunta)
    leo = revisar_practica(ada)
    conclusion = (
        f"Conclusión conjunta: Ada nos ha explicado «{ada['titulo']}» y Leo "
        f"lo ha convertido en la práctica «{ada['practica']['nombre']}» con "
        f"ritmos A={ada['practica']['rate_a']}/día y "
        f"B={ada['practica']['rate_b']}/día durante "
        f"{ada['practica']['duration_days']} días. Ejecuta el laboratorio, "
        "descarga el CSV, guarda tu revisión y concluye solo lo que muestren "
        "esos datos sintéticos. "
        f"Siguiente pregunta pequeña: {ada['siguiente_pregunta']}"
    )
    texto = "\n\n".join(
        [
            PRIVACIDAD,
            "— Ada, tu agente investigador —",
            ada["respuesta"],
            "— Leo, tu agente de laboratorio —",
            leo["texto"],
            "— Conclusión conjunta de Ada y Leo —",
            conclusion,
            LIMITES,
        ]
    )
    return {
        "pregunta": ada["pregunta"],
        "tema": ada["tema"],
        "titulo": ada["titulo"],
        "privacidad": PRIVACIDAD,
        "ada": ada,
        "leo": leo,
        "practica": ada["practica"],
        "conclusion": conclusion,
        "siguiente_pregunta": ada["siguiente_pregunta"],
        "limites": LIMITES,
        "respuesta": texto,
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Leo, agente de laboratorio local de Aurora Cell, en sesión conjunta con Ada"
    )
    parser.add_argument("pregunta", nargs="*", help="Pregunta en español sencillo")
    args = parser.parse_args()
    pregunta = " ".join(args.pregunta) or input("Pregunta para Ada y Leo: ")
    print(sesion_conjunta(pregunta)["respuesta"])


if __name__ == "__main__":
    main()
