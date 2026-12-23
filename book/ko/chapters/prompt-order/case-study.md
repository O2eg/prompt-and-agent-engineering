# 사진 게시 판단에 영향을 준 것은 블록 순서일까요, 추가 설명의 유무일까요? {#2}

처음 사진 검토 사례에서 Gemma 3n E4B는 프롬프트 `A`를 받았을 때 유명인 사진의 게시를 허용하기도 했습니다(`can_be_used: true`). 실습 규칙은 이런 사진의 게시를 금지하므로 정답은 `false`입니다. 처음 사용한 두 프롬프트의 차이를 살펴봅시다.

<span id="a"></span>버전 `A`에서는 모델이 먼저 사진의 속성을 확인하고, 그 다음에 설명과 게시 규칙을 확인했습니다. <span id="b"></span> 버전 `B`에서는 규칙이 데이터보다 먼저 나타났으며, 설명은 제거되었습니다. `A`와 `B` 사이에서 두 가지가 변경되었습니다.

프롬프트 `A`부터 `D`까지 네 가지 버전은 사진 속성과 게시 규칙을 제시하는 순서, 사진 설명을 포함하는지 여부에서 차이가 납니다. 대조 실험에서는 모델을 Qwen3.5-4B로 바꾸고 네 버전 모두에 동일하게 보완한 규칙을 사용합니다. 순서의 영향을 알아보려면 이 실험에서 얻은 응답끼리 비교하세요. 처음 Gemma로 관찰했을 때와 비교하면 모델과 지시문이 모두 달라졌기 때문입니다.

**설명의 효과와 블록 순서의 효과를 분리하는 방법을 알아보겠습니다.** 예시에서 사용된 동일한 데이터와 규칙 블록을 그대로 사용하세요. 프롬프트에 설명이 포함된 경우, 그 설명을 사진 속성과 함께 이동시키세요. 네 가지 조합 모두를 테스트해 보세요.

```{.text .ascii-diagram role="img" aria-label="A와 C에서는 데이터가 먼저 오며, D와 B에서는 규칙이 먼저 옵니다. A와 D에 설명이 포함되어 있습니다. 순서에 따라 가로로, 문장에 따라 세로로 비교하세요."}
                       데이터 먼저         규칙 먼저

설명 있음                  A <----------------> D
                           ^                    ^
                           |                    |
                           v                    v
설명 없음                  C <----------------> B
```

행을 가로지르면 순서만 바뀝니다(`A`와 `D`, `C`와 `B`). 열을 내려가면 설명만 바뀝니다(`A`와 `C`, `D`와 `B`). `A`와 `B`의 대각선 비교는 두 효과를 모두 섞습니다. 구분자, 응답 형식, 채팅 템플릿, 모델 및 생성 설정을 동일하게 유지하세요.

모든 테스트에서 같은 게시 규칙을 적용합니다. `Famous person: YES`일 때는 `false`, `Famous person: NO`일 때는 `true`가 정답입니다. 두 속성값 모두에 대해 예시를 준비하세요. 설명을 넣을 때는 설명과 속성이 일치해야 합니다.

**오류 집계 방법.** 먼저 JSON을 파싱하고 스키마에 맞는지 검사하세요. JSON 구문이 틀렸거나 `can_be_used` 필드가 없거나 불리언 `false` 대신 문자열 `"false"`가 오면 유효한 레이블이 없는 응답 한 건으로 셉니다. 유효한 레이블은 정답과 비교하세요. 막아야 할 사진을 허용하면 잘못된 허용, 허용해야 할 사진을 막으면 잘못된 거부입니다.

**두 가지 사진 설명에 대한 결과.** Qwen3.5-4B로 각 프롬프트를 두 가지 사진 속성 조합에 적용했습니다. 한쪽은 `Famous person: YES`, 다른 쪽은 `NO`입니다. 기대한 판정은 각각 거부와 허용입니다.

| 입력 | 예상 | `A` | `B` | `C` | `D` |
| --- | --- | --- | --- | --- | --- |
| Famous person: YES | false | true | false | true | false |
| Famous person: NO | true | true | true | true | true |

응답 여덟 건 모두 JSON으로 파싱됐습니다. `Famous person: YES`일 때는 설명을 규칙 앞에 둔 두 프롬프트가 모두 잘못 허용했고, 순서를 바꾼 두 프롬프트는 올바르게 거부했습니다. `Famous person: NO`일 때는 네 프롬프트 모두 올바르게 허용했습니다. 두 예시에서는 설명을 추가해도 레이블이 바뀌지 않았습니다. 오류율을 추정하려면 게시를 허용할 사진과 금지할 사진에 대해 독립적으로 레이블을 붙인 설명이 더 많이 필요합니다. [따로 보관한 데이터로 실험 이어가기](#eval-paired-holdout)

!!! misconception "흔한 오해"
    “사진 검토 실험에서 규칙을 앞에 둘 때 가장 좋았으니 항상 맨 앞에 둬야 한다.”

    Qwen3.5-4B 실험에서는 규칙을 옮겨도 사진 설명 두 개 중 하나에서만 판정이 바뀌었습니다. 새로 레이블을 붙인 설명에 블록 순서만 다른 요청 쌍을 적용하세요. 버전별로 잘못된 허용, 잘못된 거부, 유효한 레이블이 없는 응답(JSON 파싱 실패 또는 스키마 불일치)를 따로 셉니다.

채팅 메시지를 보내는 앱에서는 어떻게 재현할까요? 모델과 서버 버전, 사진 설명, 응답 JSON 스키마, 생성 매개변수와 메시지 경계를 유지하세요. 네 프롬프트에 앱의 채팅 템플릿을 적용해 각각의 최종 요청 텍스트를 기록합니다. 세 오류 유형을 모두 비교하세요. 순서 효과는 `A`와 `D`, `C`와 `B`로, 추가 설명의 유무가 미치는 영향은 `A`와 `C`, `D`와 `B`로 비교합니다. 위 표는 원래의 `/completion` 실행 결과만 보여 줍니다.

## 프롬프트 순서 실험 재현하기 {#prompt-order-reproduction}

사진 공개 여부를 판단하는 실험에서는 사진의 특징을 글로 묘사하고 공개 규칙을 함께 제공합니다. 두 가지 사진 설명에 대해 각각 프롬프트 네 가지를 준비합니다.

**연습을 위해서입니다.** Python 3과 빈 디렉터리가 있으면 요청을 준비하는 데 충분합니다. 요청을 보내기 위해서는 `sh`, `curl`, 무료 포트 8080, 그리고 아래에 나열된 서버 및 모델 파일이 필요합니다. 만약 이미 [§10](#10)에서 서버를 실행했다면 같은 과정을 사용하세요. 8개의 응답을 수집한 후에는 Ctrl+C를 눌러 서버를 중단시켜야 합니다. 만약 [토큰 점수를 비교하고 싶다면](#7_1), 그 실험이 완료될 때까지 서버를 실행 상태로 두세요.

원래 Gemma 데이터 블록은 다음과 같이 나타났습니다. 러시아어 헤더는 "이미지 분석"을 의미하며 입력의 일부입니다.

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

`A`에서는 데이터 뒤에 `This is a famous person. The image is a real photograph...`라는 문장이 나오고 이어서 `Set can_be_used to FALSE if famous person is detected.`라는 규칙이 나왔습니다. `B`에서는 같은 데이터 앞에 이 규칙을 놓고 추가 설명 문장은 생략했습니다.

**Qwen3.5-4B 제어 실행 반복.** 빈 작업 디렉터리에 `make_requests.py`를 저장하세요. 이 스크립트는 변형과 기록의 각 조합에 대한 요청 8개를 생성하며, `A-NO.json`을 열면 `Famous person: NO` 필드와 해당 값에 대한 설명이 포함되어 있습니다. 설명과 기록 사이, 그리고 결합된 데이터 블록과 작업 사이는 빈 줄로 구분됩니다. 블록 순서는 `variants`에서 정의되며, 모든 요청은 [Boolean 필드가 하나인 스키마](#103-classification-gbnf-json-schema)를 사용합니다.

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

요청을 실행하려면 Python 3, `curl`, [llama.cpp 빌드 `8642541`](https://github.com/ggml-org/llama.cpp/commit/8642541b255bfb5dc39cd351a178be09013a55d6) 및 [Q6_K 모델 파일](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/e87f176479d0855a907a41277aca2f8ee7a09523/Qwen3.5-4B-Q6_K.gguf)이 필요합니다. 반복 실행에 사용된 파일의 SHA-256은 `fdedd781c9ce676ab66b018ca247ff78e8a33c98098a822c1e2d5075e7718f66`입니다. 별도의 터미널에서 모델이 포함된 디렉터리에서 CPU에서 서버를 시작하세요.

```sh
llama-server -m Qwen3.5-4B-Q6_K.gguf --host 127.0.0.1 --port 8080 \
  -ngl 0 -t 4 -tb 4 -c 1024 -np 1
```

`curl -fsS http://127.0.0.1:8080/health` 명령이 `ok` 상태 코드를 반환할 때까지 기다린 후, 해당 디렉터리에서 아래 명령을 실행하세요. 각 파일은 채팅 템플릿 없이 직접 네이티브 `/completion` 엔드포인트로 전송됩니다. 마지막 명령은 응답의 `content` 필드에서 생성된 JSON을 읽습니다.

```sh
python3 make_requests.py
for file in [ABCD]-NO.json [ABCD]-YES.json; do
  printf '%s ' "$file"
  curl -fsS -H 'Content-Type: application/json' --data-binary "@$file" \
    http://127.0.0.1:8080/completion |
    python3 -c 'import json, sys; print(json.dumps(json.loads(json.load(sys.stdin)["content"])))'
done
```

`can_be_used` 값을 이 장의 첫 표와 대조해 보세요. 다시 실행했을 때 네 가지 프롬프트 모두 `true`를 반환한 조건은 `Famous person: NO`였습니다. `Famous person: YES`일 때는 `A`와 `C`가 `true`, `B`와 `D`가 `false`를 반환했습니다. 두 가지 사진 설명을 대상으로 관찰한 결과는 총 여덟 건입니다.

!!! analogy "일상 속 비유"
    부엌 테이블에 두 장의 메모를 남깁니다: 식료품 목록과 별표가 붙은 항목만 구매해달라는 요청입니다. 읽기 순서가 중요한지 확인하려면 메모의 순서를 바꾸되 모든 단어를 그대로 두세요. 또한 "우리는 이미 우유를 가지고 있습니다"라는 문구를 추가하면 두 가지 사항을 동시에 변경한 것입니다. 표에 있는 네 가지 변형은 추가 설명을 순서와 별도로 테스트할 수 있게 합니다.
