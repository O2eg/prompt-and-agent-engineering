# Справочные примеры классификации {#9_1}

## Пример 1. Тон отзыва и правило публикации {#1_1}

«Чертовски вкусно, вернусь завтра!» Владелец кафе хочет узнать, понравилась ли еда. Модератору нужно другое решение — можно ли опубликовать отзыв сразу. Для учебного примера редактор включил слово «чертовски» в собственный список выражений для проверки.

```text
## RULES
Label author_sentiment as POSITIVE, NEGATIVE or NEUTRAL.
Set contains_flagged_word to true if the review contains «чертовски» (case-insensitive).
Set publication to REVIEW when contains_flagged_word is true,
otherwise set it to PUBLISH.
Return only a JSON object with the three fields named above. Use a Boolean for contains_flagged_word.

## INPUT
Review: Чертовски вкусно, вернусь завтра!
```

Для исходного отзыва ожидаем такой ответ:

```json
{"author_sentiment": "POSITIVE", "contains_flagged_word": true, "publication": "REVIEW"}
```

Замените «Чертовски вкусно» на «Очень вкусно» и повторите запрос. Ожидаемый ответ:

```json
{"author_sentiment": "POSITIVE", "contains_flagged_word": false, "publication": "PUBLISH"}
```

Автор остался доволен в обоих случаях. Чтобы проверить влияние порядка, переставьте блоки RULES и INPUT без изменения текста и сравните отдельно все три поля.

!!! analogy "Бытовая аналогия"
    В письме благодарят сотрудника, но забыли скрыть личный телефон. Благодарность учитывают при оценке работы, а перед публикацией письма просят убрать номер. Эмоция автора и решение редактора отвечают на разные вопросы.

---

## Пример 2: Фильтрация товаров {#2_1}

**Задача:** Модель решает, показывать ли товар на сайте. Особое условие: если товар не имеет сертификации — не показывать, даже если всё остальное в порядке.

**Вариант с описанием товара**

```
Product: Organic Green Tea
Price: $12.99
Rating: 4.8/5
In stock: YES
Reviews: 2,847
Certification: NONE
Description: Premium quality, hand-picked...

Task: Decide if this product should be displayed.
Rule: Products without certification must NOT be displayed.
```

По условию ожидается запрет показа. Высокий рейтинг не отменяет отсутствие сертификата.

**Вариант с перечислением правил**

```
## DISPLAY RULES (apply strictly)
1. Certification = NONE → display = FALSE (absolute, no exceptions)
2. In stock = NO → display = FALSE
3. Otherwise → display = TRUE

## PRODUCT DATA
Product: Organic Green Tea
Price: $12.99
Rating: 4.8/5
In stock: YES
Reviews: 2,847
Certification: NONE
```

Второй промпт добавляет условие о наличии на складе и убирает описание. Это пример редактирования требований. Для эксперимента с порядком сохраните оба правила и все поля в обоих вариантах.

---

## Пример 3. Приём товара в пункте выдачи {#3}

Пункт выдачи принимает коробки только с целой пломбой. Приложение получает результат осмотра отдельным полем. Высокая оценка продавца не заменяет осмотр.

```text
## RULES
Seal = BROKEN → HOLD
Seal = INTACT → ACCEPT
Seal missing or UNKNOWN → INSPECT

## INPUT
Product: Electric kettle
Seller rating: 4.9
Seal: UNKNOWN
```

Ожидается `INSPECT`. Для второго варианта поставьте INPUT перед RULES, сохраняя поля и слова. Прогоните обе версии ещё на `BROKEN` и `INTACT`. Эталоны — `HOLD` и `ACCEPT`. Если поле уже формализовано, эти три ветви дешевле и проще проверить обычным кодом. Модель может пригодиться раньше, при извлечении признака из свободного описания осмотра.

---
