# 📏 Process Supervision (PRM) & CoT Evaluation Rubrics

This document defines the quality assurance standards and error taxonomy used to audit Chain-of-Thought (CoT) traces in `dataset/cot_prm_benchmark.jsonl`.

---

## 1. Step-Level Classification Labels

Every intermediate reasoning step `[S1, S2, ..., Sn]` is audited independently and assigned one of three states:

| Label | Definition | Impact on Training |
| :--- | :--- | :--- |
| **`CORRECT`** | The step is factually accurate, logically valid, and follows directly from prior premises. | Positive reward signal (+1). |
| **`FLAWED`** | The exact step where a logical fallacy, calculation error, hallucination, or constraint breach first occurs (**First Error Step**). | Negative reward signal (-1); primary target for PRM penalty. |
| **`PROPAGATED_ERROR`** | A subsequent step that applies valid logic *only* to a false premise inherited from an earlier `FLAWED` step. | Neutral/Masked in PRM to avoid penalizing valid deduction on corrupted state. |

---

## 2. Reasoning Failure Taxonomy

* **`BASE_RATE_NEGLECT`**: Ignoring prior probabilities when evaluating conditional statistics.
* **`FALSE_PREMISE_ACCEPTANCE`**: Failing to challenge an impossible or contradictory assumption embedded in the user prompt.
* **`CONSTRAINT_DRIFT`**: Losing track of negative or structural constraints (e.g., banned letters, exact word counts) midway through generation.
* **`UNFAITHFUL_COT`**: Reaching a correct final conclusion through invalid or disconnected intermediate steps.
* **`CAUSAL_REVERSAL`**: Confusing correlation or reverse causality with direct causal mechanisms.

---

## 3. Golden SFT Rewrite Standards (1–5 Scale)

All `golden_cot_response` entries in this repository meet **Score 5 (Publication/Training Grade)**:
1. **Atomic Steps:** Each reasoning step performs one verifiable logical or mathematical operation.
2. **Explicit Verification:** Before outputting the final answer, the trace explicitly self-checks all negative and formatting constraints.
3. **Zero Fluff:** Eliminates conversational filler, hedging, and redundant restatements.
