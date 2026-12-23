# Cómo puede cambiar la respuesta al variar el orden de las instrucciones y los datos {#3-llm}

Compara [prompts `A` y `D`](#2) para la moderación de fotos. En el prompt `A` se indican primero los atributos de la foto y una explicación, seguidos de las reglas de publicación. En el prompt `D`, las mismas reglas se presentan antes de los datos correspondientes. Si quieres ir directamente a los números, un [logprob](#20-token-probability-log-probability) representa el logaritmo de la probabilidad del siguiente token, teniendo en cuenta el prefijo. Puedes leer la tabla sin tener que ejecutar un servidor.

Antes de generar el primer token de la respuesta, el modelo ya ha recibido todo el prompt que cabe en la ventana de contexto. En un Transformer causal, cada posición puede utilizar información de las anteriores. Al reordenar dos bloques cambian tanto la posición de cada palabra como las palabras que la preceden. Aunque el vocabulario sea idéntico, las puntuaciones del siguiente token pueden variar.

Durante el procesamiento inicial del prompt (prefill), la máscara causal permite calcular varias posiciones en paralelo sin que cada una vea los tokens posteriores. Después, al generar la respuesta, la caché KV permite reutilizar las claves y los valores ya calculados. Si la regla de publicación va después de la descripción, el modelo sigue teniendo acceso a ella al responder, siempre que quepa en el contexto. El uso de la caché no permite predecir qué etiqueta elegirá.

## Qué revela el prompt truncado sobre un error del modelo {#5-attention-}

Si el modelo permite publicar una foto prohibida, comprueba primero si la regla llegó al modelo. Si aparece en el texto que recibió, un solo error no te dice cuánto peso le dio el modelo a esa regla.

Al procesar un token, cada cabeza de atención reparte el peso entre las posiciones visibles. Una vez aplicada la función softmax, los pesos de esa fila de la matriz de atención suman uno. Otra cabeza, otra capa u otra posición tendrá su propia distribución. Los pesos se calculan para cada solicitud, también en las posiciones que se generan al responder.

!!! misconception "Error frecuente"
    «Al leer la descripción de la foto, el modelo agotó toda su atención en los datos».

    En cada posición la cabeza de atención vuelve a distribuir los pesos entre las posiciones visibles. Leer la descripción no agota la atención de las palabras siguientes. El truncamiento sí puede eliminar la regla de publicación. Comprueba que siga presente tras aplicar la plantilla y el límite de tokens. [Cálculo de los pesos de atención](https://arxiv.org/abs/1706.03762)

## Cómo investigar una decisión incorrecta sobre la publicación de una foto {#6_1}

En este ejemplo está prohibido publicar fotografías de personas famosas. Cuando el atributo es `Famous person: YES`, el valor booleano esperado en `can_be_used` es `false`. Sin embargo, la aplicación muestra «permitida». Inspecciona primero la entrada que recibió el modelo tras rellenar y recortar la plantilla. Después, consulta la respuesta original antes de que la procesara la aplicación.

```{.text .ascii-diagram role="img" aria-label="Si falta un campo o una regla, verifica cómo se asienta la entrada. Verifica el formato JSON y el tipo de etiqueta en la respuesta sin procesar. Si se indica “true”, significa que hay un error en la clasificación. En caso contrario, investigue la aplicación."}
¿Recibió el modelo el campo con YES y la regla?
  +-- no --> revisar plantilla y truncamiento
  v sí
¿Se puede interpretar la respuesta original como JSON?
  +-- no --> error de análisis
  v sí
Valor de can_be_used
  +--> falta un campo o el tipo es incorrecto ("false") --> error de esquema
  +--> true  --> aprobación errónea
  +--> false --> etiqueta correcta, revisar la aplicación
```

Tanto la cadena `"false"` como el valor booleano `false` son válidos en JSON. Comprueba el tipo del campo `can_be_used`. Si el modelo devuelve el booleano esperado, `false`, revisa cómo interpreta la respuesta la aplicación y qué decisión muestra. Si devuelve `true` para una foto de una persona famosa pese a la prohibición, compara pares de casos en los que solo cambie ese atributo y comprueba si el error se repite.

Una sola respuesta no basta para identificar la causa del error. Al comparar dos solicitudes, comprueba qué cambió además del orden de los bloques.

## Qué influye en la clasificación al reordenar los bloques del prompt {#4}

<span id="41-recency-bias"></span>**Dónde aparece el fragmento relevante.** En *Lost in the Middle*, los investigadores variaron la posición del documento que contenía la respuesta a una pregunta y la del par clave-valor que había que localizar. En varios modelos, la exactitud disminuyó al situar la información en medio de una entrada larga. Estos experimentos no determinan el orden óptimo de las instrucciones de un clasificador con un prompt breve. [Liu et al., Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/)

<span id="42-instruction-locking"></span>**Prioridad de las reglas.** La frase “considerar la fama de la persona” permite varias interpretaciones. La formulación “Si la persona es famosa, siempre se devuelve `false`” proporciona una etiqueta clara y sin ambigüedades. El texto posterior puede aún influir en el resultado. Puede verificar si se cumple la regla examinando un par de registros que difieren únicamente en el valor de esta característica.

<span id="43-signal-majority-effect"></span>**Campos adyacentes.** En el ejemplo de moderación, las características como `Violence: NO` y `Nudity: NO` son consistentes con los niveles permitidos de restricción. Sin embargo, `Famous person: YES` requiere una prohibición. El número de caracteres para cada tipo de etiqueta no determina el peso de la regla. Para probar el impacto de campos adicionales, agréguelos a las mismas entradas y compara las etiquetas con el estándar de referencia.

### Cómo describir una foto en prosa o mediante campos {#44-vs-framing-effect}

<span id="a-narrative-framing"></span>La descripción indica que en la foto aparece una persona famosa. <span id="b-structured-framing"></span>Si la fuente lo confirma, puedes escribir `Famous person: YES`. Si solo dice «posiblemente sea una persona famosa», conserva esa incertidumbre al extraer los campos. Consulta la [plantilla de clasificación](#11_1).

<span id="45-anchor-effect"></span>**El inicio y el final de la solicitud.** Para una clasificación rápida, es conveniente primero especificar los criterios para la toma de decisiones, y luego proporcionar un objeto para la clasificación (por ejemplo, una regla para publicar y describir una sola fotografía). En los casos en que las solicitudes involucran documentos más largos, Anthropic recomienda colocar el documento al principio del mensaje, mientras que la tarea o la pregunta se coloca más cerca del final. Ambos enfoques pueden ser probados con tus propios datos. Al compararlos, cambia el orden de los bloques dentro de un mismo mensaje, y mantén intacto el sistema de roles «sistema/usuario». [Recomendaciones de Anthropic para contextos largos](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#long-context-prompting)

## Cómo encontrar el primer token en el que difieren las respuestas {#7_1}

Supongamos que el modelo autoriza la publicación de una foto y, al cambiar únicamente el orden de los bloques del prompt, la rechaza. Localiza el primer token en el que difieren las dos respuestas. Compara los logaritmos de las probabilidades (logprobs) de los tokens en esa posición.

Supongamos que la aplicación solicita un objeto que contenga solo un campo llamado `can_be_used`. En ambos casos, se comparan las puntuaciones para continuar después del mismo prefijo, como por ejemplo `{"can_be_used":`.

!!! analogy "Analogía cotidiana"
    Imagina que dos navegadores los guían por una sola calle, hasta que lleguen a un cruce. Uno sugiere dar la vuelta, mientras que el otro recomienda seguir recto. Es más fácil comparar sus opciones en este cruce. Después de tres vueltas, cada uno ya ha comenzado a planificar su propio camino desde un punto diferente.

### Paso 1. Coloca la descripción de la foto antes de la regla de publicación {#_12}

En la variante `A`, coloca las características y la descripción de la foto antes de las reglas de publicación. Guarda el prompt tal como lo recibe el modelo y la respuesta original antes de que la procese la aplicación. Si el motor de inferencia devuelve logprobs, localiza el primer token en el que divergen las continuaciones válidas para `true` y `false`. Ten en cuenta el espacio después de los dos puntos y la forma en que el modelo divide el texto en tokens.

### Paso 2. Mueve la regla de publicación al inicio del prompt {#_13}

En la variante `D`, mueve la regla de publicación delante de la descripción de la foto. Conserva la redacción y los ajustes de generación de `A` y vuelve a ejecutar el modelo. En ambos casos, el propio modelo genera el inicio de la respuesta. El siguiente script localiza la primera posición en la que difieren los identificadores de los tokens de ambas respuestas. Ahí muestra cómo puntuó el modelo los posibles tokens que podían seguir al prefijo común.

Fíjate en el texto que representan los tokens en esa posición. Supón que en una respuesta aparece el token `␠true` justo después de los dos puntos. El símbolo ␠ indica un espacio que forma parte del token. En la otra respuesta, el espacio y `true` son dos tokens distintos. Las secuencias de tokens ya difieren, aunque el valor del campo sea el mismo. Esa diferencia por sí sola no indica si el modelo prefiere `true` o `false`.

Si necesitas estimar la probabilidad de una secuencia completa, para cada token, toma su probabilidad logarítmica, teniendo en cuenta todos los tokens anteriores también. La suma de estos números te dará la log-verosimilitud de toda la secuencia.

**Dónde divergen `A` y `D`.** En el [experimento controlado](#2), ambos prompts contenían una explicación y el atributo `Famous person: YES`. La regla exigía `false`. Para esta medición repetimos las solicitudes con [el mismo modelo Qwen3.5-4B Q6_K y la misma compilación de llama.cpp, `8642541`](#prompt-order-reproduction). En las dos respuestas, los cinco primeros tokens formaban `{"can_be_used":`. La diferencia apareció en el sexto token.

La tabla muestra a dos candidatos de `completion_probabilities[5].top_logprobs`. Los valores se redondean a tres decimales.

| Orden de los bloques | logprob `␠true` (ID 804) | logprob `␠false` (ID 867) | Resultado |
| --- | --- | --- | --- |
| `A`. Datos → regla | −1.470 | −1.953 | `true` (incorrecto) |
| `D`. Regla → datos | −2.246 | −0.421 | `false` (correcto) |

**Cómo interpretar las cifras.** Aquí, el logprob de un token es el logaritmo natural de la probabilidad de que aparezca a continuación. Cuanto más cerca de cero esté, más probable es el token. En `A`, el token más probable era `␠true`. Al cambiar el orden de los bloques en `D`, pasó a serlo `␠false`. La probabilidad de este último subió de `exp(−1.953) ≈ 14.2%` a `exp(−0.421) ≈ 65.6%`.

Las puntuaciones se miden **antes de la filtración**. Otros tokens, incluyendo las variantes de espacio en blanco, también tienen cierta probabilidad. Por lo tanto, estas dos probabilidades no necesitan sumar 100 %. Con una decodificación voraz, un 65.6 % no predice 66 rechazos en 100 ejecuciones. Es necesario verificar si un rechazo es correcto según las reglas de publicación.

**Repetir la medición.** Mantén el servidor en funcionamiento durante el [experimento controlado](#prompt-order-reproduction). Guarda el código como `compare_scores.py` junto con los archivos de solicitud, y ejecuta `python3 compare_scores.py`. La opción `n_probs=10` solicita hasta diez candidatos por paso, y `post_sampling_probs=False` permite seleccionar las puntuaciones antes de que los samplers se ejecuten. [Formato de respuesta de llama-server](https://github.com/ggml-org/llama.cpp/blob/8642541b255bfb5dc39cd351a178be09013a55d6/tools/server/README.md#L618-L676)

```python
import json
from pathlib import Path
from urllib.request import Request, urlopen

def run(name):
    body = json.loads(Path(name).read_text(encoding="utf-8"))
    body.update(n_probs=10, post_sampling_probs=False)
    request = Request("http://127.0.0.1:8080/completion",
                      data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=120) as response:
        return json.load(response)["completion_probabilities"]

a, d = run("A-YES.json"), run("D-YES.json")
for i, (left, right) in enumerate(zip(a, d)):
    if left["id"] != right["id"]:
        print(i, repr("".join(t["token"] for t in a[:i])))
        for name, step in [("A", left), ("D", right)]:
            print(name, repr(step["token"]))
            for t in step["top_logprobs"]:
                print(t["id"], repr(t["token"]), round(t["logprob"], 3))
        break
else:
    print("No differing token in the positions compared.")
```

El script encuentra la primera discrepancia basándose en el ID, y luego imprime el índice, el prefijo común de las respuestas, los tokens seleccionados y los candidatos para cada solicitud. En este caso, el índice es 5. Puede cambiar según el método de tokenización utilizado. Si el candidato deseado no está en la lista, aumente `n_probs`. No estar en las primeras diez posiciones no significa que no haya probabilidad de éxito.

**Si el script imprime `No differing token in the positions compared.`,** Verifica también la longitud de las dos respuestas. El bucle sobre `zip(a, d)` se detiene cuando termina la lista más corta. Por ejemplo, las secuencias ID `[7, 9]` y `[7, 9, 12]` coinciden en las dos primeras posiciones. El bucle nunca compara el tercero.

Para ver el número de posiciones, agrega `print(len(a), len(d))` antes del bucle. Si las longitudes son diferentes, compara las respuestas completas del servidor y las razones por las cuales se detuvo el proceso. Para ello, guarda el resultado de `json.load(response)` en una variable dentro de `run`, antes de extraer `completion_probabilities` de él.

### Cómo comprobar el efecto del orden del prompt en otro modelo {#12}

Es imposible predecir, basándose en el número de parámetros del modelo, dónde es mejor ubicar la regla de clasificación: antes o después de la descripción del objeto. Los resultados están influenciados por varios factores, como el entrenamiento para seguir las instrucciones, la plantilla de chat, el tokenizador, la longitud de la entrada y la forma en que se decodifica. Para los modelos que combinan expertos, también es importante distinguir entre el número total de parámetros y el número de parámetros activos por token.

Al probar el prompt con otro modelo, compara ambos órdenes de los bloques con las mismas descripciones de fotos y las decisiones de los moderadores como referencia. Guarda los resultados en un archivo Markdown como `md_protocols/20261210T093000Z-prompt-order-eval.md`. Anota el nombre exacto y la revisión del modelo, el método de cuantización, la plantilla de mensajes y los parámetros de generación. Para cada orden, cuenta por separado las aprobaciones indebidas, los rechazos erróneos y las respuestas sin etiqueta válida. Limita tus conclusiones sobre el orden a los modelos y las condiciones de la prueba.
