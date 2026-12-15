# 명령줄 프로그램 검사 자동화하기 {#agent-script-workshop}

!!! principle "엔지니어링 원칙"
    순서 조회 연습에서는 모든 변경 사항이 `orders.py` 파일을 실행해 두 개의 매장의 상태를 확인하고, 그 결과를 주문 기록과 비교하는 것을 의미합니다. **반복되는 단계를 공유된 함수로 옮기세요. 각 경우마다, 매장, 주문 번호, 예상되는 메시지, 그리고 종료 코드를 별도로 지정해야 합니다.** 이렇게 하면 전체 테스트 코드를 복사하지 않고도 각 경우를 처리할 수 있습니다.

**시작 전.** 터미널에서 작업 중인 `orders.py`가 있는 디렉터리로 이동합니다. Python 3에는 `unittest`가 포함되어 있습니다. [전통 스크립트와 비교](#agent-script-inventory)를 위해만 `sh`를 사용하세요.

A-17의 수동 검증 프로세스를, 두 개의 별도 매장에서 실행할 수 있는 테스트로 전환할 것입니다. 전체 프로젝트를 하나의 팀이 관리할 수 있도록 할 것입니다.

## 주문 조회 테스트 네 개를 파일 하나에 작성하기 {#agent-script-parity}

올바르게 동작하는 [orders.py](#agent-order-example)와 같은 폴더에 아래 예제를 `test_orders.py`로 저장하세요. 그 폴더에서 `python3 -m unittest -v test_orders`를 실행합니다. 각 테스트는 담당자가 실제로 사용하는 명령을 실행합니다. 네 테스트 모두 `check_lookup`에 매장 코드와 주문 번호, 예상 메시지와 종료 코드를 전달합니다. 예를 들어 해당 매장에 주문이 없을 때는 `orders.py`의 종료 코드가 1이어야 합니다. 이 코드와 함께 ‘주문을 찾을 수 없음’이 출력되면 테스트는 통과합니다.

```python
from pathlib import Path
import subprocess
import sys
import unittest

APP = Path(__file__).with_name("orders.py")


class OrderLookupTests(unittest.TestCase):
    def check_lookup(self, store, number, expected_status, expected_code):
        result = subprocess.run(
            [sys.executable, str(APP), "--store", store, "--number", number],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, expected_code, result.stderr)
        self.assertEqual(result.stdout.rstrip("\n"), expected_status)

    def test_depot(self):
        self.check_lookup("depot", " a-17 ", "수령 준비 완료", 0)

    def test_same_number_in_passage(self):
        self.check_lookup("passage", "A-17", "발송 완료", 0)

    def test_spaces_in_source(self):
        self.check_lookup("depot", "b-04", "포장 중", 0)

    def test_missing_in_selected_store(self):
        self.check_lookup("passage", "B-04", "주문을 찾을 수 없음", 1)
```

!!! analogy "일상 속 비유"
    호텔 객실의 자물쇠를 바꿨다고 해 봅시다. 그 방 열쇠로 문이 열렸습니다. 아무 열쇠로나 열리는 자물쇠도 이 검사만큼은 통과합니다. 옆방 열쇠로도 시험해 보세요. 이번에는 문이 열리지 않아야 합니다. 특정 매장에 없는 주문을 조회하는 테스트도 같은 역할을 합니다.

매장을 확인하지 않고 주문 번호만 비교하면 Passage 매장을 검사하는 두 테스트에서 같은 결함이 서로 다른 방식으로 드러납니다. `check_lookup`에 있는 두 검증문의 순서에 주목하세요.

- Passage 매장의 A-17을 조회하면 매장을 검사하는 버전과 검사하지 않는 버전 모두 주문을 찾습니다. 종료 코드가 0이므로 첫 번째 검증문은 통과합니다. 두 번째 검증문은 ‘발송 완료’ 대신 ‘수령 준비 완료’가 출력된 사실을 잡아냅니다.
- Passage 매장의 B-04에 대한 예상 결과는 ‘주문을 찾을 수 없음’과 종료 코드 1입니다. 잘못된 조회로 Depot 매장의 주문과 종료 코드 0이 반환되면 첫 번째 검증문에서 테스트가 실패합니다. 메시지를 비교하는 단계까지 가지 않습니다.

**에이전트와 새로운 대화를 시작하세요. 테스트 개발의 이력은 전혀 없어야 합니다.** Python 3가 필요하며, 이 장에서 제공하는 `orders.py`와 `test_orders.py` 파일이 포함된 폴더도 필요합니다. 에이전트에게 Passage에 있는 테스트 A-17을 찾아내도록 요청하세요. 새로운 스크립트를 사용하지 않고 그 테스트를 재현해야 합니다. 이 프로젝트에서는 디렉터리 이름이 테스트의 식별자 역할을 합니다. 명령어를 하나씩 실행해 주세요.

```sh
python3 -c "import unittest, test_orders as t; print(unittest.defaultTestLoader.getTestCaseNames(t.OrderLookupTests))"
python3 -m unittest -q test_orders.OrderLookupTests.test_same_number_in_passage
python3 -m unittest -q test_orders
```

첫 번째 명령은 테스트 네 개를 실행하지 않고 이름만 나열합니다. 두 번째 명령은 테스트 하나를, 세 번째 명령은 네 개 모두를 실행합니다. `orders.py`의 복사본에서 조회 조건 중 `order_store == store and ` 부분을 지우세요. 마지막 두 명령을 다시 실행합니다. 단일 테스트는 ‘발송 완료’ 대신 ‘수령 준비 완료’가 나와 실패합니다. 전체 테스트에서는 다른 매장의 B-04까지 반환하기 때문에 두 건이 실패합니다. 확인한 뒤 정상 버전으로 복원하세요.

다음 장에서는 프로젝트를 위해 하네스를 어떻게 개발하는지에 대해 논의할 것입니다. [프로젝트를 위한 하네스 개발 방법](#agent-harness-growth)

!!! result-check "결과 확인 방법"
    올바르게 동작하는 프로그램으로 `test_orders.py`의 주문 조회 테스트 네 개를 실행하세요. 테스트는 그대로 두고 `orders.py`의 복사본에서 `order_store == store and` 조건을 제거합니다. `passage`를 조회하는 두 테스트는 실패하고 `depot`를 조회하는 두 테스트는 통과해야 합니다. 조건을 복원한 뒤 네 테스트 모두 다시 통과하는지 확인하세요.

## 일회성 스크립트의 검사를 테스트 모음으로 옮기기 {#agent-script-inventory}

!!! principle "엔지니어링 원칙"
    단일 순서 조회 스크립트를 공유된 테스트 스위트로 대체할 경우, 일관성을 유지하기가 어렵습니다. **이전의 모든 시나리오를 새로운 테스트와 매칭시켜서, 상태 메시지의 여백이나 명령어의 종료 코드 등 동일한 속성이 확인되는지 확인해야 합니다.** 테스트가 출력 내용을 처리하는 방식에 아주 작은 변화가 있더라도, 그로 인해 버그가 숨겨질 수 있습니다.

이 예제는 POSIX `sh` 셸을 사용합니다. 지원팀이 지난 한 달 동안 Depot과 Passage에 대해 별도의 검사를 작성했다고 가정합니다. 위의 첫 두 테스트와 비교하세요.

작업 디렉터리에 남은 일회용 스크립트 두 개를 살펴봅시다. `orders.py`와 같은 디렉터리에 저장하세요. 첫 번째 스크립트인 `check-depot.sh`는 주문 번호에 소문자를 쓰고 앞뒤에 공백을 넣어 조회합니다.

```sh
#!/bin/sh
status=$(python3 orders.py --store depot --number ' a-17 ') || exit 1
[ "$status" = "수령 준비 완료" ]
```

두 번째 스크립트인 `check-passage.sh`는 A-17 명령어가 Passage에 “발송 완료”라는 메시지를 출력하는지 확인합니다.

```sh
#!/bin/sh
status=$(python3 orders.py --store passage --number 'A-17') || exit 1
[ "$status" = "발송 완료" ]
```

`sh check-depot.sh`를 실행하세요. 그 직후에 `echo $?`를 실행하세요. 이 과정을 `check-passage.sh`에도 반복하세요. 정상적인 버전에서는 두 가지 검사 모두 0을 반환하며, 이는 모든 것이 올바르다는 것을 의미합니다. 단순히 주문 번호만 비교하는 버전에서는 Depot의 스크립트는 여전히 0을 반환하지만 Passage의 스크립트는 1을 반환합니다.

두 스크립트는 매장만 달리해 `orders.py`를 실행합니다. `test_orders.py`에서는 `check_lookup` 메서드가 이 명령을 호출합니다. `test_depot`와 `test_same_number_in_passage`는 두 스크립트와 마찬가지로 매장별 A-17의 상태를 검증합니다. 나머지 두 테스트는 저장된 번호에 공백이 있는 Depot의 B-04를 찾을 수 있는지, Passage에는 이 주문이 없는지 확인합니다.

**불필요한 공백 검사.** `$(...)` 명령 치환을 쓰면 `sh`는 끝의 줄 바꿈만 없애고 공백은 그대로 둡니다. 이 출력에서는 파이썬의 `rstrip("\n")`도 같은 역할을 합니다. `orders.py` 사본에서 `print(status)`를 `print("  " + status + "  ")`로 바꿔 보세요. Depot 스크립트는 종료 코드 1을 반환하고 통합 테스트 모음에서는 상태 검사 세 개가 실패합니다. `strip()`을 쓰면 이 결함을 놓칩니다. 다음 단계로 넘어가기 전에 정상 작동하던 버전으로 되돌리세요.

!!! result-check "결과 확인 방법"
    `orders.py`의 두 버전에서 기존 스크립트와 새로운 테스트의 결과를 비교해 보세요. Passage에 나와 있는 검사 A-17은 작동 중인 버전에서는 통과되어야 하며, 매장을 비교하지 않는 버전에서는 오류가 발견되어야 합니다. CI 환경에서 스크립트를 교체하기 전에 차이점을 분석하고 손실된 테스트를 복구해야 합니다. 실제 서비스와 함께 개별적인 통합 테스트 결과도 저장해 두세요.
