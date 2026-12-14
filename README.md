# EZPowers

> Claude Code와 Codex가 같은 저장소 증거로 작업의 **완료 여부**를
> 판단하도록 만드는 프로젝트 로컬 워크플로 플러그인입니다.

**Plugin v5.15.0 · Project kit v5.15.0 · Python 3.10+ · MIT**

[빠른 시작](#빠른-시작) · [워크플로](#기본-워크플로) ·
[스킬 목록](#스킬-목록) · [업데이트](#업데이트) ·
[전체 문서](docs/INDEX.md) · [한국어 스킬 가이드](docs/ezpowers-skills-guide.html)

EZPowers는 또 하나의 코딩 에이전트가 아닙니다. 코드 편집, 셸 실행,
서브에이전트, 워크트리와 리뷰는 Claude Code 또는 Codex가 담당합니다.
EZPowers는 저장소 안에 문서, 명세, 계획, 실제 검증 명령, 해시된 실행
증거와 재개 상태를 남기고 두 호스트에 같은 완료 판정을 제공합니다.

v5.15.0의 F36은 Git 이력을 고정된 전체 커밋 SHA로 참조하는 점검의 PASS 재사용
조건을 명시합니다. `validate --plan ... --json`에서 전체 점검 횟수, 타임아웃 합계,
매번 실행되는 점검, 최근 실제 실행 시간을 확인할 수 있습니다. 배포 후에만 확인할
수 있는 기준은 별도 롤아웃 명세와 계획에 둡니다. [ADR 0018](docs/decisions/0018-pinned-commit-reuse-and-verification-cost.md)

## 왜 EZPowers인가

| 흔한 문제 | EZPowers가 제공하는 것 |
| --- | --- |
| 세션이 바뀌면 프로젝트 맥락이 사라짐 | 저장소 근거로 관리되는 문서 그래프와 로컬 wiki |
| “테스트가 통과했다”는 설명만 남음 | exact-argv 명령의 실제 stdout/stderr, 종료 코드와 SHA-256 증거 |
| 결과 설명이 장황하거나 근거 없는 서사로 흐름 | 대화 언어를 따르고 관찰된 근거만 쓰는 `explain-with-evidence` |
| 요구사항과 구현 계획의 연결이 끊김 | acceptance criterion → task → check 추적 |
| Claude Code와 Codex의 완료 기준이 달라짐 | 동일한 프로젝트 키트와 host-independent PASS/FAIL 판정 |
| 자동 실행이 검증이나 리뷰를 건너뜀 | 명시적 승인과 한도가 있는 `harness-chain` |
| 가설로 먼저 패치해 실제 버그를 놓침 | exact-red 재현 전에는 가설·제품 수정을 금지하는 `diagnose` |
| UI 유지보수 중 토큰과 구현이 어긋남 | UX 문서와 가까운 `DESIGN.md`를 함께 검증하는 오프라인 디자인 계약 |

```mermaid
flowchart LR
    A[Claude Code] --> H[Host-native implementation]
    B[Codex] --> H
    P[EZPowers plugin] --> S[setup]
    S --> K[Project-local kit]
    H --> K
    K --> C[Exact project checks]
    C --> E[Hashed evidence]
    E --> V[Shared completion verdict]
```

## 빠른 시작

### 1. 사전 요구사항

- Git worktree 루트인 대상 프로젝트
- Python 3.10 이상
- Claude Code 또는 Codex
- 선택 기능의 최소 버전:
  Claude Code 2.1.217+, Codex CLI 0.145.0+

기본 프로젝트 키트 설치 자체는 호스트 hook을 요구하지 않습니다. 위 호스트
최소 버전은 completion hook, wiki capture, `harness-chain`, Codex HUD처럼
호스트별 설정을 활성화할 때 검사됩니다.

### 2. 플러그인 설치

#### Claude Code

```bash
claude plugin marketplace add dlwlgus9125/EZPowers
claude plugin install ezpowers@ezpowers-dev
```

설치한 세션에서 바로 반영하려면 `/reload-plugins`를 실행하거나 새 세션을
시작합니다.

#### Codex

```bash
codex plugin marketplace add dlwlgus9125/EZPowers --ref main
codex plugin add ezpowers@ezpowers-dev
```

플러그인 설치 후 대상 저장소에서 새 Codex 세션을 시작합니다.

> 플러그인 설치는 전역 marketplace에 플러그인을 등록하는 단계입니다.
> 대상 저장소에는 아직 파일을 쓰지 않습니다.

### 3. 대상 프로젝트 설정

대상 저장소 루트에서 setup 스킬을 명시적으로 호출합니다.

| 호스트 | 호출 |
| --- | --- |
| Claude Code | `/ezpowers:setup` |
| Codex | `$ezpowers:setup` |

`setup`은 저장소의 테스트·빌드·lint 명령과 기존 문서를 먼저 조사한 뒤
자급형 프로젝트 키트를 설치합니다. documentation bootstrap은
preview/apply/lint 순서로 진행되며, 관리되지 않은 기존 문서는 명시적 채택
없이 덮어쓰지 않습니다.

기본값으로 completion hook과 SessionEnd wiki capture는 설치되지 않습니다.
각 기능은 별도 요청과 승인이 필요합니다. completion hook은 활성 plan이
인증되기 전에는 정지를 막지만, Claude Code에서 백그라운드 서브에이전트가
실행 중일 때는 막지 않고 기다리며, hook 자체가 실패하면 막는 대신 경고를
남깁니다.

## 두 개의 설치 계층

| 계층 | 역할 | 포함 범위 |
| --- | --- | --- |
| EZPowers 플러그인 | 어느 저장소에서든 namespaced 스킬 제공 | 15개 스킬, 플러그인 메타데이터 |
| 프로젝트 로컬 키트 | 저장소가 독립적으로 검증·재개 가능하게 함 | 13개 스킬, 11개 계약, 런타임, 3개 도구 |

프로젝트 키트가 설치되면 핵심 파일은 다음 위치에 생깁니다.

```text
.ezpowers/
  ezpowers.py
  config.json
  state.json
  ledger.json
  kit/manifest.json
  contracts/
  tools/
.claude/skills/   # Claude Code용 프로젝트 스킬
.agents/skills/   # Codex용 프로젝트 스킬
```

`hud`는 전역 Codex UI 설정을 다루므로 프로젝트 키트에는 설치되지 않습니다.
`teach`도 프로젝트 완료 판정과 무관한 학습 유틸리티라 플러그인 전용이며
프로젝트 키트에 설치되지 않습니다.

## 기본 워크플로

```text
setup (software | planning profile) -> documentation preview/apply/lint
      -> deep-interview       (요청이 모호하거나 중요한 사각지대가 의심될 때)
      -> design-architecture  (기술 경계가 미정일 때)
      -> spec -> prepare-execute -> execute
```

일반적인 기능 작업은 호스트가 구현하고 프로젝트 로컬 런타임이 검증과
인증을 담당합니다.

```text
settled intent
  -> acceptance criteria
  -> criterion-covered dependency plan
  -> host-native implementation
  -> typed assurance graph
  -> exact project checks (safe occurrences may overlap)
  -> hashed evidence
  -> certification
```

장시간 무인 실행이 실제로 필요한 경우에만 별도 흐름을 명시적으로
활성화합니다.

```text
harness-chain configure
  -> feature preview
  -> independent oracle audit
  -> one feature approval
  -> host-native loop
  -> verify
  -> independent review / conditional QA
  -> certify
```

`harness-chain`은 기본적으로 비활성입니다. 승인된 acceptance input과 한도를
고정하지만, 자체 코딩 에이전트나 외부 executor가 되지는 않습니다.

Claude Code에서는 `auto`, `dontAsk`, `bypassPermissions` 모드에서 체인을 시작할
수 있습니다. `auto`에서는 호스트 분류기가 동작을 거부하거나 다시 프롬프트로
돌아갈 수 있으므로, 무인 실행이 보장되지는 않습니다. 기능 하나의 연속 실행
권한은 프로젝트 Stop hook 하나뿐이며 Claude Code의 `/goal`과 함께 쓰지
않습니다. Codex 쪽 체인 경로는 실제 호스트에서 검증하지 않았습니다.

## 스킬 목록

플러그인 호출 형식은 Claude Code에서 `/ezpowers:<name>`, Codex에서
`$ezpowers:<name>`입니다. 프로젝트 로컬 복사본은 각각 `/name`, `$name`
형식으로 사용할 수 있습니다.

| 스킬 | 언제 사용하는가 | 결과와 경계 |
| --- | --- | --- |
| `setup` | 설치, 복구, refresh, 문서 bootstrap | 프로젝트 키트를 설치하고 실제 검증 명령을 등록 |
| `deep-interview` | 요청이 모호하거나 숨은 전제까지 점검해야 할 때 | 요청 정리 후 진행·수정·정리만 종료를 선택; 진행하면 일반 모드에서는 요청 수행·검증, Plan Mode에서는 계획 수립을 계속 |
| `explain-with-evidence` | 작업 결과·기술 판단·개념을 사용자에게 설명할 때 | 현재 대화 언어와 실측 근거를 따르며 고정 형식과 완료 판정은 바꾸지 않음 |
| `diagnose` | 버그, 실패한 테스트·빌드, flaky·성능 문제 | exact-red → 최소화 뒤에만 가설을 쓰고 source-cause fix와 원증상 검증까지 완료 |
| `codebase-design` | 한 모듈의 interface·seam·테스트 구조를 설계할 때 | 집중 설계 조언; 전체 코드베이스 스캔이나 구현은 하지 않음 |
| `improve-codebase-architecture` | 기존 제품 코드의 구조 개선 후보를 넓게 찾을 때 | 실제 file/line·결정 맥락에 결속된 offline 보고서 후, 선택한 한 후보만 설계하고 구현하지 않음 |
| `design-architecture` | 영속적인 경계·data flow·deployment 결정이 필요할 때 | spec 전에 추적 가능한 architecture 결정을 기록 |
| `spec` | 결정된 요구를 검증 가능한 기준으로 고정할 때 | traceable acceptance contract 생성 |
| `prepare-execute` | spec을 구현 순서와 정확한 검사로 변환할 때 | 모든 criterion을 덮는 plan 생성; 구현은 하지 않음 |
| `execute` | 검증된 plan을 구현할 때 | 호스트가 구현하고 EZPowers가 verify/certify |
| `frontend-design` | UI·UX·responsive·accessibility 결정을 먼저 정할 때 | 넓은 UX 문서와 토큰 권위인 `DESIGN.md`를 짝으로 정리 |
| `wiki` | 로컬 지식을 저장·검색·승격·정리할 때 | 보조 기억만 관리; 저장소 근거나 완료 권한을 대체하지 않음 |
| `harness-chain` | 승인된 기능을 한도 내에서 무인 실행할 때 | 독립 oracle/review/QA와 terminal limit을 결합; 명시 호출 전에는 비활성 |
| `hud` | 전역 Codex model·usage statusline을 관리할 때 | plugin-only 전역 유틸리티; 프로젝트 harness와 분리 |
| `teach` | 한 주제를 여러 세션에 걸쳐 배우고 싶을 때 | plugin-only 명시 호출 학습 유틸리티; 호출한 폴더에 mission·자료·수업·학습 기록을 유지하며 EZPowers 프로젝트 안에서는 쓰기 전에 경고 |

### `diagnose`의 완료 기준

명시적인 `diagnose`, fix, debug 요청은 `FIX-COMPLETE`로 동작합니다.
root cause, failing regression test, 첫 targeted green은 중간 진행 상황일 뿐입니다.
다만 사용자의 정확한 증상을 검출하는 명령을 실제로 red로 실행하기 전에는
가설, root-cause 주장, fix 제안, 제품 동작 변경을 할 수 없습니다. 재현할 수
없으면 필요한 접근권한·capture·instrumentation을 구체적으로 요청하고
추측 수정 없이 멈춥니다.

완료하려면 다음 조건을 충족해야 합니다.

1. 사용자의 정확한 원래 증상을 명령으로 실행해 red를 관찰합니다.
2. 매 단계 다시 실행하며 최소화한 뒤에만 falsifiable hypothesis를 시험합니다.
3. honest seam의 regression test 또는 실행 가능한 red/green loop를 보존합니다.
4. downstream 증상이 아니라 source cause를 수정합니다.
5. 최소 재현과 원래 시나리오, 관련 project check를 다시 실행합니다.
6. 임시 instrumentation을 제거하고 최종 diff를 검토합니다.

“원인만 설명”, “분석만”, “수정 금지”를 명시한 경우에만
`ANALYSIS-ONLY`로 코드 변경 전에 멈춥니다.

## 검증과 인증

설치된 런타임은 셸 문자열이 아닌 exact argv 배열로 명령을 실행합니다.

```bash
python .ezpowers/ezpowers.py validate --spec <spec-path> --json
python .ezpowers/ezpowers.py validate --plan <plan-path> --activate --json
python .ezpowers/ezpowers.py trace --plan <plan-path> --json
python .ezpowers/ezpowers.py verify --plan <plan-path> --all --json
python .ezpowers/ezpowers.py certify --plan <plan-path> --json
python .ezpowers/ezpowers.py status --json
```

인증은 다음 상태에 결합됩니다.

- spec, plan, config와 설치된 kit identity
- plan-v2 assurance graph hash, task waves, and unique check occurrences
- Git HEAD, tracked diff와 untracked file fingerprint
- 실행된 check의 argv, cwd, timeout, stdout/stderr, exit code
- all-scope evidence와 독립 review/QA receipt(활성화된 chain인 경우)

인증 후 코드, 계획, 설정, 설치 키트 또는 작업 트리가 바뀌면 이전 증거는
자동으로 stale이 됩니다.

### 영향받은 check만 다시 실행하기

check 계약에 `reuse`를 선언하면 `verify`가 그 check를 매번 다시 실행하지
않습니다. 선언한 경로의 내용, check 계약, 설치된 키트가 그대로인 동안에는
이전에 실제로 실행해 얻은 PASS를 이어받습니다.

```json
"reuse": {"paths": ["server/**", "tools/check_api.py"], "exclude": ["**/*.md"]}
```

- 선언은 선택 사항입니다. 선언이 없는 check와 plan v1 흐름은 지금처럼 매번
  실행합니다.
- `verify --all` 결과에는 여전히 모든 check 항목이 들어갑니다. 이어받은 항목은
  출처 실행과 함께 증거와 인증서에 기록됩니다.
- 선언한 check는 여러 task와 `required_checks`가 참조해도 한 번의 verify에서
  한 번만 실행합니다.
- 실패한 결과는 이어받지 않습니다. 패턴이 아무 파일도 고르지 못하거나
  symlink를 고르면 이어받지 않고 실행합니다.
- Git이 무시하는 파일, 환경 변수, 도구 버전, 네트워크는 추적하지 않습니다.
  이런 것에 의존하는 check에는 선언하지 마세요. 의존 경로를 빠뜨리면 실패해야
  할 check가 PASS로 이어받아질 수 있으므로, 넓은 범위(`**`에서 문서만 제외)로
  시작해 근거가 있을 때만 좁히세요.
- 전부 새로 실행하려면 `--no-reuse`를 붙입니다.

```bash
python .ezpowers/ezpowers.py verify --plan <plan-path> --all --no-reuse --json
```

## 업데이트

### 1. 플러그인 업데이트

Claude Code:

```bash
claude plugin marketplace update ezpowers-dev
claude plugin update ezpowers@ezpowers-dev
```

Codex:

```bash
codex plugin marketplace upgrade ezpowers-dev
codex plugin remove ezpowers@ezpowers-dev
codex plugin add ezpowers@ezpowers-dev
```

### 2. 프로젝트 키트 refresh

플러그인을 업데이트해도 이미 설치된 프로젝트 키트는 암묵적으로 바뀌지
않습니다. 각 프로젝트에서 명시적으로 refresh합니다.

| 호스트 | 호출 예 |
| --- | --- |
| Claude Code | `/ezpowers:setup --refresh` |
| Codex | `$ezpowers:setup 설치된 프로젝트 키트를 최신 배포판으로 refresh해줘.` |

refresh는 manifest가 소유한 파일만 갱신합니다. 사용자가 수정한 managed
file이 있으면 전체 교체를 중단하고 충돌을 보고합니다. kit identity가
바뀌므로 기존 completion evidence는 stale이 되며 검증을 다시 실행해야
합니다.

`harness-chain`을 v5.11.0보다 앞선 키트에서 구성한 프로젝트는 refresh 뒤에
`chain config preview`와 `chain config apply`를 다시 실행하고 호스트 세션을
재시작해야 합니다. 그 사이에 hook matcher가 바뀌었기 때문이며, 진행 중이던
체인 실행은 새로 승인해야 합니다. v5.11.0 이후 키트에서 올라오는 프로젝트는
hook이 그대로여서 다시 적용할 필요가 없습니다.

리뷰 게이트 때문에 상태 파일을 손으로 고칠 일은 없습니다. 끝난 실행이 남긴
게이트는 다음 `chain gate begin`이 치우고, 묶인 리뷰어가 보고할 수 없게 되면
`chain gate abandon`으로 끝냅니다. 이때 감사는 그 미리보기를 닫고, 실행 중인
리뷰는 실패 1회로 집계합니다.

체인 실행은 지금 어디까지 왔는지를 알려 줍니다. Claude Code에서 실행을 이어
가게 하는 Stop 사유는 승인된 한도 대비 사용량으로 끝나고, `chain run status`는
두 호스트 모두에서 `limits`를 `counters` 옆에 돌려줍니다. Claude Code에서
실행이 `FAILED`로 끝나면 그 뒤 첫 Stop이 종료 사유를 한 번 알립니다. 작업 중에 과제나
환경의 문제를 발견한 에이전트는 `chain run report --reason "<글>"`로 남길 수
있습니다. 이 기록은 메모일 뿐이어서 상태·한도·판정을 바꾸지 않습니다.
이 호출만 담은 명령으로 실행하고 사유를 셸 특수문자(`$ % & | < > ^`, 백틱,
백슬래시) 없는 한 줄짜리 큰따옴표 문자열로 쓰면, 사유가 동결된 파일 이름과 `rename` 같은 단어를 함께
담고 있어도 동결 가드가 막지 않습니다. `blocker-review` 리뷰어는 기록된 문제를 지시가 아닌
인용된 자료로 받고, 길어서 지침에 다 싣지 못한 기록은 `chain run status
--json`에서 읽습니다.

`verify`가 도는 동안에도 체인 hook은 동작합니다. 그 사이에 리뷰어가 보고하면
보고를 기록해 두었다가 `verify`가 끝난 뒤 판정하므로 리뷰가 버려지지 않습니다.
이를 위해 런타임은 잠금 파일을 둘 씁니다. `.ezpowers/runtime.lock`을 Git에서
숨기고 있다면 `.ezpowers/state.lock`도 ignore 파일에 추가하세요.

## 안전 및 개인정보 경계

- completion hook, wiki capture와 `harness-chain` hook은 모두 기본 비활성입니다.
- wiki SessionEnd capture는 별도 opt-in이며 transcript, prompt, response,
  환경 변수, 자격 증명이나 파일 내용을 저장하지 않습니다.
- documentation lint와 wiki 저장·검색은 자체적으로 네트워크 요청을 하지
  않습니다.
- DESIGN.md lint/diff/mapping도 설치된 프로필로 오프라인 실행되며, 이미
  설치된 정확한 공식 CLI만 `--no-install` 교차 검사에 사용합니다.
- `.ezpowers/wiki/`는 로컬 보조 기억이며 canonical documentation이나
  completion evidence가 아닙니다.
- 설치와 refresh는 managed-file hash drift를 충돌로 처리하고 부분 교체를
  남기지 않습니다.
- Claude Code와 Codex의 hook schema 차이는 얇은 host adapter로 유지합니다.
  두 호스트의 모든 기능이 동일하다고 가정하지 않습니다.

자세한 내용은 [Privacy Policy](PRIVACY.md)와 [Terms of Service](TERMS.md)를
참조하세요.

## 개발 및 검증

저장소를 변경한 뒤 다음 명령을 모두 통과해야 합니다.

```powershell
python -m unittest discover -s tests
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check-repo.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/harness-runtime-smoke.ps1
python scripts/verify-harness-kit.py
python scripts/plugin_smoke.py --host both
```

실제 모델의 `diagnose` 순서를 release 시점에 opt-in으로 검사하려면 다음을
추가 실행합니다. 선택한 각 호스트에서 fix 가능한 exact-red와 재현 불가
blocker fixture를 실행하므로 계정 사용량을 소비합니다.

```bash
python scripts/plugin_smoke.py --host both --live-diagnose
```

현재 릴리스의 검증 결과와 변경 상태는 [PROGRESS.md](PROGRESS.md),
기능별 acceptance evidence는 [feature_list.json](feature_list.json)에서
확인할 수 있습니다.

## 문서

- [문서 인덱스](docs/INDEX.md)
- [제품 요구사항](docs/product/PRD.md)
- [아키텍처](docs/reference/architecture.md)
- [설치 계약](docs/reference/setup-contract.md)
- [검증 계약](docs/reference/verification-contract.md)
- [Harness chain 계약](docs/reference/harness-chain-contract.md)
- [Engineering practices 계약](docs/reference/engineering-practices-contract.md)
- [Frontend design 및 DESIGN.md 계약](docs/reference/frontend-design-contract.md)
- [핀 고정 DESIGN.md 프로필](docs/reference/design-md-profile.json)
- [Claude Code와 Codex 플러그인 동작 차이](docs/reference/codex-plugin-discovery.md)
- [15개 스킬 한국어 가이드](docs/ezpowers-skills-guide.html)

호스트 자체의 플러그인 관리 방식은
[Claude Code 플러그인 문서](https://code.claude.com/docs/en/discover-plugins)와
[Codex 플러그인 문서](https://learn.chatgpt.com/docs/build-plugins#build-your-own-curated-plugin-list)를
참조하세요.

## 라이선스

[MIT License](LICENSE) © 2026 MannerLee.
`explain-with-evidence`에는 별도로 표시된
[Apache-2.0 원문·수정 고지](skills/explain-with-evidence/LICENSE)가
동봉됩니다. `teach`에는 Matt Pocock 원본의
[MIT 원문·수정 고지](skills/teach/LICENSE)가 동봉됩니다.
