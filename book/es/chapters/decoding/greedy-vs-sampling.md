# 3. Decodificación voraz y muestreo aleatorio en llama.cpp {#3-greedy-vs-sampling}

## Cómo activar la decodificación voraz {#greedy}

En la cadena de muestreo estándar de llama.cpp, usa `temperature = 0` para la decodificación voraz. El decodificador elige el token con mayor puntuación **entre los candidatos que llegan a la etapa de temperatura**.

La selección también puede resolverse antes. Con `top_k = 1` queda un solo candidato tras aplicar top-K. Si hay un único líder y el resto de parámetros conservan sus valores predeterminados, ambas vías dan el mismo resultado. Si top-K deja varios candidatos y antes de ajustar la temperatura se aplica el muestreo típico o XTC, estos filtros pueden eliminar al líder inicial. En el apartado 9.1 veremos un ejemplo.

!!! analogy "Analogía cotidiana"
    El navegador en cada intersección elige el camino más corto. Esta secuencia de decisiones puede llevar a un desvío largo. Por lo tanto, el mejor «token» en el paso actual no garantiza un resultado exitoso en general.

### Cuándo conviene usar la decodificación voraz {#_6}

- La selección voraz puede utilizarse como modo básico para comparar dos prompts.
- Si las puntuaciones son fijas, todos los pasos previos a la selección voraz son deterministas y hay un único candidato con la mayor puntuación, el resultado no depende de la semilla (`seed`) del generador de números aleatorios.

### Limitaciones de la decodificación voraz {#_7}

- La decodificación desesperada puede repetir una frase inapropiada o seleccionar una etiqueta incorrecta.
- Si, bajo la misma solicitud, el descodificado resulta diferente en cada caso, encuentra la primera posición en la que los tokens difieren. Compara las versiones del programa utilizadas para ejecutar el modelo y las puntuaciones de los tokens en esa posición. ¿Los dos tokens compartían la misma primera posición?
- En [GBNF](#4-grammar-gbnf), la elección está limitada por las reglas gramaticales. Por ejemplo, si la gramática permite el uso de dos etiquetas, se debe verificar los datos originales para determinar si el modelo ha elegido la etiqueta correcta.

### Cómo afecta la semilla a la reproducibilidad {#seed}

| Parámetro | Tipo | Valor por defecto |
| --- | --- | --- |
| `seed` | int | -1 (aleatorio) |

El parámetro `seed` inicializa el generador de números pseudoaleatorios que se usa en el muestreo. Para reproducir una ejecución, anota también la versión del modelo, la plantilla de chat, la compilación de llama.cpp, el tipo de hardware y los parámetros de procesamiento por lotes. La selección por argmax no requiere ningún sorteo.

!!! analogy "Analogía cotidiana"
    Imagina un programa que reparte cartas. Si partes de la misma baraja en el mismo orden y usas el mismo algoritmo para barajar con la semilla 42, puedes reproducir el reparto. En otro programa, el número 42 por sí solo no te dice en qué orden saldrán las cartas. Para reproducir el resultado también necesitas conocer las condiciones de ejecución.

Incluso si mantienes fija la semilla (`seed`), la versión de `llama.cpp`, la plataforma de cálculo (CPU, CUDA o Metal) y el tamaño del lote pueden afectar a la reproducibilidad de los resultados.

---
