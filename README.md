# Agent Operations Loop

[English](README.en.md) · [MIT 라이선스](LICENSE)

한 명의 운영자가 자연어로 반복 업무를 요청하고, 확인된 실수를 공통 절차·도구·검증 사례에 반영하기 위한 프로젝트 설치 패키지입니다. 쇼핑몰, 사업 관리, 서평단 운영처럼 업무 분야가 달라도 같은 실행·개선 흐름을 사용할 수 있습니다.

이 저장소에는 **설치 대상 프로젝트에서 읽을 `AGENTS.md` 전문**, 실행·개선·평가 절차, 프로젝트 연결 양식, 설치 도구가 들어 있습니다. 문서를 설치하는 것과 에이전트의 실제 준수·운영 도구의 실행 강제를 구분합니다.

```mermaid
flowchart TD
    A[자연어 요청] --> B[AGENTS.md와 프로젝트 업무 연결 확인]
    B --> C[업무 단계·현재 근거·기존 승인 확인]
    C --> D[해당 절차와 연결된 업무 도구로 실행]
    D --> E[결과 재조회·처리 기록 확인·보고]
    E --> F{재사용할 교정 사항이 있는가?}
    F -- 예 --> G[사례 재현·책임 영역 수정]
    G --> H[사고·정상·별도 사례 평가]
    H --> I[검증된 버전을 다음 업무에 적용]
    I --> B
```

## 1분 데모

이 저장소를 복제한 뒤 `python3 examples/quickstart.py`를 실행하세요. 임시 가상 프로젝트에서 계획이 파일을 바꾸지 않는지, 기존 지침을 보존하는지, 수동 수정된 관리 파일을 덮어쓰지 않는지 확인합니다. 모델 로그인, API 키, 실제 업무 데이터, 외부 패키지는 필요 없습니다.

## 포함된 파일

| 파일 | 역할 |
| --- | --- |
| [templates/AGENTS.md](templates/AGENTS.md) | 설치 대상 에이전트가 읽는 공통 진입 지침 전문 |
| [templates/project.md](templates/project.md) | 각 사업의 단계·데이터 원본·도구·승인·평가 환경 연결 양식 |
| [core/execution.md](core/execution.md) | 요청 분류, 현재 상태 확인, 승인 재사용, 실행·복구·보고 절차 |
| [core/improvement.md](core/improvement.md) | 교정 대화에서 재현·수정·평가·적용으로 이어지는 개선 절차 |
| [core/evaluation.md](core/evaluation.md) | 정상 업무 완료와 오류 방지를 함께 평가하는 기준 |
| [examples/commerce.md](examples/commerce.md) | 가상 쇼핑몰 적용 예시 |
| [install.py](install.py) | 설치 계획, 적용, 설치 무결성 검사 CLI |
| [INSTALL.md](INSTALL.md) | 설치·업데이트·복구 안내 |
| [VERIFICATION.md](VERIFICATION.md) | 실제 수행한 설치 도구 검증과 미검증 범위 |

이 저장소 루트의 [AGENTS.md](AGENTS.md)는 패키지 자체를 개발하는 에이전트의 지침입니다. 다른 사업에 배포하는 전문은 `templates/AGENTS.md`입니다.

## 설치

Python 3.9 이상과 Git이 필요합니다. 아래 `/separate/path`와 `/path/to/business`는 실제 경로로 바꾸세요. 패키지 원본과 업무 프로젝트는 서로 포함되지 않는 별도 폴더에 둡니다.

```sh
git clone https://github.com/shadyalright/agent-operations-loop-oss.git /separate/path/agent-operations-loop
git -C /separate/path/agent-operations-loop checkout v0.2.0
python3 /separate/path/agent-operations-loop/install.py plan --target /path/to/business
python3 /separate/path/agent-operations-loop/install.py install --target /path/to/business
python3 /separate/path/agent-operations-loop/install.py check --target /path/to/business
```

설치 결과는 다음과 같습니다.

```text
사업 프로젝트/
├── AGENTS.md                       # 기존 내용 보존 + 공통 관리 블록
└── docs/agent-ops/
    ├── project.md                  # 사업별 연결 정보: 운영자가 소유
    ├── manifest.json               # 설치 버전과 관리 파일 해시
    └── core/
        ├── execution.md
        ├── improvement.md
        └── evaluation.md
```

설치 후 `docs/agent-ops/project.md`에 실제 업무 단계와 도구를 연결하세요. 새 에이전트 세션에서 `AGENTS.md`가 실제로 로드되는지도 확인해야 합니다. GJC의 전역 설정, `.gjc`, Memory, Skill 등록은 이 설치 도구가 변경하지 않습니다. 자연어 업무 절차와 명시적으로 호출하는 Skill을 구분하며, Skill 설치 없이 문서 절차를 적용하는 방식입니다.

## 다른 프로젝트 에이전트에게 전달할 요청

```text
https://github.com/shadyalright/agent-operations-loop-oss 의 v0.2.0을
현재 사업 프로젝트와 별도의 폴더에 받아 INSTALL.md를 읽고 설치해줘.

기존 AGENTS.md와 업무 규칙을 먼저 확인하고 충돌을 정리해줘.
설치 도구의 plan → install → check를 사용하고, 기존 지침과 프로젝트별
설정은 보존해줘. docs/agent-ops/project.md에는 이 사업의 실제 업무 단계,
현재 사실의 원본, 실행 도구, 승인 범위, 처리 기록과 재시도 방법을 연결해줘.
근거가 없는 연결은 만들었다고 하지 말고 미연결로 표시해줘.

전역 설정·.gjc·인증정보·운영 데이터는 이 설치 작업으로 변경하지 마.
설치 검증과 새 세션의 실제 행동 검증을 구분해서 보고해줘.
실제 발송이나 운영 데이터 변경 없이, 가상 자료와 가짜 도구로 새 세션
평가가 가능한 환경인지 확인하고 가능한 평가를 수행해줘.
```

## 적용 범위

- 공통 규칙을 매번 과거 대화에서 다시 찾는 대신, 현재 버전의 진입 지침과 해당 업무 절차를 사용합니다.
- 에이전트가 지침을 읽었다고 항상 준수하는 것은 아닙니다. 중복 방지·승인 유효성·발송 차단은 각 사업의 도구에서 구현하고 검증해야 합니다.
- 교정 대화는 개선의 입력입니다. 모델 가중치 학습이나 모든 대화의 자동 Skill 생성을 구현한 패키지는 아닙니다.
- `check` 통과는 설치 파일의 무결성 확인입니다. 업무 연결 완료, 새 세션 준수, 무사고 운영을 의미하지 않습니다.
- Linux/NAS에 의존적인 코드는 두지 않았지만, 이번 검증은 macOS에서 수행했습니다. NAS의 Python·파일 권한·GJC 진입 지침 로딩은 그 환경에서 확인해야 합니다.

업데이트는 검토한 버전을 명시적으로 설치합니다. 각 사업 프로젝트가 GitHub의 변경을 자동으로 받아 운영에 적용하지 않습니다.

## 새 서버와 NAS 준비

설치 전에 [SERVER_SETUP.md](SERVER_SETUP.md)를 확인하세요. GitHub 접근과 모델 로그인, NAS 실행 환경, 사업별 도구 연결, Memory의 선택적 역할, 새 세션 평가, 업데이트·복구를 함께 설명합니다. 문서 설치만으로 사업 데이터나 예약 작업이 연결되지는 않습니다.
