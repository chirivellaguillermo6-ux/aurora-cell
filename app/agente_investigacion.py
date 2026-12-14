"""Ada, agente investigador de Aurora Cell.

Ayudante local y privado para Miguel: responde en español sencillo sobre
investigación, ADN, ADN sintético y genes diseñados, células, placenta, médula
ósea, organoides, ingeniería de tejidos, sensores y reparación de tejidos; propone la siguiente pregunta pequeña y prepara prácticas A/B con
datos sintéticos.

No es un ser vivo, no crea células reales y no sustituye a investigadores,
médicos ni laboratorios. Separa siempre lo que se sabe, lo que se está
probando, lo que es hipótesis y lo que hoy no está demostrado.
"""

from __future__ import annotations

import re
import unicodedata


LIMITES = (
    "Límites honestos: esto es estudio y simulación con datos sintéticos. "
    "No promete curas, vida artificial ni humanoides. Crear o modificar "
    "células reales, embriones o tejidos exigiría un laboratorio autorizado, "
    "permisos, supervisión científica y revisión ética y legal."
)

TEMAS = {
    "celula-viva": {
        "titulo": "Qué es una célula viva",
        "palabras": ["celula viva", "celula", "celulas", "vida", "viva", "vivas"],
        "sabe": (
            "Una célula viva tiene una membrana que la separa del exterior, "
            "usa energía, guarda instrucciones en su ADN, fabrica proteínas, "
            "responde a señales y puede dividirse. Necesita agua, nutrientes, "
            "una temperatura adecuada y eliminar residuos."
        ),
        "prueba": (
            "En laboratorios se cultivan células en placas con medios "
            "controlados y se mide cómo crecen, se diferencian o responden "
            "a una señal concreta."
        ),
        "hipotesis": (
            "Si cambiamos una sola condición, por ejemplo los nutrientes, "
            "podemos comprobar si el crecimiento cambia de forma repetible."
        ),
        "imposible": (
            "Hoy no se puede fabricar desde cero, en un ordenador, una "
            "célula completa igual que una natural y que funcione sola."
        ),
        "siguiente": "¿Qué parte mínima necesita una célula para mantenerse viva?",
        "practica": {
            "nombre": "Crecimiento celular según nutrientes",
            "pregunta": "¿Crece más rápido una población sintética con más nutrientes?",
            "variable": "ritmo de crecimiento",
            "rate_a": 0.55,
            "rate_b": 0.35,
            "duration_days": 10,
        },
    },
    "celulas-sinteticas": {
        "titulo": "Células sintéticas y adaptativas",
        "palabras": [
            "celula sintetica", "celulas sinteticas",
            "celula adaptativa", "celulas adaptativas", "biologia sintetica", "vesicula artificial", "sistema artificial",
        ],
        "sabe": (
            "La biología sintética modifica células existentes o construye "
            "sistemas parecidos a células para que hagan una función: "
            "detectar una sustancia, producir una proteína o responder a "
            "una señal."
        ),
        "prueba": (
            "Se están probando bacterias y levaduras programadas, vesículas "
            "artificiales y circuitos genéticos sencillos. Aún son sistemas "
            "limitados y necesitan condiciones muy controladas."
        ),
        "hipotesis": (
            "Una célula adaptativa útil tendría que detectar un cambio, "
            "decidir una respuesta sencilla y mantenerla sin perder el "
            "control del crecimiento."
        ),
        "imposible": (
            "Hoy no existe una célula artificial completa, autónoma y "
            "segura capaz de formar por sí sola un tejido complejo."
        ),
        "siguiente": "¿Qué función sencilla debería hacer primero una célula programada?",
        "practica": {
            "nombre": "Respuesta adaptativa a una señal",
            "pregunta": "¿Responde mejor la condición A cuando aparece una señal?",
            "variable": "ritmo de respuesta",
            "rate_a": 0.60,
            "rate_b": 0.30,
            "duration_days": 10,
        },
    },
    "adn-programado": {
        "titulo": "ADN programado",
        "palabras": ["adn programado", "programar el adn", "programar una celula", "programar las celulas", "programar celulas", "se pueden programar", "pueden programar las celulas", "programacion de celulas", "hasta donde se puede llegar programando", "circuito genetico", "circuitos geneticos", "interruptor genetico", "gen sintetico", "adn sintetico"],
        "sabe": (
            "El ADN guarda instrucciones. Cambiar o añadir genes puede hacer "
            "que una célula fabrique una proteína nueva o responda a una "
            "señal. Es como cambiar algunas líneas de un manual, pero la "
            "célula entera puede reaccionar de formas no previstas."
        ),
        "prueba": (
            "Se prueban circuitos genéticos que funcionan como interruptores: "
            "si aparece una sustancia, se enciende una función; si desaparece, "
            "se apaga."
        ),
        "hipotesis": (
            "Un programa seguro necesitaría interruptores de parada, límites "
            "de crecimiento y comprobación repetida antes de cualquier uso real."
        ),
        "imposible": (
            "Hoy no se puede escribir un ADN completo y predecir con certeza "
            "todo lo que hará un organismo complejo."
        ),
        "siguiente": "¿Qué interruptor de seguridad debería tener una célula programada?",
        "practica": {
            "nombre": "Interruptor genético encendido/apagado",
            "pregunta": "¿Qué ocurre si la señal A enciende el crecimiento y la B no?",
            "variable": "señal de encendido",
            "rate_a": 0.50,
            "rate_b": 0.15,
            "duration_days": 10,
        },
    },
    "adn-sintetico-genes": {
        "titulo": "ADN sintético, genes diseñados y tejidos artificiales",
        "palabras": [
            "crear su propio adn", "crear nuestro propio adn",
            "crear un adn", "crear adn", "hacer su propio adn",
            "hacer sus propios genes", "hacer nuestros propios genes",
            "crear genes", "genes disenados", "disenar genes",
            "gen disenado", "genoma sintetico", "genomas sinteticos",
            "celula minima", "tejido artificial", "tejidos artificiales",
            "ingenieria de tejidos", "crear tejidos", "crear un tejido",
            "celula artificial", "celulas artificiales",
            "adn artificial", "genes artificiales",
        ],
        "sabe": (
            "Diseñar ADN significa decidir en el ordenador el orden de sus "
            "letras y fabricar después esos tramos en un laboratorio "
            "autorizado; la célula no crea su ADN desde la nada, lo lee, lo "
            "copia y usa sus genes para fabricar proteínas. Un gen diseñado "
            "necesita también señales que digan cuándo encenderse y cuándo "
            "apagarse, y varios genes conectados pueden formar un circuito "
            "genético sencillo, parecido a un interruptor. Ya se han logrado "
            "genomas sintéticos bacterianos y una célula mínima de laboratorio "
            "con solo los genes imprescindibles para vivir en condiciones muy "
            "controladas. También hay ingeniería de tejidos y organoides: "
            "células cultivadas sobre soportes o en grupos pequeños que imitan "
            "parte de un tejido, y algunos tejidos sencillos se estudian o se "
            "usan en medicina con controles estrictos."
        ),
        "prueba": (
            "Se están probando bacterias y levaduras con ADN rediseñado, "
            "circuitos genéticos que detectan una señal y responden, células "
            "mínimas para entender qué genes son esenciales, y organoides o "
            "tejidos cultivados para estudiar enfermedades y probar ideas. "
            "Falta mucho para tejidos grandes y completos: necesitan vasos "
            "que lleven oxígeno y nutrientes, retirar residuos, defenderse de "
            "infecciones, mantenerse ordenados y parar de crecer cuando toca."
        ),
        "hipotesis": (
            "Si un circuito genético sintético se enciende solo con su señal "
            "y tiene una parada de seguridad, en la simulación producirá más "
            "proteína y un tejido inventado crecerá más ordenado que con el "
            "circuito apagado; eso solo enseña el método, no demuestra que "
            "una célula o un tejido real se comporten igual."
        ),
        "imposible": (
            "Hoy no se puede crear desde cero una célula artificial completa "
            "y autónoma, ni diseñar todos sus genes con resultado seguro, ni "
            "fabricar un tejido complejo completo, una placenta artificial "
            "funcional o un humanoide vivo. Tampoco deben diseñarse organismos "
            "peligrosos. Cualquier trabajo real con ADN sintético, células o "
            "tejidos exige laboratorio autorizado, permisos, supervisión "
            "científica y revisión ética y legal."
        ),
        "siguiente": "¿Qué función sencilla y segura debería hacer primero un gen diseñado: detectar una señal o fabricar una proteína?",
        "practica": {
            "nombre": "Circuito genético y tejido sintético A/B",
            "pregunta": "¿Qué ocurre si la señal A enciende un gen de crecimiento y en B queda apagado?",
            "variable": "señal que enciende el gen diseñado",
            "rate_a": 0.48,
            "rate_b": 0.22,
            "duration_days": 12,
        },
    },
    "placenta": {
        "titulo": "Placenta",
        "palabras": ["placenta", "cordon umbilical", "embarazo", "feto", "desarrollo del bebe", "intercambio madre bebe"],
        "sabe": (
            "La placenta es un órgano temporal del embarazo. Intercambia "
            "oxígeno y nutrientes entre la madre y el bebé, retira residuos, "
            "produce hormonas y actúa como barrera parcial. No es una bolsa "
            "simple: es tejido vivo con vasos y células especializadas."
        ),
        "prueba": (
            "Se estudian células de placenta, organoides y modelos de "
            "intercambio en laboratorio para entender enfermedades del "
            "embarazo. Una placenta artificial completa para desarrollar "
            "un ser humano no existe hoy como tecnología aprobada."
        ),
        "hipotesis": (
            "Un modelo útil tendría que controlar oxígeno, nutrientes, "
            "residuos, temperatura, infecciones y señales hormonales a la vez."
        ),
        "imposible": (
            "Hoy no se puede crear una placenta artificial completa y segura "
            "para desarrollar humanoides."
        ),
        "siguiente": "¿Qué intercambio de la placenta deberíamos simular primero: oxígeno o nutrientes?",
        "practica": {
            "nombre": "Intercambio tipo placenta",
            "pregunta": "¿Qué condición mantiene mejor un valor sintético de oxígeno?",
            "variable": "aporte de oxígeno/nutrientes",
            "rate_a": 0.45,
            "rate_b": 0.30,
            "duration_days": 10,
        },
    },
    "organoides": {
        "titulo": "Organoides",
        "palabras": ["organoide", "organoides", "mini organo", "miniorgano", "imitar un organo", "parte de un organo"],
        "sabe": (
            "Un organoide es una estructura pequeña de células que imita "
            "parte de un tejido u órgano. Sirve para estudiar desarrollo y "
            "respuestas, pero no es un órgano completo ni una persona."
        ),
        "prueba": (
            "Hay organoides de intestino, cerebro, hígado y placenta en "
            "investigación. Les faltan vasos sanguíneos completos, nervios, "
            "sistema inmunitario y el entorno entero del cuerpo."
        ),
        "hipotesis": (
            "Si un organoide recibe mejor oxígeno y nutrientes, podría "
            "crecer de forma más ordenada; hay que medirlo y repetirlo."
        ),
        "imposible": (
            "Hoy un organoide no puede convertirse por sí solo en un humanoide."
        ),
        "siguiente": "¿En qué se diferencia un organoide de un órgano completo?",
        "practica": {
            "nombre": "Crecimiento de organoide sintético",
            "pregunta": "¿Crece más ordenado con mejor aporte de nutrientes?",
            "variable": "aporte al organoide",
            "rate_a": 0.40,
            "rate_b": 0.25,
            "duration_days": 12,
        },
    },
    "sensores": {
        "titulo": "Sensores como nervios",
        "palabras": ["sensor", "sensores", "nervio", "nervios", "detectar", "sentir"],
        "sabe": (
            "Los nervios detectan cambios y envían señales. Un sensor "
            "artificial podría medir temperatura, presión, oxígeno, acidez "
            "o daño, y convertirlo en una señal eléctrica o química."
        ),
        "prueba": (
            "Existen sensores flexibles y piel artificial experimental que "
            "detectan tacto y temperatura. Unirlos a tejido vivo de forma "
            "segura y duradera sigue siendo investigación."
        ),
        "hipotesis": (
            "Un tejido con sensores necesitaría detectar el cambio, "
            "interpretarlo y responder sin dañar las células."
        ),
        "imposible": (
            "Hoy no hay sensores artificiales que den a un tejido artificial "
            "una sensibilidad completa igual que la humana."
        ),
        "siguiente": "¿Qué debería detectar primero un sensor: calor, presión u oxígeno?",
        "practica": {
            "nombre": "Sensor de oxígeno sintético",
            "pregunta": "¿Detecta antes el cambio la condición A que la B?",
            "variable": "sensibilidad del sensor",
            "rate_a": 0.65,
            "rate_b": 0.35,
            "duration_days": 8,
        },
    },
    "reparacion": {
        "titulo": "Reparación de tejidos",
        "palabras": ["reparar", "reparacion", "lesion", "lesiones", "curar", "herida"],
        "sabe": (
            "El cuerpo repara tejidos con inflamación controlada, células "
            "que se dividen, vasos nuevos y remodelación. No siempre queda "
            "igual que antes; a veces queda cicatriz."
        ),
        "prueba": (
            "Se investigan células madre, materiales de soporte y señales "
            "que ayuden a cerrar heridas o regenerar partes de tejidos."
        ),
        "hipotesis": (
            "Una reparación programada necesitaría saber dónde está el daño, "
            "cuánto crecer y cuándo parar."
        ),
        "imposible": (
            "Hoy no se puede garantizar que un tejido artificial se repare "
            "solo, sin errores, como en la ciencia ficción."
        ),
        "siguiente": "¿Cómo sabe un tejido cuándo debe parar de crecer al repararse?",
        "practica": {
            "nombre": "Reparación sintética con parada",
            "pregunta": "¿Qué condición repara antes sin pasarse de la capacidad?",
            "variable": "ritmo de reparación",
            "rate_a": 0.50,
            "rate_b": 0.30,
            "duration_days": 10,
        },
    },
    "bioetica": {
        "titulo": "Bioética y límites",
        "palabras": [
            "etica", "bioetica", "legal", "ley", "leyes", "permiso", "comite de etica", "consentimiento", "que se puede y que no", "limites legales", "humanoide",
            "humanoides", "esclavo", "violencia",
        ],
        "sabe": (
            "Investigar con células, embriones o seres que pudieran sentir "
            "exige normas éticas y legales. La seguridad, el consentimiento "
            "y evitar sufrimiento son límites centrales."
        ),
        "prueba": (
            "Los comités de ética revisan proyectos con células humanas, "
            "animales y datos de salud antes de autorizarlos."
        ),
        "hipotesis": (
            "Si un ser artificial pudiera pensar y sentir, habría que "
            "tratarlo como libre y con derechos, nunca como esclavo."
        ),
        "imposible": (
            "No es aceptable ni legal crear humanoides o experimentar con "
            "personas desde un programa casero."
        ),
        "siguiente": "¿Qué límite ético pondrías primero en esta investigación?",
        "practica": {
            "nombre": "Decisión ética paso a paso",
            "pregunta": "¿Qué riesgos hay que revisar antes de seguir investigando?",
            "variable": "revisión de riesgos",
            "rate_a": 0.35,
            "rate_b": 0.20,
            "duration_days": 6,
        },
    },
    "metodo-cientifico": {
        "titulo": "Método científico",
        "palabras": ["metodo cientifico", "metodo", "investigar", "investigacion", "hipotesis", "pregunta cientifica", "evidencia", "comprobar", "repetir un experimento", "reproducibilidad"],
        "sabe": "Investigar es hacer una pregunta clara, decir antes qué creemos que pasará, probarlo cambiando una cosa cada vez, medir, repetir y contar también lo que salió mal. Una sola prueba no demuestra una verdad para siempre.",
        "prueba": "Los equipos serios guardan datos, métodos y versiones para que otra persona pueda repetir el trabajo y comprobar si obtiene lo mismo.",
        "hipotesis": "Si la pregunta es pequeña y la medición está clara, el resultado será más fácil de repetir y de discutir.",
        "imposible": "Ningún método convierte una idea bonita en verdad sin pruebas; tampoco una simulación sustituye a un experimento real bien hecho.",
        "siguiente": "¿Qué pregunta pequeña puedes responder con una sola comparación A/B?",
        "practica": {"nombre": "Pregunta e hipótesis", "pregunta": "¿Qué condición A/B responde mejor a tu pregunta?", "variable": "una sola condición", "rate_a": 0.45, "rate_b": 0.30, "duration_days": 7},
    },
    "diseno-experimentos": {
        "titulo": "Diseño de experimentos",
        "palabras": ["diseno de experimentos", "experimento", "grupo control", "control", "variable", "variables", "muestra", "replicas", "repeticiones", "aleatorio", "ciego", "sesgo"],
        "sabe": "Un buen experimento compara con un control, cambia una variable principal, repite la medición y evita sesgos. Si cambias todo a la vez, no sabrás qué causó el resultado.",
        "prueba": "Se usan réplicas, asignación al azar y, cuando se puede, medición sin saber qué muestra es A o B para no engañarse.",
        "hipotesis": "Con control y repeticiones, una diferencia real se distingue mejor de una casualidad.",
        "imposible": "Un experimento mal diseñado no se arregla después con números bonitos; hay que repetirlo mejor.",
        "siguiente": "¿Cuál será tu grupo control y qué única variable cambiarás?",
        "practica": {"nombre": "Control frente a cambio", "pregunta": "¿Se mantiene igual el control B mientras cambia A?", "variable": "condición experimental", "rate_a": 0.50, "rate_b": 0.25, "duration_days": 7},
    },
    "estadistica": {
        "titulo": "Estadística básica",
        "palabras": ["estadistica", "promedio", "media", "mediana", "variabilidad", "desviacion", "porcentaje", "grafica", "datos", "significativo", "p valor", "error"],
        "sabe": "La estadística resume datos: promedio, mediana, dispersión y gráficas. También ayuda a preguntar si una diferencia puede deberse al azar. Hay que mirar el tamaño del efecto, no solo si sale significativo.",
        "prueba": "En investigación se repiten mediciones y se informan intervalos de incertidumbre para no vender una casualidad como descubrimiento.",
        "hipotesis": "Si repetimos la medición sintética varias veces, el promedio será más estable que un dato suelto.",
        "imposible": "La estadística no demuestra por sí sola la causa; un número llamativo puede venir de sesgos o de elegir solo los datos que gustan.",
        "siguiente": "¿Qué promedio y qué dispersión tienen tus dos condiciones A y B?",
        "practica": {"nombre": "Promedios A/B", "pregunta": "¿La diferencia A/B se mantiene al repetir la simulación?", "variable": "repetición de la medición", "rate_a": 0.48, "rate_b": 0.32, "duration_days": 10},
    },
    "fuentes": {
        "titulo": "Buscar y leer fuentes fiables",
        "palabras": ["fuentes", "fuente fiable", "articulo", "articulos", "paper", "publicacion", "revista cientifica", "buscar informacion", "bibliografia", "referencias", "pubmed"],
        "sabe": "Una fuente fiable dice quién hizo el estudio, con qué método, cuántas muestras, qué encontró y qué límites tiene. Un titular o un vídeo no bastan. Conviene comparar varias fuentes y mirar la fecha.",
        "prueba": "Las revisiones sistemáticas juntan muchos estudios y valoran su calidad antes de concluir.",
        "hipotesis": "Si dos fuentes independientes coinciden con métodos claros, la idea merece más confianza que si solo la repite una página.",
        "imposible": "Buscar en internet no garantiza verdad: hay estudios débiles, intereses comerciales y resultados que luego no se repiten.",
        "siguiente": "¿Quién hizo el estudio, con qué muestras y qué no pudo demostrar?",
        "practica": {"nombre": "Comparar dos fuentes", "pregunta": "¿Qué fuente explica mejor método, datos y límites?", "variable": "calidad de la fuente", "rate_a": 0.42, "rate_b": 0.28, "duration_days": 5},
    },
    "adn-genes": {
        "titulo": "ADN y genes",
        "palabras": ["adn y genes", "que es el adn", "doble helice", "cromosoma", "cromosomas", "genoma", "proteina", "proteinas", "arn", "codigo genetico", "letras del adn", "bases nitrogenadas"],
        "sabe": "El ADN es una molécula con cuatro letras: A, T, C y G. Los genes son tramos con instrucciones, muchas veces para fabricar proteínas. El ARN ayuda a leer esas instrucciones. El conjunto completo es el genoma.",
        "prueba": "Secuenciar ADN permite leer el orden de las letras y comparar personas, células o especies, con cuidado de no sacar conclusiones exageradas.",
        "hipotesis": "Cambiar una letra importante puede cambiar una proteína, pero muchas letras no tienen efecto o su efecto depende del contexto.",
        "imposible": "Leer el ADN no permite predecir toda una persona: influyen muchos genes, el ambiente, el azar y la historia de cada célula.",
        "siguiente": "¿Cómo pasa la información del ADN a una proteína?",
        "practica": {"nombre": "Copiar una secuencia", "pregunta": "¿Qué pasa si una letra cambia en una secuencia sintética?", "variable": "una letra del ADN", "rate_a": 0.44, "rate_b": 0.30, "duration_days": 6},
    },
    "mutaciones": {
        "titulo": "Mutaciones",
        "palabras": ["mutacion", "mutaciones", "errores al copiar", "error de copia", "cambio en el adn", "variante genetica", "variantes", "cancer y mutaciones"],
        "sabe": "Una mutación es un cambio en el ADN. Puede no hacer nada, cambiar una proteína o, en algunos casos, contribuir a una enfermedad. Las células reparan muchos errores al copiarse.",
        "prueba": "Se estudia qué mutaciones aparecen en tumores y qué genes de control del crecimiento quedan afectados, sin que una sola mutación explique todo el cáncer.",
        "hipotesis": "Si fallan los controles que paran la división, una población celular sintética crecerá más rápido en la simulación.",
        "imposible": "No toda mutación causa enfermedad ni se puede saber solo por una mutación cómo acabará una persona concreta.",
        "siguiente": "¿Qué controles impiden que una célula se divida sin parar?",
        "practica": {"nombre": "Control de crecimiento perdido", "pregunta": "¿Qué ocurre si A pierde un freno de crecimiento y B lo conserva?", "variable": "freno de división", "rate_a": 0.62, "rate_b": 0.34, "duration_days": 10},
    },
    "epigenetica": {
        "titulo": "Epigenética",
        "palabras": ["epigenetica", "epigenetico", "metilacion", "interruptores de genes", "encender y apagar genes", "sin cambiar las letras", "histonas"],
        "sabe": "La epigenética estudia marcas e interruptores que encienden o apagan genes sin cambiar las letras del ADN. Así, una célula de piel y una neurona pueden tener el mismo ADN y hacer trabajos distintos.",
        "prueba": "Se investigan marcas epigenéticas en desarrollo, cáncer y envejecimiento, y si algunas pueden cambiarse de forma segura.",
        "hipotesis": "Si un gen de crecimiento queda encendido demasiado tiempo en la simulación, la población crecerá más; si se apaga, bajará.",
        "imposible": "No se puede reprogramar una persona entera cambiando marcas epigenéticas a voluntad; es complejo y puede tener efectos no previstos.",
        "siguiente": "¿Qué gen conviene encender o apagar en cada tipo de célula?",
        "practica": {"nombre": "Gen encendido o apagado", "pregunta": "¿Qué cambia si el gen A está encendido y el B apagado?", "variable": "interruptor epigenético", "rate_a": 0.52, "rate_b": 0.24, "duration_days": 8},
    },
    "crispr": {
        "titulo": "CRISPR y edición genética",
        "palabras": ["crispr", "edicion genetica", "editar genes", "tijeras moleculares", "cortar el adn", "cas9", "terapia genica"],
        "sabe": "CRISPR es una herramienta que puede cortar el ADN en un sitio elegido para desactivar, corregir o insertar instrucciones. Es potente, pero puede cortar donde no debe y la célula repara el corte de formas distintas.",
        "prueba": "Se prueba en células en laboratorio y en algunas terapias muy concretas con controles estrictos. Editar embriones humanos para crear bebés no está permitido en la práctica clínica y plantea graves problemas éticos.",
        "hipotesis": "Una edición segura necesitaría llegar solo a las células deseadas, cortar solo el sitio correcto y comprobar efectos durante mucho tiempo.",
        "imposible": "CRISPR no permite hoy diseñar un humanoide ni corregir cualquier enfermedad sin riesgos.",
        "siguiente": "¿Cómo se comprueba que CRISPR no cortó en otro sitio?",
        "practica": {"nombre": "Edición con aciertos y errores", "pregunta": "¿Qué condición sintética acierta más y se equivoca menos?", "variable": "precisión de edición", "rate_a": 0.46, "rate_b": 0.30, "duration_days": 8},
    },
    "celulas-madre": {
        "titulo": "Células madre",
        "palabras": ["celulas madre", "celula madre", "totipotente", "pluripotente", "ips", "reprogramar celulas"],
        "sabe": "Las células madre pueden dividirse y dar lugar a células especializadas. En la médula ósea forman las células de la sangre. Algunas células adultas pueden reprogramarse en laboratorio a un estado parecido al embrionario, llamadas iPS.",
        "prueba": "Se estudian para entender enfermedades, probar fármacos y, en casos concretos, regenerar tejidos. La leucemia se relaciona con células sanguíneas que crecen mal en la médula ósea.",
        "hipotesis": "Si las señales de diferenciación son claras, una población sintética producirá más células del tipo deseado y menos desorden.",
        "imposible": "Las células madre no son una cura universal ni pueden crear hoy un órgano completo o un humanoide.",
        "siguiente": "¿Qué señales le dicen a una célula madre en qué convertirse?",
        "practica": {"nombre": "Diferenciación guiada", "pregunta": "¿Qué señal produce una población sintética más ordenada?", "variable": "señal de diferenciación", "rate_a": 0.47, "rate_b": 0.31, "duration_days": 12},
    },
    "diferenciacion": {
        "titulo": "Diferenciación celular y desarrollo",
        "palabras": ["diferenciacion", "diferenciarse", "como se especializa una celula", "se especializan las celulas", "celula se convierte en otra", "desarrollo embrionario", "embrion", "tejidos se forman", "especializarse", "destino celular", "morfogenesis"],
        "sabe": "Diferenciarse es especializarse: una célula activa unos genes y apaga otros hasta convertirse, por ejemplo, en piel, músculo o neurona. En el desarrollo importan señales, posición, tiempo y contacto con vecinas.",
        "prueba": "Los organoides y modelos de desarrollo ayudan a ver cómo aparecen capas y estructuras, pero de forma simplificada.",
        "hipotesis": "Si una señal llega antes o más fuerte en la simulación, más células tomarán un destino concreto.",
        "imposible": "Todavía no se puede dirigir desde cero todo el desarrollo de un cuerpo humano artificial de forma segura.",
        "siguiente": "¿Qué señal decide el primer destino de una célula?",
        "practica": {"nombre": "Señal y destino celular", "pregunta": "¿Qué intensidad de señal ordena mejor el crecimiento sintético?", "variable": "intensidad de señal", "rate_a": 0.43, "rate_b": 0.29, "duration_days": 12},
    },
    "bioinformatica": {
        "titulo": "Bioinformática básica",
        "palabras": ["bioinformatica", "secuenciar", "secuenciacion", "ordenador y adn", "datos geneticos", "algoritmo", "base de datos", "comparar secuencias", "comparan secuencias", "secuencias en el ordenador", "genoma en el ordenador"],
        "sabe": "La bioinformática usa ordenadores para guardar, comparar y analizar datos biológicos: secuencias de ADN, proteínas, imágenes y resultados. Ayuda a encontrar patrones, pero un patrón no siempre es una causa.",
        "prueba": "Se usan programas para alinear secuencias, buscar variantes y simular redes de genes antes de probar en laboratorio.",
        "hipotesis": "Si dos secuencias sintéticas se parecen mucho, quizá comparten función; hay que comprobarlo con más datos.",
        "imposible": "Un programa no convierte datos en verdad automática: si los datos son malos o el modelo es simple, la conclusión puede fallar.",
        "siguiente": "¿Qué datos necesitas guardar para repetir tu análisis igual?",
        "practica": {"nombre": "Comparar secuencias sintéticas", "pregunta": "¿Qué condición conserva mejor la secuencia al copiarla?", "variable": "errores de copia", "rate_a": 0.40, "rate_b": 0.26, "duration_days": 6},
    },
    "medula-osea": {
        "titulo": "Médula ósea y formación de la sangre",
        "palabras": [
            "medula osea", "tuetano", "donde se hace la sangre",
            "donde se forma la sangre", "como se forma la sangre",
            "hematopoyesis", "celulas madre hematopoyeticas",
            "celulas madre de la sangre", "globulos rojos",
            "globulos blancos", "plaquetas", "hemoglobina",
            "trasplante de medula", "donacion de medula", "donar medula",
            "leucemia", "nicho de la medula", "baja la hemoglobina",
            "hemoglobina baja", "anemia",
        ],
        "sabe": (
            "La médula ósea es el tejido blando que está dentro de algunos "
            "huesos, como la pelvis, las costillas y el esternón; en lenguaje "
            "corriente a veces se le llama tuétano, aunque no es lo mismo que "
            "la médula espinal, que es parte del sistema nervioso. En la "
            "médula ósea ocurre la hematopoyesis: las células madre "
            "hematopoyéticas, las células madre de la sangre, se dividen y "
            "dan lugar a glóbulos rojos, que llevan oxígeno gracias a la "
            "hemoglobina; glóbulos blancos, que defienden de infecciones; y "
            "plaquetas, que ayudan a cerrar heridas y detener sangrados. "
            "Esas células madre viven en un entorno especial llamado nicho, "
            "con células de apoyo, vasos y señales que les dicen cuándo "
            "dividirse, cuándo especializarse y cuándo quedarse en reposo. "
            "En general, la leucemia aparece cuando una célula de la sangre "
            "en la médula ósea adquiere cambios que hacen que se multiplique "
            "mal y desplace a las células normales; hay tipos distintos y "
            "cada caso lo valora el equipo médico. Si la hemoglobina baja en "
            "una persona concreta, puede haber causas generales muy distintas "
            "(falta de hierro, sangrado, riñón, inflamación o problemas de la "
            "médula, entre otras) y solo su médico, con su analítica e "
            "historia, puede decir qué pasa: Ada explica en general, no "
            "diagnostica a nadie."
        ),
        "prueba": (
            "Se investiga cómo el nicho mantiene sanas a las células madre de "
            "la sangre, cómo aparecen los cambios que llevan a leucemias y "
            "cómo hacer trasplantes de médula o de células madre más seguros: "
            "en un trasplante, en general, se sustituye la médula enferma por "
            "células madre sanas, propias o de un donante compatible, tras un "
            "tratamiento previo y con muchos controles. La donación de médula "
            "suele hacerse recogiendo células madre de la sangre del donante "
            "o, en algunos casos, de la pelvis, y la compatibilidad se busca "
            "en registros de donantes. También se prueban organoides y "
            "modelos de médula en laboratorio para estudiar el nicho sin "
            "tocar a personas."
        ),
        "hipotesis": (
            "Si el nicho manda señales más ordenadas en una simulación, la "
            "producción sintética de células de la sangre será más equilibrada; "
            "si una población pierde los frenos de crecimiento, crecerá más "
            "rápido y desplazará a la normal, como idea general a estudiar con "
            "datos inventados."
        ),
        "imposible": (
            "Hoy no se puede fabricar una médula ósea completa en un "
            "ordenador, ni predecir la evolución de una persona, ni prometer "
            "una cura de la leucemia desde Aurora Cell. Cualquier decisión "
            "sobre diagnóstico, trasplante o tratamiento corresponde al "
            "equipo médico de cada persona."
        ),
        "siguiente": "¿Qué señal del nicho le dice a una célula madre de la sangre que se divida o que descanse?",
        "practica": {
            "nombre": "Producción de sangre equilibrada o desordenada",
            "pregunta": "¿Qué población sintética crece más: la que conserva los frenos o la que los pierde?",
            "variable": "frenos de crecimiento en la médula sintética",
            "rate_a": 0.60,
            "rate_b": 0.35,
            "duration_days": 10,
        },
    },
    'interior-celula': {'titulo': 'La célula por dentro: partes y trabajos', 'palabras': ['celula por dentro', 'como es una celula por dentro', 'de que esta compuesta una celula', 'partes de la celula', 'organulos', 'membrana celular', 'nucleo celular', 'mitocondrias', 'ribosomas', 'citoplasma', 'lisosomas', 'aparato de golgi', 'reticulo endoplasmatico', 'citoesqueleto'], 'sabe': 'Una célula humana típica tiene membrana, que separa dentro y fuera y regula qué entra y sale; citoplasma, donde ocurre gran parte del trabajo; núcleo, que guarda casi todo el ADN; ribosomas, que fabrican proteínas; mitocondrias, que producen energía utilizable; retículo y aparato de Golgi, que preparan y reparten proteínas y grasas; lisosomas, que reciclan residuos; y citoesqueleto, que da forma y mueve materiales. No todas las células tienen todas las piezas igual: los glóbulos rojos maduros, por ejemplo, no tienen núcleo.', 'prueba': 'En laboratorio se observan estas partes con microscopios y se mide qué ocurre cuando una señal o un nutriente cambia, siempre en células cultivadas y con controles.', 'hipotesis': 'Si falla la energía o la limpieza en una simulación, el crecimiento sintético bajará aunque haya nutrientes, porque una célula necesita varias funciones a la vez.', 'imposible': 'Ver las piezas no basta para fabricar una célula completa desde cero ni para predecir todo lo que hará una célula real.', 'siguiente': '¿Qué parte de la célula quieres mirar primero: membrana, núcleo o mitocondrias?', 'practica': {'nombre': 'Energía y limpieza celular', 'pregunta': '¿Crece menos una población sintética si baja su energía disponible?', 'variable': 'energía disponible', 'rate_a': 0.55, 'rate_b': 0.3, 'duration_days': 10}},
    'tipos-celulas': {'titulo': 'Tipos de células y su trabajo', 'palabras': ['tipos de celulas', 'cuantos tipos de celulas', 'cuantas celulas hay', 'cuantas celulas tiene el cuerpo', 'billones de celulas', 'a que se dedica cada celula', 'trabajo de cada celula', 'neuronas', 'celulas musculares', 'celulas de la piel', 'celulas del higado', 'celulas del hueso'], 'sabe': 'El cuerpo humano tiene decenas de billones de células y más de 200 tipos. Los glóbulos rojos llevan oxígeno, los blancos defienden, las plaquetas ayudan a cerrar heridas, las neuronas transmiten mensajes, las musculares se contraen, las de la piel protegen, las del hueso forman y reparan el esqueleto y las del hígado transforman sustancias. Casi todas guardan el mismo ADN; se diferencian por los genes que tienen encendidos.', 'prueba': 'Los atlas celulares miden genes activos en muchas células para clasificar tipos y estados, y todavía aparecen subtipos nuevos según el tejido y la situación.', 'hipotesis': 'Si dos poblaciones sintéticas encienden programas distintos, producirán funciones distintas aunque partan de las mismas instrucciones.', 'imposible': 'Contar tipos no significa conocer por completo cada célula ni poder fabricar un cuerpo juntando piezas sueltas.', 'siguiente': '¿Qué tipo de célula quieres conocer primero: sangre, neurona, músculo o piel?', 'practica': {'nombre': 'Mismo ADN, trabajos distintos', 'pregunta': '¿Qué programa sintético produce más función especializada?', 'variable': 'programa de genes encendido', 'rate_a': 0.5, 'rate_b': 0.32, 'duration_days': 10}},
    'cromosomas': {'titulo': 'Cromosomas: los 46 tomos del ADN', 'palabras': ['46 cromosomas', 'cuarenta y seis cromosomas', 'que son los cromosomas', 'cromosomas', 'pares de cromosomas', 'cromosoma x', 'cromosoma y', 'cariotipo', 'tomos del adn'], 'sabe': 'En casi cada célula humana hay 46 cromosomas: 23 pares. Un cromosoma es ADN muy empaquetado con proteínas, como un tomo de una enciclopedia; dentro van muchos genes y también tramos que regulan cuándo se leen. Heredamos un juego de 23 de cada progenitor. Los cromosomas sexuales suelen ser XX o XY, aunque existen variaciones. Al dividirse, la célula copia y reparte los cromosomas para que cada célula hija reciba su juego.', 'prueba': 'El cariotipo y la secuenciación permiten ver si falta o sobra material cromosómico y estudiar reordenaciones, con interpretación médica especializada cuando se trata de una persona.', 'hipotesis': 'Si el reparto de cromosomas falla en una simulación, algunas células hijas quedarán con instrucciones de más o de menos y crecerán peor.', 'imposible': 'Tener el mapa de los 46 tomos no permite predecir toda una persona ni corregir cualquier cambio cromosómico sin riesgos.', 'siguiente': '¿Quieres seguir por cómo se copian los cromosomas antes de dividirse una célula?', 'practica': {'nombre': 'Reparto de cromosomas', 'pregunta': '¿Qué población sintética crece mejor: reparto ordenado o reparto con errores?', 'variable': 'errores de reparto', 'rate_a': 0.52, 'rate_b': 0.28, 'duration_days': 10}},
    'crecimiento-division': {'titulo': 'Cómo crece y se divide una célula', 'palabras': ['como crece una celula', 'como se divide una celula', 'division celular', 'mitosis', 'meiosis', 'ciclo celular', 'se divide en dos', 'duplicar el adn', 'copiar el adn antes de dividirse', 'fases de la division'], 'sabe': 'Para dividirse por mitosis, una célula crece, copia su ADN y sus cromosomas, comprueba daños, separa las copias y se parte en dos células hijas parecidas. Hay puntos de control que pueden parar el ciclo si algo va mal. La meiosis es distinta: forma óvulos o espermatozoides con 23 cromosomas y mezcla información de los dos progenitores.', 'prueba': 'Se estudian las señales que empujan o frenan el ciclo celular porque, cuando los frenos fallan, puede aparecer crecimiento descontrolado; también se prueban fármacos que actúan sobre la división, con efectos y límites conocidos.', 'hipotesis': 'Si una población sintética pierde un punto de control, crecerá más rápido en la simulación, pero también acumulará más errores.', 'imposible': 'Acelerar la división no crea automáticamente tejido sano: sin orden, oxígeno, nutrientes y parada, el crecimiento puede ser dañino.', 'siguiente': '¿Qué freno de la división quieres estudiar primero?', 'practica': {'nombre': 'División con frenos o sin frenos', 'pregunta': '¿Qué población sintética crece más si pierde un freno de división?', 'variable': 'freno del ciclo celular', 'rate_a': 0.62, 'rate_b': 0.36, 'duration_days': 10}},
    'lectura-gen': {'titulo': 'Cómo se lee un gen y se fabrica una proteína', 'palabras': ['como se lee un gen', 'leer un gen', 'se lee el adn', 'transcripcion', 'traduccion', 'arn mensajero', 'fabricar una proteina', 'como se fabrica una proteina', 'del adn a la proteina', 'ribosoma lee', 'codigo de tres letras', 'codones'], 'sabe': 'Leer un gen tiene dos grandes pasos. En la transcripción, la célula copia el tramo de ADN del gen en ARN mensajero. En la traducción, un ribosoma lee ese ARN de tres letras en tres letras y une aminoácidos en orden hasta formar una proteína. Después la proteína se pliega y puede modificarse; su forma ayuda a decidir su trabajo. Las señales de la célula deciden qué genes se leen, cuánto y cuándo.', 'prueba': 'Se mide el ARN y las proteínas de células cultivadas para saber qué genes están activos y cómo responden a una señal o a un fármaco en investigación.', 'hipotesis': 'Si un gen sintético se transcribe más, la simulación producirá más proteína, salvo que falte energía o materia prima.', 'imposible': 'Conocer la secuencia no garantiza la forma final ni el efecto completo de una proteína en una persona.', 'siguiente': '¿Quieres practicar con un gen que se enciende solo cuando llega una señal?', 'practica': {'nombre': 'Del gen a la proteína', 'pregunta': '¿Qué condición sintética fabrica más proteína: gen leído o gen en silencio?', 'variable': 'lectura del gen', 'rate_a': 0.58, 'rate_b': 0.2, 'duration_days': 8}},
    'sensores-celulares': {'titulo': 'Sensores de la célula: detectar sustancias y señales', 'palabras': ['sensores de la celula', 'celulas que detectan', 'detectar sustancias', 'receptores celulares', 'receptor de la celula', 'senal quimica', 'mensajeros celulares', 'como detecta una celula', 'como detectan', 'detectan las celulas', 'detectan una sustancia', 'biosensor', 'biosensores', 'celula sensor'], 'sabe': 'Las células detectan su entorno con receptores: proteínas de la membrana o del interior que reconocen una sustancia, luz, presión o cambios químicos. Al activarse, lanzan mensajeros internos que pueden encender o apagar genes, mover la célula o liberar otra señal. Un biosensor de laboratorio aprovecha esa idea para avisar, por ejemplo brillando, cuando aparece una sustancia.', 'prueba': 'Se prueban células y sistemas sin células que detectan contaminantes, nutrientes o marcadores en muestras, buscando que no den falsas alarmas.', 'hipotesis': 'Si el sensor sintético es más sensible, responderá antes a la señal, pero también puede equivocarse más si el umbral es demasiado bajo.', 'imposible': 'Un sensor que brilla en laboratorio no diagnostica por sí solo una enfermedad ni controla una célula real sin riesgos.', 'siguiente': '¿Qué debería detectar primero tu sensor: oxígeno, una sustancia o un cambio de acidez?', 'practica': {'nombre': 'Sensor sensible o prudente', 'pregunta': '¿Qué sensor sintético detecta antes la señal sin pasarse de falsas alarmas?', 'variable': 'sensibilidad del sensor', 'rate_a': 0.65, 'rate_b': 0.35, 'duration_days': 8}},
    'circuitos-geneticos': {'titulo': 'Circuitos genéticos: si pasa esto, haz aquello', 'palabras': ['circuitos geneticos', 'circuito genetico', 'si pasa esto haz aquello', 'puerta logica genetica', 'retroalimentacion genetica', 'dos senales', 'circuito con dos senales', 'memoria genetica', 'oscilador genetico'], 'sabe': 'Un circuito genético une varios genes y señales: un gen puede encender a otro, apagarlo o responder solo si llegan dos señales a la vez. Con retroalimentación, la propia salida puede frenar o reforzar el circuito, creando memoria sencilla u oscilaciones. Cuantas más piezas, más difícil es que todo funcione como se dibujó, porque la célula gasta energía y las piezas se estorban entre sí.', 'prueba': 'En bacterias y levaduras se prueban interruptores, sensores y circuitos de dos señales en laboratorio autorizado, midiendo fugas, retrasos y fallos.', 'hipotesis': 'Si el circuito sintético exige dos señales para encenderse, dará menos falsas alarmas que uno que responde a una sola.', 'imposible': 'Hoy no se puede programar una célula como un ordenador perfecto ni garantizar que un circuito complejo siga funcionando igual en un tejido.', 'siguiente': '¿Prefieres un circuito que responda a una señal o que necesite dos para mayor seguridad?', 'practica': {'nombre': 'Circuito de dos señales', 'pregunta': '¿Qué circuito sintético se enciende con menos errores: una señal o dos?', 'variable': 'número de señales exigidas', 'rate_a': 0.48, 'rate_b': 0.3, 'duration_days': 10}},
    'tejidos': {'titulo': 'Tejidos: muchas células trabajando juntas', 'palabras': ['que es un tejido', 'tejidos del cuerpo', 'muchas celulas juntas', 'matriz extracelular', 'union entre celulas', 'tejido epitelial', 'tejido muscular', 'tejido nervioso', 'tejido conectivo', 'como se forma un tejido'], 'sabe': 'Un tejido es un conjunto ordenado de células parecidas o cooperantes, unidas entre sí y a una matriz que ellas mismas fabrican. Hay tejidos epiteliales que cubren, conectivos que sostienen, musculares que se contraen y nerviosos que transmiten señales. Para funcionar necesitan vasos o cercanía a ellos, oxígeno, nutrientes, retirada de residuos y señales que mantengan el orden.', 'prueba': 'La ingeniería de tejidos cultiva células sobre soportes y prueba cómo se ordenan; algunos tejidos sencillos se usan o estudian en medicina, pero los grandes y complejos siguen siendo difíciles.', 'hipotesis': 'Si las células sintéticas reciben soporte y oxígeno suficientes, el tejido inventado crecerá más ordenado que sin soporte.', 'imposible': 'Juntar células en una placa no crea automáticamente un órgano completo ni un tejido listo para una persona.', 'siguiente': '¿Qué tejido quieres mirar primero: piel, músculo, hueso o sangre?', 'practica': {'nombre': 'Tejido con soporte o sin soporte', 'pregunta': '¿Qué tejido sintético crece más ordenado: con soporte y oxígeno o sin ellos?', 'variable': 'soporte y oxígeno', 'rate_a': 0.5, 'rate_b': 0.27, 'duration_days': 12}},
    'placenta-artificial': {'titulo': 'Placenta artificial: lo que se sabe y lo que falta', 'palabras': ['placenta artificial', 'utero artificial', 'incubadora liquida', 'placenta sintetica', 'mantener un prematuro', 'bebe prematuro extremo'], 'sabe': 'La placenta natural intercambia oxígeno y nutrientes, retira residuos, produce hormonas y protege en parte al bebé. Los sistemas llamados placenta o útero artificiales en investigación intentan ayudar a fetos muy prematuros ya formados, sobre todo en animales, manteniendo circulación y oxigenación fuera del útero. No son una placenta completa creada desde cero ni sirven para crear un ser humano o un humanoide.', 'prueba': 'Hay experimentos en animales y estudios de seguridad; en humanos no es un tratamiento aprobado de uso general y exige comités éticos, ensayos y controles muy estrictos.', 'hipotesis': 'Si un modelo sintético controla oxígeno, nutrientes, residuos y temperatura a la vez, mantendrá valores más estables que si solo controla el oxígeno.', 'imposible': 'Hoy no existe una placenta artificial segura y aprobada para desarrollar personas ni humanoides.', 'siguiente': '¿Qué intercambio simulamos primero: oxígeno, nutrientes o retirada de residuos?', 'practica': {'nombre': 'Oxígeno estable en un modelo', 'pregunta': '¿Qué modelo sintético mantiene mejor el oxígeno: control simple o control completo?', 'variable': 'control del intercambio', 'rate_a': 0.52, 'rate_b': 0.34, 'duration_days': 10}},
    'leucemia-general': {'titulo': 'Leucemia en general: cuando falla la fábrica de la sangre', 'palabras': ['que es la leucemia', 'leucemia en general', 'leucemia mieloide', 'leucemia aguda', 'leucemia cronica', 'cancer de la sangre', 'celulas leucemicas', 'falla la fabrica de la sangre'], 'sabe': 'La leucemia es un grupo de cánceres de las células que forman la sangre, sobre todo en la médula ósea. Una célula adquiere cambios que hacen que se multiplique mal, no madure bien o desplace a las células normales; por eso pueden bajar glóbulos rojos, defensas sanas o plaquetas. Hay tipos agudos y crónicos, mieloides y linfoides, con evoluciones y tratamientos distintos. Esto es información general: no diagnostica ni valora el caso de ninguna persona.', 'prueba': 'Se investiga qué cambios genéticos aparecen, cómo el entorno de la médula influye y qué tratamientos dirigidos o celulares pueden ayudar en tipos concretos, siempre en hospitales y ensayos controlados.', 'hipotesis': 'Si una población sintética pierde frenos y madura mal, crecerá más y desplazará a la población normal en la simulación; eso enseña la idea, no predice una enfermedad real.', 'imposible': 'Aurora Cell no puede diagnosticar, pronosticar ni curar la leucemia; cualquier decisión médica corresponde al equipo que trata a cada persona.', 'siguiente': '¿Quieres que sigamos por los tipos de leucemia o por cómo se estudia en laboratorio?', 'practica': {'nombre': 'Fábrica de sangre desordenada', 'pregunta': '¿Qué población sintética desplaza a la normal: la que conserva frenos o la que los pierde?', 'variable': 'frenos y maduración', 'rate_a': 0.64, 'rate_b': 0.35, 'duration_days': 10}},
    'anomalias-mejora': {'titulo': 'Anomalías y cómo mejorar un experimento', 'palabras': ['anomalia', 'anomalias', 'dato raro', 'datos raros', 'resultado raro', 'fallo del experimento', 'fallos del experimento', 'como mejorar un experimento', 'mejorar el experimento', 'que salio mal', 'error experimental', 'artefacto', 'valor atipico', 'no coincide la repeticion'], 'sabe': 'Una anomalía es un resultado que no encaja con lo esperado o con las repeticiones. Puede ser un descubrimiento, pero antes hay que descartar fallos: cambiar dos variables a la vez, partir de valores distintos, medir mal, copiar mal un número, contaminar una muestra o elegir solo los datos que gustan. Mejorar un experimento significa repetir, usar control, cambiar una sola cosa, registrar todo con procedencia y contar también lo que salió mal.', 'prueba': 'Los laboratorios serios repiten, calibran instrumentos, ciegan la medición cuando pueden y guardan datos crudos para que otra persona compruebe el resultado.', 'hipotesis': 'Si repetimos la simulación con los mismos datos y sale distinto, hay un error de registro o de cálculo que debemos encontrar antes de concluir.', 'imposible': 'Borrar una anomalía porque estorba no la convierte en falsa; sin repetir y revisar, no sabemos si era fallo o pista importante.', 'siguiente': '¿Qué anomalía quieres revisar primero: no coincide la repetición o un dato se sale de la gráfica?', 'practica': {'nombre': 'Cazar la anomalía', 'pregunta': '¿Qué condición sintética se repite igual y cuál introduce un dato raro?', 'variable': 'error de medición', 'rate_a': 0.5, 'rate_b': 0.3, 'duration_days': 7}},
}

RUTA = [
    "¿Qué es una célula viva y qué partes mínimas necesita para mantenerse?",
    "¿Qué se ha logrado ya con células sintéticas y qué falta todavía?",
    "¿Cómo se programan células con ADN para que hagan una función concreta?",
    "¿Cómo funciona la placenta: oxígeno, nutrientes, barrera y hormonas?",
    "¿Cómo forma la médula ósea la sangre y qué es el nicho de las células madre hematopoyéticas?",
    "¿Qué es un organoide y en qué se diferencia de un órgano completo?",
    "¿Qué se ha logrado con genomas sintéticos, células mínimas, genes diseñados e ingeniería de tejidos, y qué falta todavía?",
    "¿Qué sensores podrían imitar nervios para detectar cambios?",
    "¿Cómo se repara un tejido cuando se lesiona y cuándo para?",
    "¿Qué riesgos éticos y legales habría antes de pensar en humanoides?",
]


RUTA_NIVELES = [
    {
        "nivel": "Nivel 1 · Empezar a investigar",
        "pasos": [
            "Qué es una célula viva y qué necesita para mantenerse.",
            "Método científico: pregunta, hipótesis, prueba A/B y repetición.",
            "Cómo leer una fuente fiable sin creerse solo el titular.",
        ],
    },
    {
        "nivel": "Nivel 2 · ADN paso a paso",
        "pasos": [
            "ADN y genes: letras A, T, C y G, ARN y proteínas.",
            "Mutaciones: errores de copia, reparación y cuándo importan.",
            "Epigenética: interruptores que encienden y apagan genes.",
            "CRISPR: cortar y editar ADN, aciertos, errores y límites.",
        ],
    },
    {
        "nivel": "Nivel 3 · Células y tejidos",
        "pasos": [
            "Células madre y diferenciación: cómo se especializa una célula.",
            "Placenta y desarrollo: oxígeno, nutrientes, barrera y hormonas.",
            "Médula ósea: hematopoyesis, glóbulos rojos y blancos, plaquetas, nicho y leucemia en general.",
            "Organoides: mini-tejidos útiles que no son órganos completos.",
            "Sensores y reparación: detectar daño, responder y parar.",
        ],
    },
    {
        "nivel": "Nivel 4 · Investigar con datos",
        "pasos": [
            "Diseño de experimentos: control, variables, réplicas y sesgos.",
            "Estadística básica: promedios, dispersión, gráficas e incertidumbre.",
            "Bioinformática: secuencias, bases de datos y simulaciones.",
            "ADN sintético y genes diseñados: genomas sintéticos, célula mínima y circuitos genéticos.",
            "Ingeniería de tejidos y organoides: soportes, oxígeno, vasos y límites.",
            "Biología sintética y bioética: qué se puede probar y qué no debe hacerse.",
        ],
    },
]


def ruta_aprendizaje() -> list[dict]:
    """Ruta por niveles de investigación y ADN para Miguel."""
    return [
        {"nivel": nivel["nivel"], "pasos": list(nivel["pasos"])}
        for nivel in RUTA_NIVELES
    ]


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]+", " ", texto)


def detectar_tema(pregunta: str) -> str | None:
    """Detecta el tema por frases y sinónimos; None si no lo reconoce."""
    texto = " " + _normalizar(pregunta) + " "
    mejor_tema = None
    mejor_puntos = 0
    for clave, tema in TEMAS.items():
        puntos = 0
        for palabra in tema["palabras"]:
            frase = _normalizar(palabra).strip()
            if frase and f" {frase} " in texto:
                # Las frases largas y concretas pesan más que una palabra suelta.
                puntos += 2 + len(frase.split())
        # Temas muy concretos ganan cuando se nombran con claridad.
        if clave in ("placenta", "bioetica", "crispr", "epigenetica", "medula-osea", "adn-sintetico-genes", "interior-celula", "tipos-celulas", "cromosomas", "crecimiento-division", "lectura-gen", "sensores-celulares", "circuitos-geneticos", "tejidos", "placenta-artificial", "leucemia-general", "anomalias-mejora") and puntos:
            puntos += 2
        if puntos > mejor_puntos:
            mejor_tema, mejor_puntos = clave, puntos
    return mejor_tema if mejor_puntos else None


def ruta_investigacion() -> list[str]:
    return list(RUTA)


def responder_agente(pregunta: str) -> dict:
    """Responde una pregunta de Miguel en español sencillo.

    Devuelve un diccionario listo para la interfaz local y para pruebas.
    """
    pregunta = (pregunta or "").strip()
    if not pregunta:
        pregunta = "¿Por dónde empiezo a investigar células y placenta?"
    clave = detectar_tema(pregunta)
    if clave is None:
        clave = "no-lo-se-todavia"
        tema = {
            "titulo": "Todavía no lo sé",
            "sabe": (
                "No reconozco ese tema en mi base de conocimiento local, así "
                "que no voy a inventar una respuesta."
            ),
            "prueba": (
                "Podemos buscarlo en fuentes fiables: quién lo estudió, con "
                "qué método, cuántas muestras y qué límites declaró."
            ),
            "hipotesis": (
                "Primero hay que convertir la duda en una pregunta pequeña "
                "que se pueda comprobar o simular."
            ),
            "imposible": (
                "Sin fuentes ni datos no se puede afirmar que sea verdad."
            ),
            "siguiente": "¿Puedes decirlo con otras palabras o darme una pista del tema?",
            "practica": {
                "nombre": "Buscar antes de concluir",
                "pregunta": "¿Qué fuente explica mejor método, datos y límites?",
                "variable": "calidad de la fuente",
                "rate_a": 0.42,
                "rate_b": 0.28,
                "duration_days": 5,
            },
        }
    else:
        tema = TEMAS[clave]
    practica = dict(tema["practica"])
    practica["instrucciones"] = (
        "Práctica en Aurora Cell con datos sintéticos: ejecuta el laboratorio "
        f"A/B con ritmo A={practica['rate_a']}/día y B={practica['rate_b']}/día "
        f"durante {practica['duration_days']} días, guarda la revisión y "
        "descarga el CSV para comparar. Concluye solo lo que muestren esos "
        "datos inventados."
    )
    texto = "\n\n".join(
        [
            f"Tema: {tema['titulo']}",
            f"Lo que se sabe: {tema['sabe']}",
            f"Lo que se está probando: {tema['prueba']}",
            f"Hipótesis para estudiar: {tema['hipotesis']}",
            f"Lo que hoy no está demostrado: {tema['imposible']}",
            f"Siguiente pregunta pequeña: {tema['siguiente']}",
            f"Práctica propuesta: {practica['nombre']}. {practica['pregunta']} "
            f"Variable que cambia: {practica['variable']}.",
            practica["instrucciones"],
            LIMITES,
        ]
    )
    return {
        "pregunta": pregunta,
        "tema": clave,
        "titulo": tema["titulo"],
        "sabe": tema["sabe"],
        "prueba": tema["prueba"],
        "hipotesis": tema["hipotesis"],
        "imposible_hoy": tema["imposible"],
        "siguiente_pregunta": tema["siguiente"],
        "practica": practica,
        "limites": LIMITES,
        "respuesta": texto,
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Ada, agente investigador local de Aurora Cell"
    )
    parser.add_argument(
        "pregunta", nargs="*", help="Pregunta en español sencillo"
    )
    parser.add_argument(
        "--ruta", action="store_true", help="Muestra la ruta de investigación"
    )
    parser.add_argument(
        "--ruta-adn",
        action="store_true",
        help="Muestra la ruta de aprendizaje de ADN e investigación por niveles",
    )
    args = parser.parse_args()
    if args.ruta_adn:
        for nivel in ruta_aprendizaje():
            print(nivel["nivel"])
            for paso in nivel["pasos"]:
                print(f"  - {paso}")
        return
    if args.ruta:
        for i, paso in enumerate(ruta_investigacion(), 1):
            print(f"{i}. {paso}")
        return
    pregunta = " ".join(args.pregunta) or input("Pregunta para el agente: ")
    print(responder_agente(pregunta)["respuesta"])


if __name__ == "__main__":
    main()
