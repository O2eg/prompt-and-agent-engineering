<details markdown="1" open>
<summary>모델 선택</summary>

- [Artificial Analysis · Models][artificial-analysis-models] - 모델의 품질, 가격, 속도를 비교해 직접 테스트할 후보를 추립니다.
- [Text Arena][text-arena] - 이름을 가린 두 모델의 답변 중 사람들이 어느 쪽을 선호하는지 살펴봅니다. 투표 수와 불확실성 구간도 확인하세요.
- [Stanford HELM Capabilities][stanford-helm-capabilities] - 시나리오별 점수를 비교하고 개별 프롬프트를 살펴보며 모델이 왜 그 점수를 받았는지 확인합니다.
- [LiveBench][livebench] - 버그 수정이나 연구 보고서 작성 같은 과제의 결과물을 비교합니다. 점수를 비교할 때는 벤치마크 버전을 맞추세요.
- [Epoch Capabilities Index][epoch-capabilities-index] - 여러 벤치마크로 모델의 역량이 어떻게 달라지는지 추적하고 점수가 비슷한 모델 간의 차이가 얼마나 불확실한지 살펴봅니다.
- [Vals Index][vals-index] - 전문 분야 과제의 정확도, 비용, 소요 시간을 비교한 뒤 지수를 구성하는 개별 벤치마크를 살펴봅니다.

</details>

<details markdown="1" open>
<summary>코딩과 저장소 작업</summary>

- [Artificial Analysis · Coding Agents][artificial-analysis-coding-agents] - 같은 모델을 서로 다른 코딩 에이전트 하네스에서 실행했을 때의 성능과 작업당 비용을 비교합니다.
- [SWE-bench][swe-bench] - 실제 저장소 이슈를 해결한 비율을 보여 줍니다. 같은 에이전트 환경에서 모델을 비교하려면 Bash Only를 선택하세요.
- [SWE-Bench Pro V2][swe-bench-pro] - 평가 절차를 고정하고 새로 구성한 공개 저장소 과제 모음으로 결과를 비교합니다.
- [SWE-bench-Live][swe-bench-live] - GitHub에서 수집한 과제의 수정 내용을 살펴봅니다. 각 에이전트가 데이터의 어느 부분으로 평가받았는지 확인하세요.
- [Terminal-Bench][terminal-bench] - 검증된 터미널 작업에서 모델과 에이전트 조합별로 완료율과 비용 등을 비교합니다.
- [LiveCodeBench][livecodebench] - 프로그래밍 문제의 첫 시도 성공률을 난이도별로 비교합니다.
- [Aider Polyglot][aider-polyglot] - 파이썬, Go, Rust 등 여섯 언어로 된 연습 문제에서 모델이 Aider를 통해 코드를 어떻게 수정하는지 살펴봅니다.
- [WebDev Arena][webdev-arena] - 생성된 웹 인터페이스 두 개 중 사용자가 어느 쪽을 선호하는지 확인합니다.

</details>

<details markdown="1" open>
<summary>에이전트와 도구</summary>

- [Berkeley Function Calling Leaderboard][berkeley-function-calling-leaderboard] - 모델이 적절한 함수를 올바른 인수로 호출하는지 확인합니다. 단일 턴과 다중 턴 점수를 나누어 살펴보세요.
- [MCP Atlas][mcp-atlas] - 모델이 MCP 서버에서 제공하는 도구를 어떻게 선택하고 조합해 작업을 마치는지 살펴봅니다.
- [τ-bench][tau-bench] - 고객 지원 에이전트가 고객의 요청을 명확히 파악하고 적절한 API를 사용하며 서비스 정책을 지키는지 확인합니다.
- [OSWorld][osworld] - 데스크톱과 응용 프로그램을 조작해 과제를 수행하는 에이전트를 비교합니다.
- [WebArena][webarena] - 쇼핑 절차처럼 웹사이트에서 재현할 수 있는 과제로 브라우저 에이전트를 비교합니다.
- [METR · Time Horizons][metr-time-horizons] - 에이전트의 예상 성공률이 50% 또는 80%인 작업의 길이를 비교합니다. 길이는 사람이 작업하는 데 걸리는 시간으로 측정합니다.

</details>

<details markdown="1" open>
<summary>지시문, 문맥, 문서 검색</summary>

- [MultiChallenge][multichallenge] - 사용자가 대화 도중 세부 사항을 추가해도 모델이 앞서 받은 지시를 지키는지 확인합니다.
- [JSONSchemaBench][jsonschemabench] - 제약 디코딩 없이 모델 스스로 스키마에 맞는 JSON을 얼마나 잘 생성하는지 비교합니다.
- [LongBench v2][longbench-v2] - 긴 문서에 관한 질문에 답하거나 여러 출처의 근거를 종합하는 능력을 비교합니다.
- [MTEB · Embedding Leaderboard][mteb-embedding-leaderboard] - 지식 베이스 검색에 쓸 임베딩 모델을 고릅니다. 사용할 언어와 검색 과제부터 살펴보세요.
- [FACTS Grounding][facts-grounding] - 모델이 작성한 긴 답변의 주장을 제공된 문서가 얼마나 뒷받침하는지 살펴봅니다.
- [AA-Omniscience][aa-omniscience] - 지식을 묻는 질문에 모델이 맞게 답한 경우 모른다고 인정한 경우 틀리게 답한 경우를 비교합니다.
- [DeepResearch Bench][deepresearch-bench] - 연구 보고서의 품질과 결론을 뒷받침하는 인용의 정확성을 비교합니다.

</details>

<details markdown="1" open>
<summary>러시아어 작업용 모델</summary>

- [MERA Text][mera-text] - 러시아어 과제에서 모델을 비교합니다. 추론 능력과 현지 문화에 대한 이해도를 나누어 보여 줍니다.
- [LLM Arena RU][llm-arena-ru] - 러시아어 답변 블라인드 평가에서 투표자가 선호한 답변과 각 모델의 득표수를 확인합니다.
- [MERA Code][mera-code] - 코드 변경에 대한 코드 생성, 단위 테스트, 러시아어 리뷰 의견을 비교합니다.

</details>

<details markdown="1" open>
<summary>비용, 속도, 사용량</summary>

- [Artificial Analysis · API Providers][artificial-analysis-api-providers] - 여러 제공업체가 같은 모델을 서비스할 수 있습니다. 가격과 답변이 시작되기까지 걸리는 시간을 비교합니다.
- [MLPerf Inference · Datacenter][mlperf-inference-datacenter] - 지정된 작업 부하에서 서버 처리량과 지연 시간을 비교합니다. 모델과 테스트 시나리오를 맞추세요.
- [OpenRouter Rankings][openrouter-rankings] - OpenRouter에서 처리한 토큰 수로 모델의 인기를 살펴봅니다. 이 순위는 해당 플랫폼에서의 사용량을 나타냅니다.

</details>

<details markdown="1" open>
<summary>SQL, 비전 및 기타 과제</summary>

- [BIRD · Text-to-SQL][bird-text-to-sql] - 자연어 요청을 SQL로 변환하는 시스템을 비교합니다. 실행 정확도는 쿼리 결과를 기준으로 평가합니다.
- [Spider 2.0][spider-2-0] - 규모가 큰 스키마를 탐색하고 특정 SQL 방언을 써야 하는 분석 작업을 에이전트가 어떻게 처리하는지 살펴봅니다.
- [Vision Arena][vision-arena] - 이미지에 관한 질문에 모델이 내놓은 답변을 사용자가 얼마나 선호하는지 비교합니다.
- [ARC Prize][arc-prize] - 시스템이 패턴을 추론하고 낯선 과제에 적응하는 방식을 살펴봅니다. 결과를 비교할 때는 같은 ARC-AGI 버전을 선택하세요.
- [Hugging Face · Find a Leaderboard][hugging-face-find-a-leaderboard] - Hugging Face 커뮤니티 디렉터리에서 언어, 코드, 비전, 오디오 분야의 더 세분화된 순위를 찾아보세요.

</details>
