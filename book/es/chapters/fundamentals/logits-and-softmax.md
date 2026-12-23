# De los logits a las probabilidades {#logits-softmax}

## Los logits como puntuaciones de los posibles tokens siguientes {#logits}

Después de las [capas de atención](#8-attention-self-attention) y otras transformaciones, el modelo tiene una representación de la última posición. Utiliza esta representación para calcular los **logits**, que son puntuaciones numéricas para cada token del vocabulario.

Un modelo con 32 000 tokens en el vocabulario genera 32 000 logits en cada paso.

!!! distinction "Conceptos que suelen confundirse"
    - Un **logit** puntúa un candidato antes de calcular probabilidades. Puede ser negativo. Con −1 y −4 gana el primer token.
    - La **probabilidad** depende también de los demás candidatos. Tras aplicar softmax, dos tokens con logits iguales reciben ½ cada uno. Si son cuatro, cada uno recibe ¼.

[Softmax](#softmax) convierte logits finito en probabilidades que suman 1 y preserva la clasificación de los candidatos. Durante la generación, [temperatura](#21-temperature), [sesgo de logits](#71-logit-bias) y [Sanciones de repetición](#51-repeat-penalty) pueden cambiar el logits ellos mismos. La configuración determina [El orden de las operaciones](#12-sampler-chain).

!!! analogy "Analogía cotidiana"
    Imagina un panel de jueces que anota puntuaciones de 9.5, 3.2 y -1.7. Ya se puede adivinar quién está por delante. Para elegir al ganador al azar, basándose en estas puntuaciones, primero es necesario convertir los mismos en probabilidades.

## Cómo convierte softmax las puntuaciones de los tokens en probabilidades {#softmax}

Softmax convierte los [logits](#logits){.term-link} finitos en **probabilidades** positivas, cuyo sumatorio es igual a 1.

```
P(token_i) = exp(logit_i) / Σ exp(logit_j)
```

Cuanto mayor es el logit de un candidato, mayor es su probabilidad. Para saber **cuántas veces es más probable `A` que `B`**, divide `P(A)` entre `P(B)`. Las dos probabilidades tienen el mismo denominador en softmax, así que este se cancela al dividirlas. Supón que los logits de `A` y `B` son 3 y 2, respectivamente.

`P(A) / P(B) = exp(3) / exp(2) = exp(3 − 2) = exp(1) ≈ 2.72`.

Añadir otro candidato con un logit finito aumenta el denominador. Las probabilidades de que tanto `A` como `B` ocurran disminuyen, pero su relación permanece igual. Todo depende únicamente de la diferencia entre los dos logits.

Añadir 7 a cada logit multiplica el numerador y cada término del denominador por el mismo factor, `exp(7)`. Este factor se cancela, dejando las probabilidades sin cambios.

!!! analogy "Analogía cotidiana"
    Imagina que Ana tiene tres boletos para un sorteo y Boris tiene uno. Si duplicamos el número de boletos de cada uno, sus probabilidades de ganar siguen siendo ¾ y ¼. En softmax, la **exponencial de cada logit** hace las veces de número de boletos. Sumar la misma constante a todos los logits multiplica todos esos recuentos por el mismo factor.

Cuando la temperatura T es positiva, el decodificador divide el logit de cada token por T. Para un conjunto fijo de candidatos, T < 1 acentúa la ventaja de los que van en cabeza y T > 1 aplana la distribución. A medida que T se acerca a cero, la probabilidad se concentra en los candidatos con la puntuación máxima. En la configuración habitual de llama.cpp, T = 0 activa la decodificación voraz.

En llama.cpp, la temperatura predeterminada se establece después de «top-P». Mover la temperatura antes de este filtro podría cambiar los tokens que realmente permanecerán en el conjunto. [Ejemplo numérico](#12-sampler-chain)

```text
texto → tokenizador → ID → vectores → capas → logits de la siguiente posición
                                 restricciones y ajustes de las puntuaciones
                                      ├─ voraz → candidato mejor puntuado
                                      └─ muestreo → distribución → sorteo
                             ID elegido → más texto → siguiente paso
```

Para una selección cuidadosa, es suficiente comparar las puntuaciones. La función softmax mantiene el orden de estas puntuaciones. En el caso de una selección aleatoria, se necesitan probabilidades. Para obtener más detalles sobre el orden de los filtros y el recálculo de las probabilidades, véase [la cadena de latencia específica](#12-sampler-chain).
