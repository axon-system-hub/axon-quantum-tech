---
name: axon-brain-fusion
description: Human-brain-inspired cognitive routing protocol connecting AXON's 4-tier memory (L0 KIRI, L1 Claude-Mem, L2 AXON LanceDB/gbrain/Ontology, L3 Metacognition) with domain skills. Use when deciding where to search, store, verify, promote, or execute across AXON's memory and skill ecosystem.
---

# AXON Brain Fusion Protocol

Treat the AXON ecosystem as a single integrated brain with 6 functional regions so memory never duplicates, code chunks never pollute long-term knowledge, and every task activates the right memory, reasoning, and skill path.

## 1. Brain Region Map

| Brain Region | Layer | Role | Primary Memory / MCP | Connected Skills |
| --- | --- | --- | --- | --- |
| **Sensory Cortex (감각피질)** | **L0** | Real-time codebase, AST symbols, Git co-change, screen/device perception | `kiri` (`context_bundle`, `deps_closure`, `hybrid_search`), `cua-driver`, `artemis` | `tri-fusion-control`, `cua-app-debugger`, `reverse-engineer-anything`, `axon-model-rea` |
| **Hippocampus (해마)** | **L1** | Short-term episodic buffer & consolidation into long-term memory | `claude-mem` (`search` -> `timeline` -> `get_observations`, `save_memory`) + `D:\AxonMemoryOS\fusion\axon_fusion_bridge.py` | `axon-brain-fusion` |
| **Temporal Neocortex (측두엽 신피질)** | **L2** | Permanent verified facts, semantic vectors, knowledge graphs, Engram, Obsidian visual graph | `axon-memory-os` (`lancedb_search/ingest`, `ontology_*`, `get/commit_daily_proven_fact`, `gbrain_status`), `axon-core`, `graphify`, `obsidian` (`vault`, `create_document_with_properties`) | `axon-ontology-ssot`, `axon-modular-lego-engine` |
| **Prefrontal Cortex (전전두엽)** | **L3** | Planning, metacognition, hallucination gating, formal verification, principles | `axon-memory-os` (`astra_formal_verify`, `get_sovereign_principles`, `fable_self_repair_contract`), `exaone` | `axon-metacognitive-engine`, `axon-native-compute`, `axon-jacobian-sota-quant`, `axon-mlqt-ntc-openshell` |
| **Basal Ganglia & Cerebellum (기저핵·소뇌)** | **EXEC** | Specialized procedural execution with low cognitive overhead | `axon-ai-eda-studio`, `cadcraft`, `solidcraft`, `artcraft`, `axon_flstudio`, `rea` | Domain skills (`cadcraft-*`, `solidcraft-*`, `kpop-flstudio`, `artcraft-multimodal-studio`, `webapp-testing`, `frontend-design`, etc.) |
| **Corpus Callosum & Thalamus (뇌량·시상)** | **BUS** | Cross-region routing & multi-agent memory sync | `axon-core:routing`, `axon-memory-os:swarm_sync/broadcast`, `D:\AxonMemoryOS\fusion\brain_router.json` | `axon-brain-fusion` |

## 2. Standard 6-Step Cognitive Loop

1. **Perceive (L0 Sensory Cortex)**: For code/repo tasks, query `kiri` (`context_bundle` / `deps_closure`) first instead of dumping raw files into long-term memory.
2. **Recall Episodic (L1 Hippocampus)**: When resuming recent work, use `claude-mem` progressive disclosure (`search` -> `timeline` -> `get_observations` only for filtered IDs).
3. **Recall Semantic (L2 Neocortex)**: Check `get_daily_proven_facts` and `lancedb_search` / `ontology_context` so already-proven facts (`LOCKED_DO_NOT_REPROVE`) are never re-proven.
4. **Deliberate & Verify (L3 Prefrontal Cortex)**: Apply `axon-metacognitive-engine` and sovereign principles before committing architectural changes or promoting memories.
5. **Execute Skill (Basal Ganglia / Cerebellum)**: Load the matched domain skill (`SKILL.md`) and execute deterministically.
6. **Consolidate (Hippocampus -> Neocortex)**:
   - Run `python D:\AxonMemoryOS\fusion\axon_fusion_bridge.py promote --apply` to filter high-signal L1 observations (`decision`, `bugfix`, `feature`, `discovery`, `refactor`, `architecture`) into the AXON staging ledger.
   - Commit verified milestones directly via `lancedb_ingest` and `commit_daily_proven_fact`.

## 3. Neuroscience SOTA Mechanisms (v2.0)

- **Ebbinghaus / FSRS Decay & Active Forgetting** (`ZenBrain`, `SCM` arXiv:2604.20943): computes $R(t) = e^{-t / S}$ per staged observation and archives low-retention entries (`< 0.25`) into `archived_forgetting.jsonl`.
- **Bi-Temporal Versioning & SleepGate Conflict Resolution** (`Graphiti`, `SleepGate` arXiv:2603.14517): tracks `valid_from`, `valid_until`, and `supersedes` to eliminate proactive interference when newer decisions replace older ones.
- **Hebbian Plasticity & Homeostatic Synaptic Downscaling** (`EngramRAG`): strengthens co-activated brain regions and skills in `hebbian_weights.json`, ranks `route` recommendations by Hebbian weight, and gently downscales (`0.98x`) during `dream`.
- **Offline Dreaming Consolidation** (`Sleep-time Compute` arXiv:2504.13171): runs NREM promotion + SleepGate conflict resolution + active forgetting + REM downscaling in a single command.

## 4. Router & Dream CLI

```powershell
python D:\AxonMemoryOS\fusion\axon_fusion_bridge.py status
python D:\AxonMemoryOS\fusion\axon_fusion_bridge.py route "<task description>" --reinforce
python D:\AxonMemoryOS\fusion\axon_fusion_bridge.py reinforce --regions sensory_cortex,prefrontal_cortex --skills axon-native-compute --outcome success
python D:\AxonMemoryOS\fusion\axon_fusion_bridge.py dream --apply
python D:\AxonMemoryOS\fusion\axon_fusion_bridge.py selftest
```
