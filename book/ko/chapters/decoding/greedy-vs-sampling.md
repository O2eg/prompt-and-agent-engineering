# 3. 탐욕적 디코딩과 무작위 샘플링 {#3-greedy-vs-sampling}

## 탐욕적 디코딩(greedy decoding) {#greedy}

llama.cpp의 기본 샘플러 체인에서 탐욕적 디코딩을 사용하려면 `temperature = 0`으로 설정하세요. 디코더는 **온도 적용 단계까지 남은 후보 중에서** 점수가 가장 높은 토큰을 고릅니다.

!!! distinction "혼동하기 쉬운 개념"
    - **`top_k = 1`**은 Top-K 단계에서 후보 하나만 남깁니다.
    - **`temperature = 0`**은 온도 단계에서 1위를 고릅니다. Top-K와 온도 사이에 전형성 샘플링이나 XTC가 작동하고 후보가 여럿이면 처음 1위가 탈락할 수 있습니다. §9.1을 참고하세요.

일반적인 처리 순서에서 나머지 설정이 기본값이고 단독 1위라면 두 방식의 결과는 같습니다.

!!! analogy "일상 속 비유"
    각 분기점에서 내비게이터는 다음 도로 구간 중 가장 짧은 것을 선택합니다. 이런 지역적 선택들이 합쳐져 긴 우회로가 될 수 있습니다. 또한 이 단계에서 가장 좋은 토큰이 반드시 가장 좋은 전체 답변으로 이어지지는 않습니다.

### 탐욕적 디코딩이 유용한 경우 {#_6}

- 두 프롬프트를 비교할 때 탐욕적 디코딩을 기준으로 삼을 수 있습니다.
- 토큰 점수가 고정돼 있고 탐욕적으로 선택하기 전의 모든 단계가 결정론적이며 최고점인 토큰이 하나뿐이라면, 난수 생성기의 초깃값인 `seed`에 관계없이 결과는 같습니다.

### 탐욕적 디코딩의 한계 {#_7}

- 탐욕적 디코딩에서도 부적절한 문구가 반복되거나 잘못된 레이블이 선택될 수 있습니다.
- 같은 요청에 탐욕적 디코딩으로 서로 다른 답이 나오면 처음으로 토큰이 달라진 위치를 찾으세요. 모델 실행 프로그램의 버전과 해당 위치의 토큰 점수를 비교하세요. 두 후보의 점수가 공동 최고점이었나요?
- [GBNF](#4-grammar-gbnf)에서는 문법 규칙에 따라 선택의 폭이 제한됩니다. 예를 들어 문법이 두 개의 레이블을 허용한다면 모델이 올바른 레이블을 선택했는지 원본 데이터를 확인해야 합니다.

### 시드가 재현성에 미치는 영향 {#seed}

| 매개변수 | 유형 | 기본값 |
| --- | --- | --- |
| `seed` | int | -1 (무작위) |

`seed`는 샘플링에 쓰는 의사 난수 생성기를 초기화합니다. 실행 결과를 재현하려면 모델과 채팅 템플릿, llama.cpp 빌드, 장치 종류, 배치 설정도 함께 기록하세요. 순수하게 argmax로만 고르는 과정에는 무작위 추출이 없습니다.

!!! analogy "일상 속 비유"
    같은 카드 게임 프로그램에서 처음 카드 순서와 섞는 알고리즘을 그대로 두고 난수 시드로 42를 쓰면 같은 순서로 카드를 나눠 줄 수 있습니다. 다른 프로그램에서는 42만으로 카드 순서를 알 수 없습니다. 모델의 `seed`도 실행 조건과 함께 기록해야 합니다.

**`seed`를 고정하고 재현성 확인하기.** `A-YES.json`을 준비하고 [사진 검토 실험](#prompt-order-reproduction)의 CPU 서버 실행 명령에 `--ubatch-size 64`를 추가하세요. 이 값은 물리적 마이크로배치 하나에 들어가는 토큰 수의 상한입니다. 한 번에 요청 하나만 처리합니다. 아래 코드를 `A-YES.json`과 같은 폴더에 `seed_probe.py`로 저장하세요. 스크립트는 자유롭게 텍스트를 생성하도록 JSON 스키마 제약을 제거한 뒤 같은 요청을 두 번 보냅니다.

```python
import json
from pathlib import Path
from urllib.request import Request, urlopen

body = json.loads(Path("A-YES.json").read_text(encoding="utf-8"))
del body["json_schema"]
body.update(seed=42, temperature=0.8, top_k=40, n_predict=16,
            cache_prompt=False, n_probs=10, post_sampling_probs=False)
for run in (1, 2):
    request = Request("http://127.0.0.1:8080/completion",
                      data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=120) as response:
        result = json.load(response)
    steps = result["completion_probabilities"]
    print(run, result["stop_type"], [step["id"] for step in steps])
    for step in steps:
        print(step["id"], [(t["id"], round(t["logprob"], 3))
                           for t in step["top_logprobs"]])
```

스크립트 폴더에서 `python3 seed_probe.py > run64.txt`를 실행하세요. 서버를 중지하고 `--ubatch-size 64`만 `--ubatch-size 128`로 바꾼 뒤 다시 시작하세요. `python3 seed_probe.py > run128.txt`를 실행하세요. 각 파일에서 두 번의 실행으로 얻은 토큰 ID 목록을 비교한 다음 두 파일의 첫 번째 실행 결과를 서로 비교하세요.

!!! misconception "흔한 오해"
    “`seed`가 같으면 서버가 달라도 반드시 같은 텍스트를 반환한다.”

    `seed`가 같아도 마이크로배치 크기, `llama.cpp` 빌드와 하드웨어에 따라 토큰 점수가 달라질 수 있습니다. ID 목록이 같다면 시험한 조건에서만 재현성을 확인한 것입니다. ID가 다르면 처음 달라진 위치에서 후보와 [로그 확률](#7_1)을 비교하세요. 한 목록이 다른 목록의 앞부분과 일치하고 먼저 끝났다면 길이와 종료 사유(`stop_type`)를 비교하세요.

---
