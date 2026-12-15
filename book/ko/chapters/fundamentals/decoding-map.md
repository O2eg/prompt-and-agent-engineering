# 디코딩 매개변수 한눈에 보기 {#vi-params}

처음 읽는다면 [디코딩의 작동 원리](#llamacpp)부터 살펴보세요. 필터가 어떻게 작동하는지 익힌 뒤 이 페이지에서 필요한 용어를 찾거나 [llama.cpp가 매개변수를 적용하는 순서](#12-sampler-chain)를 확인할 수 있습니다.

**매개변수를 용도별로 찾기.** 아래 항목은 용도별로 묶었습니다. 나열된 순서와 실제 실행 순서는 다를 수 있습니다. 로짓 편향(`logit_bias`)은 지정한 토큰 ID의 로짓에 일정한 값을 더합니다. DRY는 반복된 토큰열의 길이에 따라 페널티를 부과합니다. 문법을 설정하면 다음에 올 수 없는 토큰을 제외하고, 탐욕적 디코딩은 남은 후보 중 점수가 가장 높은 토큰을 고릅니다.

!!! map-legend ""
    - **로짓 변환**{.logit-mod}
    - **구조적 제약**{.struct}
    - **분포**{.dist}
    - **후보 필터링**{.filter}
    - **반복 페널티**{.penalty}
    - **제어**{.ctrl}

!!! decoding-stage "원시 점수"
    - [`logits` 로짓 (점수 벡터)](#logits){.logit-mod}

!!! decoding-stage "편향과 페널티"
    - [`mod` 로짓 편향](#71-logit-bias){.logit-mod}
    - [`pen` 반복 페널티](#51-repeat-penalty){.penalty}
    - [`pen` 출현 페널티](#53-presence-penalty){.penalty}
    - [`pen` 빈도 페널티](#54-frequency-penalty){.penalty}

!!! decoding-stage "유효성 검사"
    - [`gram` GBNF 문법](#4-grammar-gbnf){.struct}
    - [`gram` JSON 스키마](#42-json-schema){.struct}

!!! decoding-stage "확률"
    - [`prob` 소프트맥스 (로짓 → P)](#softmax){.dist}

!!! decoding-stage "기본 경로에서 페널티 적용 후 거치는 단계"
    - [`pen` DRY](#73-dry-dont-repeat-yourself){.penalty}
    - [`filt` Top-N-Sigma](#top-n-sigma){.filter}
    - [`filt` Top-K](#22-top-k){.filter}
    - [`filt` 전형성 샘플링](#25-typical-sampling-locally-typical-sampling){.filter}
    - [`filt` Top-P](#23-top-p-nucleus-sampling){.filter}
    - [`filt` Min-P](#24-min-p){.filter}
    - [`filt` XTC](#27-xtc-exclude-top-choices){.filter}
    - [`dist` 온도](#21-temperature){.dist}

!!! decoding-stage "토큰 선택"
    - [`ctrl` 탐욕적(argmax)](#greedy){.ctrl}
    - [`ctrl` 시드](#seed){.ctrl}
    - [`alt` Mirostat (대체 분기)](#72-mirostat){.ctrl}

!!! decoding-stage "종료"
    - [`stop` EOS 토큰](#5-bos-eos-pad-tokens){.ctrl}
    - [`stop` 종료 시퀀스](#-_1){.ctrl}
    - [`stop` max_tokens / n_predict](#36-token-limit-rate-limit){.ctrl}

문법 검사는 선택한 토큰이 허용되는지 확인합니다. 허용되지 않으면 문법에 맞는 후보 중에서 다시 뽑습니다. 확률이 필요한 단계에서는 소프트맥스를 적용합니다. [적용 순서에 따라 결과가 달라지는 예시](#12-sampler-chain)

### 매개변수를 함께 쓰면 어떻게 될까요? {#decoding-interactions}

행과 열에서 매개변수를 하나씩 골라 두 설정이 만나는 칸을 보세요. 초록색은 구조적 제약을 함께 쓸 수 있는 경우, 빨간색은 적용 순서나 필터가 겹치는 효과에 주의할 경우입니다. 표에는 공통 샘플러의 기본 경로와 별도의 Mirostat 경로가 나옵니다. [Mirostat v2](#mirostat-v1-vs-v2)에서는 온도를 먼저 적용하고 정보량 임곗값으로 후보를 거릅니다. 토큰을 하나 고를 때마다 임곗값을 갱신합니다.

|  | [온도](#21-temperature){.term-link} | [Top-K](#22-top-k){.term-link} | [Top-P](#23-top-p-nucleus-sampling){.term-link} | [Min-P](#24-min-p){.term-link} | [문법](#4-grammar-gbnf){.term-link} | [반복 페널티](#51-repeat-penalty){.term-link} | [Mirostat](#72-mirostat){.term-link} |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **[온도](#21-temperature){.term-link}** | - {.rel-cell-neutral} | T > 0이면 순위 유지 {.rel-cell-neutral} | 적용 순서에 주의 {.rel-cell-conflict} | 적용 순서에 주의 {.rel-cell-conflict} | T = 0도 가능 {.rel-cell-synergy} | 페널티로 점수 변경 {.rel-cell-neutral} | 온도 먼저 적용 {.rel-cell-neutral} |
| **[Top-K](#22-top-k){.term-link}** | T > 0이면 순위 유지 {.rel-cell-neutral} | - {.rel-cell-neutral} | 두 기준을 차례로 적용 {.rel-cell-conflict} | 두 기준을 차례로 적용 {.rel-cell-conflict} | k = 1도 가능 {.rel-cell-synergy} | 1위 후보가 바뀔 수 있음 {.rel-cell-neutral} | Top-K 생략 {.rel-cell-neutral} |
| **[Top-P](#23-top-p-nucleus-sampling){.term-link}** | 적용 순서에 주의 {.rel-cell-conflict} | 두 기준을 차례로 적용 {.rel-cell-conflict} | - {.rel-cell-neutral} | 두 기준을 차례로 적용 {.rel-cell-conflict} | 호환 가능 {.rel-cell-synergy} | 확률 질량 변화 {.rel-cell-neutral} | Top-P 생략 {.rel-cell-neutral} |
| **[Min-P](#24-min-p){.term-link}** | 적용 순서에 주의 {.rel-cell-conflict} | 두 기준을 차례로 적용 {.rel-cell-conflict} | 두 기준을 차례로 적용 {.rel-cell-conflict} | - {.rel-cell-neutral} | 호환 가능 {.rel-cell-synergy} | 기준값 변화 {.rel-cell-neutral} | Min-P 생략 {.rel-cell-neutral} |
| **[문법](#4-grammar-gbnf){.term-link}** | T = 0도 가능 {.rel-cell-synergy} | k = 1도 가능 {.rel-cell-synergy} | 호환 가능 {.rel-cell-synergy} | 호환 가능 {.rel-cell-synergy} | - {.rel-cell-neutral} | 허용된 후보 중 선택 {.rel-cell-neutral} | 호환 가능 {.rel-cell-synergy} |
| **[반복 페널티](#51-repeat-penalty){.term-link}** | 페널티로 점수 변경 {.rel-cell-neutral} | 1위 후보가 바뀔 수 있음 {.rel-cell-neutral} | 확률 질량 변화 {.rel-cell-neutral} | 기준값 변화 {.rel-cell-neutral} | 허용된 후보 중 선택 {.rel-cell-neutral} | - {.rel-cell-neutral} | 페널티 생략 {.rel-cell-neutral} |
| **[Mirostat](#72-mirostat){.term-link}** | 온도 먼저 적용 {.rel-cell-neutral} | Top-K 생략 {.rel-cell-neutral} | Top-P 생략 {.rel-cell-neutral} | Min-P 생략 {.rel-cell-neutral} | 호환 가능 {.rel-cell-synergy} | 페널티 생략 {.rel-cell-neutral} | - {.rel-cell-neutral} |

예를 들어 Top-K 이전에 반복에 대한 처벌이 적용된다면 토큰의 순서가 점수에 따라 변할 수 있습니다. 이는 k = 1인 경우에도 선택에 영향을 줄 수 있습니다. 구조가 문법 규칙에 의해 제한된다면 탐색적인 디코딩 방식은 허용되는 연속적인 값을 선택할 것입니다. [GBNF를 이용한 예시](#11-temperature00-top_k1-grammar)

---
