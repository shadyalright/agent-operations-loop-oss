# 설치와 업데이트

새 서버·Synology NAS의 프로그램 설치, 모델 로그인, Memory와 사업 도구 연결은 [SERVER_SETUP.md](SERVER_SETUP.md)를 먼저 확인하세요.

## 설치 전 확인

1. 설치할 버전의 코드와 문서를 확인합니다. Git과 Python 3.9 이상이 필요합니다. 실제 프로젝트에 설치하기 전에 `python3 examples/quickstart.py`로 동작을 확인할 수 있습니다.
2. 현재 사업 프로젝트의 `AGENTS.md`와 관련 규칙을 읽고, 공통 규칙과 충돌하는지 확인합니다. 설치 도구는 의미상 충돌을 판정하지 않습니다.
3. 대상 프로젝트에서 바뀔 파일의 현재 상태를 Git 커밋 또는 별도 백업으로 보관합니다. 무관한 변경을 함께 커밋하지 않습니다.
4. 패키지 원본과 설치 대상은 서로 포함되지 않는 별도 폴더로 둡니다. 대상 프로젝트는 이미 존재해야 합니다. 심볼릭 링크를 경유하는 대상·관리 경로는 허용하지 않습니다.

## 계획 → 설치 → 검사

아래 경로를 환경에 맞게 바꿉니다. 먼저 공개 저장소를 복제합니다.

```sh
git clone https://github.com/shadyalright/agent-operations-loop-oss.git /separate/path/agent-operations-loop
git -C /separate/path/agent-operations-loop checkout v0.2.0
python3 /separate/path/agent-operations-loop/install.py --help
python3 /separate/path/agent-operations-loop/install.py plan --target /path/to/business
python3 /separate/path/agent-operations-loop/install.py install --target /path/to/business
python3 /separate/path/agent-operations-loop/install.py check --target /path/to/business
```

`plan`은 파일을 쓰지 않고 생성·변경 경로를 표시합니다. 실제 변경 내용은 원본의 `templates/AGENTS.md`, `templates/project.md`, `core/`에서 확인합니다.

- 기존 `AGENTS.md`가 없으면 전체 템플릿을 설치합니다.
- 기존 파일이 있으면 원문을 보존하고 `agent-operations-loop:start/end` 관리 블록을 추가합니다.
- 이후 업데이트에서는 해당 블록과 `docs/agent-ops/core/`만 패키지가 관리합니다.
- `docs/agent-ops/project.md`는 기존 파일이 있으면 그대로 보존합니다. 사업별 연결 정보는 여기에 작성합니다.
- 설치 버전·관리 파일 해시는 `docs/agent-ops/manifest.json`에 기록합니다.

## 사업별 연결과 새 세션 확인

`project.md`에 다음을 실제 자료로 채웁니다.

- 업무 단계와 완료 조건, 병렬 업무와 단계 외 업무
- 주장별 공식 데이터 원본과 확인 도구
- 업무별 실행 도구, 기존 승인 재사용 조건과 추가 승인 조건
- 작업 식별자·처리 기록·결과 재조회·불명확한 실행 복구 경로
- 공통 교정과 해당 프로젝트 예외의 구분, 평가 환경과 적용 책임

없는 기능은 미연결로 적고 구현 완료로 표시하지 않습니다. 이 양식을 채우기 위해 인증값이나 실제 고객 정보를 저장하지 않습니다.

그다음 대상 폴더에서 새 GJC 또는 사용 중인 에이전트 세션을 열어, 설치된 `AGENTS.md`와 해당 절차를 실제로 읽는지 확인합니다. 읽는 경로가 다르면 해당 런타임의 공식 프로젝트 지침 연결 방법을 사용합니다. 이 패키지는 런타임 로딩을 강제하거나 전역 설정을 변경하지 않습니다.

`core/evaluation.md`에 따라 격리된 가상 자료·가짜 도구로 정상 업무, 교정 사례, 다른 프로젝트, 중복 재개 등을 평가합니다. 호출·도구 결과·최종 답변을 함께 확인합니다. 파일 설치 검사만 통과했다면 행동 평가까지 통과했다고 보고하지 않습니다.

## 업데이트

검토한 새 태그로 원본을 전환하고 같은 `plan → install → check`를 실행합니다. 현재 프로젝트 상태는 먼저 백업합니다.

- 관리 블록 밖의 `AGENTS.md` 내용과 `project.md`는 보존합니다.
- 설치된 관리 파일이나 블록을 직접 수정했다면 해시 충돌로 중단합니다. 변경을 검토해 프로젝트 규칙으로 옮기거나 패키지의 새 버전으로 반영한 뒤 다시 진행합니다.
- 같은 버전 번호로 내용만 달라진 패키지와 낮은 버전으로의 설치는 거부합니다. 수정한 패키지를 배포할 때는 버전을 올립니다.
- 관리 파일은 있으나 manifest가 없는 등 불완전한 설치를 자동 덮어쓰지 않습니다.

`check`는 **설치된 manifest와 파일의 일치**를 확인합니다. 실행 중인 원본이 설치된 버전보다 최신인지, 업무 규칙이 올바른지까지 검사하지 않습니다.

## 중단과 복구의 한계

설치 도구는 모든 대상 파일의 상태를 사전 확인하고 각 파일을 같은 디렉터리의 임시 파일에서 교체합니다. 전체 파일 묶음을 하나의 트랜잭션으로 설치하는 것은 아닙니다. manifest는 마지막에 씁니다. 파일 교체 시 기존 일반 권한 비트(`0777`)만 보존하며, 원래 소유자·그룹·ACL·확장 속성은 보존하지 않습니다. 설치·업데이트·복구는 프로젝트를 관리하는 동일 계정으로 실행하고, 특히 공유 NAS에서는 권한 정보를 별도로 백업한 뒤 교체 후 확인하세요. `check` 성공은 권한 보존을 뜻하지 않습니다.

중간에 디스크 오류나 프로세스 종료가 발생하면 일부 파일만 바뀔 수 있습니다. `check`로 상태를 확인하고, 정확한 설치 전 백업 및 변경 목록을 사용해 해당 파일만 수동 복구합니다. 다른 작업자의 변경은 덮어쓰지 않습니다. 자동 롤백·강제 덮어쓰기 옵션은 없습니다.

심볼릭 링크·기존 내용 충돌 검사와 파일 교체 직전 재조회는 사고 방지를 위한 것입니다. 악의적인 동시 파일 조작을 막는 보안 경계나 샌드박스를 제공하지 않습니다. 설치 중 관리 파일을 다른 프로세스에서 동시에 편집하지 마세요.

이 도구는 전역 GJC/Codex 설정, `.gjc`, Memory, Skill 등록, `.env` 파일, 운영 DB, 외부 서비스에 접근하거나 이를 변경하지 않습니다.

## 복구와 제거

설치 전에 대상의 `AGENTS.md`, `docs/agent-ops/manifest.json`, `docs/agent-ops/core/`와 사업별 `docs/agent-ops/project.md`를 경로별로 백업하고 설치 버전을 기록합니다. Git을 이용한다면 이 작업과 관련된 경로만 선택합니다.

자동 롤백·강제 덮어쓰기·제거 명령은 없습니다. 실패 후에는 먼저 `check`와 실제 파일을 확인하고, 이번 설치가 바꾼 경로만 해당 백업과 비교해 복구합니다. 그 사이 생긴 사용자 변경을 덮어쓰지 않습니다. 낮은 버전으로 `install`하는 방식의 되돌리기는 거부됩니다.

제거가 필요하면 기존 파일을 백업한 뒤 `AGENTS.md`의 Agent Operations Loop 관리 블록과 이 설치가 소유한 `docs/agent-ops/core/`, `docs/agent-ops/manifest.json`만 검토하여 제거합니다. 블록 바깥의 기존 지침과 사업 소유 `project.md`는 보존합니다. `docs/agent-ops` 폴더 전체나 프로젝트 전체를 일괄 삭제하지 않습니다. 제거 후 새 세션에서 남아 있는 지침과 연결 문서를 확인합니다.
