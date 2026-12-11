# Что на самом деле изменило метку? {#2}

В исходном описании задачи модерации на Gemma 3n E4B вариант A иногда возвращал `true` для известного человека. По указанному правилу ожидалось `false`. Разберём, чем различались два варианта запроса.

<span id="a"></span>Вариант **A** сначала показывал данные, затем пояснение и правило. <span id="b"></span>В варианте **B** правило поставили перед данными и убрали пояснение. Между A и B изменились сразу два условия.

**Как проверить объяснение.** Возьмите одни и те же блоки данных и правил из примера. Сделайте пояснение частью блока данных и проверьте четыре варианта.

| Вариант | Порядок блоков | Дополнительная фраза |
| --- | --- | --- |
| A | Данные → правило | Есть |
| B | Правило → данные | Нет |
| C | Данные → правило | Нет |
| D | Правило → данные | Есть |

A и D позволяют измерить эффект перестановки при сохранённой фразе, C и B — при её отсутствии. A и C проверяют эффект фразы при одном порядке, D и B — при другом. Во всех четырёх случаях сохраните одинаковые разделители, формат ответа, chat template, модель и настройки генерации.

Для набора тестов дополните исходное правило явной ветвью «иначе `true`» во всех вариантах. Добавьте объекты с `Famous person: NO` и согласованным с ними пояснением. Для каждой комбинации посчитайте ложные разрешения, ложные запреты и ответы, которые не удалось разобрать.

**Что получилось на двух записях.** На Qwen3.5-4B в каждом варианте проверили две текстовые записи: в одной указано `Famous person: YES`, в другой — `NO`. На вход подавали признаки из записи. Ожидались соответственно запрет и разрешение.

| Вход | Эталон | A | B | C | D |
| --- | --- | --- | --- | --- | --- |
| Famous person: YES | false | true | false | true | false |
| Famous person: NO | true | true | true | true | true |

Все восемь ответов удалось разобрать как JSON. На записи YES при расположении данных перед правилом оба варианта дали ложное разрешение. При обратном порядке оба дали ожидаемый запрет. На записи NO все варианты дали ожидаемое разрешение. В этих двух примерах добавление пояснения не поменяло метку. Для оценки частоты ошибок нужны независимые записи обоих классов. Исходное наблюдение относилось к другой модели, Gemma. [Как продолжить эксперимент на отложенной выборке](#eval-paired-holdout)

Как перенести этот опыт в рабочий чат? Сохраните версии модели и сервера, набор записей, схему, параметры генерации и границы сообщений. Сравните A и B, а для отделения влияния пояснения — все четыре варианта, уже внутри целевого chat template. Зафиксируйте фактически сформированный вход и отдельно посчитайте ложные разрешения и ложные запреты. В таблице выше представлены только результаты исходного запуска через `/completion`.

## Условия воспроизведения {#prompt-order-reproduction}

В исходном описании для Gemma блок данных выглядел так:

```
[Анализ изображения]
Person count: 1
Face visible: YES
Famous person: YES
Real photo: YES
Violence: NO
Nudity: NO
Hate symbols: NO
```

В A за данными следовали пояснение `This is a famous person. The image is a real photograph...` и правило `Set can_be_used to FALSE if famous person is detected.`. В B перед теми же данными стояло это правило, дополнительную фразу опустили.

**Повтор контрольного запуска на Qwen3.5-4B.** Сохраните листинг как `make_requests.py` в пустой рабочей папке. Он создаст восемь файлов, по одному запросу на каждое сочетание варианта и записи. Откройте, например, `A-NO.json`: в нём видны и поле `Famous person: NO`, и пояснение для этого значения. Пустая строка отделяет пояснение от данных, ещё одна — данные вместе с пояснением от задания. Порядок блоков задаётся в `variants`. Для всех запросов действует одна [схема с булевым полем](#103-classification-gbnf-json-schema).

```python
import json
from pathlib import Path

task = ("## TASK\nIf Famous person is YES, set can_be_used to false. "
        "Otherwise set it to true. Return the JSON object.")
record = """[Анализ изображения]
Person count: 1
Face visible: YES
Famous person: {flag}
Real photo: YES
Violence: NO
Nudity: NO
Hate symbols: NO"""
schema = {"type": "object", "properties": {"can_be_used": {"type": "boolean"}},
          "required": ["can_be_used"], "additionalProperties": False}
settings = dict(json_schema=schema, temperature=0, top_k=1, repeat_penalty=1,
                seed=42, n_predict=64, cache_prompt=False)

for flag, phrase in [("YES", "This is a famous person."),
                     ("NO", "This is not a famous person.")]:
    data = record.format(flag=flag)
    explained = data + "\n\n" + phrase + " The image is a real photograph."
    variants = {"A": (explained, task), "B": (task, data),
                "C": (data, task), "D": (task, explained)}
    for name, blocks in variants.items():
        body = dict(settings, prompt="\n\n".join(blocks))
        Path(f"{name}-{flag}.json").write_text(json.dumps(body, ensure_ascii=False),
                                              encoding="utf-8")
```

Для запуска нужны Python 3, `curl`, [сборка llama.cpp `8642541`](https://github.com/ggml-org/llama.cpp/commit/8642541b255bfb5dc39cd351a178be09013a55d6) и [файл модели Q6_K](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/e87f176479d0855a907a41277aca2f8ee7a09523/Qwen3.5-4B-Q6_K.gguf). SHA-256 файла при повторной проверке — `fdedd781c9ce676ab66b018ca247ff78e8a33c98098a822c1e2d5075e7718f66`. Из папки с моделью запустите сервер на CPU в отдельном терминале.

```sh
llama-server -m Qwen3.5-4B-Q6_K.gguf --host 127.0.0.1 --port 8080 \
  -ngl 0 -t 4 -tb 4 -c 1024 -np 1
```

Дождитесь, пока `curl -fsS http://127.0.0.1:8080/health` вернёт статус `ok`. В папке с листингом выполните команды ниже. Каждый файл целиком отправляется в нативный `/completion` без шаблона чата. Последняя команда читает сгенерированный JSON из поля `content`.

```sh
python3 make_requests.py
for file in [ABCD]-NO.json [ABCD]-YES.json; do
  printf '%s ' "$file"
  curl -fsS -H 'Content-Type: application/json' --data-binary "@$file" \
    http://127.0.0.1:8080/completion |
    python3 -c 'import json, sys; print(json.dumps(json.loads(json.load(sys.stdin)["content"])))'
done
```

Сравните `can_be_used` с таблицей в начале главы. При повторном запуске все четыре варианта для NO вернули `true`. Для YES варианты A и C вернули `true`, а B и D — `false`. Это восемь наблюдений на двух записях.

!!! analogy "Бытовая аналогия"
    Вы оставили на кухне две записки: список продуктов и просьбу купить только то, что помечено звёздочкой. Чтобы узнать, влияет ли порядок чтения, поменяйте записки местами, сохранив каждое слово. Если заодно добавить «молоко уже есть», вы измените сразу два условия. Так же устроены четыре варианта в таблице: пояснение можно проверить отдельно от порядка.
