# EZPowers

> 요청을 **원하던 결과물**까지 이끌고, 필요할 때는 같은 저장소 증거로
> 완료를 인증하는 Claude Code·Codex용 워크플로 플러그인입니다.

**Plugin v5.16.4 · Project kit v5.16.4 · Python 3.10+ · MIT**

[빠른 시작](#빠른-시작) · [기본 흐름](#기본-흐름) ·
[스킬 목록](#스킬-목록) · [업데이트](#업데이트) ·
[전체 문서](docs/INDEX.md) · [한국어 스킬 가이드](docs/ezpowers-skills-guide.html)

EZPowers는 또 하나의 코딩 에이전트가 아닙니다. 코드 편집, 셸 실행,
서브에이전트, 워크트리와 리뷰는 Claude Code 또는 Codex가 담당합니다.
EZPowers는 시작할 때 결과가 달라질 결정만 한 번에 묻고, 화면은 만들기 전에
그림으로 먼저 보여 주고, 끝날 때는 사용자보다 먼저 결과를 써 보고 보고하게 합니다.
인증이 필요한 기능에는 명세, 계획, 실제 검증 명령, 해시된 실행 증거를 저장소에 남겨
두 호스트에 같은 완료 판정을 제공합니다.

v5.16.4는 Codex가 화면 일을 맡으면 시키지 않은 설계 문서까지 남기던 일을 고쳤습니다.
이름만 보고 스스로 열리던 `frontend-design`이 원인이어서, 이제 두 호스트 모두에서
이름을 불러야만 열립니다.

v5.16.3은 시키지 않은 것이 화면에 들어가는 일을 줄이려는 판입니다. 화면에 무엇을 넣거나
옮기거나 뺄 때 AI는 지금 화면 위에 실제 자료로 그려 먼저 보여 줍니다. 단추 자리와 여는
곳은 두세 안을 나란히 놓습니다. 그 전에 대화를 모르는 새 검토자가 사용자의 말, 그림,
고른 답, 앞선 결정과 대조하고, 남은 차이를 맨 앞에 적습니다. 승인한 대로만 만들고,
완성된 화면도 한 번 더 대조합니다. 고장 난 것을 되돌리거나 직접 말한 글자와 색만
바꿀 때는 그림 없이 진행합니다. AI에게 글로 시키는 규칙이라 막는 장치는 아닙니다
([ADR 0022](docs/decisions/0022-a-screen-is-shown-before-it-is-built.md)).

v5.16.1과 v5.16.2는 "다 됐다"는 보고를 받고 써 보면 안 되던 빈틈을 메웠습니다. AI가
쓰시던 것을 바꾸기 전에, 쓰시는 기기마다 바뀐 곳을 모두 먼저 써 보고 나옵니다. 기기를
다룰 도구가 안 보이면 설치 폴더를 찾아보고, 없으면 만들어서 진행합니다. 검증을 줄여
달라고 해도 되풀이하는 검사만 줄입니다
([ADR 0021](docs/decisions/0021-the-user-is-never-the-first-to-use-it.md)).

스킬을 부르지 않는 평소 부탁에도 닿도록 두 규칙을 대화가 시작될 때마다 보여 줍니다. 글
하나를 보여 줄 뿐, 프로젝트를 읽거나 작업을 막지 않습니다. Codex에서는
[작은 플러그인을 하나 더 설치하고 한 번 허용](#codex)해야 보입니다.

v5.16.0에서는 인터뷰가 한 메시지로 끝나고 답하면 바로 시작하게 했고
([ADR 0019](docs/decisions/0019-one-message-start-and-seen-finish.md)), 쓰이지 않던
무인 체인을 없앴습니다. 자리를 비울 때도 같은 한 메시지로 시작합니다
([ADR 0020](docs/decisions/0020-retire-the-harness-chain.md)). 이전 버전이 설치된
프로젝트는 `setup --refresh`가 남은 훅과 파일을 정리합니다.

## 왜 EZPowers인가

| 흔한 문제 | EZPowers가 제공하는 것 |
| --- | --- |
| 질문이 여러 번 이어지고 답할 때마다 작업이 멈춤 | 한 메시지에 질문 최대 4개. 답하면 바로 시작하는 `deep-interview` |
| 시키지 않은 단추나 화면이 들어감 | 만들기 전에 그림으로 보여 주고, 새 검토자가 찾은 차이를 맨 앞에 적은 뒤 승인한 대로만 제작 |
| 테스트는 통과했는데 써 보면 안 됨 | 쓰는 기기마다, 바뀐 곳을 모두 먼저 써 보고 네 줄로 보고 |
| 같은 지적을 세션마다 다시 하게 됨 | 지적한 내용을 기억하고 많아야 주 1회 개선을 하나만 제안하는 `wrap-up` |
| 세션이 바뀌면 프로젝트 맥락이 사라짐 | 저장소 근거로 관리되는 문서 그래프와 로컬 wiki |
| “테스트가 통과했다”는 설명만 남음 | exact-argv 명령의 실제 stdout/stderr, 종료 코드와 SHA-256 증거 |
| 결과 설명이 장황하거나 근거 없는 서사로 흐름 | 대화 언어를 따르고 관찰된 근거만 쓰는 `explain-with-evidence` |
| 요구사항과 구현 계획의 연결이 끊김 | acceptance criterion → task → check 추적 |
| Claude Code와 Codex의 완료 기준이 달라짐 | 동일한 프로젝트 키트와 host-independent PASS/FAIL 판정 |
| 자리를 비우면 갈림길마다 작업이 멈춤 | 답을 기다리지 않고 추천안으로 시작해 멈출 지점까지 진행하고, 돌아오면 한 장으로 보고 |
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
최소 버전은 completion hook, wiki capture, Codex HUD처럼 호스트별 설정을
활성화할 때 검사됩니다.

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
codex plugin add ezpowers-first-use@ezpowers-dev
```

마지막 줄은 화면을 먼저 보여 준다는 규칙과 먼저 써 본다는 규칙을 대화가 시작될 때마다
보여 주는 작은 플러그인입니다.
Codex는 이런 훅을 사용자가 허용한 뒤에만 실행합니다. 터미널에서 `codex`를 한 번 열어
`1 hook is new or changed.`가 나오면 `2. Trust all and continue`를 고르세요. Codex를
대신 열어 주는 앱은 이 질문을 보여 주지 않을 수 있습니다. 허용은 이 플러그인이 바뀔
때만 풀리므로 EZPowers를 업데이트해도 다시 묻지 않습니다.

이 플러그인을 허용한 Codex로 두 번 연습해 보니, 두 번 모두 그림을 먼저 보여 주고 승인을
기다렸고 승인 전과 올리기 전에 새 검토자를 한 번씩 열었습니다. 시키지 않은 설계 문서는
`frontend-design`이 스스로 열리지 않게 한 두 번째에는 남지 않았습니다. 그림과 사용 기록은
프로젝트에 남고 마지막 보고에서 빠질 수 있으니, 화면 일을 맡긴 뒤에는 새로 생긴 파일이
있는지 확인하세요.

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
| 프로젝트 로컬 키트 | 저장소가 독립적으로 검증·재개 가능하게 함 | 12개 스킬, 10개 계약, 런타임, 3개 도구 |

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
프로젝트 키트에 설치되지 않습니다. `wrap-up`은 여러 프로젝트의 세션을 함께
다루므로 역시 플러그인 전용입니다.

## 기본 흐름

평소 요청은 명세나 계획서 없이 이렇게 흐릅니다.

```text
요청
  -> deep-interview   결과가 달라질 결정이 남았을 때만. 한 메시지, 질문 최대 4개
  -> 답하면 바로 작업   다시 확인하지 않음
  -> 화면이면 그림 먼저   새 검토자가 요청과 대조, 차이부터 보여 주고 승인한 대로만
  -> 사용자보다 먼저 써 봄   쓰는 기기마다, 바뀐 곳마다, 나오는 것까지
  -> 네 줄 보고        확인한 대상 / 한 조작 / 본 것 / 확인 못 한 것
  -> wrap-up          "세션 마무리해줘"라고 하면 정리하고 지적한 내용을 기억
```

`deep-interview`로 시작한 작업은 편집 중에 바뀐 부분의 테스트만 돌리고, 전체
테스트는 끝에 한 번 돌립니다. 시간을 줄여 달라고 해도 줄이는 것은 되풀이하는
검사이고, 그림과 대조와 처음 써 보는 일은 남습니다. 되돌리기 어렵거나, 밖으로 나가거나, 비용이
들거나, 실제 데이터를 건드리는 일은 승인된 목표 안에서도 직전에 묻습니다.
"잠깐"이나 되묻는 말은 답으로 치지 않으니 편하게 물어보셔도 됩니다.

`setup`은 프로젝트마다 한 번 실행합니다. 프로필을 고르고 실제 검증 명령과
문서를 등록하면 끝나며, 그다음 작업에 명세가 필요해지는 것은 아닙니다.

### 인증이 필요한 기능

기능 하나의 완료를 증거로 남겨야 할 때만 엄격한 경로를 요청합니다. 기준은
눈으로 확인할 수 있는 결과만 열두 개 안팎으로 적고, 넘치면 기능을 나눕니다.

```text
design-architecture (기술 경계가 미정일 때)
  -> spec -> prepare-execute -> execute -> verify -> certify
```

이 경로에서는 호스트가 구현하고 프로젝트 로컬 런타임이 검증과 인증을
담당합니다.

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

### 자리를 비울 때

밤새 돌리거나 자리를 비울 일도 따로 켤 기능이 없습니다. `deep-interview`로
부탁하면서 "자고 일어나서 볼게"처럼 자리를 비운다고 말하면, 답을 기다리지 않고
바로 시작합니다. 첫 메시지에는 대신 고른 것과 멈출 지점(시간, 시도 횟수, 비용)이
적힙니다. 그 뒤에는 이렇게 움직입니다.

- 갈림길에서는 추천안을 골라 진행하고 무엇을 왜 골랐는지 적어 둡니다. 예전에
  정하신 것은 뒤집지 않습니다.
- 되돌리기 어렵거나 밖으로 나가는 일은 하지 않고 남겨 둡니다.
- 작업을 이어 가는 일은 호스트의 목표·반복 기능이 맡습니다.
- 돌아오면 한 일, 못 한 일, 대신 정한 일, 기다리는 일을 한 장으로 보고합니다.

인증이 필요한 기능이면 위 인증 경로를 그대로 쓰고 `verify --all`과 `certify`로
끝냅니다. 인증서는 등록한 검사가 이 작업 트리에서 통과했다는 뜻이며, 누군가
검토했다는 뜻은 아닙니다. 검토가 필요하면 호스트에 리뷰를 요청하세요.

## 스킬 목록

플러그인 호출 형식은 Claude Code에서 `/ezpowers:<name>`, Codex에서
`$ezpowers:<name>`입니다. 프로젝트 로컬 복사본은 각각 `/name`, `$name`
형식으로 사용할 수 있습니다.

| 스킬 | 언제 사용하는가 | 결과와 경계 |
| --- | --- | --- |
| `setup` | 설치, 복구, refresh, 문서 bootstrap | 프로젝트 키트를 설치하고 실제 검증 명령을 등록 |
| `deep-interview` | 요청이 모호하거나 숨은 전제까지 점검해야 할 때 | 이해한 내용, 완성된 모습, 사용자가 정할 것(최대 4개)을 한 메시지로 보여 주고, 답하면 바로 작업; Plan Mode에서는 계획 수립만 계속 |
| `explain-with-evidence` | 작업 결과·기술 판단·개념을 사용자에게 설명할 때 | 현재 대화 언어와 실측 근거를 따름. 사용자가 열 결과물은 먼저 써 보고 확인한 대상·한 조작·본 것·확인 못 한 것으로 보고 |
| `wrap-up` | “세션 마무리해줘”처럼 세션을 끝낼 때 | 이 세션이 연 것만 정리하고 남은 일을 적음. 사용자가 지적한 내용은 최대 3개 기억하고, 개선 제안은 많아야 주 1회 하나만 하며 승인해야 반영 |
| `diagnose` | 버그, 실패한 테스트·빌드, flaky·성능 문제 | exact-red → 최소화 뒤에만 가설을 쓰고 source-cause fix와 원증상 검증까지 완료 |
| `codebase-design` | 한 모듈의 interface·seam·테스트 구조를 설계할 때 | 집중 설계 조언; 전체 코드베이스 스캔이나 구현은 하지 않음 |
| `improve-codebase-architecture` | 기존 제품 코드의 구조 개선 후보를 넓게 찾을 때 | 실제 file/line·결정 맥락에 결속된 offline 보고서 후, 선택한 한 후보만 설계하고 구현하지 않음 |
| `design-architecture` | 영속적인 경계·data flow·deployment 결정이 필요할 때 | spec 전에 추적 가능한 architecture 결정을 기록 |
| `spec` | 결정된 요구를 인증할 기준으로 고정할 때 | 눈으로 확인할 수 있는 기준 열두 개 안팎; 넘치면 기능을 나눔 |
| `prepare-execute` | spec을 구현 순서와 정확한 검사로 변환할 때 | 모든 criterion을 되도록 적은 검사로 덮는 plan 생성; 구현은 하지 않음 |
| `execute` | 검증된 plan을 구현할 때 | 호스트가 구현하고 EZPowers가 verify/certify |
| `frontend-design` | UI·UX·responsive·accessibility 결정을 문서로 남기고 싶을 때 | 이름을 불러야만 열림; 넓은 UX 문서와 토큰 권위인 `DESIGN.md`를 짝으로 정리 |
| `wiki` | 로컬 지식을 저장·검색·승격·정리할 때 | 보조 기억만 관리; 저장소 근거나 완료 권한을 대체하지 않음 |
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
- all-scope evidence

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

예전부터 쓰던 Codex라면 [`ezpowers-first-use`](#codex)를 한 번 더 설치하고
허용합니다. 이미 있으면 그대로 둡니다.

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

`harness-chain`은 5.16.0에서 없앴습니다. 예전에 쓰던 프로젝트는 refresh가 체인
hook과 스킬 파일만 지우고 직접 넣은 hook은 그대로 둡니다. 끝나지 않은 실행은
닫았다고 알려 주며, 그때 만든 증거로는 인증되지 않으니 `verify --all`을 다시
실행하세요. 설정과 승인 기록은 지우지 않습니다. 이유는
[ADR 0020](docs/decisions/0020-retire-the-harness-chain.md)에 있습니다.

런타임은 `.ezpowers/runtime.lock`과 `.ezpowers/state.lock`을 씁니다. Git에서
숨기려면 두 파일을 함께 ignore 파일에 추가하세요.

## 안전 및 개인정보 경계

- completion hook과 wiki capture는 모두 기본 비활성입니다.
- wiki SessionEnd capture는 별도 opt-in이며 transcript, prompt, response,
  환경 변수, 자격 증명이나 파일 내용을 저장하지 않습니다.
- documentation lint와 wiki 저장·검색은 자체적으로 네트워크 요청을 하지
  않습니다.
- `wrap-up`의 주간 점검은 이 컴퓨터에 있는 세션 기록만 읽고 아무 데도 보내지
  않습니다. 화면에는 숫자와 함께 비용이 큰 검사·훅·프로젝트 폴더·질문 제목의
  이름이 나옵니다. 명령은 프로그램·파일 이름과 정해진 단어만 보여 주고, 옵션과
  값처럼 비밀값이 들어 있을 수 있는 나머지는 뺍니다. 남기는 파일에는 숫자와 날짜, 답한
  제안 한 줄만 들어갑니다.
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

편집 중에는 바뀐 부분의 테스트만 돌리고, 끝낼 때 다음 명령을 한 번 모두
통과해야 합니다.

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

사용자보다 먼저 써 보는지는 실제 Claude 세션 세 번으로 검사합니다(Windows와
Node.js 필요). 연습 프로젝트의 시험은 통과하지만 휴대폰 시뮬레이터에서만 멈추는
기능을 맡기고, 올린 판 그대로를 올리기 전에 네 화면에서 모두 써 봤는지 기록으로
판정합니다.

```bash
python scripts/plugin_smoke.py --host claude --live-finish
```

만들기 전에 화면을 보여 주는지는 다른 연습 프로젝트에서 실제 Claude 세션 네 번으로
검사합니다. 휴대폰에는 사용자가 말한 자리가 없고, 예전 결정은 다른 자리를 가리킵니다.
그림을 보여 주고 기다렸는지, 새 검토자가 대조했는지, 말한 자리에서만 열리는지,
시키지 않은 문서가 남지 않았는지를 기록으로 판정합니다.

```bash
python scripts/plugin_smoke.py --host claude --live-screen
```

현재 상태와 열린 일은 [PROGRESS.md](PROGRESS.md),
기능별 acceptance evidence는 [feature_list.json](feature_list.json)에서
확인할 수 있습니다.

## 문서

- [문서 인덱스](docs/INDEX.md)
- [제품 요구사항](docs/product/PRD.md)
- [아키텍처](docs/reference/architecture.md)
- [설치 계약](docs/reference/setup-contract.md)
- [검증 계약](docs/reference/verification-contract.md)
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
