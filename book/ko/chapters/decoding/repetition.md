# 5. 반복 제어 {#5}

반복 페널티(`repeat_penalty`, `presence_penalty`, `frequency_penalty`)는 최근에 나온 토큰에 따라 달라집니다. 최고 점수의 토큰을 고르기 전에 페널티로 순위가 바뀌면 탐욕적 디코딩에서도 결과가 달라질 수 있습니다.

!!! use-cases "이럴 때 유용합니다"
    - 긴 답변에서 같은 단락의 반복을 줄일 수 있는지 확인합니다.
    - 페널티를 높일 때 모델이 같은 변수를 다시 참조하면서 변수명을 바꾸는 이유를 찾습니다.

## 5.1 반복된 토큰에 페널티 부여하기(repeat penalty) {#51-repeat-penalty}

**시작 전.** 아래 코드 스니펫은 계산의 일부입니다. Python 3에서 실행하려면 `token, recent_tokens, logit, penalty = 7, [7, 9], -3, 1.2`를 앞에 넣고 `print(logit)`를 뒤에 추가한 후 리스트의 7을 8로 변경해 페널티가 여전히 적용되는지 확인하세요.

| 매개변수 | 유형 | 중립 기본값 |
| --- | --- | --- |
| `repeat_penalty` | float | 1.0 |

토큰이 이미 히스토리 창에 나타났다면 알고리즘은 그 토큰의 양수 로짓 값을 `repeat_penalty` 계수로 나눕니다. 그런 다음 음수 로짓 값을 이 계수로 곱합니다. 계수가 1보다 크면, 두 번의 연산을 통해 점수가 감소합니다.

```python
if token in recent_tokens:
    logit = logit / penalty if logit > 0 else logit * penalty
```

예를 들어 계수가 1.2라면 로짓 3은 2.5로, -3은 -3.6으로 바뀝니다. 다른 후보의 로짓이 2.8이라면, 페널티는 top_k = 1일 때도 승자를 바꿀 수 있습니다. [페널티 구현](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/src/llama-sampler.cpp)

아래의 범위들은 처음 시도할 때의 지침일 뿐입니다. 이 효과의 성능은 해당 모델의 로짓 값과, 그 모델에서 계속해서 처리해야 할 텍스트에 따라 달라집니다.

| repeat_penalty (p) | 예상되는 효과 |
| --- | --- |
| 1.0 | 비활성화 |
| 1.0 < p ≤ 1.1 | 경미한 반복 억제 |
| 1.1 < p ≤ 1.3 | 더 강력한 반복 제거 |
| p > 1.3 | 출력을 방해할 수 있는 공격적인 억제 |

> 구조화된 출력을 위해 `repeat_penalty = 1.0`으로 시작하세요. 페널티는 토큰 ID에 적용됩니다. JSON에서 단독으로 있는 콜론과 인용부호에 연결된 콜론은 서로 다른 ID를 가질 수 있습니다. 큰 페널티는 필수 키가 다시 나타나는 것을 막을 수 있습니다.

---

## 5.2 반복을 확인할 이전 토큰의 범위(repeat last N) {#52-repeat-last-n}

| 매개변수 | 유형 | 기본값 |
| --- | --- | --- |
| `repeat_last_n` | int | 64 |

매개변수 `repeat_last_n`은 반복이 발생할 때 벌금을 계산할 때 텍스트의 마지막 토큰 중 몇 개를 고려해야 하는지를 결정합니다.

`repeat_last_n = 64`일 경우 히스토리는 최근 최대 64개의 토큰을 포함합니다. 하나의 단어는 해당 윈도우에서 여러 위치를 차지할 수 있습니다.

| repeat_last_n | 효과 |
| --- | --- |
| 0 | 비활성화 |
| 64 | 표준 윈도우 |
| 256+ | 거리가 먼 반복을 포착하는 넓은 윈도우 |
| −1 | 작업 문맥 크기를 사용 |

---

## 5.3 등장 여부에 따른 페널티(presence penalty) {#53-presence-penalty}

| 매개변수 | 유형 | 예시 값 |
| --- | --- | --- |
| `presence_penalty` | float | −0.5, 0, 0.5 |

토큰이 히스토리 창 내 어딘가에 나타난다면 디코더는 그 토큰의 로짓 값에서 `presence_penalty`를 **한 번** 빼줍니다. 양수인 경우 점수가 낮아지고, 음수인 경우 점수가 높아집니다. 0이면 이런 페널티가 적용되지 않습니다. [llama.cpp CLI의 버전 `7de1119`](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/common/arg.cpp#L2096-L2115)는 `presence_penalty`와 `frequency_penalty`가 유한한 수인지 확인합니다. API는 추가적인 제한사항을 가질 수도 있습니다.

```
logit[token] -= presence_penalty   (if the token has appeared at least once)
```

---

## 5.4 등장 빈도에 따른 페널티(frequency penalty) {#54-frequency-penalty}

| 매개변수 | 유형 | 예시 값 |
| --- | --- | --- |
| `frequency_penalty` | float | −0.5, 0, 0.5 |

`frequency_penalty`를 사용하면 디코더는 창 내에서 특정 토큰이 발생한 횟수에 **비례하는 금액**을 뺍니다. 예를 들어 어떤 토큰이 세 번 발생했고 그 로짓 값이 4라고 가정해 봅시다. 그러면 계수 0.5에 의해 `4 − 3 × 0.5 = 2.5`가 됩니다. 반대로 계수 -0.5에 의해 `4 − 3 × (−0.5) = 5.5`가 되며, 이는 반복이 더 많이 일어나도록 유도합니다.

```
logit[token] -= frequency_penalty * count(token)
```

!!! analogy "일상 속 비유"
    복사점에서 각 페이지 복사본은 2 센트입니다. 한 번 복사하면 영수증에 2 센트가 추가되고 세 번이면 6 센트가 추가됩니다. 양의 빈도 페널티의 경우, 토큰의 각 발생이 또한 감산에 동일한 금액을 추가합니다. 출현 페널티는 각 고유 페이지의 첫 복사본에 대한 일회성 수수료와 같습니다.

### 반복, 존재, 빈도 페널티 비교 {#repeat-presence-frequency-penalty}

| 속성 | [repeat_penalty](#51-repeat-penalty){.term-link} | [presence_penalty](#53-presence-penalty){.term-link} | frequency_penalty |
| --- | --- | --- | --- |
| 방법 | 로짓의 부호에 따라 조정 | 로짓에서 뺌 | 페널티 × 발생 횟수에서 뺌 |
| 토큰이 나타난 후 횟수에 의존? | 아님 | 아님 | 예 |
| 반복 주문 억제 | 이전에 주문한 요리의 매력도를 낮춤 | "이전에 주문함"으로 표시 | 해당 요리의 이전 주문 횟수당 요금 부과 |

반복적인 행동에 대한 처벌을 결정할 때는 먼저 중립적인 값부터 사용해야 합니다 (`repeat_penalty = 1`, `presence_penalty = 0`, `frequency_penalty = 0`). 각 계수를 개별적으로 조정해야 합니다. 여러 처벌을 동시에 적용한다면 그 효과는 함께 합산되어야 하며, 처벌이 적용되는 순서도 고려되어야 합니다.

---
