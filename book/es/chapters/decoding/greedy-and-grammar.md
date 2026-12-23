# 11. Cómo funciona la decodificación voraz con GBNF {#11-temperature00-top_k1-grammar}

Una gramática GBNF restringe la forma de una respuesta. En cada paso, el decodificador solo considera aquellos tokens que pueden extender el prefijo existente, sin violar la gramática. Puedes trazar el diagrama en papel. Para ejecutar el experimento, necesitarás un [muestreo de solicitud y un servidor local](#104-json-gbnf).

Supongamos que la gramática solo admite `red` y `blue` como valores de `code`. La puntuación de un token antes de convertirla en probabilidad se llama logit. Si el token con el logit más alto inicia la palabra `green`, la gramática lo descarta. La decodificación voraz elige el token con el logit más alto entre los candidatos permitidos.

```text
root ::= "{\"code\":\"" ("red" | "blue") "\"}"
```

Lee la regla `root` de izquierda a derecha. Primero, es necesario escribir `{"code":"`, luego elegir `red` o `blue`, y finalmente añadir `"}`. El símbolo `|` separa las opciones. Los caracteres `\"` dentro de la regla indican que el guion cerrado debe incluirse en el resultado. Por lo tanto, el resultado sería `{"code":"blue"}`.

Al generar una cadena de texto JSON, el decodificador comprueba si la gramática permite añadir cada nuevo token, teniendo en cuenta los caracteres ya emitidos y la división del texto en tokens. La probabilidad de una palabra completa puede depender de varios pasos. Ni la decodificación voraz ni el muestreo aleatorio ordinario exploran todo el árbol de continuaciones posibles.

```text
salida hasta ahora: {"code":"
  ├─ g…  8 puntos → la gramática lo excluye
  ├─ b…  6 puntos → mejor opción permitida → continuar con blue
  └─ r…  4 puntos → permitido, con menor puntuación
```

En este paso del ejemplo, cada uno de los tres candidatos aporta la primera letra de una palabra. Para completar el objeto JSON aún hacen falta el resto del valor, las comillas de cierre y la llave de cierre.

En la [solicitud final](#104-json-gbnf), esta gramática funciona con `temperature = 0` y `top_k = 1`. Para probarlo, reduzca `n_predict` a 1. Es posible que el límite limite el prefijo permitido antes de cerrar el objeto, aunque todos los tokens emitidos son permitidos.

En una ejecución de referencia en CPU (`llama-server`, commit `8642541`, `Qwen3.5-4B-Q6_K.gguf`), con un límite de 32 tokens se obtuvo `{"code":"blue"}` y `stop_type = eos`. Con un límite de 1 token, la misma solicitud solo produjo dos caracteres, `{"`, y terminó con `stop_type = limit`. Un token puede contener varios caracteres.

**Recorrido rápido · 5/5** · [Empieza el curso básico](#i) · [Vuelve a las rutas de lectura](#-)
