# Карта связей: параметры декодирования {#vi-params}

Эта карта служит справочником. При первом чтении переходите к [объяснению декодирования](#llamacpp). После знакомства с фильтрами вернитесь к карте, чтобы найти нужный термин или уточнить [порядок выполнения в llama.cpp](#12-sampler-chain).

!!! map-legend ""
    - **Модификация логитов**{.logit-mod}
    - **Структурный фильтр**{.struct}
    - **Распределение**{.dist}
    - **Фильтрация кандидатов**{.filter}
    - **Штрафы повторений**{.penalty}
    - **Контроль**{.ctrl}

!!! decoding-stage "Исходные оценки"
    - [`logits` Logits (вектор оценок)](#logits){.logit-mod}

!!! decoding-stage "Смещения и штрафы"
    - [`mod` Logit Bias](#71-logit-bias){.logit-mod}
    - [`pen` Repeat Penalty](#51-repeat-penalty){.penalty}
    - [`pen` Presence Penalty](#53-presence-penalty){.penalty}
    - [`pen` Frequency Penalty](#54-frequency-penalty){.penalty}

!!! decoding-stage "Проверка допустимости"
    - [`gram` GBNF Grammar](#4-grammar-gbnf){.struct}
    - [`gram` JSON Schema](#42-json-schema){.struct}

!!! decoding-stage "Вероятности"
    - [`prob` Softmax (logits → P)](#softmax){.dist}

!!! decoding-stage "Стадии обычной цепочки после penalties"
    - [`pen` DRY](#73-dry-dont-repeat-yourself){.penalty}
    - [`filt` Top-N-Sigma](#top-n-sigma){.filter}
    - [`filt` Top-K](#22-top-k){.filter}
    - [`filt` Typical](#25-typical-sampling-locally-typical-sampling){.filter}
    - [`filt` Top-P](#23-top-p-nucleus-sampling){.filter}
    - [`filt` Min-P](#24-min-p){.filter}
    - [`filt` XTC](#27-xtc-exclude-top-choices){.filter}
    - [`dist` Temperature](#21-temperature){.dist}

!!! decoding-stage "Выбор токена"
    - [`ctrl` Greedy (argmax)](#greedy){.ctrl}
    - [`ctrl` Seed](#seed){.ctrl}
    - [`alt` Mirostat (альтернатива)](#72-mirostat){.ctrl}

!!! decoding-stage "Остановка"
    - [`stop` EOS Token](#5-bos-eos-pad-tokens){.ctrl}
    - [`stop` Стоп-последовательности](#-_1){.ctrl}
    - [`stop` max_tokens / n_predict](#36-token-limit-rate-limit){.ctrl}

Грамматика проверяет допустимость выбранного токена и при необходимости участвует в повторной выборке. Softmax используют стадии, которым нужны вероятности. [Пример влияния порядка](#12-sampler-chain)

### Как взаимодействуют параметры {#decoding-interactions}

В таблице показана обычная конфигурация common sampler и отдельная ветвь Mirostat. Цветом выделены совместимые структурные ограничения и сочетания, где стоит проверить порядок или суммарное сужение выбора.

|  | [Temp](#21-temperature){.term-link} | [Top-K](#22-top-k){.term-link} | [Top-P](#23-top-p-nucleus-sampling){.term-link} | [Min-P](#24-min-p){.term-link} | [Grammar](#4-grammar-gbnf){.term-link} | [Rep.Pen](#51-repeat-penalty){.term-link} | [Mirostat](#72-mirostat){.term-link} |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **[Temperature](#21-temperature){.term-link}** | — {.rel-cell-neutral} | Ранг сохраняется при T > 0 {.rel-cell-neutral} | Важен порядок {.rel-cell-conflict} | Важен порядок {.rel-cell-conflict} | Допустим и T = 0 {.rel-cell-synergy} | Штраф меняет оценки {.rel-cell-neutral} | T перед Mirostat {.rel-cell-neutral} |
| **[Top-K](#22-top-k){.term-link}** | Ранг сохраняется при T > 0 {.rel-cell-neutral} | — {.rel-cell-neutral} | Две отсечки {.rel-cell-conflict} | Две отсечки {.rel-cell-conflict} | Допустим и k = 1 {.rel-cell-synergy} | Штраф может сменить лидера {.rel-cell-neutral} | Top-K вне ветви {.rel-cell-neutral} |
| **[Top-P](#23-top-p-nucleus-sampling){.term-link}** | Важен порядок {.rel-cell-conflict} | Две отсечки {.rel-cell-conflict} | — {.rel-cell-neutral} | Две отсечки {.rel-cell-conflict} | Совместимы {.rel-cell-synergy} | Меняется масса {.rel-cell-neutral} | Top-P вне ветви {.rel-cell-neutral} |
| **[Min-P](#24-min-p){.term-link}** | Важен порядок {.rel-cell-conflict} | Две отсечки {.rel-cell-conflict} | Две отсечки {.rel-cell-conflict} | — {.rel-cell-neutral} | Совместимы {.rel-cell-synergy} | Меняется порог {.rel-cell-neutral} | Min-P вне ветви {.rel-cell-neutral} |
| **[Grammar](#4-grammar-gbnf){.term-link}** | Допустим и T = 0 {.rel-cell-synergy} | Допустим и k = 1 {.rel-cell-synergy} | Совместимы {.rel-cell-synergy} | Совместимы {.rel-cell-synergy} | — {.rel-cell-neutral} | Выбор среди допустимых {.rel-cell-neutral} | Совместимы {.rel-cell-synergy} |
| **[Repeat Penalty](#51-repeat-penalty){.term-link}** | Штраф меняет оценки {.rel-cell-neutral} | Штраф может сменить лидера {.rel-cell-neutral} | Меняется масса {.rel-cell-neutral} | Меняется порог {.rel-cell-neutral} | Выбор среди допустимых {.rel-cell-neutral} | — {.rel-cell-neutral} | Penalties вне ветви {.rel-cell-neutral} |
| **[Mirostat](#72-mirostat){.term-link}** | T перед Mirostat {.rel-cell-neutral} | Top-K вне ветви {.rel-cell-neutral} | Top-P вне ветви {.rel-cell-neutral} | Min-P вне ветви {.rel-cell-neutral} | Совместимы {.rel-cell-synergy} | Penalties вне ветви {.rel-cell-neutral} | — {.rel-cell-neutral} |

Например, если штраф применяется перед top-K, он может поменять лидера даже при k = 1. Если структура ограничена грамматикой, greedy выбирает допустимое продолжение. [Пример с GBNF](#11-temperature00-top_k1-grammar)

---
