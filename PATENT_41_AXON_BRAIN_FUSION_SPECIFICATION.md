# 특허명세서 (Patent Specification) — AXON-PAT-41

## 【발명의 명칭】
**인간 뇌 6영역 인지 매핑 기반의 4계층 하이브리드 AI 에이전트 메모리·컨텍스트 융합 시스템, 이중 시간축 순행 간섭 해소 방법 및 오프라인 수면 응고(Dreaming) 장치**  
*(4-Tier Hybrid AI Agent Memory and Context Fusion System Based on 6-Region Human Brain Cognitive Mapping, Bi-Temporal Proactive Interference Resolution Method, and Offline Dreaming Consolidation Apparatus)*

---

### 【기술분야】
본 발명은 인공지능(AI) 에이전트의 장기 기억 관리, 실시간 코드·컨텍스트 추출 및 인지 라우팅 시스템에 관한 것으로, 더욱 상세하게는 인간 뇌의 보완학습체계(Complementary Learning Systems, CLS) 및 6개 기능 영역(감각·시지각 피질, 해마, 측두엽 신피질, 전전두엽, 기저핵·소뇌, 뇌량·시상)을 소프트웨어 아키텍처에 1:1 매핑하여, 실시간 코드 컨텍스트 계층(L0: DuckDB FTS + AST + Git Co-change), 단기 에피소드 버퍼 계층(L1: 로컬 SQLite + Lifecycle Hooks), 영구 장기기억·의미망 계층(L2: LanceDB 벡터 + PostgreSQL/pgvector 지식 그래프 + 온톨로지 + 불변 공유 원장), 및 전전두엽 메타인지·형식검증 계층(L3)을 역할 분리 융합하되, 에빙하우스(Ebbinghaus) 망각곡선 기반 능동적 망각, 이중 시간축(Bi-Temporal) 충돌 태거 기반 순행 간섭 차단, 헤브 가소성(Hebbian Plasticity) 동시 발화 가중치 라우팅 및 오프라인 수면 응고(Dreaming: NREM + SleepGate + Active Forgetting + REM 시냅스 하향조절) 사이클을 결합한 AI 에이전트 인지 메모리 운영체제에 관한 것이다.

---

### 【배경기술】
종래의 대규모 언어 모델(LLM) 기반 코딩·자율 에이전트는 매 세션이 종료될 때마다 작업 맥락을 상실하는 무상태(Stateless) 한계를 가지며, 이를 보완하기 위해 도입된 종래의 단순 벡터 검색 증강 생성(RAG) 방식은 다음과 같은 구조적 결함을 겪고 있다.

첫째, 휘발성 소스코드 청크와 영구 보존되어야 할 아키텍처 결정·검증 사실이 단일 벡터 DB에 혼재됨으로써 장기 기억 저장소가 코드 노이즈로 오염되고 검색 정밀도가 급락한다.

둘째, 종래의 에이전트 메모리 시스템은 오래된 사실과 최신 결정이 충돌할 때 이를 시간축 상에서 구분하지 못하여, 과거의 폐기된 결정이 현재의 추론을 방해하는 ‘순행 간섭(Proactive Interference)’ 현상을 유발한다.

셋째, 모든 작업 로그를 무제한 누적 저장하는 방식은 토큰 비용과 검색 지연을 기하급수적으로 증가시키며, 사용 빈도와 중요도에 따른 선택적 망각 및 시냅스 강화 메커니즘이 부재하여 반복 수행되는 전문 절차(Skill)에 대한 라우팅 효율이 개선되지 않는다.

넷째, 종래의 로컬 DuckDB 기반 코드 인덱싱 서버는 Windows 등 엄격한 파일 핸들 잠금 정책을 가진 운영체제에서 연결 해제 시 `DuckDBInstance` 핸들이 즉시 반환되지 않아 동일 프로세스 재접근 및 테스트 teardown 시 `IO Error` / `EBUSY` 교착을 일으키는 실무적 장애가 존재하였다.

---

### 【발명의 내용】

#### 【해결하고자 하는 과제】
1. 실시간 코드 탐색(L0 감각피질), 단기 에피소드 자동 수집(L1 해마), 영구 검증 지식·온톨로지(L2 측두엽 신피질), 메타인지·형식검증(L3 전전두엽), 전문 스킬 실행(기저핵·소뇌), 영역 간 라우팅(뇌량·시상)을 6개 뇌 영역으로 분리·융합하여 메모리 오염과 중복을 원천 차단하는 아키텍처 제공.
2. 단기 에피소드(L1)에서 장기 기억(L2)으로의 승격 시 `<private>` 보안 필터, 최소 정보량 게이트, SHA-256 중복 차단 및 메타인지 검증 스테이징을 거치도록 하여 불변 원장(`LOCKED_DO_NOT_REPROVE`)의 무결성을 보장하는 브릿지 제공.
3. 모든 승격 기억에 이중 시간축(`valid_from`, `valid_until`, `supersedes`)을 부여하고 동일 프로젝트·유형 내 의미 중복(Jaccard 유사도 임계치 초과) 시 기존 기억을 자동 만료(`SUPERSEDED`)시켜 순행 간섭을 해소하는 방법 제공.
4. 유형별 안정도($S_0$)와 재호출 횟수(`access_count`) 기반의 에빙하우스 유지율 $R(t) = e^{-t / S}$를 산출하여 저신호·만료 기억을 별도 아카이브로 능동적 망각(Active Forgetting)시키는 장치 제공.
5. 동시 발화된 뇌 영역 쌍 및 스킬의 연결 가중치를 강화하는 헤브 가소성(Hebbian Plasticity)과, 오프라인 수면 응고(`dream`) 시 가중치 폭주를 방지하는 시냅스 하향조절(Homeostatic Synaptic Downscaling, 예: $0.98\times$)을 결합한 적응형 인지 라우터 제공.
6. 로컬 DuckDB 코드 컨텍스트 엔진(L0)의 종료 시 `DuckDBConnection.closeSync()`와 `DuckDBInstance.closeSync()`를 연속 호출하여 Windows 환경의 파일 핸들 잠금 교착을 해소하는 안정적 로컬 MCP 런타임 제공.

---

### 【특허청구범위】

#### 【청구항 1】 (독립항: 뇌 6영역 기반 4계층 하이브리드 AI 에이전트 메모리·컨텍스트 융합 시스템)
인공지능 에이전트의 기억, 사고 및 절차적 스킬 실행을 통합 관리하는 컴퓨팅 시스템에 있어서,  
대상 Git 저장소의 소스코드, 추상 구문 트리(AST) 심볼, 파일 의존성 그래프 및 커밋 공동 변경(Co-change) 이력을 로컬 분석형 데이터베이스(DuckDB)에 실시간 인덱싱하여 최소 토큰 코드 스니펫을 제공하는 **감각피질 계층(L0)**;  
에이전트의 도구 호출 및 세션 생명주기 훅(Lifecycle Hook)을 통해 작업 관찰 및 시행착오를 로컬 데이터베이스(SQLite)에 자동 기록하되, 외부 클라우드 동기화 및 중복 벡터 인덱싱이 차단된 로컬 전용 가드로 동작하며 인덱스→타임라인→상세의 3단계 점진적 회상을 제공하는 **해마 계층(L1)**;  
검증된 장기 사실 원장, 의미 벡터 저장소(LanceDB), 온톨로지 그래프 및 관계형 벡터 데이터베이스(PostgreSQL/pgvector)를 포함하여 영구 지식을 보존하는 **측두엽 신피질 계층(L2)**;  
메타인지 지식 저장소, 형식 검증 엔진 및 불변 원칙 대조기를 포함하여 추론의 환각을 억제하고 기억 승격의 적정성을 판정하는 **전전두엽 계층(L3)**;  
복수의 도메인 특화 실행 도구 및 절차적 스킬 명세(Skill)를 저장·실행하는 **기저핵·소뇌 실행 계층**; 및  
입력 질의를 상기 6개 영역 중 적어도 하나로 매핑하고, 상기 해마 계층(L1)의 고가치 관찰만을 선별하여 상기 측두엽 신피질 계층(L2)의 스테이징 원장으로 승격하는 **뇌량·시상 융합 브릿지**;  
를 포함함을 특징으로 하는 4계층 하이브리드 AI 에이전트 메모리·컨텍스트 융합 시스템.

#### 【청구항 2】 (종속항: 이중 시간축 기반 순행 간섭 해소 방법)
제1항에 있어서, 상기 뇌량·시상 융합 브릿지는,  
상기 해마 계층(L1)으로부터 추출된 신규 관찰 레코드에 유효 시작 시각(`valid_from`), 유효 종료 시각(`valid_until`) 및 대체 대상 식별자(`supersedes`)를 포함하는 이중 시간축(Bi-Temporal) 메타데이터를 부여하고,  
동일 프로젝트 및 동일 관찰 유형 내의 기존 활성 레코드와의 토큰 집합 유사도(Jaccard Similarity)가 미리 정해진 충돌 임계치 이상이면서 내용 해시(SHA-256)가 상이한 경우, 상기 기존 활성 레코드의 `valid_until`에 현재 시각을 기록하여 `SUPERSEDED` 상태로 전환하고 상기 신규 관찰 레코드의 `supersedes` 필드에 기존 레코드 식별자를 연결함으로써 순행 간섭(Proactive Interference)을 해소함을 특징으로 하는 시스템.

#### 【청구항 3】 (종속항: 에빙하우스 망각곡선 기반 능동적 망각)
제1항 또는 제2항에 있어서, 상기 뇌량·시상 융합 브릿지는,  
관찰 유형별 기본 안정도 $S_0$ 및 누적 재호출 횟수(`access_count`)로부터 기억 안정도 $S = S_0 \cdot (1 + \alpha \cdot \text{access\_count})$를 산출하고, 경과 일수 $t$에 따른 기억 유지율 $R(t) = e^{-t / S}$를 계산하여,  
상기 유지율 $R(t)$가 망각 임계치 미만이거나 `SUPERSEDED` 상태이면서 일정 기준 미만으로 감쇠된 기억을 활성 큐에서 분리하여 별도의 망각 아카이브 저장소(`archived_forgetting.jsonl`)로 이관함을 특징으로 하는 시스템.

#### 【청구항 4】 (종속항: 헤브 가소성 기반 뇌 영역·스킬 라우팅 및 시냅스 하향조절)
제1항에 있어서, 상기 뇌량·시상 융합 브릿지는,  
질의 처리 과정에서 동시 활성화된 뇌 영역 쌍(`region_a <-> region_b`) 및 실행된 절차적 스킬의 연결 가중치를 작업 성패에 따라 갱신하는 헤브 가소성(Hebbian Plasticity) 가중치 저장소를 구비하되,  
후속 질의 라우팅 시 트리거 매칭 수와 해당 영역의 헤브 가중치의 곱으로 활성 우선순위를 산출하고 스킬 목록을 헤브 가중치 내림차순으로 정렬하며,  
오프라인 수면 응고 단계에서 전체 헤브 가중치에 기준값(1.0) 방향으로 수렴하는 시냅스 하향조절 계수(Homeostatic Downscaling Factor, $0 < \gamma < 1$)를 곱하여 가중치 폭주를 방지함을 특징으로 하는 시스템.

#### 【청구항 5】 (독립항: AI 에이전트 오프라인 수면 응고(Dreaming) 처리 방법)
컴퓨터 프로세서에 의해 수행되는 AI 에이전트 기억 응고 방법에 있어서,  
(a) 단기 에피소드 저장소(L1)에서 워터마크 이후의 신규 관찰을 스캔하고 민감 태그(`<private>`), 최소 정보량 및 SHA-256 중복 필터를 적용하여 승격 후보를 추출하는 NREM 선별 단계;  
(b) 상기 승격 후보와 기존 스테이징 기억 간의 이중 시간축 충돌을 탐지하여 구 기억을 만료 처리하고 대체 관계를 기록하는 SleepGate 충돌 해소 단계;  
(c) 전체 스테이징 기억에 대해 에빙하우스 망각곡선 기반 유지율 $R(t)$를 재계산하여 임계치 미만의 기억을 망각 아카이브로 분리하는 능동적 망각 단계; 및  
(d) 뇌 영역 및 스킬 간 헤브 가소성 가중치에 시냅스 하향조절을 적용하고 통합 수면 응고 리포트를 기록하는 REM 정규화 단계;  
를 순차적으로 수행함을 특징으로 하는 오프라인 수면 응고(Dreaming) 처리 방법.

#### 【청구항 6】 (종속항: 로컬 DuckDB 인스턴스 즉시 해제 기반 Windows MCP 안정화)
제1항에 있어서, 상기 감각피질 계층(L0)의 로컬 분석형 데이터베이스 클라이언트는,  
데이터베이스 종료 시 WAL 체크포인트(`CHECKPOINT`)를 수행한 직후 연결 객체의 동기 종료(`connection.closeSync()`)에 이어 인스턴스 객체의 동기 종료(`instance.closeSync()`)를 연속 호출함으로써, 운영체제의 파일 핸들 잠금 해제를 가비지 컬렉션(GC)에 의존하지 않고 즉시 완료하여 동일 프로세스 내 재접속 및 동시 MCP 세션 기동 시의 파일 잠금 오류를 방지함을 특징으로 하는 시스템.

---

### 【발명의 상세한 설명 및 구현 실시예】

#### 1. 시스템 아키텍처 (6개 뇌 영역 매핑)
| 뇌 영역 | 계층 | 핵심 컴포넌트 | 기억 저장소 / 백엔드 |
| --- | --- | --- | --- |
| 감각·시지각 피질 | L0 | KIRI MCP (`v0.27.0`), CUA, Artemis | `D:\kiri\var\axon-quantum.duckdb` |
| 해마 (Hippocampus) | L1 | Claude-Mem (`v17.2.2`, Local-Only Guard) | `~/.claude-mem/claude-mem.db` |
| 측두엽 신피질 | L2 | AXON MemoryOS, gbrain, Graphify | `ontology.db`, `LanceDB`, `gbrain-postgres:5433`, `daily_proven_ledger.jsonl` |
| 전전두엽 (PFC) | L3 | AXON Metacognitive Engine, Astra Formal Verify | `meta_knowledge_store.db`, Sovereign Principles |
| 기저핵·소뇌 | EXEC | 도메인 전문 MCP (EDA, CAD, Solid, Art, FL Studio) | `skills/*/SKILL.md` |
| 뇌량·시상 | BUS | AXON Brain Fusion Bridge v2.0 | `brain_router.json`, `hebbian_weights.json`, `axon_fusion_bridge.py` |

#### 2. 실측 검증 결과 (Windows 11 / Local Real Execution, 2026-12-04)
1. **L0 KIRI Windows 패치 및 풀 인덱싱 검증**:
   - `D:\kiri\src\shared\duckdb.ts`의 `close()`에 `instance.closeSync()` 추가 및 재빌드 완료.
   - `D:\axon-양자기술` 저장소 169개 파일 풀 인덱싱, DuckDB FTS 빌드, GraphMetrics 계산, Git Co-change 분석(20 commits, 134 edges) 정상 완료(`exit 0`).
   - MCP stdio 프로토콜 `tools/list` 6종(`context_bundle`, `semantic_rerank`, `files_search`, `snippets_get`, `deps_closure`, `hybrid_search`) 응답 검증 완료.
2. **L1 Claude-Mem 로컬 전용 가드 및 SQLite 검증**:
   - `CLAUDE_MEM_TELEMETRY_ENABLED=false`, `CLAUDE_MEM_CLOUD_SYNC_ENABLED=false`, `CLAUDE_MEM_CHROMA_ENABLED=false` 적용.
   - SQLite 테스트 스위트 419건 중 410건 통과, MCP `tools/list` 응답 검증 완료.
3. **v2.0 뇌과학 메커니즘 자체 검증 (`selftest` & `dream --apply`)**:
   - 에빙하우스 감쇠: `fresh=1.0`, `stale=0.0` (PASS)
   - 이중 시간축 충돌 해소: `bitemporal_conflict_resolved=1`, `superseded_id=FUSION-CM-1-aaaa1111` (PASS)
   - 능동적 망각 분리: `kept=1`, `forgotten=1` (PASS)
   - 헤브 가소성 강화 및 REM 시냅스 하향조절(`0.98×`): 3영역 / 3 공활성 엣지 / 3 스킬 정상 반영 및 `last_dream_report.json` 생성 완료.
   - AXON 불변 공유 원장 커밋: `AXON-4TIER-MEMORY-FUSION-KIRI-CLAUDEMEM-20261204`, `AXON-BRAIN-FUSION-V2-NEUROSCIENCE-SOTA-20261204`.

