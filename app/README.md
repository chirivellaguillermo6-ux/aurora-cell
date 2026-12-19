# Aplicación Aurora Cell

Prototipo local construido a partir de la documentación de Aurora Cell. Implementa el recorrido de demostración descrito en los documentos:

1. Crear un proyecto con pregunta e hipótesis.
2. Importar un CSV y registrar su huella SHA-256.
3. Ejecutar y comparar dos simulaciones de circuito RC. El informe incluye una tabla de comparación con la constante de tiempo τ, la tensión final, el porcentaje de la fuente alcanzado, qué condición carga más rápido y la diferencia de tensión final.
4. Guardar una nota de revisión.
5. Generar un informe Markdown con procedencia. Al generarlo, cada simulación se repite automáticamente desde sus parámetros guardados y el informe indica si la repetición coincide punto por punto con el resultado guardado (comprobación de repetibilidad). El informe lleva además su propio sello de integridad: la huella SHA-256 de su texto, para que quien lo reciba compruebe que nadie lo ha cambiado después de generarlo (si se altera una letra, la huella deja de coincidir). Para comprobarlo sin programar: en la pantalla del prototipo, sección «5. Comprobar el sello de un informe recibido», pega el texto completo del informe y pulsa «Comprobar el sello»; responde «Sello correcto» o «Sello incorrecto» en español sencillo.
6. Descargar las simulaciones en CSV (una fila por punto, con los parámetros de cada condición) para abrirlas en una hoja de cálculo o graficarlas sin copiar datos a mano.
7. Crear escenarios de investigación para explorar —placenta y células madre, y médula ósea y leucemia— con pregunta, hipótesis, variables a registrar y un CSV sintético ya importado con su huella. Son plantillas de método para preparar el trabajo con investigadores: no contienen datos de pacientes ni afirman resultados médicos.
8. Ejecutar el laboratorio completo en un paso: crea el escenario, simula el crecimiento celular (modelo logístico, unidades relativas sintéticas) en dos condiciones A/B con ritmos ajustables, guarda la revisión y genera el informe con la comparación —valor final, porcentaje de la capacidad y días hasta la mitad— y la repetibilidad comprobada punto por punto.
9. Descargar también el crecimiento A/B en CSV (una fila por punto, con escenario y parámetros de cada condición) para graficarlo o compararlo en una hoja de cálculo sin copiar la tabla del informe a mano.
10. Preguntar a **Ada, tu agente investigador** local: responde en español sencillo sobre 32 temas: la célula por dentro, tipos de células, cromosomas, crecimiento y división, cómo se lee un gen, sensores celulares, circuitos genéticos, tejidos, placenta artificial, leucemia en general, anomalías y cómo mejorar un experimento, método científico, diseño de experimentos, estadística básica, fuentes fiables, ADN y genes, mutaciones, epigenética, CRISPR, biología sintética, ADN sintético y genes diseñados (genomas sintéticos bacterianos, célula mínima, circuitos genéticos, ingeniería de tejidos y organoides, con sus límites), células madre, diferenciación, placenta y desarrollo, médula ósea y formación de la sangre (hematopoyesis, células madre hematopoyéticas, glóbulos rojos y blancos, plaquetas, nicho, leucemia en general, trasplante y donación, sin diagnosticar a nadie), organoides, sensores, reparación de tejidos, bioinformática y bioética. Reconoce sinónimos y, si no sabe un tema, lo dice sin inventar y propone cómo buscarlo. Separa lo que se sabe, lo que se prueba, la hipótesis y lo que hoy no está demostrado; propone la siguiente pregunta pequeña y deja preparados los ritmos A/B de una práctica con datos sintéticos. No promete curas, vida artificial ni humanoides.

11. Trabajar en tu **laboratorio individual y privado** con **Ada y Leo**: lo que hagas ahí no lo ven otros usuarios ni tú ves lo de ellos, y solo se usan datos sintéticos, sin datos personales ni de salud. Ada aporta el conocimiento y **Leo, tu agente de laboratorio**, coopera con ella: convierte la respuesta de Ada en una práctica A/B con una sola variable y su control, te dice qué medir y cómo leer el resultado sin concluir de más, y te hace la crítica honesta («qué falta, qué puede fallar») con fallos concretos de cada tema y cómo mejorarlos. La **sesión conjunta** deja una conclusión de los dos y la siguiente pregunta pequeña, y prepara los ritmos A/B del laboratorio. Leo sabe de método, ADN básico, células, placenta, médula ósea, ADN sintético y tejidos lo necesario para cooperar con Ada sin duplicarla; en ese tema simula un circuito genético encendido/apagado y el crecimiento de un tejido sintético A/B con datos inventados, con crítica honesta y lectura sin concluir de más. Ninguno promete curas, vida artificial ni humanoides.

12. Comprobar **qué pasa si cambia solo una cosa**: el informe del laboratorio repite cada condición con su ritmo un 10 % menos y un 10 % más, dejando todo lo demás igual, y dice si la conclusión aguanta incluso en el peor cruce o si se daría la vuelta. También señala lo contrario a lo esperado: el mismo +10 % mueve menos a la condición que ya está cerca de la capacidad máxima, porque se frena contra el tope.
13. Revisar las **anomalías a estudiar** en el informe: lo que salga al contrario de lo esperado —una serie que baja cuando debía subir, un cambio de quién va delante entre A y B o un resultado final contrario a los parámetros— queda señalado con sus números para estudiar el porqué antes de concluir; si no hay ninguna, el informe lo dice claramente.

## Ejecutar

Requiere Python 3.10 o superior. No necesita paquetes externos.

```bash
python app/aurora_cell.py
```

Después abre `http://127.0.0.1:8765` en el navegador.

Los datos se guardan localmente en `app/aurora_cell.sqlite3`. Ese archivo no debe subirse al repositorio.

## Ada, agente investigador, por comando

```bash
python app/agente_investigacion.py "¿Cómo funciona la placenta?"
python app/agente_investigacion.py "¿Qué son las tijeras moleculares para cortar el ADN?"
python app/agente_investigacion.py "¿Dónde se hace la sangre?"
python app/agente_investigacion.py --ruta
python app/agente_investigacion.py --ruta-adn
python app/agente_laboratorio.py "¿Dónde se hace la sangre?"
python app/agente_laboratorio.py "¿Se puede crear un tejido artificial con genes diseñados?"
```

## Probar

```bash
python -m unittest discover -s tests -v
```

Los datos incluidos en la demostración son sintéticos. Este prototipo no afirma resultados médicos.
