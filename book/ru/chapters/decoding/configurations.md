# 10. Рекомендуемые конфигурации (справочник) {#10}

Ниже приведены стартовые настройки для llama.cpp. Проверяйте качество на своей модели. В разделах 10.3 и 10.4 показано полное тело запроса к нативному `POST /completion` запущенного `llama-server`.

## 10.1 Chat / General {#101-chat-general}

```json
{
  "temperature": 0.7,
  "top_k": 40,
  "top_p": 0.95,
  "min_p": 0.05,
  "repeat_penalty": 1.1,
  "repeat_last_n": 64
}
```

Оцените ответы и на обычных диалогах, и на запросах, где важно дословно сохранять имена или числа.

---

## 10.2 Classification / Extraction (без grammar) {#102-classification-extraction-grammar}

```json
{
  "temperature": 0.0,
  "top_k": 1
}
```

В таком режиме выбирается наиболее высоко оценённый кандидат из оставшихся. Если метка нужна приложению, отдельно проверяйте её допустимость и правильность.

---

## 10.3 Classification с GBNF / JSON Schema {#103-classification-gbnf-json-schema}

Нативный `POST /completion` принимает схему в поле `json_schema`. Передайте это тело как `application/json`. Поле `content` в ответе сервера содержит сгенерированный текст.

```json
{
  "prompt": "If Famous person is YES, can_be_used must be false; otherwise true. Famous person: YES. Return a JSON object with boolean can_be_used.",
  "temperature": 0,
  "repeat_penalty": 1,
  "n_predict": 64,
  "json_schema": {
    "type": "object",
    "properties": {
      "can_be_used": {
        "type": "boolean"
      }
    },
    "required": [
      "can_be_used"
    ],
    "additionalProperties": false
  }
}
```

Здесь ожидается `false`. Замените YES только в записи на NO и проверьте, что значение сменилось на `true`. Схема разрешает оба ответа и проверяет только форму.

---

## 10.4 Строгий JSON с GBNF {#104-json-gbnf}

В этом варианте грамматика задаёт единственное поле `code` и два допустимых значения. В JSON обратные косые черты экранируются ещё раз при записи строки грамматики.

```json
{
  "prompt": "Return a JSON object with code equal to blue.",
  "temperature": 0,
  "top_k": 1,
  "n_predict": 32,
  "grammar": "root ::= \"{\\\"code\\\":\\\"\" (\"red\" | \"blue\") \"\\\"}\""
}
```

Сохраните тело запроса в `request.json` и выполните `curl -sS -H 'Content-Type: application/json' --data-binary @request.json http://127.0.0.1:8080/completion`. Ожидается объект `{"code":"blue"}` внутри `content`. При остановке по лимиту проверьте, завершён ли объект. [Нативный API llama-server](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/tools/server/README.md)

---

## 10.5 Креативное письмо / Storytelling {#105-storytelling}

```json
{
  "temperature": 0.9,
  "top_k": 0,
  "top_p": 0.95,
  "min_p": 0.05,
  "repeat_penalty": 1.15,
  "repeat_last_n": 256
}
```

> `top_k = 0` (отключён) — полагаемся на [top_p](#23-top-p-nucleus-sampling){.term-link} и [min_p](#24-min-p){.term-link} для адаптивной фильтрации.
>
> Режим «свободное сочинение»: широкий выбор слов, мягкая защита от повторов, большое окно памяти (256 токенов), чтобы не повторять абзацы.

---

## 10.6 Code Generation {#106-code-generation}

```json
{
  "temperature": 0.2,
  "top_k": 40,
  "top_p": 0.9,
  "min_p": 0.05,
  "repeat_penalty": 1.0
}
```

Если нужны разные варианты решения, сгенерируйте несколько и прогоните тесты для каждого.

---

## 10.7 Mirostat (альтернативный подход) {#107-mirostat}

```json
{
  "mirostat": 2,
  "temperature": 0.8,
  "mirostat_tau": 5,
  "mirostat_eta": 0.1
}
```

При `tau = 5` цель — в среднем около пяти бит неожиданности на выбранный токен. В данной реализации Mirostat использует отдельную ветвь после температуры. [Как устроен Mirostat](#72-mirostat)

---
