# Cómo medir la calidad de las respuestas en detalle {#eval-statistics}

Utiliza esta sección para evaluar la fiabilidad de una comparación de prompts, elegir una métrica para la generación de código o decidir qué respuestas requieren revisión humana. En el [ejemplo con 100 consultas](#eval-paired-holdout), el nuevo prompt corrigió 15 errores e introdujo 5. La exactitud subió 10 puntos porcentuales.

**¿Qué tan estable es esa estimación?** Supongamos que probaste los nuevos y los antiguos prompts en los mismos 100 incidencias de clientes. Cada incidencia proporciona un par de resultados. ¿El modelo respondió correctamente con el prompt antiguo? ¿Respondió correctamente con el nuevo prompt?

En el bootstrap pareado, elige una consulta al azar, anota los resultados de ambos prompts para esa consulta y devuélvela al conjunto antes de volver a elegir. Haz 100 extracciones. Una consulta puede aparecer varias veces y otras pueden no aparecer. Calcula la diferencia de exactitud en esa muestra. El código siguiente repite el procedimiento 10 000 veces y estima un intervalo de confianza del 95 % a partir de los percentiles de las diferencias obtenidas.

!!! analogy "Analogía cotidiana"
    Imagina una caja con 100 cartas. Cada carta muestra dos puntuaciones para la misma obra, una según el sistema de puntuación antiguo y otra según el nuevo sistema. Saquen una carta, anoten ambas puntuaciones y vuelvan a colocarla en su lugar. Repitan este proceso hasta que hayan realizado 100 sacadas. Algunas cartas aparecerán varias veces, mientras que otras no aparecerán en absoluto. Las dos puntuaciones siempre permanecen juntas.

**Para esta práctica.** Usa la [comparación de dos prompts en las mismas 100 consultas](#eval-paired-holdout). Ambos acertaron en 70 y fallaron en 10. Esas 80 consultas aportan cero a la diferencia. En las otras 20, el prompt nuevo corrigió 15 errores y convirtió 5 aciertos en errores. Guarda el código como `bootstrap.py` y ejecuta `python3 bootstrap.py`. Incluye todos los datos y solo requiere la biblioteca estándar de Python 3.12.

```python
from random import Random

# Contribución de una incidencia a la diferencia de exactitud sobre 100 incidencias, en puntos porcentuales.
changes = [0] * 80 + [1] * 15 + [-1] * 5
rng = Random(42)
gains_pp = []
for _ in range(10_000):
    sample = rng.choices(changes, k=len(changes))
    gains_pp.append(100 * sum(sample) / len(sample))
gains_pp.sort()
print(gains_pp[249], gains_pp[9749])  # 2.0 19.0 puntos porcentuales
```

Cada número en `gains_pp` representa el cambio en la proporción de respuestas correctas obtenidas en cada muestreo repetido. Después de ordenar los datos de izquierda a derecha, los cambios más pequeños aparecen en el lado izquierdo, mientras que los cambios más grandes aparecen en el lado derecho. Para obtener el 95 % central de los resultados, necesitamos encontrar los límites en el 2.5 % y 97.5 %.

Con 10 000 valores, las posiciones son `10,000 × 0.025 = 250` y `10,000 × 0.975 = 9,750`. Tomamos los valores que ocupan las posiciones 250 y 9 750 tras ordenar la lista. En Python los índices empiezan en cero, así que usamos `249` y `9749`.

El intervalo de +2 a +19 puntos porcentuales refleja la incertidumbre de la mejora estimada con esta muestra. El cálculo supone que las solicitudes son independientes. Si varios mensajes pertenecen a una misma incidencia, toma la incidencia completa con todos sus mensajes como unidad de muestreo. Si cambia el público, vuelve a evaluar el sistema. En el [experimento sobre el orden de los bloques](#2) obtuvimos ocho respuestas a partir de dos descripciones de fotos. Cambiar la semilla permite observar la variación de las respuestas para una entrada conocida. El número de entradas independientes sigue siendo el mismo. [Comparación estadística en procesamiento del lenguaje natural (NLP)](https://aclanthology.org/P18-1128/)

## Rúbricas para automatizar la evaluación con un modelo como juez {#53-eval-rubrics data-toc-label="Rúbricas para evaluar con un LLM"}

Supongamos que el operador está solicitando información sobre el estado del pedido A-17 en la tienda Passage. Comunica la pregunta a los modelos, junto con la respuesta verificada y una descripción del pedido en el momento de la solicitud. Si no hay información disponible, indica claramente ese hecho. En esta tarea, **toda la respuesta** es aceptable. La respuesta debe indicar el estado del pedido. El número del pedido y la tienda pueden omitirse, pero si se especifican, deben coincidir con la información solicitada en la solicitud. Para obtener detalles adicionales (como la fecha de entrega), también se requieren datos para su verificación.

```
Aplica las condiciones en orden y elige la primera decisión que corresponda.
1. reject - falta el estado o la respuesta menciona otro pedido u otra tienda.
2. reject - alguna afirmación sobre el pedido contradice los datos de referencia.
3. human_review - no hay contradicciones, pero los datos no permiten confirmar
   el estado al recibir la consulta o alguna otra afirmación sobre el pedido.
4. accept - se confirman el estado y todas las demás afirmaciones sobre el pedido.

Explica la decisión. Puntúa cada aspecto de la respuesta del 1 al 5.
Si detectas un error inequívoco, tenlo en cuenta en la puntuación de exactitud.
Si no detectas errores pero no puedes verificar la exactitud, asigna null a accuracy.

1. EXACTITUD: ¿Son ciertas todas las afirmaciones?
   5 = todos los datos son correctos
   3 = imprecisiones menores
   1 = errores de hecho graves

2. EXHAUSTIVIDAD: ¿Cubre la respuesta todos los aspectos de la pregunta?
   5 = respuesta completa
   3 = aborda lo esencial pero faltan detalles
   1 = incompleta o fuera de tema

3. FORMATO: ¿Se ajusta la respuesta al formato solicitado?
   5 = coincidencia exacta
   3 = pequeñas desviaciones
   1 = formato incorrecto

Devuelve un objeto JSON con los campos decision, reason, accuracy, completeness y format.
```

Supón que en Passage el pedido A-17 figura como «Enviado», pero el modelo dice «Listo para recoger». Aunque la respuesta obtenga 1 en exactitud, 5 en exhaustividad y 5 en formato, con una media de 3,67, el veredicto es `reject`. La exhaustividad y el formato sirven para elegir entre las respuestas que ya cumplen los requisitos obligatorios.

```{.text .ascii-diagram role="img" aria-label="Si falta el estado del pedido, se cita otra tienda u otro pedido o algún dato contradice los registros, rechaza la respuesta. Si no hay contradicciones pero faltan pruebas, pide una revisión humana. Acepta la respuesta cuando todo esté confirmado."}
¿La respuesta indica un estado?
  +-- no ----------------------------------> reject
  v sí
¿Menciona otro pedido u otra tienda?
  +-- sí ----------------------------------> reject
  v no
¿Alguna afirmación contradice los datos del pedido?
  +-- sí ----------------------------------> reject
  v no
¿Se ha verificado todo lo que se dice del pedido?
  +-- no ----------------------------------> human_review
  v sí
accept
```

**Si el modelo que evalúa la respuesta no puede consultar el pedido, ¿qué errores puede detectar de todos modos?** Compara tres respuestas a «¿En qué estado está el pedido A-17 de Passage?». «Lo comprobaré más tarde» recibe `reject` porque falta el estado. «Se ha enviado A-71» también recibe `reject` porque el número es otro. Para «Se ha enviado A-17» corresponde `human_review` con `accuracy: null`. El número coincide, pero todavía no se puede verificar el envío.

**¿Qué pasa si el modelo promete una fecha de entrega?** Supón que responde «El pedido A-17 se ha enviado y se entregará hoy». El registro confirma el envío. Si no consta la fecha de entrega, el evaluador elige `human_review`. Si el transportista confirma que la entrega se aplaza hasta mañana, elige `reject`. Para emitir `accept` debe haber pruebas de ambas afirmaciones.

!!! analogy "Analogía cotidiana"
    El mensajero verifica la dirección. El paquete está dirigido al número 8, pero la etiqueta indica que el número de la casa es 6. Incluso si el empaquetado es perfecto, eso no ayuda a pasar la inspección. Y si el número en la etiqueta está borroso debido a la lluvia, entonces es necesario confirmar la dirección. En el primer caso, la discrepancia ya ha sido identificada. En el segundo caso, todavía no hay datos disponibles para resolver el problema.

Pídele a dos personas que evalúen de forma independiente las mismas respuestas, utilizando las reglas establecidas para el modelo de juez. Primero, analiza los casos en los que las personas eligieron soluciones diferentes. Luego, compara las soluciones del modelo de juez con las evaluaciones realizadas por las personas, especialmente en aquellas situaciones en las que es difícil decidir si se debe desviarse de la respuesta estándar o si se debe realizar una verificación manual.

## Cómo elegir una métrica para evaluar las respuestas {#53-eval-metrics data-toc-label="Métricas de calidad de las respuestas"}

| Tarea | Métrica | Lo que mide |
| --- | --- | --- |
| Clasificación | Exactitud, precisión, exhaustividad y F1 | La exactitud mide la proporción de aciertos. La precisión indica qué proporción de las predicciones positivas era correcta. La exhaustividad indica qué proporción de los casos positivos se detectó. F1 es la media armónica de precisión y exhaustividad. [Cálculo con 100 reseñas](#48-safety-filter-content-moderation) |
| Extracción de datos | Coincidencia exacta y nivel de token en F1 | La verificación de coincidencia exacta determina si todo el texto extraído coincide con el estándar de referencia. El valor F1, para los tokens, indica cuántos tokens coinciden y cuántos son incorrectos o faltan. |
| Resumen | ROUGE-L, BERTScore | ROUGE-L utiliza las subsecuencias más comunes. BERTScore compara las representaciones contextuales de los tokens. |
| Generación de código | pass@k | Estimar la probabilidad de que al menos una de las k soluciones al problema pase todos sus testes. |
| Preguntas abiertas | El LLM juzga utilizando una rúbrica. | Un modelo evalúa la respuesta según los criterios especificados. |
| Revisión por un experto | Evaluación humana | Los revisores siguen las directrices acordadas. |

**F1 para una clase.** En el apartado 48, el filtro detectó 8 infracciones (TP), bloqueó 4 reseñas legítimas (FP) y dejó pasar 2 infracciones (FN). Para la clase «infracción», la precisión es `8/12` y la exhaustividad, `8/10`. Puedes calcular su media armónica directamente a partir de la matriz de confusión.

`F1 = 2 × TP / (2 × TP + FP + FN) = 16 / (16 + 4 + 2) ≈ 72.7%`.

Tanto los bloqueos injustificados como las infracciones que pasan inadvertidas aumentan el denominador de F1. Si las consecuencias de ambos errores son muy distintas en tu aplicación, examina también cada tipo de error por separado antes de elegir un modelo.

Supongamos que el modelo ha generado cinco soluciones para un problema. Dos de estas soluciones pasaron todas las pruebas, mientras que tres de ellas contenían errores en sus cálculos. Si elegimos dos soluciones diferentes de entre estas diez parejas, entonces solo hay tres parejas que consisten en dos soluciones no exitosas. La puntuación para pass@2 es igual a `1 − 3/10 = 0.7`. En general, para n soluciones y c éxitos, la puntuación se calcula como `1 − C(n−c, k)/C(n, k)`, donde el numerador se considera cero cuando n−c < k. Para un conjunto de problemas, las puntuaciones se promedian sobre cada problema. [Metrica HumanEval](https://arxiv.org/abs/2107.03374)

Involucra a las personas en situaciones donde el coste de cometer errores es alto, donde los estándares son subjetivos, o donde la verificación automática solo cubre una parte de los resultados. Para verificar el formato, a menudo es suficiente utilizar un validador. En cuanto al tono de la respuesta y a la referencia a las fuentes, se debe determinar de antemano qué casos necesitan ser verificados manualmente y en qué categorías se encuentran.

Guarda [la versión en formato prompt](#58-prompt-versioning){.term-link} junto con los resultados de la evaluación, de modo que podamos volver a la formulación verificada en cualquier momento.

---

## Cómo comprobar la calibración del clasificador y decidir cuándo pedir ayuda a una persona {#calibration-abstention}

Supongamos que un clasificador devuelve `{"label":"allow","confidence":0.95}`. El campo pasa la validación del esquema. ¿Qué significa 0.95? Antes de tratarlo como la probabilidad de una decisión correcta, compara las puntuaciones en ese rango con la fracción de decisiones correctas en un conjunto de datos etiquetado por separado. Esto comprueba **calibración**. También puede obtener una puntuación de la logprobs de las etiquetas. [Probabilidad de Next-Token](#20-token-probability-log-probability) te dice qué tan probable es una continuación. Para ver qué tan bien predice la puntuación la corrección, se necesita evidencia empírica.

!!! use-cases "Cuándo te será útil"
    - Medir cuántas veces acierta el clasificador cuando declara un 95 % de confianza.
    - Fijar un umbral de derivación al operador y estimar el volumen de revisión manual.

Imagina que clasificas 100 solicitudes. La tabla las agrupa según el valor de `confidence` que devuelve el modelo. A partir de estos resultados de ejemplo, vamos a elegir el umbral de confianza a partir del cual la aplicación aceptará una respuesta automáticamente.

| Puntuación | Solicitudes | Etiquetas correctas | Exactitud observada |
| ---: | ---: | ---: | ---: |
| 0.60 | 30 | 18 | 60 % |
| 0.85 | 40 | 32 | 80 % |
| 0.95 | 30 | 28 | 93.3 % |

La aplicación asigna automáticamente una etiqueta si la puntuación alcanza el umbral establecido. Por debajo de ese umbral, la decisión se deja en manos del revisor humano (*abstencion*). **Cobertura** es la proporción de todas las solicitudes que son manejadas de forma automática. **Riesgo**, por otro lado, es la proporción de esas decisiones automáticas que son incorrectas.

Para ver de dónde proviene la primera fila de la siguiente tabla, establece el umbral en 0.85. Ahora ambos grupos califican para decisiones automáticas. El grupo con una puntuación de 0.85 tiene `40 − 32 = 8` errores. El grupo con una puntuación de 0.95 tiene `30 − 28 = 2` errores. El sistema maneja 70 de los 100 pedidos de forma automática. Para estimar el riesgo, divide el número de errores por esos 70 decisiones automáticas.

| Umbral | Cobertura | Errores entre los casos aceptados | Se envió para su revisión. |
| ---: | ---: | ---: | ---: |
| 0.85 | 70/100 = 70 % | 10/70 ≈ 14.3 % | 30 |
| 0.95 | 30/100 = 30 % | 2/30 ≈ 6.7 % | 70 |

Si autorizar una solicitud por error resulta especialmente costoso, mide qué proporción de las solicitudes aprobadas automáticamente debía haberse rechazado. Elige un umbral en función del riesgo tolerable y del volumen que pueda revisar una persona. Fíjalo y comprueba el resultado con datos que hayas reservado para la prueba final. En una muestra de 20 solicitudes, un solo error cambia la tasa en 5 puntos porcentuales. Si cambias de modelo o de público, vuelve a medir la calibración. [Calibración de probabilidades](https://proceedings.mlr.press/v70/guo17a.html) y [respuesta selectiva al cambiar de dominio](https://aclanthology.org/2020.acl-main.503/).

!!! analogy "Analogía cotidiana"
    **Elegir cuándo pintar el cerco.** La previsión indica que hay un 90 % de probabilidad de que haga buen tiempo. Para saber qué valor tiene esa predicción, observa los 100 días con la misma previsión. ¿Cuántos días realmente tuvieron clima seco? Si solo pintas cuando la probabilidad de que haga buen tiempo sea muy alta, posponerás el trabajo con más frecuencia. La fracción de días en los que puedes seguir adelante corresponde a la «cobertura». La fracción de esos días en los que la lluvia arruina tu trabajo corresponde al «riesgo».

---
