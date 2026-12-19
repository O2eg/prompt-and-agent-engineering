# 13. Consejos prácticos para ajustar la generación de texto {#13}

## 13.1 Cómo elegir un punto de referencia para un experimento {#131}

Comienza con las recomendaciones para tu modelo. [Elige un punto de referencia para tu tarea](#12-summary) y guarda los ajustes. Cambia un parámetro a la vez y envía las mismas solicitudes en cada ejecución.

## 13.2 Cómo encontrar la causa de una respuesta incorrecta {#132}

| Síntoma | ¿Qué debemos verificar primero? | Cómo probar una posible causa |
| --- | --- | --- |
| Una frase o un párrafo entero se repite una y otra vez. | ¿Aparece la frase repetidamente en el prompt o en las respuestas muestreadas? ¿Coincide el modelo de chat con el modelo de la red? | Compara las respuestas del modelo antes y después de cambiar una de las penalidades por las repeticiones. Verifica si las repeticiones necesarias todavía se mantienen. |
| El texto pierde coherencia. | Plantilla, datos de entrada, cuantificación y configuraciones de muestreo | Primero, obtenga una respuesta utilizando un ejemplo breve, con el modelo recomendado. Luego, cambia la temperatura. |
| JSON truncado | Las razones para la terminación, el límite en el número de tokens de respuesta, y la obtención de todas las partes del flujo de datos. | Guarda el texto del modelo antes de que sea procesado por la aplicación, así como la razón por la cual se detuvo el proceso de generación. Verifica si todo el texto se interpreta como JSON. |
| El campo de respuesta está vacío. | ¿Tiene el campo en el documento original algún significado? Y ¿el esquema permite que se ingrese una cadena vacía? | Proporciona dos documentos que tengan una diferencia: por ejemplo, en el primer documento hay un número de pedido, mientras que en el segundo documento este número se omite. Compara los valores de los campos en las respuestas. |
| Parece que el modelo ha olvidado un dato. | Después de elegir los documentos y recortar el texto, ¿sigue presente el fragmento en la entrada del modelo? | Si está presente, acércalo a la pregunta sin cambiar el límite de tokens. Si falta, corrige el montaje del contexto. |
| Las respuestas son idénticas. | Modo de codicia; semilla fija; número de candidatos aceptables | Compara las opciones permitidas y los parámetros necesarios para la ejecución, antes de realizar cualquier cambio en el modelo. |

## 13.3 Cómo comparar configuraciones de generación con las mismas entradas {#133-ab}

1. Prepara el [conjunto de herramientas necesarias para la configuración y las pruebas individuales](#eval-paired-holdout). Incluye casos raros con altas tasas de error (por ejemplo, revisiones que contienen datos personales, los cuales no pueden ser publicados).
2. Compara las configuraciones `A` y `B` con las mismas entradas, por ejemplo, un conjunto de reseñas que los moderadores ya hayan aprobado o rechazado. Cambia un solo parámetro, como la temperatura. Mantén la misma versión del modelo, el mismo motor de inferencia y los demás ajustes.
3. Para evaluar la variabilidad en un muestreo aleatorio, utiliza el mismo conjunto de `seed` para ambas configuraciones en cada solicitud. Por ejemplo, si se seleccionan 40 reseñas de forma independiente y se utilizan tres valores de `seed`, se obtendrán 120 ejecuciones para cada configuración. El número de reseñas diferentes sigue siendo el mismo: 40.
4. Para cada solicitud, compara las respuestas en las configuraciones `A` y `B` en términos de corrección, formato y longitud. Repite las mismas solicitudes individualmente para medir las variaciones entre las diferentes ejecuciones. Luego, evalúa las configuraciones que haya elegido en las solicitudes que no utilizó para el ajuste del sistema.

---
