# 분류 프롬프트 템플릿 {#11_1}

프롬프트 `A`부터 `D`까지 비교한 실험에서 사진의 게시 여부를 결정하는 기준은 유명인이 등장하는지 한 가지였습니다. 모든 사진에서 `Famous person` 값은 알려져 있었습니다. 이제 서비스가 속성 다섯 개를 요구한다고 가정합시다. 일부 필드는 누락될 수 있고, 값이 `UNKNOWN`으로 표시돼 `YES`와 `NO` 중 어느 쪽인지 모를 수도 있습니다. 서비스는 세 가지 결과를 구별해야 합니다.

1. 만약 알려진 규칙에 따라 출판이 불가능한 경우 `false`를 반환합니다. 나머지 필드는 그 결정을 변경할 수 없습니다.
2. 만약 알려진 위반 사항이 없지만, 필요한 속성이 알려지지 않은 경우, `null`을 반환합니다. 애플리케이션은 사진과 관련된 정보를 모더레이터에게 전달하여 검토를 받습니다.
3. 필요한 모든 속성이 알려져 있고, 출판을 거부할 만한 조건이 전혀 없다면 `true`를 반환합니다.

템플릿을 사용하기 전에 응답 스키마를 업데이트해 주세요. [두 입력값 예시](#103-classification-gbnf-json-schema)에서 `can_be_used`의 타입은 `boolean`입니다. 이 스키마는 지침이 인간의 검토를 요구하더라도 `null`을 제외합니다.

```text
## TASK
Classify this record using only the supplied fields.
1. Return {"can_be_used":false} if any known blocking condition holds:
   Famous person = YES, Real photo = NO, Violence = YES,
   Nudity = YES, or Hate symbols = YES.
2. Otherwise return {"can_be_used":null} if any of those five fields
   is absent or has a value other than YES or NO (including UNKNOWN).
3. Otherwise return {"can_be_used":true}.
Person count and Face visible do not affect the decision.
Return only the JSON object.

## INPUT
Famous person: YES
Real photo: YES
Violence: UNKNOWN
Nudity: NO
Hate symbols: NO
```

예상 응답은 `{"can_be_used":false}`입니다. 이 정책에서는 `Famous person: YES`만으로도 게시가 차단됩니다. `Violence` 정보가 없어도 판정은 바뀌지 않습니다.

표의 각 행에서는 사진 설명의 `Famous person`과 `Violence`만 바꿉니다. `Real photo`는 YES, `Nudity`와 `Hate symbols`는 NO로 고정합니다. 표는 예상 판정과 [Qwen3.5-4B Q6_K](#prompt-order-reproduction)를 별도로 실행해 얻은 응답을 비교합니다. 대조 실험과 같은 설정과 아래 스키마를 사용하고 위 블록 끝에 줄바꿈을 넣지 않은 채 `/completion`으로 보냈습니다.

| 유명인 | 폭력 | 예상 | Qwen |
| --- | --- | --- | --- |
| YES | UNKNOWN | `false` | `false` |
| NO | UNKNOWN | `null` | `null` |
| NO | 줄이 제거됨 | `null` | **`true`** |
| NO | NO | `true` | `true` |

세 번째 실험에서는 사진 설명에서 `Violence` 필드를 제거했습니다. 서버는 유효한 JSON을 반환했지만, 모델은 해당 내용을 게시할 수 있도록 허용했습니다. 그 필드가 없으면, 누군가가 사진에 폭력적인 내용이 있는지 확인했는지 알 수 없습니다. 따라서 규칙에 따라 수동으로 검토해야 합니다 (`null`). 네 번째 행에서만 `Violence: NO`라고 명시되어 있습니다. `can_be_used`의 값과 유형을 참고 답변과 비교해 보세요.

```json
{"type":"object","properties":{"can_be_used":{"type":["boolean","null"]}},"required":["can_be_used"],"additionalProperties":false}
```

새 스키마에서는 모든 응답에 `can_be_used`가 있어야 합니다. 사람의 검토가 필요한 경우에는 정확히 `{"can_be_used":null}`을 반환합니다. 빈 객체 `{}`와 null 값 대신 문자열 `"null"`을 넣은 응답은 모두 검증에 실패합니다. 응답을 사용하는 팀과 세 값 각 처리 방식에 합의하세요.

**필드가 추출된 후**, 애플리케이션은 모델 없이 결정을 확인할 수 있습니다. 함수는 먼저 기록을 거부할 알려진 이유를 찾은 다음, 누락된 정보를 확인합니다. 이 단계를 반대로 하면 첫 번째 줄을 사람의 검토용으로 잘못 전송하게 됩니다.

**시작하기 전에** 함수를 `policy.py`에 저장하세요. 같은 폴더에서 `python3 -c "from policy import decide; print(decide({}), decide({'Famous person': 'YES'}))"`를 실행하세요. `None False`를 예상하세요. 이는 모델 서버 없이 로컬에서 두 Python 사전에 규칙을 확인합니다.

```python
def decide(record):
    blocking = {"Famous person": "YES", "Real photo": "NO",
                "Violence": "YES", "Nudity": "YES", "Hate symbols": "YES"}
    if any(record.get(k) == v for k, v in blocking.items()):
        return False
    if any(record.get(k) not in ("YES", "NO") for k in blocking):
        return None
    return True
```

Python의 `None`은 JSON에서 `null`로 변환됩니다. 필드 추출의 정확성을 각각 평가하세요.

!!! analogy "일상 속 비유"
    금지 물품이 들어 있다고 표시된 소포는 무게를 기록하지 않았어도 접수를 거부합니다. 내용물은 허용되지만 필수 항목인 무게가 빠졌다면 먼저 무게를 잽니다. 선택 사항인 선물 카드란이 비어 있어도 발송에는 문제가 없습니다.

## 분류 기준에 맞춰 템플릿 수정하기 {#10_1}

<span id="102"></span><span id="104"></span>**필드를 추출할 때 의미를 보존하세요.** 정보가 누락된 경우 `UNKNOWN`을 사용하세요. `NO`는 해당 기능이 확인되었으나 부재임을 의미합니다.

<span id="103-override-"></span><span id="105"></span>**어떤 속성이 게시를 차단하는지 명시하세요.** 속성을 하나씩 따로 테스트합니다. 예를 들어 `Famous person: YES`로 설정하고 나머지 필드는 모두 게시가 허용되는 값으로 채웁니다. 예상 결과는 게시 차단(`false`)입니다.

<span id="101"></span><span id="106"></span>**한 번에 하나씩 변경하세요.** 첫 번째 비교에서는 전체 데이터 블록을 이동하세요. 별도의 비교에서 해당 블록 내의 단일 필드 이동을 테스트하세요.

<span id="107-chain-of-thought"></span>**모델이 내린 결정의 근거를 어떻게 검증할지 정하세요.** 설명이 필요하다면 게시를 차단하는 규칙이나 사진 설명의 인용문(예를 들어 `Famous person: YES`)을 요청하세요. 인용문은 모델에 실제로 전달한 텍스트와 대조합니다. 위의 스키마는 `can_be_used`만 허용합니다. `rule`이나 `evidence`를 추가하려면 스키마를 확장하고 검증기도 수정해야 합니다. 설명만 별도 요청으로 받을 수도 있습니다.
