# 분류 예시 {#9_1}

## 예시 1. 리뷰 감정 분석 및 게시 정책 {#1_1}

“Damn delicious! I’ll be back tomorrow.” 우리말로 하면 “끝내주게 맛있네요! 내일 또 올게요.”라는 리뷰입니다. 카페 주인이 알고 싶은 것은 손님이 음식을 좋아했는지입니다. 게시 담당자는 이 리뷰를 바로 공개해도 되는지 판단해야 합니다. 이 예시에서 편집자는 검토가 필요한 단어 목록에 ‘damn’을 넣었습니다.

!!! analogy "일상 속 비유"
    신문에서는 다음과 같은 규칙이 있습니다: 개인 전화번호가 포함된 편지는, 해당 번호가 삭제될 때까지 보관됩니다. 독자들은 편집부에 감사의 뜻을 전하며 자신의 전화번호를 남깁니다. 전화번호가 삭제되면, 그 편지는 게시될 수 있습니다. 이 경우에도 편지의 긍정적인 분위기는 그대로 유지됩니다.

```text
## RULES
Label author_sentiment as POSITIVE, NEGATIVE or NEUTRAL.
Set contains_flagged_word to true if the review contains “damn” (case-insensitive).
Set publication to REVIEW when contains_flagged_word is true,
otherwise set it to PUBLISH.
Return only a JSON object with the three fields named above. Use a Boolean for contains_flagged_word.

## INPUT
Review: Damn good! I’ll be back tomorrow!
```

원래 리뷰에 대한 예상 응답은 다음과 같습니다.

```json
{"author_sentiment": "POSITIVE", "contains_flagged_word": true, "publication": "REVIEW"}
```

“Damn delicious!”를 “Very tasty!”로 바꾸고 다시 요청하세요. 예상 응답은 다음과 같습니다.

```json
{"author_sentiment": "POSITIVE", "contains_flagged_word": false, "publication": "PUBLISH"}
```

두 리뷰 모두에서, 손님들은 음식이 맛있다고 평가했습니다. 단, “damn”이라는 단어의 사용과 게시 결정만이 달랐습니다. 프롬프트의 효과를 테스트하기 위해 각 리뷰의 RULES과 INPUT을 서로 바꾸면서도 텍스트는 그대로 유지했습니다. 감정, 표시된 단어, 그리고 게시 결정을 개별적으로 비교해보았습니다.

---

## 예시 2. 제품 필터링 {#2_1}

**작업:** 모델이 웹사이트에 제품을 표시할지 여부를 결정합니다. 웹사이트의 규정에 따르면 인증서가 없는 제품은 다른 조건이 모두 충족되더라도 숨겨져야 합니다.

**제품 설명이 있는 버전**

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

예상 결정은 제품을 숨기는 것입니다. 높은 평점은 누락된 인증서를 상쇄하지 않습니다.

**명시적 규칙 목록을 포함한 버전**

애플리케이션은 `Certification` 및 `In stock`에 유효한 값이 있는지 이미 확인했습니다. 모델 호출 전에 누락되거나 알려지지 않은 필수 필드를 가진 기록을 수동 검토를 위해 전송합니다. 해당 확인이 없으면 `Otherwise` 분기가 잘못되어 표시를 허용할 수 있습니다.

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

두 번째 프롬프트에서는 제품이 재고에 있는지에 관한 조건이 추가되었으며, 제품에 대한 설명은 제거되었습니다. 이는 요구 사항을 어떻게 수정할 수 있는지를 보여주는 예시입니다. 두 프롬프트에서 항목의 순서를 시험해보려면, 인증과 재고 상태와 관련된 조건, 그리고 제품 카드의 모든 필드를 유지하는 것이 중요합니다.

---

## 예제 3. 수령 창구에서 소포 수령 {#3}

수령 창구에서 봉인이 뜯기지 않은 상자만 받는다고 해 봅시다. 앱은 검사 결과를 별도 필드로 받습니다. 판매자 평점이 높아도 상자를 검사한 결과를 대신할 수는 없습니다.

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

`INSPECT`을 예상합니다. 두 번째 버전에서는 INPUT을 RULES 앞에 이동시키되 모든 필드와 단어를 유지합니다. `BROKEN`과 `INTACT`로 두 버전을 모두 실행합니다. 예상 레이블은 `HOLD`와 `ACCEPT`입니다. 필드가 이미 구조화되어 있다면 일반 코드가 이 세 가지 분기를 확인하는 더 간단하고 비용 효율적인 방법입니다. 모델은 텍스트 기반 검사 보고서에서 해당 기능을 추출하여 더 일찍 도움을 줄 수 있습니다.

---
