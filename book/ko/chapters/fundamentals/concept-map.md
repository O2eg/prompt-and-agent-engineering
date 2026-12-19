# 부록. 개념 지도 {#vi}

궁금한 용어나 해 보고 싶은 작업을 고르면 해당 절로 이동합니다.

!!! map-legend ""
    - **아키텍처**{.cat-arch}
    - **학습**{.cat-train}
    - **프롬프트 엔지니어링**{.cat-prompt}
    - **생성**{.cat-gen}
    - **품질과 안전**{.cat-quality}
    - **RAG 및 데이터**{.cat-rag}
    - **최신 모델 기능**{.cat-modern}
    - **서비스 운영과 평가**{.cat-prod}

!!! concept-group cat-arch "모델 아키텍처"
    - [1. 트랜스포머](#1-transformer)
    - [2. 토큰/서브워드](#2-token-subword)
    - [3. 토크나이저](#3-tokenizer-tokenization)
    - [4. BPE](#4-bpe-byte-pair-encoding)
    - [5. BOS / EOS / PAD](#5-bos-eos-pad-tokens)
    - [6. 임베딩](#6-embedding)
    - [7. 위치 인코딩](#7-positional-encoding)
    - [8. 어텐션](#8-attention-self-attention)
    - [9. 멀티헤드 어텐션](#9-multi-head-attention)
    - [10. KV 캐시](#10-kv-cache)
    - [11. 문맥 창](#11-context-window)
    - [12. 펄플렉서티](#12-perplexity)
    - [로짓과 소프트맥스](#logits)

!!! concept-group cat-gen "생성 및 추론"
    - [13. 추론](#13-inference)
    - [14. 프리필 / 디코드](#14-prefill-decode-phases)
    - [15. 지연 시간 / TTFT](#15-latency-ttft-time-to-first-token)
    - [16. 처리량](#16-throughput-tokenssec)
    - [17. 배치 / 연속 배치](#17-batch-size-continuous-batching)
    - [18. 추측 디코딩](#18-speculative-decoding)
    - [19. 빔 탐색](#19-beam-search)
    - [20. 토큰 확률](#20-token-probability-log-probability)
    - [샘플링](#sampling)

!!! concept-group cat-train "학습 및 적응"
    - [사전 학습 및 손실 함수](#pretraining-next-token)
    - [21. 지시 미세 조정](#21-instruction-tuning-instruction-following)
    - [22. RLHF / DPO / PPO](#22-rlhf-dpo-ppo)
    - [23. 미세 조정 / LoRA](#23-fine-tuning-lora-qlora)
    - [24. 양자화](#24-quantization-gguf-gptq-awq-exl2)
    - [25. 지식 증류](#25-distillation)
    - [26. MoE](#26-mixture-of-experts-moe)
    - [27. 치명적 망각](#27-catastrophic-forgetting)
    - [28. 과적합 / 과소적합](#28-overfitting-underfitting)
    - [29. 벤치마크](#29-benchmark-mmlu-humaneval-gsm8k)
    - [29a. 학습 데이터](#29a-training-data)

!!! concept-group cat-prompt "프롬프트 엔지니어링 실습"
    - [작업 정의 및 인수 기준](#task-acceptance)
    - [메시지 역할 및 신뢰 경계](#messages-trust)
    - [30. 프롬프트 템플릿](#30-prompt-template-chat-template)
    - [31. 시스템 프롬프트](#31-system-prompt)
    - [32. 퓨샷/제로샷](#32-few-shot-zero-shot-one-shot)
    - [33. 문맥 내 학습](#33-in-context-learning-icl)
    - [34. 사고 과정](#34-chain-of-thought-cot)
    - [34a. 프롬프팅 기법](#34a-advanced-prompting)
    - [35. 멀티턴](#35-multi-turn-single-turn)
    - [35a. 대화 문맥 관리](#35a-context-management)
    - [36. 토큰/속도 제한](#36-token-limit-rate-limit)
    - [37. 프롬프트 캐싱](#37-prompt-caching)

!!! concept-group cat-quality "품질과 안전"
    - [38. 환각](#38-hallucination)
    - [39. 근거 연결](#39-grounding)
    - [42. 구조화된 출력](#42-structured-output)
    - [멱등성이 있는 도구 호출](#tool-idempotency)
    - [43. 도구 사용](#43-tool-use-function-calling)
    - [44. 에이전트 워크플로](#44-agentic-workflow)
    - [45. 스캐폴드와 오케스트레이션](#45-scaffold-orchestration)
    - [46. 정렬](#46-alignment)
    - [47. 가드레일](#47-guardrails)
    - [48. 안전 필터](#48-safety-filter-content-moderation)
    - [49. 프롬프트 주입](#49-prompt-injection)
    - [50. 탈옥](#50-jailbreak)
    - [50a. 개인정보 보호 및 데이터 유출](#50a-data-privacy)

!!! concept-group cat-rag "RAG와 데이터"
    - [RAG 답변 진단 및 인용문 확인](#rag-evidence)
    - [40. RAG](#40-rag-retrieval-augmented-generation)
    - [41. 청킹](#41-chunking)
    - [41a. 검색을 위한 임베딩](#41a-embedding-models-vector-db)
    - [41b. 재순위화와 하이브리드 검색](#41b-reranking)
    - [문서 버전 및 접근 권한](#rag-document-lifecycle)
    - [문맥 창](#11-context-window)
    - [54. 긴 입력의 중간에 있는 정보를 놓치는 현상](#54-lost-in-middle)

!!! concept-group cat-modern "최신 모델의 기능"
    - [51. 추론 모델](#51-reasoning-models)
    - [52. 멀티모달 모델](#52-multimodal)
    - [60. MCP](#60-mcp)

!!! concept-group cat-prod "서비스 운영과 평가"
    - [평가 자체 점검](#eval-verifier-quality)
    - [프롬프트 쌍 비교](#eval-paired-holdout)
    - [확률 보정과 사람의 검토](#calibration-abstention)
    - [관측 가능성과 추적](#observability-trace)
    - [53. 평가](#53-evals)
    - [55. 프롬프트 체인](#55-prompt-chaining)
    - [56. 토큰 경제학](#56-token-economics)
    - [57. 모델 선택](#57-model-selection)
    - [58. 프롬프트 버전 관리](#58-prompt-versioning)
    - [59. 오류 처리](#59-error-handling)
    - [섀도 배포, 카나리 배포, 롤백](#production-rollout)

!!! concept-group cat-prod topic-catalog "에이전트를 활용한 소프트웨어 개발"
    <button class="topic-toggle-all" type="button" data-collapse="모두 접기" hidden>모두 펼치기</button>

    !!! topic-column ""
        !!! topic-category "작업 정의와 계획"
            - [모델과 도구, 에이전트 루프](#agent-loop)
            - [에이전트에게 맡길 작업에 맞는 접근법 고르기](#agent-methods)
            - [명세 주도 개발](#agent-spec)
            - [코드를 수정하기 전에 계획부터 요청해야 하는 경우](#agent-research-plan)
            - [구현에 앞서 문제 정의 검토하기](#agent-spec-challenge)
            - [엔지니어가 설계안을 고수할 때와 재검토할 때](#agent-design-decision)
            - [구체적으로 지시할 때와 대안을 요청할 때](#agent-design-brief)
            - [특정 구현 방식을 고집하면 설계에 어떤 문제가 생길까요?](#agent-design-pressure)
            - [에이전트의 반론을 검증하고 결정의 근거 설명하기](#agent-design-evidence)
            - [어떤 판단을 에이전트에게 맡겨도 될까요?](#agent-delegation-scope)

        !!! topic-category "유지해야 할 역량과 연습 방법"
            - [AI 시대에도 꾸준히 연습해야 할 엔지니어링 역량](#agent-core-skills)
            - [기억할 지식, 찾아볼 정보, 직접 연습할 기술 구분하기](#agent-skill-priorities)
            - [다음 작업에서 연습할 기술 고르기](#agent-skill-practice)
            - [합리적인 위임과 자립심 저하를 구분하는 방법](#agent-independence)

        !!! topic-category "저장소와 AGENTS.md, 스킬"
            - [에이전트가 작업할 수 있도록 저장소 준비하기](#agent-harness)
            - [AGENTS.md를 둘 위치와 포함할 규칙](#agent-repo-instructions)
            - [프로젝트 구조와 에이전트의 작업 산출물](#agent-project-records)
            - [에이전트 스킬이 필요한 경우와 SKILL.md에 적을 내용](#agent-skills)
            - [에이전트 스킬을 갱신하기 전에 확인할 사항](#agent-skill-provenance)

        !!! topic-category "프로젝트 문서"
            - [에이전트와 작업할 때 프로젝트 문서를 최신 상태로 유지하는 방법](#agent-docs)
            - [명세서와 사용 설명서, 아키텍처 문서를 갱신할 시점](#agent-docs-timing)
            - [문서 관리를 위해 AGENTS.md, 에이전트 스킬, CI에 역할 나누기](#agent-docs-rules)
            - [오래됐거나 서로 모순되는 마크다운 문서 찾기](#agent-docs-audit)

        !!! topic-category "좋은 구현을 프로젝트 규칙으로 정리하기"
            - [에이전트와 함께 기존 프로젝트에서 개발 규칙 도출하기](#agent-reusable-rules)
            - [새 코드의 본보기가 될 구현을 에이전트에게 찾아 달라고 요청하기](#agent-rule-examples)
            - [프로젝트의 공통 규칙과 과거의 예외 구분하기](#agent-rule-exceptions)
            - [코드 예시를 프로젝트 규칙과 스킬, 검사로 바꾸기](#agent-rule-adoption)

        !!! topic-category "하네스와 자동화, 비용"
            - [명령줄 프로그램 검사 자동화하기](#agent-script-workshop)
            - [에이전트의 임시 스크립트로 프로젝트 하네스 구축하기](#agent-harness-growth)
            - [API 하네스와 UI 하네스를 비롯한 시스템 테스트 방법](#agent-harness-interfaces)
            - [하네스로 절약한 토큰 수 측정하기](#agent-harness-cost)
            - [프로젝트 규칙이나 에이전트 스킬을 바꾼 효과 측정하기](#agent-workflow-eval)
            - [작업 배정부터 인수까지 팀이 들인 시간 측정하기](#agent-team-effort)

        !!! topic-category "개발 속도와 CI, 테스트 환경"
            - [코드 수정부터 스테이징 서버에서의 테스트까지 개발 주기 단축하기](#agent-feedback-cycle)
            - [코드 변경부터 테스트 결과 확인까지 걸리는 시간 측정하기](#agent-cycle-timing)
            - [변경된 구성 요소에 맞춰 테스트 선별하기](#agent-affected-tests)
            - [컨테이너 이미지를 다시 빌드하고 의존성을 다시 내려받는 이유](#agent-cycle-cache)
            - [로컬과 CI, 스테이징 환경에서 시스템 테스트하기](#agent-test-environments)
            - [테스트할 변경 사항을 가상 머신에 배포하기](#agent-stage-delivery)
            - [프로젝트 하네스로 검사 시간 단축하기](#agent-cycle-harness)

        !!! topic-category "토큰과 문맥, 대화 압축"
            - [에이전트가 토큰과 문맥 공간을 사용하는 방식](#agent-context)
            - [대화 내용을 압축할 때와 새 대화를 시작할 때](#agent-compact)
            - [대화 압축 전에 저장할 정보와 압축 후 확인할 사항](#agent-compact-check)

        !!! topic-category "도구와 권한, 장애 대응"
            - [에이전트에게 허용할 작업 정하기](#agent-action-permissions)
            - [외부 서비스가 호출자의 신원을 확인하는 방식](#agent-tool-identity)
            - [실습. 에이전트의 주문 조회 도구 두 가지 비교하기](#agent-tool-evals)
            - [연결이 끊긴 뒤 작업 결과 확인하기](#agent-recovery)

        !!! topic-category "협업과 인수인계"
            - [여러 에이전트가 동시에 수정할 때 시스템을 파악하기 어려운 이유](#agent-review-capacity)
            - [하위 에이전트에게 조사할 질문 하나를 맡기기](#agent-delegate-research)
            - [에이전트를 사용할 수 없을 때 작업을 이어 가는 방법](#agent-execution)
            - [에이전트 세션마다 마크다운 작업 기록 남기기](#agent-work-journal)
            - [이전 세션의 기록을 바탕으로 작업 재개하기](#agent-resume-journal)
            - [에이전트나 대화 기록 없이 혼자서 작업 이어 가기](#agent-human-handoff)

        !!! topic-category "모델과 에이전트 클라이언트 교체"
            - [특정 모델이나 에이전트 클라이언트에 대한 의존 줄이기](#agent-portability)
            - [에이전트 클라이언트의 설정을 저장소로 옮기기](#agent-portable-workflow)
            - [새 모델을 시험하고 기존 모델로 돌아갈 준비하기](#agent-switch-trial)

        !!! topic-category "팀에서의 AI 활용"
            - [팀에서 AI를 활용하는 방법](#agent-team-policy)
            - [AI를 사용할 작업과 데이터, 도구에 합의하기](#agent-team-data)
            - [에이전트가 코드를 작성하고 리뷰하면 누가 책임을 질까요?](#agent-team-ownership)
            - [에이전트와 작업할 때 예상 소요 시간을 산정하고 검증하는 방법](#agent-team-deadlines)

    !!! topic-column ""
        !!! topic-category "테스트 커버리지와 에이전트의 자율 작업"
            - [테스트 커버리지로 코드 품질 높이기](#agent-coverage)
            - [줄 커버리지와 분기 커버리지 보고서 읽기](#agent-coverage-report)
            - [실습. 커버리지가 100%여도 놓칠 수 있는 결함](#agent-coverage-lab)
            - [커버리지 목표를 세우고 새 테스트의 가치 평가하기](#agent-coverage-target)
            - [에이전트에게 장시간 자율 작업을 맡겨도 되는 경우](#agent-autonomy)
            - [계속 감독하지 않아도 에이전트가 처리할 수 있는 작업](#agent-autonomy-fit)
            - [에이전트에게 테스트 커버리지를 목표치까지 높이도록 요청하기](#agent-autonomy-coverage)
            - [시간 제한을 정하고 중단된 작업 재개하기](#agent-autonomy-run)

        !!! topic-category "디버깅과 테스트, 인수 검사, 리뷰"
            - [에이전트가 계속 코드를 고쳐도 오류가 사라지지 않는다면](#agent-debug-hypotheses)
            - [사용자 관점에서 인수 테스트하기](#agent-acceptance)
            - [인수 테스트가 주문 조회 오류를 잡아내는지 확인하기](#agent-independent-verification)
            - [에이전트가 작성한 테스트는 실제로 결함을 잡아낼까요?](#agent-test-audit)
            - [위험에 따라 독립적인 코드 리뷰 진행하기](#agent-cross-review)
            - [에이전트가 작성한 코드를 한 줄도 빠짐없이 읽어야 할까요?](#agent-review-depth)
            - [에이전트의 수정 내용을 제대로 이해했는지 확인하기](#agent-review-prediction)

        !!! topic-category "그래픽 사용자 인터페이스(UI)와 UI 키트"
            - [에이전트와 개발할 때 그래픽 사용자 인터페이스(UI)의 일관성을 유지하는 방법](#agent-ui-consistency)
            - [UI 키트만으로 대화 상자의 일관성을 확보하기 어려운 이유](#agent-ui-composition)
            - [애플리케이션에 어울리는 대화 상자를 에이전트에게 요청하기](#agent-ui-brief)
            - [에이전트와 대화 상자의 화면 구성 검토하기](#agent-ui-review)
            - [시각적 회귀 테스트에서 기준 스크린샷을 사용하는 방법](#agent-ui-golden)
            - [UI 키트를 확장할 시점과 애플리케이션 화면을 점검하는 방법](#agent-ui-audit)

        !!! topic-category "점진적인 기능 개발과 안정화"
            - [여러 에이전트 세션에 걸쳐 기능 개발하기](#agent-multi-session)
            - [다음 기능 개발을 시작할 때와 멈출 때](#agent-entropy-routine)
            - [개발을 잠시 멈추고 변경 사항 파악하기](#agent-pause)
            - [개발 속도를 늦춰야 할 때와 새 기능 개발을 재개할 때](#agent-development-pace)
            - [일정이 촉박해도 반드시 지켜야 하는 출시 조건](#agent-quality-gates)

        !!! topic-category "이 정도면 충분하다 - 개선을 멈출 시점"
            - [이 정도면 충분하다(Good Enough) - 기능 개선을 멈출 시점](#agent-good-enough)
            - [‘한 번 더 개선해 줘’라는 요청이 끝없이 이어지는 이유](#agent-improvement-loop)
            - [실제 운영 조건에서 기능 요구 사항 도출하기](#agent-real-constraints)
            - [첫 수정 전에 완료 기준 정하기](#agent-done-criteria)
            - [개선 효과가 줄어들 때 한 번 더 수정할 가치가 있을까요?](#agent-diminishing-returns)
            - [에이전트의 제안 중 어떤 것을 구현해야 할까요?](#agent-improvement-triage)
            - [반복 횟수를 정하고 적절한 시점에 에이전트 멈추기](#agent-iteration-budget)
            - [AGENTS.md와 작업 지시문에 개선을 멈출 기준 적기](#agent-good-enough-rules)

        !!! topic-category "시스템 이해하기"
            - [에이전트가 빠르게 바꾸는 시스템의 동작을 놓치지 않는 방법](#agent-system-understanding)
            - [몇 차례 수정만으로 아키텍처가 불분명해지는 이유](#agent-system-drift)
            - [커지는 프로젝트를 따라가지 못하고 있다는 징후](#agent-understanding-signals)
            - [시스템 구성 요소와 설계 결정 기록을 최신 상태로 유지하기](#agent-architecture-map)
            - [에이전트와 함께 프로젝트 구성과 현황 조사하기](#agent-system-inventory)
            - [규모가 커진 시스템을 다시 파악하기](#agent-rebuild-understanding)

        !!! topic-category "중복 코드와 리팩터링"
            - [코드베이스의 엔트로피 관리하기](#agent-code-entropy)
            - [불필요한 복잡성 알아보기](#agent-complexity)
            - [서로 다른 규칙을 섣불리 합치지 않고 중복 코드 찾기](#agent-growth-duplicates)
            - [사용하지 않는 것으로 보이는 코드를 삭제하기 전에 확인할 사항](#agent-dead-code)
            - [리팩터링을 시작할 때와 기능 개발을 계속할 때](#agent-growth-timing)
            - [Git 기록에서 변경 비용이 큰 코드 찾기](#agent-growth-history)
            - [리팩터링이 효과를 냈는지 평가하기](#agent-growth-lab)

        !!! topic-category "코드베이스의 성장과 아키텍처"
            - [에이전트와 함께 1만 줄에서 100만 줄로 커지는 코드베이스 관리하기](#agent-codebase-growth)
            - [모듈을 나누고 의존 관계 관리하기](#agent-growth-boundaries)
            - [하위 호환성 요구 사항과 프로토타입의 잔재 구분하기](#agent-growth-legacy)
            - [여러 팀에 걸친 데이터 형식 마이그레이션 조율하기](#agent-growth-migration)
            - [아키텍처 결정을 프로젝트 검사에 반영하기](#agent-growth-checks)

        !!! topic-category "학습과 독립적인 작업"
            - [에이전트와 일하면서 엔지니어링 역량을 유지하는 방법](#agent-engineering-control)
            - [낯선 코드의 동작 파악하기](#agent-trace-behavior)
            - [이벤트 순서가 달라졌을 때 시스템 동작 예측하기](#agent-prediction-lab)
            - [에이전트와 함께 엔지니어로 성장하기](#agent-learning)
            - [구현을 맡길 때와 힌트만 요청할 때](#agent-learning-roles)
            - [직접 작성한 코드의 리뷰를 에이전트에게 요청하기](#agent-reverse-review)
            - [기술 문서를 스스로 읽고 이해하는 능력 유지하기](#agent-reading-docs)
            - [에이전트의 실수로 연습 문제 만들기](#agent-learning-lab)

        !!! topic-category "멘토링과 전문성 개발"
            - [AI 시대에 스스로 판단하는 엔지니어를 키우는 방법](#agent-mentoring)
            - [멘토가 과제를 설계하고 도움을 단계적으로 줄이는 방법](#agent-mentoring-steps)
            - [새로 익힌 기술을 다른 작업에도 적용할 수 있는지 확인하기](#agent-mentoring-assessment)
            - [AI 시대에 엔지니어의 가치는 어디에 있을까요?](#agent-professional-value)
            - [엔지니어가 여전히 직접 내려야 하는 결정](#agent-value-decisions)
            - [프로젝트에 기여한 바를 설명하고 성장 방향 정하기](#agent-value-evidence)

[에이전트가 코드를 쓸 때 엔지니어는 무엇을 책임져야 할까요?](#book-conclusion)

---
