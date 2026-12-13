# Aplicación Aurora Cell

Prototipo local construido a partir de la documentación de Aurora Cell. Implementa el recorrido de demostración descrito en los documentos:

1. Crear un proyecto con pregunta e hipótesis.
2. Importar un CSV y registrar su huella SHA-256.
3. Ejecutar y comparar dos simulaciones de circuito RC. El informe incluye una tabla de comparación con la constante de tiempo τ, la tensión final, el porcentaje de la fuente alcanzado, qué condición carga más rápido y la diferencia de tensión final.
4. Guardar una nota de revisión.
5. Generar un informe Markdown con procedencia. Al generarlo, cada simulación se repite automáticamente desde sus parámetros guardados y el informe indica si la repetición coincide punto por punto con el resultado guardado (comprobación de repetibilidad).
6. Descargar las simulaciones en CSV (una fila por punto, con los parámetros de cada condición) para abrirlas en una hoja de cálculo o graficarlas sin copiar datos a mano.
7. Crear escenarios de investigación para explorar —placenta y células madre, y médula ósea y leucemia— con pregunta, hipótesis, variables a registrar y un CSV sintético ya importado con su huella. Son plantillas de método para preparar el trabajo con investigadores: no contienen datos de pacientes ni afirman resultados médicos.
8. Ejecutar el laboratorio completo en un paso: crea el escenario, simula el crecimiento celular (modelo logístico, unidades relativas sintéticas) en dos condiciones A/B con ritmos ajustables, guarda la revisión y genera el informe con la comparación —valor final, porcentaje de la capacidad y días hasta la mitad— y la repetibilidad comprobada punto por punto.
9. Descargar también el crecimiento A/B en CSV (una fila por punto, con escenario y parámetros de cada condición) para graficarlo o compararlo en una hoja de cálculo sin copiar la tabla del informe a mano.

## Ejecutar

Requiere Python 3.10 o superior. No necesita paquetes externos.

```bash
python app/aurora_cell.py
```

Después abre `http://127.0.0.1:8765` en el navegador.

Los datos se guardan localmente en `app/aurora_cell.sqlite3`. Ese archivo no debe subirse al repositorio.

## Probar

```bash
python -m unittest discover -s tests -v
```

Los datos incluidos en la demostración son sintéticos. Este prototipo no afirma resultados médicos.
