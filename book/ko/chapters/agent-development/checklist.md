# 에이전트를 효과적으로 활용하기 위한 개발 체크리스트 {#agent-practice-checklist}

!!! principle "엔지니어링 원칙"
    저장소의 `AGENTS.md`에 타당한 규칙이 가득해도 아무도 따르지 않을 수 있습니다. **최근 완료한 과제 하나를 기준으로 각 실천 방법을 평가하세요.** 팀에서 그 규칙을 실제로 적용한 흔적을 명령, 실행 결과나 리뷰 의견에서 찾아보세요.

가장 최근에 마친 작업을 떠올려 보세요. 명령어, 코드 변경 내역, 테스트 기록에서 각 항목을 실천한 근거를 찾아보세요. ‘꾸준히 실천함’을 고르기 전에는 같은 방식을 적용할 만한 최근 작업 몇 건도 함께 확인하세요. 각 항목은 <span data-rating="regular">꾸준히 실천함</span>, <span data-rating="sometimes">가끔 실천함</span>, <span data-rating="next">도입할 만함</span>, <span data-rating="unneeded">아직 필요 없음</span> 중 하나로 평가합니다.

| 내 작업에서 무엇을 확인할 수 있나요? | 관련 내용 | 나의 평가 |
| --- | --- | --- |
| **접근 방식 선택**{data-practice="agent-method-fit"} 요구 사항과 내가 제안한 구현 방식을 구분했습니다. 알려진 결함은 실패하는 예시로 재현했습니다. 설계에 이견이 있다면 어느 검사에서 내 가설이 맞거나 틀렸음이 드러났는지 보여 줄 수 있습니다. 새 기능에 승인이 필요할 때는 이해관계자와 동작을 합의하고 `md_specs/`의 Markdown 명세서에 검증 예시와 함께 기록했습니다. | [접근 방법 선택](#agent-method-fit) · [명세서 예시](#agent-spec-example) · [설계 결정 검증](#agent-design-decision) | |
| **에이전트와 작업 시작하기.**{data-practice="agent-repo-instructions"} 새 에이전트가 `AGENTS.md`에서 프로젝트 규칙을 찾고 시작 지침(예를 들어 `S.MD`)을 따라 먼저 읽을 파일을 파악했습니다. 지난 대화를 다시 설명하지 않고도 작업을 맡길 수 있었습니다. | [프로젝트 규칙](#agent-repo-instructions) · [세션 시작 지침](#agent-session-warmup) | |
| **환경과 권한**{data-practice="agent-harness-design"} 에이전트가 변경을 검증할 때 실행할 수 있는 명령과 접근할 수 있는 데이터를 알고 있습니다. 예를 들어 CI 실패를 조사할 때는 특정 프로젝트의 로그 읽기만 허용했습니다. 빌드를 다시 실행할지는 별도로 판단합니다. | [프로젝트 환경](#agent-harness-design) · [허용할 작업](#agent-action-permissions) | |
| **문맥 예산**{data-practice="agent-context-window"} 수정에 필요한 파일과 로그의 해당 줄을 짚어 낼 수 있습니다. 후속 요청에서는 관련 부분만 발췌해 전체 로그 경로와 함께 에이전트에게 줍니다. 대화 압축 후에는 에이전트의 계획을 작업 제약과 이전 검증 결과에 비춰 확인합니다. | [문맥에 넣을 정보 선택](#agent-context-window) · [전체 토큰 사용량](#agent-context-cost) · [대화를 압축할 시점](#agent-compact) | |
| **인수 검사**{data-practice="agent-order-criteria"} 사용자가 실제로 작업하는 방식으로 결과를 확인했습니다. 결함을 수정한 경우에는 수정 전에 실패하고 수정 후에 통과하는 테스트가 있습니다. | [사용자 관점에서 검증](#agent-order-criteria) · [두 버전 비교](#agent-independent-verification) · [에이전트가 작성한 테스트 검토](#agent-test-audit) | |
| **인수인계**{data-practice="agent-work-journal"} 에이전트가 사용 한도에 도달해도 다른 에이전트가 `md_protocols/`의 Markdown 기록에서 정확한 리비전과 마지막 명령, 결과, 다음 단계를 찾을 수 있습니다. 기록에는 검사를 재현하는 데 필요한 정보가 있습니다. 생성 요청 도중 연결이 끊겼다면 애플리케이션에 서비스와 결과를 대조할 키가 남아 있습니다. | [에이전트 세션 기록](#agent-work-journal) · [작업 재개](#agent-resume-journal) | |
| **독립적인 리뷰**{data-practice="agent-review-input"} 위험이 큰 변경은 독립적인 리뷰 에이전트가 실패할 만한 상황(예를 들어 API 페이지 경계에서 행이 빠지는 경우)을 조사하고 `md_reviews/`에 Markdown 보고서를 남겼습니다. 이 보고서로 문제를 재현하고 수정 결과를 확인할 수 있습니다. | [리뷰 에이전트에게 전달할 정보](#agent-review-input) · [조회 함수에서 결함 두 개 찾기](#agent-review-example) | |
| **중복 관리**{data-practice="agent-entropy-routine"} 바꾼 규칙(예를 들어 첨부 파일 크기 제한)을 어디에서 구현했는지 확인했습니다. 리팩터링 후에는 이제 한 곳에서만 수정하면 되는 부분과 모듈별로 여전히 다른 부분을 설명할 수 있습니다. 일회용 스크립트를 통합했다면 기존의 모든 사례를 새 테스트 모음에서도 검사하는지 보여 줄 수 있습니다. | [중복 탐색](#agent-entropy-signals) · [일회용 스크립트로 하네스 만들기](#agent-harness-growth) · [모듈 경계 검증](#agent-growth-checks) | |
| **다음 단계로 넘어갈 준비**{data-practice="agent-increment-readiness"} 입력부터 결과까지 새 시나리오를 테스트하고 이전 검사도 다시 실행했습니다. 합의된 모듈이 여전히 데이터를 처리하는지 확인했습니다. 예를 들어 브라우저의 폼이 크기를 검사했더라도 업로드 서비스는 모든 파일의 크기를 직접 확인합니다. | [기능 추가를 멈출 시점](#agent-entropy-routine) · [인수 검사의 빈틈 찾기](#agent-independent-verification) | |
| **반복 가능한 절차**{data-practice="agent-skill-authoring"} 매번 설명해야 했던 검사 절차를 `SKILL.md`에 스킬로 작성했습니다. 대화 기록이 없는 새 세션에서 에이전트가 지침을 찾아 검사를 실행했고 예상한 결과가 나왔습니다. | [스킬 작성](#agent-skill-authoring) · [효과 측정](#agent-workflow-eval) | |

**큰 변경 사항을 받아들이기 전에 다음 질문에 자신의 말로 답할 수 있는지 확인하세요.**

- 이번 변경으로 사용자의 어떤 문제를 해결했나요? [더 간단한 대안으로 무엇을 검토했나요?](#agent-complexity)
- 프로그램은 어디에서 [핵심 결정을 내리며](#agent-trace-behavior) 어떤 클라이언트가 그 결정에 의존하나요?
- 전에도 리뷰에서 같은 문제를 지적했다면 [다음 에이전트는 어디서 올바른 예를 찾고 어떻게 규칙을 확인할 수 있을까요?](#agent-rule-adoption)
- 새 대화 상자에 어떤 [UI 키트 패턴](#agent-ui-brief)을 적용했나요? 기본 상태와 로딩 중인 상태, 입력 오류가 난 상태를 비교했나요? 스크린샷 대조 외에 어떤 [사용자 동작](#agent-ui-review)을 직접 검증했나요?
- [다른 데이터로 실행하면](#agent-review-prediction) 어떤 일이 일어날까요? 어떤 결과가 나오면 내 예측이 틀렸다고 볼 수 있을까요?
- 동료가 [에이전트 없이 문제를 재현](#agent-human-handoff)하려면 어떤 절차를 따라야 하나요? 저장소에서 무엇을 찾아야 하나요?
- [처음으로 판단에 도움이 되는 테스트 결과를 얻기까지](#agent-cycle-timing) 얼마나 걸리나요? 전체 테스트는 어디까지 검증하며, [테스트 환경에서는 어느 버전을 실행했나요?](#agent-stage-delivery)
- [커버리지를 높이려고 추가한 테스트](#agent-coverage-target)가 이제 어떤 버그를 잡아낼 수 있나요? 프로그램을 복사해 그 버그를 일부러 넣어 보면 어떤 결과가 나오나요?
- [실행이 중간에 끊기면](#agent-autonomy-run) 어떤 결과가 남나요? 어떤 조건에서 에이전트가 멈추고 내게 결정을 맡기나요?
- [문서에 나온 예](#agent-docs) 중 어떤 것을 릴리스 후보 버전에서 직접 실행해 봤나요?
- 어느 컴포넌트가 [데이터 사본을 따로 보관하나요](#agent-architecture-map)? 사용자가 다음에 데이터를 수정하면 그 사본은 어떻게 갱신되나요?
- 한 번 더 고치면 무엇이 좋아지나요? [에이전트는 언제 멈춰야 할까요?](#agent-iteration-budget)
- 이번 변경에서 어느 부분을 [한 줄씩 자세히 읽었나요](#agent-review-depth)? 어느 부분은 코드를 다시 생성하고 실행해 동작을 확인했나요?
- [출시 여부는 누가 결정하나요?](#agent-team-ownership) 별도 승인이 필요한 작업은 무엇인가요?
- [아직 검증하지 않은 가정 중 무엇이 다음 작업을 가로막을 수 있나요](#agent-pause)? 그 가정을 어떻게 검증할 수 있을까요?

다음 작업에서는 구체적인 지연이나 실수를 막을 수 있었을 개선점 하나를 골라 보세요. 예를 들어 Codex의 사용 한도에 도달해 Claude Code로 조사 과정을 되짚는 데 30분이 걸렸다고 합시다. 먼저 인수인계 기록을 남겨 보세요. 다음에는 새 에이전트가 그 기록만 보고 첫 시도에 마지막 검사를 재현할 수 있는지 확인하세요.

[이제 스스로 내릴 수 있는 결정은 무엇인지](#agent-independence)와 [내가 남긴 결과로 동료가 어떤 일을 할 수 있는지](#agent-value-evidence)를 따로 생각해 보세요.

!!! result-check "결과 확인 방법"
    다음에 비슷한 작업을 할 때 다시 평가해 보세요. 개발자가 에이전트의 작업 방향을 얼마나 자주 바로잡아야 했는지, 인수 전에 어떤 오류를 발견했는지 비교합니다.
