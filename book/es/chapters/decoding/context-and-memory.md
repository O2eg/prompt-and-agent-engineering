# 8. Longitud del contexto y uso de memoria {#8}

## 8.1 Cómo configurar la ventana de contexto en llama.cpp {#81}

| Parámetro | Tipo | Finalidad |
| --- | --- | --- |
| `n_ctx` | int | Tamaño de la ventana de contexto en tokens |

En llama.cpp, `--ctx-size` fija el tamaño de la ventana de contexto en tokens. Con el valor 0, la interfaz de línea de comandos toma el tamaño indicado por el modelo. Si usas un servidor, comprueba también cuánto espacio se asigna a cada secuencia. Cuando se supera ese límite, el servidor puede rechazar la solicitud, detener la generación o, si lo admite y está configurado para ello, descartar parte del contexto inicial y desplazar la ventana. Reserva espacio para los tokens de la respuesta.

!!! use-cases "Cuándo te será útil"
    - Dimensionar la ventana para un informe, las preguntas y el espacio de respuesta.
    - Comprobar el contexto disponible por solicitud al atender varias conversaciones simultáneas.

**Cómo verificar el límite por solicitud.** Cada ranura de `llama-server` atiende una secuencia activa. Busca en el registro de inicio el número de ranuras `n_slots`, su límite individual `n_ctx_slot` y el modo de caché compartida `kv_unified`. Dependen de la compilación y los parámetros de arranque.

Para comparar los valores de `n_ctx_slot`, ejecutamos en CPU `llama-server` del commit `8642541` con `Qwen3.5-4B-Q6_K.gguf` y `--ctx-size 8192 --parallel 2`. Solo cambiamos el modo de caché. Ambas ejecuciones indicaron `n_slots = 2`.

| Modo de caché | `n_ctx_slot` con `--ctx-size 8192 --parallel 2` | Cómo planificar las solicitudes |
| --- | ---: | --- |
| `--no-kv-unified` | 4096 | Cada ranura tiene una parte fija. Una entrada formateada de 3500 tokens deja `4096 − 3500 = 596` posiciones para responder. |
| `--kv-unified` | 8192 | Las ranuras comparten la caché. Una solicitud puede ocupar más de la mitad de la ventana. Dos independientes de 8192 posiciones cada una no caben a la vez. |

Supón que el informe y la pregunta ocupan 3500 tokens, incluidos los tokens especiales de la plantilla. Reservar 800 para la respuesta exige `3500 + 800 = 4300` posiciones en total. Con `--no-kv-unified` y `n_ctx_slot = 4096`, recorta al menos `4300 − 4096 = 204` tokens de entrada o cambia la configuración. Con `--kv-unified`, comprueba cuánto espacio ocupará la otra solicitud en la caché compartida.

## 8.2 Cómo ampliar la ventana de contexto con el escalado de RoPE {#82-rope-scaling}

| Parámetro | Tipo | Finalidad |
| --- | --- | --- |
| `rope_freq_base` | float | Frecuencia base de [RoPE](#7-positional-encoding){.term-link} |
| `rope_freq_scale` | float | Factor de escalado de frecuencia |

El escalado de RoPE modifica la forma de codificar la posición de cada token. Algunos modelos ya se entrenaron con un método de escalado concreto. En otros se aplica al ejecutar el modelo para procesar secuencias más largas que las del entrenamiento. Que el texto quepa en una ventana más amplia no garantiza que el modelo aproveche toda la información. Comprueba si recupera el mismo dato al situarlo al principio, en el medio y al final de una entrada larga.

!!! analogy "Analogía cotidiana"
    Si reduces la escala de un mapa, la ruta entera cabe en una página. ¿Sigues distinguiendo cada giro? Que todo quepa y que puedas identificar los detalles son dos cosas que se comprueban por separado.

---
