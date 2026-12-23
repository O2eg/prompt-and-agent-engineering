# Cómo mejorar la calidad del código con la cobertura de pruebas {#agent-coverage data-edition-fallback="agent-independent-verification"}

Supón que el informe de integración continua muestra que la cobertura del código ha pasado del 82 % al 90 %. Tu responsable quiere saber qué errores podrá detectar ahora el equipo antes de publicar la versión. El agente te dice cuántas pruebas ha añadido. ¿Cómo averiguas si esas pruebas detectarían una pérdida de datos, un error de cálculo o un fallo justo en el límite del intervalo permitido?

El informe de *cobertura de código* muestra qué partes del programa se ejecutaron durante la medición. Esto ayuda a identificar aquellos fragmentos de código que nunca fueron probados en las pruebas. Para juzgar la calidad de las pruebas, observa **qué era lo que esperaba cada prueba y qué errores podía detectar**.

!!! misconception "Error frecuente"
    «Si una prueba ejecuta todas las líneas de una función, detectará cualquier error en ella».

    Supón que una prueba calcula el total y solo comprueba que no haya excepciones. Aunque se sume dos veces el envío, puede ejecutar todas las líneas y pasar. Compara el total con la suma calculada según las condiciones del pedido.

## Cómo interpretar los informes de cobertura de líneas y ramas {#agent-coverage-report}

!!! principle "Principio de ingeniería"
    **Identifica qué cuenta la herramienta y entre qué total divide esa cifra.** Dos informes con el mismo porcentaje pueden abarcar archivos, pruebas o unidades de medida diferentes. Comprueba qué comportamiento verificaron las pruebas.

| Métrica | Cómo interpretar el resultado | Qué no revela la métrica |
| --- | --- | --- |
| Cobertura de líneas | Las pruebas ejecutaron 164 de las 200 líneas ejecutables del módulo. La cobertura fue del 82 %. | ¿Comprobaron las pruebas el resultado de los cálculos de esas líneas? |
| Cobertura de ramas | Las pruebas recorrieron una de las dos ramas posibles de una condición. Cubrieron el 50 % de las ramas de esa condición. | ¿Se probó el valor exacto en el que cambia el resultado de la condición? |
| Cobertura de líneas modificadas (*diff coverage*) | Respecto a la versión de referencia, se añadieron o modificaron 20 líneas ejecutables. Las pruebas ejecutaron 15 de ellas, lo que supone una cobertura del 75 % del cambio. | ¿Qué líneas del código existente al que llama la nueva función siguen sin probarse? |

**¿Cómo la cobertura general puede ocultar un riesgo local?** Supongamos que las pruebas ejecutan 9 500 de las 10 000 líneas ejecutables del proyecto. Un agente añade 20 líneas para recuperar un documento después de un corte. Sin embargo, ninguna de las pruebas se ejecuta. La cobertura general sigue siendo alta: 9 500 / 10 020 ≈ 94.8 %. Por lo tanto, el cambio pasa el umbral del 90 %. Pero la cobertura de la nueva lógica de recuperación es del 0 %.

Pide al agente que identifique los archivos y las líneas sin ejecutar y las ramas que las pruebas no recorrieron. Comprueba que el informe incluya también los módulos que las pruebas nunca importaron. Si un proceso independiente consume mensajes de una cola, verifica que se hayan recogido sus datos de cobertura y que figuren en el informe. La ausencia de un archivo en el informe y una cobertura del 0 % requieren investigaciones distintas.

!!! result-check "Cómo comprobar el resultado"
    Supongamos que ayer las pruebas ejecutaron 80 de 100 líneas y hoy ejecutan las mismas 80 de un total de 90. Antes de atribuir la subida del 80 % al 88,9 % a las pruebas, averigua si alguien eliminó código en desuso o excluyó de la medición diez líneas sin probar. En ambos casos, las pruebas siguen ejecutando las mismas líneas.

## Ejercicio. ¿Qué errores pueden pasar por alto unas pruebas con una cobertura del 100 %? {#agent-coverage-lab}

!!! principle "Principio de ingeniería"
    **Comprueba qué ramas recorren las pruebas y qué resultados incorrectos detectarían.** Dos valores pueden cubrir ambas ramas y dejar sin probar justo el límite donde se introdujo el error.

**Para la práctica** necesitas Python 3.12 con el módulo `venv`, una terminal y un directorio vacío. Los comandos que siguen sirven para Linux y macOS. Necesitarás acceso al paquete coverage.py para instalarlo. En Windows, sustituye `.venv/bin/python` por `.venv\Scripts\python.exe`. Ejecuta todos los comandos desde el directorio que acabas de crear.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install coverage==7.6.1
```

El editor debe elegir una miniatura grande si **la imagen original tiene una anchura de 1920 píxeles o más**. Guarda esta implementación en `preview.py`.

```python
def preview_size(width):
    size = "small"
    if width >= 1920:
        size = "large"
    return size
```

Guarda las tres pruebas siguientes en `test_preview.py`, en el mismo directorio. Empieza por ejecutar solo la primera.

```python
import unittest
from preview import preview_size


class PreviewTests(unittest.TestCase):
    def test_wide(self):
        self.assertEqual(preview_size(2560), "large")

    def test_narrow(self):
        self.assertEqual(preview_size(1280), "small")

    def test_boundary(self):
        self.assertEqual(preview_size(1920), "large")
```

**Paso 1. Mide la cobertura de una sola prueba.** Ejecuta únicamente la prueba de la imagen ancha.

```sh
.venv/bin/python -m coverage run --branch -m unittest test_preview.PreviewTests.test_wide
.venv/bin/python -m coverage report -m preview.py
```

En el informe de `preview.py`, `Stmts` indica que hay 5 sentencias ejecutables y `Miss` indica que quedaron 0 sin ejecutar. La definición de la función también cuenta, porque se ejecuta al importar el módulo. La cobertura de líneas es del 100 %. Aún falta recorrer la rama que va de la condición directamente a `return` sin asignar el valor `"large"`.

Con `--branch`, coverage.py incluye en el porcentaje `Cover` tanto las sentencias como los destinos de las ramas. Las pruebas ejecutaron las cinco sentencias y alcanzaron uno de los dos destinos posibles. El resultado es `(5 + 1) / (5 + 2) ≈ 86%`. La columna `Missing` muestra `3->5` porque no se recorrió el salto de la línea 3 a la 5. [Cómo mide coverage.py la cobertura de ramas](https://coverage.readthedocs.io/en/latest/branch.html)

**Paso 2. Recorre ambas ramas de la condición.** Añade la prueba de la imagen estrecha. En este ejemplo, cada ejecución de `coverage run` sustituye los datos de la anterior.

```sh
.venv/bin/python -m coverage run --branch -m unittest test_preview.PreviewTests.test_wide test_preview.PreviewTests.test_narrow
.venv/bin/python -m coverage report -m preview.py
```

Las dos pruebas pasan y `Cover` indica un 100 %. Ahora sustituye `>= 1920` por `> 1920` en la copia de `preview.py` que usas para practicar y repite los comandos del paso 2. Las dos pruebas siguen pasando y la cobertura sigue siendo del 100 %. Sin embargo, para una imagen de exactamente 1920 píxeles de ancho, el editor ahora elige una miniatura pequeña por error.

**Paso 3. Comprueba el requisito.** Ejecuta las tres pruebas con la versión defectuosa.

```sh
.venv/bin/python -m coverage run --branch -m unittest -v test_preview
.venv/bin/python -m coverage report -m preview.py
```

La prueba `test_boundary` detecta la diferencia entre `"small"` y `"large"`. El primer comando termina con un error, aunque el segundo sigue indicando una cobertura del 100 %. En CI, comprueba por separado el código de salida de las pruebas y el informe de cobertura. Que el informe se genere correctamente no debe ocultar que una prueba ha fallado.

!!! result-check "Cómo comprobar el resultado"
    Restaura la condición `>= 1920` en `preview.py` y repite el paso 3. Las tres pruebas deberían pasar. Las dos del paso 2 ya daban una cobertura del 100 %. La tercera detecta el error en el límite de 1920 píxeles. Esa es la mejora que el agente debe explicar en su informe.

## Cómo fijar un objetivo de cobertura y valorar las nuevas pruebas {#agent-coverage-target}

!!! principle "Principio de ingeniería"
    **Relaciona el objetivo de cobertura con un riesgo para el usuario.** Acuerda de antemano qué se medirá, qué escenarios son obligatorios y qué defectos deben detectar las pruebas. No hay un porcentaje que sirva para todos los proyectos.

Supongamos que el equipo está mejorando la importación de documentos. Las pruebas iniciales ejecutan 164 de las 200 líneas ejecutables del módulo, el 82 %. Para este ejercicio, el equipo fija un objetivo del 90 % de cobertura de líneas. Si el código y la configuración de la medición siguen iguales, las pruebas tendrán que ejecutar al menos 180 líneas, es decir, 16 más. Esa cifra no indica cuántas pruebas habrá que escribir.

1. **Registra la medición inicial.** Guarda la versión del código, el comando, la configuración, el conjunto de pruebas, las exclusiones de cobertura y el informe por archivo. Para evaluar un umbral de cobertura de líneas, usa el recuento de líneas. En el ejercicio, el porcentaje global con `--branch` también incluía los destinos de las ramas.
2. **Prioriza los fallos por sus consecuencias.** Comprueba primero que el documento original siga disponible si falla la lectura de la última página y que al repetir la importación no se dupliquen páginas. Una prueba del texto de ayuda podría ejecutar más líneas sin detectar ninguno de esos dos problemas.
3. **Usa una referencia independiente.** Importa un archivo con dos páginas distintas. Compara el número de páginas, su contenido y su orden con el archivo original. En una copia del código, sustituye la segunda página por una copia de la primera. Comprueba que la prueba falle al comparar el contenido.
4. **Mide el coste.** Mide cuánto tardan las pruebas nuevas por separado y dentro del conjunto completo. Si una prueba solo pasa después de ejecutar otra, busca el estado que comparten. Empieza por sustituir las pruebas lentas que duplican el mismo escenario.
5. **Incorpora las comprobaciones a la integración continua (CI).** Compara la cobertura del módulo y la de las líneas modificadas con sus respectivos umbrales. En un proyecto antiguo puedes empezar por impedir que baje la cobertura y controlar por separado las ramas nuevas. Mantén las pruebas de los escenarios críticos como requisito obligatorio, sea cual sea el porcentaje.

**Cuándo una carencia de cobertura apunta a un problema de diseño.** Supongamos que para reproducir un fallo en la última página hay que abrir el editor y esperar a que se interrumpa la conexión. Localiza con el agente dónde lee el módulo cada página y dónde decide si guarda el documento.

Si el importador recibe como parámetro una función de lectura, la prueba puede pasarle una función que devuelva dos páginas y falle en la tercera. Así podrás comprobar en cada ejecución que el documento anterior se conserva intacto. Mantén también una prueba de integración que lea un archivo real. Si solo encargaste al agente añadir pruebas, acuerda por separado cualquier cambio en el importador.

**Prueba un umbral en el directorio del ejercicio anterior.** Estos comandos vuelven a medir la cobertura de líneas de un solo archivo, esta vez sin medir las ramas. El umbral del 90 % sirve de ejemplo.

```sh
.venv/bin/python -m coverage run -m unittest test_preview
.venv/bin/python -m coverage report --fail-under=90 preview.py
```

Si la cobertura queda por debajo del umbral, `coverage report` termina con el código de salida `2`. El umbral se aplica a la cobertura conjunta de los archivos del informe. Para evaluar solo las líneas modificadas, compara el informe de ejecución por línea con las diferencias respecto a la versión de referencia. [Cómo fijar un umbral en coverage.py](https://coverage.readthedocs.io/en/latest/commands/cmd_reporting.html)

!!! result-check "Cómo comprobar el resultado"
    Supongamos que el agente elevó al 91 % la cobertura del módulo de importación, pero todas las pruebas siguen pasando al sustituir la segunda página por una copia de la primera. Se alcanzó el umbral, pero falta comprobar el contenido. Pide al agente que muestre una prueba que pase con la versión correcta y falle con la defectuosa al comparar las páginas. Para encargar una serie de comprobaciones, consulta [cómo delegar trabajo autónomo en el agente](#agent-autonomy-coverage).
