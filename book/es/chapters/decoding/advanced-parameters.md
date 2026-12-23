# 7. Guía de parámetros de decodificación especializados {#7}

## 7.1 Cómo ajustar la puntuación de un token concreto (logit bias) {#71-logit-bias}

| Parámetro | Tipo | Finalidad |
| --- | --- | --- |
| `logit_bias` | Arreglo de pares | En el método nativo `/completion`, la pareja `[token_id, bias]` cambia la puntuación del token. La pareja `[token_id, false]` desactiva el token. |

El parámetro `logit_bias` añade un desplazamiento a la puntuación de un token especificado antes del decodificador [elige una continuación](#sampling).

```
logit[token_id] += bias_value
```

| Sesgo | Efecto | Ejemplo cotidiano |
| --- | --- | --- |
| Valor positivo alto | Sube la puntuación de un token permitido. | El producto ocupa un lugar destacado. |
| +5..+10 | Preferencia marcada | La leche está en el expositor principal y tiene descuento. |
| +1..+3 | Preferencia leve | La leche está un poco más cerca de la caja. |
| 0 | Sin cambios | La leche sigue en su estante habitual. |
| -1..-3 | Penalización leve | La leche está en el estante de arriba y cuesta alcanzarla. |
| `false` en la API nativa | Se excluye el token. | No hay leche en el estante. |

El identificador que debes indicar en `logit_bias` depende del tokenizador del modelo. Por ejemplo, `"logit_bias": [[123, -2.0]]` reduce en dos puntos el logit del token 123. Una palabra puede dividirse en varios tokens o tener otro identificador si va precedida de un espacio. [Formato de los parámetros de llama-server](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/tools/server/README.md)

!!! misconception "Error frecuente"
    «Basta prohibir un ID de token para que una palabra no aparezca nunca».

    La prohibición afecta a un ID concreto. Comprueba cómo se divide la palabra al inicio de línea, tras un espacio y tras un signo de puntuación. Si otros tokens permitidos pueden formarla, aún puede aparecer.

---

## 7.2 Cómo regula Mirostat la información media por token {#72-mirostat}

Mirostat ajusta el muestreo a partir de los tokens que va eligiendo. Tras seleccionar un token de probabilidad p, compara su contenido de información (también llamado sorpresa o surprisal), `−log₂ p`, con la media objetivo `tau` y ajusta el umbral. Una media de 5 bits por token corresponde a una perplejidad de `2⁵ = 32`. El objetivo se aplica a una serie de pasos. Una respuesta breve puede alejarse bastante de esa media. [Basu et al., Mirostat](https://arxiv.org/abs/2007.14966)

| Parámetro | Tipo | Finalidad |
| --- | --- | --- |
| `mirostat` | int | Modo (0 = desactivado, 1 = v1, 2 = v2) |
| `mirostat_tau` | float | Información media que se busca mantener. El valor predeterminado es de 5 bits por token. |
| `mirostat_eta` | float | Tasa de adaptación (0.1) |

### Comparación de Mirostat v1 y v2 {#mirostat-v1-vs-v2}

- **v1** estima la forma de la distribución y elige cuántos candidatos conservar (k).
- **v2** filtra los candidatos según el umbral de información actual y ajusta ese umbral después de cada elección.

**¿Qué probabilidad se usa para ajustar el umbral?** En llama.cpp, Mirostat v2 vuelve a normalizar las probabilidades después de filtrar los candidatos. Para ajustar el umbral usa la probabilidad del token elegido en esa nueva distribución. Imagina dos candidatos con probabilidades de 0,75 y 0,25. Si solo queda el primero, su probabilidad pasa a ser `0.75 / 0.75 = 1`. La información que se usa para ajustar el umbral es de `−log₂ 1 = 0` bits.

### Cómo interactúa Mirostat con otros muestreadores de llama.cpp {#_10}

En el sampler común, cuando `mirostat = 1` o `2`, se crea una rama separada llamada «temperatura → MiroStat». La secuencia habitual de operaciones relacionadas con top-K, top-P y min-P no se realiza en esta rama. Con una gramática activa, la validez del token todavía se verifica. Con restricciones estrictas, la elección puede limitarse a solo una opción. [Construcción de ambas ramas](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/common/sampling.cpp)

---

## 7.3 Penalización por repetir secuencias de tokens (DRY, Don't Repeat Yourself) {#73-dry-dont-repeat-yourself}

| Parámetro | Tipo | Finalidad |
| --- | --- | --- |
| `dry_multiplier` | float | Multiplicador de penalización (0 = desactivado) |
| `dry_base` | float | Base de la penalidad exponencial (1.75) |
| `dry_allowed_length` | int | La duración de la repetición que no conlleva ninguna penalización |
| `dry_penalty_last_n` | int | Ventana de retroceso |
| `dry_sequence_breakers` | Arreglo de cadenas de texto | La coincidencia termina en el separador, por ejemplo, cuando se traduce una línea de texto. El separador puede ocupar varios tokens. |

!!! distinction "Conceptos que suelen confundirse"
    - **[Repeat Penalty](#51-repeat-penalty){.term-link}** modifica la puntuación de un token que ya apareció en la ventana de historial indicada.
    - **DRY** detecta secuencias de tokens repetidas (n-gramas). Si `dry_base` supera 1, la penalización por continuar la coincidencia crece exponencialmente con su longitud.

Prueba cada penalización por separado en una respuesta que deba repetir el nombre del producto y mostrar solo una vez el párrafo de envío. Cuenta las repeticiones del párrafo y comprueba el nombre exacto en cada aparición necesaria.

!!! analogy "Analogía cotidiana"
    El editor nota que la palabra «why» aparece varias veces en la página. Puede ser apropiada en diferentes oraciones. Si el autor comienza una oración larga con «why exactly on this day», el editor notará la repetición de esta palabra a lo largo de toda la oración. Así, DRY tiene en cuenta la longitud de las secuencias repetidas.

---

## 7.4 Penalizaciones por repetir tokens de salto de línea {#74-penalties-n-}

En el commit `7de1119` de llama.cpp, la interfaz de línea de comandos no admite la opción `no_penalize_nl`. Si el formato exige saltos de línea, puedes especificarlos en la gramática. Si quieres que DRY deje de buscar secuencias repetidas al final de cada línea, usa `dry_sequence_breakers`. Este ajuste solo afecta a DRY.

---
