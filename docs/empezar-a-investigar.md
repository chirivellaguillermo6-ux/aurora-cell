# Empezar a investigar con Aurora Cell

Aurora Cell no es solo para quien ya sabe investigar. Esta guía es para
personas novatas que sienten curiosidad y quieren empezar, aunque nunca hayan
estudiado investigación: una tabla sencilla, paso a paso, para aprender el
método **haciendo**. Si al practicar descubres que te gusta, de ahí puede
nacer el paso a formarte en serio o a unirte a un grupo que investigue.

La guía enseña el método. No promete descubrimientos, resultados médicos ni
atajos: eso solo viene del trabajo científico y clínico, con datos reales
autorizados, permisos y supervisión. Los ejemplos usan datos sintéticos.

## La tabla de investigación para principiantes

Cada proyecto nuevo se abre con estas doce casillas, en orden. Se escribe
poco y en lenguaje claro:

| Paso | Casilla | Qué escribes |
| --- | --- | --- |
| 1 | **Qué quiero averiguar** | Una pregunta concreta, en una frase. Si no cabe en una frase, hazla más pequeña. |
| 2 | **Qué creo que pasará** | Tu hipótesis, escrita *antes* de probar. Acertar o fallar da igual: lo importante es haberla escrito antes. |
| 3 | **Qué sé ya** | Documentos, enlaces y notas de partida, guardados dentro del proyecto, no en carpetas sueltas. |
| 4 | **Qué datos voy a usar** | De dónde salen, de qué fecha son y su huella SHA-256. Para practicar, datos sintéticos: sin datos de personas. |
| 5 | **Qué cambio y qué dejo igual** | Una sola cosa cambia cada vez; lo demás se queda igual. Si cambias todo a la vez, no sabrás qué causó el resultado. |
| 6 | **Cómo lo voy a probar** | Pasos numerados que otra persona pueda repetir sin preguntarte nada. |
| 7 | **Qué salió** | Los resultados tal cual, también si salen mal. Un resultado que no te gusta también es un resultado. |
| 8 | **Comparación** | Qué condición funcionó mejor, en cuánto, y con qué números lo sabes. |
| 9 | **Qué significa** | Una conclusión prudente: solo lo que tus datos demuestran, sin exagerar lo que no has probado. |
| 10 | **Qué haré después** | La siguiente prueba, una duda nueva… o parar aquí, que también es una decisión válida. |
| 11 | **Revisión** | Quién lo ha mirado, qué ha corregido y cuándo. Cuatro ojos ven más que dos. |
| 12 | **Informe final** | Todo lo anterior junto, con procedencia: listo para enseñar, repetir y comprobar. |

## Un ejemplo guiado (datos sintéticos)

El ejemplo de la demostración de la página web, rellenado en la tabla:

1. **Pregunta:** ¿qué condición carga antes el condensador de un circuito RC?
2. **Hipótesis:** la de constante de tiempo menor.
3. **Qué sé ya:** la fórmula de carga de un circuito RC y la demostración de Aurora Cell.
4. **Datos:** sintéticos, generados en el navegador; sin datos de personas.
5. **Qué cambio / qué dejo igual:** cambia solo la constante de tiempo
   (A: 1 s, B: 2 s); la fuente (5 V) y la duración (5 s) quedan igual.
6. **Cómo lo pruebo:** ejecuto las dos simulaciones, comparo punto por punto
   y descargo el CSV y el informe comprobable.
7. **Qué salió:** a los 5 s, A llega a 4,96631 V y B a 4,589575 V.
8. **Comparación:** A alcanza el 99,33 % de la fuente y B el 91,79 %;
   diferencia final: 0,376735 V.
9. **Qué significa:** en este ejemplo sintético, A carga más rápido. Nada
   más que eso: no se afirma nada fuera de este caso.
10. **Siguiente paso:** probar otra constante de tiempo o otra duración y
    comprobar si la conclusión se mantiene.
11. **Revisión:** otra persona repite el caso desde el informe y confirma
    que obtiene los mismos números.
12. **Informe:** parámetros, comparación, huella SHA-256 y repetibilidad
    comprobada, en un solo documento.

## Plantilla lista para copiar

```markdown
# Mi primera investigación

1. Qué quiero averiguar:
2. Qué creo que pasará (antes de probar):
3. Qué sé ya (documentos y enlaces):
4. Qué datos voy a usar (origen, fecha, huella SHA-256):
5. Qué cambio / qué dejo igual:
6. Cómo lo voy a probar (pasos numerados):
7. Qué salió (tal cual, también si sale mal):
8. Comparación (qué funcionó mejor y en cuánto):
9. Qué significa (solo lo que los datos demuestran):
10. Qué haré después:
11. Revisión (quién, qué corrigió, cuándo):
12. Informe final (con procedencia):
```

## Cómo lo acompaña Aurora Cell

- La demostración de la página web permite practicar el ejemplo guiado en
  menos de un minuto, con repetibilidad comprobada en vivo.
- El prototipo local del repositorio permite crear el proyecto, registrar
  pregunta e hipótesis, importar un CSV sintético con su huella, comparar
  dos simulaciones, guardar una revisión y generar el informe con
  procedencia. Es un prototipo construido desde la documentación, no el
  código original completo del proyecto.
- Avisos amables si falta la pregunta, la hipótesis o la procedencia de los
  datos, y el informe generado desde la tabla, son la dirección de trabajo
  para las próximas mejoras.

## Y después, la Biblioteca: aprender y practicar

Aurora Cell quiere crecer como **biblioteca + laboratorio**: explicaciones
claras de por qué se forma una cosa y otra —células, cáncer, placenta,
médula ósea— unidas a prácticas guiadas con datos sintéticos usando la tabla
de arriba. Tres niveles de lectura: curioso (lenguaje sencillo), estudiante
(conceptos con ejemplos) e investigador en formación (fuentes y enlaces a
estudios). Primeros temas: qué es una célula y cómo se divide, el ADN y los
errores al copiarlo, por qué a veces las células crecen sin control, la
médula ósea y la formación de la sangre, la leucemia en lenguaje sencillo,
la placenta y cómo se investiga.

Cada ficha llevará fuentes fiables —organismos oficiales, universidades y
artículos revisados— y fecha de revisión, y terminará con una práctica
guiada. La Biblioteca enseñará ciencia general: sin consejos médicos
personales y sin promesas de curas. Para un caso personal, siempre el médico.

## Qué mediríamos en un piloto con principiantes

- Tiempo hasta completar la primera investigación guiada.
- Casillas completadas sin ayuda y errores evitados por los avisos.
- Si otra persona puede repetir el caso solo con el informe.
- Si el grupo querría seguir usándolo y pagar por ello.

Enseñar la capacidad haciendo, sin vender humo: quien aprende con la tabla,
guarda sus proyectos en Aurora Cell. Esa es la apuesta para atraer clientes
nuevos y que el proyecto sobreviva.

---

Todos los derechos reservados. La publicación de este documento no concede
ninguna licencia para copiar, modificar, distribuir o utilizar Aurora Cell,
su código o su documentación sin autorización escrita de su titular o
titulares. Datos de demostración sintéticos; sin afirmaciones médicas.
