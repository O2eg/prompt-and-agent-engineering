# 3. Decodificación voraz y muestreo aleatorio en llama.cpp {#3-greedy-vs-sampling}

## Cómo activar la decodificación voraz {#greedy}

En la cadena de muestreo estándar de llama.cpp, usa `temperature = 0` para la decodificación voraz. El decodificador elige el token con mayor puntuación **entre los candidatos que llegan a la etapa de temperatura**.

!!! distinction "Conceptos que suelen confundirse"
    - **`top_k = 1`** deja un único candidato ya en la etapa Top-K.
    - **`temperature = 0`** elige al líder en la etapa de temperatura. Si entre Top-K y esa etapa actúa el muestreo típico o XTC y aún quedan varios candidatos, puede eliminar al líder inicial. Véase §9.1.

En la cadena habitual, con los demás ajustes por defecto y un solo líder, ambos métodos dan el mismo resultado.

!!! analogy "Analogía cotidiana"
    El navegador en cada intersección elige el camino más corto. Esta secuencia de decisiones puede llevar a un desvío largo. Por lo tanto, el mejor «token» en el paso actual no garantiza un resultado exitoso en general.

### Cuándo conviene usar la decodificación voraz {#_6}

- La selección voraz puede utilizarse como modo básico para comparar dos prompts.
- Si las puntuaciones son fijas, todos los pasos previos a la selección voraz son deterministas y hay un único candidato con la mayor puntuación, el resultado no depende de la semilla (`seed`) del generador de números aleatorios.

### Limitaciones de la decodificación voraz {#_7}

- La decodificación desesperada puede repetir una frase inapropiada o seleccionar una etiqueta incorrecta.
- Si la decodificación voraz da respuestas distintas a la misma solicitud, localiza la primera posición en la que difieren los tokens. Compara las versiones del programa que ejecuta el modelo y las puntuaciones de los tokens en esa posición. ¿Empataron dos candidatos en la puntuación máxima?
- En [GBNF](#4-grammar-gbnf), la elección está limitada por las reglas gramaticales. Por ejemplo, si la gramática permite el uso de dos etiquetas, se debe verificar los datos originales para determinar si el modelo ha elegido la etiqueta correcta.

### Cómo afecta la semilla a la reproducibilidad {#seed}

| Parámetro | Tipo | Valor por defecto |
| --- | --- | --- |
| `seed` | int | -1 (aleatorio) |

El parámetro `seed` inicializa el generador de números pseudoaleatorios que se usa en el muestreo. Para reproducir una ejecución, anota también la versión del modelo, la plantilla de chat, la compilación de llama.cpp, el tipo de hardware y los parámetros de procesamiento por lotes. La selección por argmax no requiere ningún sorteo.

!!! analogy "Analogía cotidiana"
    Imagina un programa que reparte cartas. Si partes de la misma baraja en el mismo orden y usas el mismo algoritmo para barajar con la semilla 42, puedes reproducir el reparto. En otro programa, el número 42 por sí solo no te dice en qué orden saldrán las cartas. Para reproducir el resultado también necesitas conocer las condiciones de ejecución.

**Cómo comprobar la reproducibilidad con una `seed` fija.** Prepara `A-YES.json` e inicia en CPU el [servidor del experimento con fotografías](#prompt-order-reproduction). Añade `--ubatch-size 64` al comando para limitar el número de tokens por microlote físico. Mantén una sola solicitud activa a la vez. Guarda el código como `seed_probe.py` junto a `A-YES.json`. El script elimina la restricción del esquema JSON para permitir la generación libre y envía dos veces la misma solicitud.

```python
import json
from pathlib import Path
from urllib.request import Request, urlopen

body = json.loads(Path("A-YES.json").read_text(encoding="utf-8"))
del body["json_schema"]
body.update(seed=42, temperature=0.8, top_k=40, n_predict=16,
            cache_prompt=False, n_probs=10, post_sampling_probs=False)
for run in (1, 2):
    request = Request("http://127.0.0.1:8080/completion",
                      data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=120) as response:
        result = json.load(response)
    steps = result["completion_probabilities"]
    print(run, result["stop_type"], [step["id"] for step in steps])
    for step in steps:
        print(step["id"], [(t["id"], round(t["logprob"], 3))
                           for t in step["top_logprobs"]])
```

En la carpeta del script, ejecuta `python3 seed_probe.py > run64.txt`. Detén el servidor, cambia solo `--ubatch-size 64` por `--ubatch-size 128` y vuelve a iniciarlo. Ejecuta `python3 seed_probe.py > run128.txt`. Compara las listas de ID de tokens de las dos ejecuciones de cada archivo y después las de la primera ejecución de cada archivo.

!!! misconception "Error frecuente"
    «Con la misma `seed`, distintos servidores siempre generan el mismo texto».

    Incluso con la misma `seed`, el tamaño del microlote, la compilación de `llama.cpp` y el hardware pueden afectar a las puntuaciones. Si coinciden las listas de ID, solo has comprobado la reproducibilidad en esas condiciones. Si difieren, compara los candidatos y los [logaritmos de sus probabilidades](#7_1) en la primera posición distinta. Si una lista es un prefijo de la otra, compara las longitudes y los motivos de parada (`stop_type`).

---
