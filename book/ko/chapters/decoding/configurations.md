# 10. 권장 시작 구성 {#10}

**§10.3 및 §10.4에 대해서는**, `curl`이라는 도구와, GGUF 모델을 실행하는 [로컬 서버](#prompt-order-reproduction)가 필요합니다.

1. 첫 번째 터미널에서, 모델이 저장된 폴더에서 `llama-server`를 실행하세요. 이 프로그램을 계속 실행해두세요. 만약 이 터미널에서 서버로부터 메시지가 나오고, 명령어 입력용 프롬프트가 없다면 그게 바로 올바른 상태입니다.
2. 두 번째 터미널에서 `curl -fsS http://127.0.0.1:8080/health` 명령을 실행하세요. 모델이 여전히 로드 중인 경우 나중에 다시 확인해 주세요. 상태가 `ok`가 되기를 기다리세요.
3. 두 번째 터미널에서, 빈 작업 디렉터리로 이동하세요. §10.3 또는 §10.4에 있는 요청 내용을 `request.json`이라는 파일로 저장하세요. 그 디렉터리에서 [§10.4의 명령어](#104-json-gbnf)를 실행하세요. 두 번째 실험을 위해서는 해당 파일의 내용을 다시 입력하고 명령어를 다시 실행하세요.

두 실험 모두에서, 네이티브 `POST /completion` 엔드포인트가 사용되었습니다. 이 장의 다른 부분은 설정을 구성하는 데 사용됩니다. 따라서 여러분도 해당 설정에 `prompt`을 추가해야 합니다. 자신의 모델을 통해 결과의 품질을 직접 테스트해 보세요.

## 10.1 일반 대화 {#101-chat-general}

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

일반 대화와 이름이나 숫자를 그대로 보존해야 하는 요청을 모두 테스트하세요.

---

## 10.2 문법 없이 분류 및 추출 {#102-classification-extraction-grammar}

```json
{
  "temperature": 0.0,
  "top_k": 1
}
```

`temperature = 0`이고 `top_k = 1`일 때, 디코더는 남아 있는 후보 중에서 가장 높은 점수를 가진 토큰을 선택합니다. 분류 과정에서는 얻어진 레이블이 허용된 레이블 목록에 포함되는지, 그리고 그 레이블이 이 예시에 적용될 수 있는지 확인해야 합니다.

---

## 10.3 GBNF 또는 JSON 스키마를 사용한 분류 {#103-classification-gbnf-json-schema}

이 예시에서는 모델이 사진의 게시가 허용되는지 그 사진의 설명을 바탕으로 판단합니다. 스키마는 단 하나의 논리적 필드만을 정의합니다: `can_be_used`. 아래와 같은 요청을 llama.cpp 서버의 `POST /completion` 엔드포인트로 전송하세요. 요청의 내용 유형은 `application/json`이어야 하며, 스키마는 `json_schema` 필드에 포함되어 있습니다. 서버가 반환하는 응답의 `content` 필드에는 생성된 텍스트가 포함됩니다.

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

설명에 `Famous person: YES`가 있으면 `false`가 `can_be_used`의 예상값입니다. 프롬프트 끝에서 `Famous person: YES`만 `Famous person: NO`로 바꾸세요. 규칙은 그대로 두고 이번에는 필드 값이 `true`인지 확인합니다. JSON 스키마는 두 값 모두 허용합니다.

---

## 10.4 GBNF로 JSON 형식 지정하기 {#104-json-gbnf}

모델에 응답을 JSON 형식으로 전송하려면, GBNF 문법은 `code`라는 단 하나의 필드만 허용합니다. 이 필드의 값은 `red` 또는 `blue` 중 하나입니다. 원하는 색상을 선택하는 것은 프롬프트에 포함된 지시에 따라 결정됩니다. JSON 형식으로 데이터를 전송할 때 문법 문자열 내의 백슬래시 기호들은 다시 이스케이프 처리되어야 합니다.

```json
{
  "prompt": "Return a JSON object with code equal to blue.",
  "temperature": 0,
  "top_k": 1,
  "n_predict": 32,
  "grammar": "root ::= \"{\\\"code\\\":\\\"\" (\"red\" | \"blue\") \"\\\"}\""
}
```

요청 내용을 `request.json` 파일에 저장해 주세요. 그런 다음 다음 명령을 실행하세요: `curl -sS -H 'Content-Type: application/json' --data-binary @request.json http://127.0.0.1:8080/completion`

**왜 출력 결과에 반대 방향의 수직 바가 표시되는가요?** 서버는 JSON 객체를 반환하며, 모델이 생성한 텍스트는 문자열로 `content` 필드에 전달됩니다. 따라서 서버의 응답에서는 `"content":"{\"code\":\"blue\"}"`와 같은 형태의 내용을 볼 수 있습니다. 문자열 주변의 따옴표는 중괄호로 둘러싸여 있습니다.

서버의 응답을 JSON 형태로 해석하고, `content` 필드의 값을 읽습니다. 예상되는 값은 문자열 `{"code":"blue"}`입니다. 이 문자열 자체도 JSON 형태로 해석하여, `code` 필드의 값과 `blue`를 비교합니다. 생성 과정에서 제한이 발생하여 실패한다면 첫 번째 해석이 성공할 수 있지만, 두 번째 해석에서는 불완전한 객체가 발견될 수 있습니다. [네이티브 API llama-server](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/tools/server/README.md)

---

## 10.5 창작 글쓰기와 이야기 만들기 {#105-storytelling}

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

> `top_k = 0`으로 top-K 필터를 끄면 [top_p](#23-top-p-nucleus-sampling){.term-link}와 [min_p](#24-min-p){.term-link}가 확률 분포에 따라 후보를 걸러 냅니다.
>
> 이 모드에서는 창의적인 텍스트를 작성하기 위한 다양한 단어들이 제공됩니다. `repeat_penalty = 1.15`라는 처벌은 지난 256개의 토큰을 고려하여 적용됩니다. `repeat_last_n` 매개변수는 처벌의 깊이를 결정합니다. 문맥 창의 크기는 변경되지 않습니다.

---

## 10.6 코드 생성 {#106-code-generation}

```json
{
  "temperature": 0.2,
  "top_k": 40,
  "top_p": 0.9,
  "min_p": 0.05,
  "repeat_penalty": 1.0
}
```

한 작업에 대해 여러 가지 코드 변형을 비교하고자 한다면 같은 프롬프트를 사용해 각 코드 변형을 생성합니다. 그런 다음 각 코드 변형에 대해 동일한 테스트를 실행해야 합니다.

---

## 10.7 Mirostat를 대안으로 {#107-mirostat}

```json
{
  "mirostat": 2,
  "temperature": 0.8,
  "mirostat_tau": 5,
  "mirostat_eta": 0.1
}
```

`tau = 5`일 때 목표 평균 정보량은 선택한 토큰 하나당 약 5비트입니다. 이 구현에서는 온도를 적용한 뒤 별도의 Mirostat 경로를 따릅니다. [Mirostat의 작동 원리](#72-mirostat)

---
