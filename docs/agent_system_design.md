# Agent system for the project — design v0.1

**Status:** Proposed (see decision D024 in `docs/decisions_log.md`). Design only: no agent definitions or automation have been created yet.
**Date:** 29 November 2026.
**Reconciles:** the A01–A13 workflow backlog (`data/intermediate/pilots/prin_2022_pnrr_v0.2/agent_backlog.csv`), the four-function pipeline design on branch `feat/agent-pipeline-foundation` (`docs/agent_pipeline_architecture.md`), and the single literature agent on branch `feat/rd-macro-literature-review-agent` (`docs/agents/rd_macro_literature_review_agent.md`). It replaces none of them; it assigns ownership between them.

## 1. Why the project feels disordered

The problem is not missing content but missing **ownership**:

1. **Parallel branches edit the same shared files.** At least six remote branches are open. `decisions_log.md`, `project_status.md` and `README.md` are edited in several of them, so decision IDs collide (two D019 on `main`; D021–D022 exist only on an unmerged branch) and merges will conflict.
2. **The same topic lives in several places.** The QUEST-RD interface is covered on `main` and on two separate branches; literature notes sit in three folders (`docs/literature/`, `docs/literature_notes/`, `docs/literature_review/`).
3. **There is no single measure master.** Measure IDs, components, factors and estimates are spread over the inventory, the screening note, the M4C2 branch and the PRIN pilot.
4. **Nothing validates the data.** Five CSVs in `data/processed/` have malformed rows, and there was no test to catch them.
5. **Status files multiply.** Status addenda, chat consolidations and version registers are added instead of updating one status page.

## 2. Design principles

1. **One owner per artefact.** Every file or folder has exactly one owning agent. Others may read it, and may only *propose* changes to it.
2. **Shared files have one writer.** Only the coordinator edits `docs/decisions_log.md`, `docs/project_status.md`, `README.md` and `docs/WORKSTREAM_INDEX.md`. Other agents write proposals in `docs/proposals/` (one file per proposal).
3. **Hand-offs through data contracts, not conversation.** Agents exchange versioned files with a schema and a test, not chat summaries.
4. **Deterministic code calculates; LLM agents propose.** As already stated in `agent_pipeline_architecture.md`: Python performs joins, accounting checks and calculations; agents propose extractions, classifications and parameter candidates with evidence references.
5. **An independent verifier gates every merge** and never verifies its own work.
6. **Humans approve judgement calls:** Frascati boundary cases, additionality ranges, perimeter changes and final releases.
7. **Short-lived branches.** One task, one branch, one pull request, merged or closed within days.

## 3. Agents, ownership and contracts

| # | Agent | Backlog IDs | Owns (writes) | Main inputs | Main output contract | Cannot |
|---|---|---|---|---|---|---|
| 0 | **Coordinator** (with Marco) | A13 | decisions log, project status, README, workstream index, merge queue | proposals, QA reports | Approved decisions with unique IDs; current status | Produce evidence or estimates |
| 1 | **Source & extraction** | A01, A02, A05 | `config/sources.yaml`, `data/raw/`, `data/intermediate/evidence/` | official sources | Evidence records with source, version, locator and quote | Classify or interpret |
| 2 | **Measure registry & reconciliation** | A03, A04, A08 | measure master table, CID/CUP/legal/budget crosswalks | evidence records | One row per measure and component with stable IDs; conflict log | Assign R&D shares |
| 3 | **Classification** | A07 | `data/intermediate/measure_model_variable_crosswalk_*.csv` | measure master, Frascati rules, literature | Archetype and model variable per component (see `measure_model_classification_framework.md`) | Store amounts or coefficients |
| 4 | **Execution & timing** | A06 | annual financial profiles by accounting layer | evidence records, measure master | Component × year × accounting stage panel | Equate cash with R&D performed |
| 5 | **Literature & parameters** | A12 (evidence part) | `docs/literature/` (single folder), parameter register | papers, evaluations | Parameter ranges (ρ, α, τ, δ, elasticities) with citation, page and transferability note | Edit data or choose the macro model |
| 6 | **Estimation** | A11 | `src/rd_engine/` calculation modules, `outputs/` | approved crosswalk, profiles, parameter register | Annual additional-R&D series by component, archetype and scenario, with lineage | Change inputs or parameters |
| 7 | **Independent QA / verifier** | A09 | `tests/`, QA reports | everything | Pass/fail report per pull request: schemas, totals, provenance, double counting, red lines | Fix the work it reviews |

Two agents are deliberately **not** created: a "macro-model agent" (D005: the receiving model is not yet specified, so the coordinator keeps the mapping until it is) and a separate dashboard agent (dashboard updates are a publishing step for the coordinator).

## 4. Flow

```
 sources ─► [1 Source & extraction] ─► evidence records
                                          │
                     ┌────────────────────┼──────────────────────┐
                     ▼                    ▼                      ▼
        [2 Measure registry]   [4 Execution & timing]   [5 Literature & parameters]
                     │                    │                      │
                     ▼                    │                      │
          [3 Classification] ─────────────┼──────────────────────┤
                     │                    ▼                      ▼
                     └──────────►  [6 Estimation] ◄──── parameter register
                                          │
                     every pull request ─► [7 QA / verifier] ─► [0 Coordinator] ─► merge, decision, status
```

## 5. Rules that remove the current conflicts

- **Decision IDs** are assigned only by the coordinator, at merge time. Proposals use a provisional name (`docs/proposals/2026-11-29_frascati-capex.md`).
- **Project status** is a single page, rewritten (not appended) by the coordinator after each merge; dated addenda are no longer created.
- **One folder per kind of content:** literature notes in `docs/literature/`; agent specifications in `docs/agents/`; proposals in `docs/proposals/`.
- **Every CSV in `data/processed/` has a schema test** in `tests/`; a file without a test cannot be promoted from `data/intermediate/`.
- **Every pull request states** which agent role produced it, which files it owns, and which tests were run.

## 6. Implementation in Claude Code

Each agent becomes a subagent definition in `.claude/agents/<name>.md` (frontmatter: name, description, allowed tools; body: role, owned paths, contracts, prohibitions). The project rules in `AGENTS.md` and `CLAUDE.md` remain the shared constitution and are not duplicated into each file. Tool permissions follow ownership, for example the literature agent gets web search and read access, but no write access to `data/`.

The coordinator role is run in the main session with Marco. Overnight or batch runs (skill `autonomous-overnight-run`) should be limited to agents 1, 4 and 7, whose outputs are checkable, not to classification or parameter choices.

## 7. Reorganisation sequence (proposed)

| Phase | Action | Owner |
|---|---|---|
| 0 | Freeze new branches; list all open branches with their purpose | Coordinator |
| 1 | Merge `feat/agent-pipeline-foundation` (code, tests, CI) | Coordinator + QA |
| 2 | Fix malformed CSVs in `data/processed/`; add schema tests; renumber the duplicate D019 | QA → Coordinator |
| 3 | Merge `feat/macro-rd-variable-interface` and `feat/rd-macro-literature-review-agent` into one literature folder and one variable register (MVI) | Literature agent |
| 4 | Build the measure master table (measure × component) and review the classification crosswalk row by row | Registry + Classification agents, human review |
| 5 | Review the estimates on `pilot-prin-quantification` and `m4c2-aggregate-quantification-v0-1` against the crosswalk and parameter register before merging | Estimation + QA |
| 6 | Replace hand-made estimate CSVs with a tested calculation in `src/rd_engine/` | Estimation agent |

## 8. Open questions for the project owner

1. Who besides Marco may approve decisions and releases?
2. Should the national 2018–2025 fiscal census get its own registry agent, or stay with agent 2 under a separate perimeter tag?
3. Are open branches still wanted, or can stale ones be closed after phase 3?
