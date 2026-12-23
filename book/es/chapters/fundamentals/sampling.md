# Cómo elegir el siguiente token {#sampling}

[Logit](#logits) le permite clasificar los tokens de los candidatos. Para tomar muestras al azar, se necesitan probabilidades. Después de filtrar a los candidatos, se puede utilizar [softmax](#softmax) para convertir sus puntuaciones en probabilidades.

## Decodificación voraz y muestreo aleatorio {#greedy-sampling}

Un token es un fragmento de texto, como una palabra, una parte de una palabra o un símbolo. En cada paso, el modelo asigna puntuaciones numéricas a las posibles continuaciones. El filtro puede excluir ciertos candidatos. El decodificador selecciona el siguiente token de entre los que quedan.

**La decodificación voraz** elige el token con la puntuación más alta. Si las puntuaciones se mantienen y hay un único máximo, siempre se elige el mismo token. En textos largos, este método puede dar lugar a repeticiones.

En **muestreo aleatorio**, la probabilidad de seleccionar un determinado token se determina según la distribución obtenida después de aplicar las configuraciones del decodificador. Por ejemplo, si un token sigue teniendo una probabilidad del 20 % de ser seleccionado, entonces, cuando este paso se repite sobre los mismos datos, ese token será seleccionado en promedio una vez de cada cinco intentos.

!!! analogy "Analogía cotidiana"
    Supongamos que todavía quedan dos platos en el menú. Si las probabilidades finales son 0.8 y 0.2, entonces, mediante una selección aleatoria, es posible que el segundo plato termine en la mesa. Pero si se realiza una selección «gula», se obtendrá el primer plato.

**Recorrido rápido · 4/5** · [Descubre por qué el JSON se ha cortado… →](#11-temperature00-top_k1-grammar)

## Cómo afectan los filtros a la selección de tokens {#sampling_1}

Al elegir el siguiente token, cada filtro solo opera sobre aquellos candidatos que hayan pasado los filtros anteriores. Por ejemplo, si Top-K ya ha reducido la lista a cinco tokens, el siguiente Top-P solo seleccionará de entre estos cinco tokens.

!!! distinction "Conceptos que suelen confundirse"
    - La **[temperatura](#21-temperature){.term-link}** cambia las probabilidades relativas de los candidatos restantes. Bajarla manteniéndola positiva amplía la ventaja del líder.
    - **[Top-K](#22-top-k){.term-link}** limita el número de candidatos con mejor puntuación. Con `top_k = 3` quedan tres de diez.
    - **[Top-P](#23-top-p-nucleus-sampling){.term-link}** toma los tokens en orden decreciente de probabilidad hasta alcanzar o superar el umbral. Con 0,9 basta uno de probabilidad 0,95. Si los diez son equiprobables quedan nueve (`9 × 0,1 = 0,9`).

[Min-P](#24-min-p){.term-link} descarta tokens con poca probabilidad relativa al líder y [Repeat Penalty](#51-repeat-penalty){.term-link} modifica la puntuación de los tokens ya vistos.

A continuación, puede [comparar dos tipos de filtros](#91), o [proceder a crear el prompt](#task-acceptance).
