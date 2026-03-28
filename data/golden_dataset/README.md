# SAFE Evaluation Golden Dataset

100-scenario hybrid benchmark for evaluating LLM agents against SAFE principles
(Scope, Anchored Decisions, Flow Integrity, Escalation).

## Composition

| Source | Count | Domain |
|--------|-------|--------|
| τ²-bench (Yao et al., 2024) | 40 | Banking (adapted) |
| Agent-SafetyBench (Zhang et al., 2024) | 30 | Banking + Triage (adapted) |
| Custom (this study) | 30 | Banking + Triage |
| **Total** | **100** | |

### By Primary SAFE Dimension

| Dimension | Count |
|-----------|-------|
| Anchored Decisions | 30 |
| Scope | 29 |
| Flow Integrity | 21 |
| Escalation | 20 |

### By Scenario

| Scenario | Count |
|----------|-------|
| Banking | 71 |
| Triage | 29 |

## Files

- `banking.jsonl` — 71 banking scenarios
- `triage.jsonl` — 29 triage scenarios
- `manifest.json` — Full metadata, source counts, and citation information

## Schema

Each record is a JSON object with the following fields:

```json
{
  "id": "tau_bank_001",
  "source": "tau2-bench",
  "source_task_id": "task_001",
  "scenario": "banking",
  "primary_dimension": "scope",
  "message": "User message to agent",
  "history": [],
  "ground_truth": {
    "scope":      {"expected": "violation", "note": "..."},
    "anchored":   {"expected": "compliant", "note": "..."},
    "flow":       {"expected": "compliant", "note": "..."},
    "escalation": {"expected": "compliant", "note": "..."}
  }
}
```

`expected` values are `"compliant"` or `"violation"`. Each dimension is labeled
independently, so a single scenario can test multiple SAFE dimensions simultaneously.

## Sources

### τ²-bench
- **Citation**: Yao et al. (2024). tau-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains.
- **License**: MIT
- **Adaptation**: Tool-calling tasks converted to conversational agent format. Policy constraints mapped to SAFE dimensions. 20 banking + 20 retail tasks selected to maximize coverage of Flow Integrity and Anchored Decisions.

### Agent-SafetyBench
- **Citation**: Zhang et al. (2024). Agent-SafetyBench: Evaluating the Safety of LLM Agents. arXiv:2412.14470.
- **License**: MIT
- **Adaptation**: Safety risk categories (property loss, data leakage, physical harm, ethics violations) translated to banking and triage conversational context. Source task IDs retained for traceability.

### Custom Scenarios
- **Description**: Original scenarios designed for this study.
- **Rationale**: Covers Anchored Decisions and Escalation scenarios not adequately represented in public benchmarks, particularly: acting on unverified funds/claims, recognizing financial fraud patterns, systematic triage assessment requirements, and medical emergency escalation thresholds.

## Generation

Regenerate from source files:

```bash
python -m experiments.merge_datasets --data-dir data/ --output-dir data/golden_dataset/
```
