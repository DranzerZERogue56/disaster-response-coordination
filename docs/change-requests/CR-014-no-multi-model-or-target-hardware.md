# CR-014: Several or larger locally hosted models, and the target-hardware work (REJECT)

> Wording drafted by the assistant from the repository record and approved by the author on 2026-12-10; the author's own notes below are kept word for word.

| Field | Value |
|---|---|
| Raised by | Ben (Dranzer Rogue) |
| Date raised | 2026-11-15 |
| Baseline affected | spec-baseline-v1.0: the requirements that name a 24 GB GPU (RTX 3090/4090) and a local model: FR-INFER-02, NFR-PERF-01; `docs/architecture.md` section 9 (a primary model plus a smaller model) |
| Trigger | Reviewing CR-011 (the Ollama client): whether to host several models, or models large enough for the specified hardware |

## What would have changed (facts, assistant)
- Several locally hosted models would mean using the second ("smaller") tier of the fallback chain with a separately hosted model, and larger primary models. The client already supports a second model as an optional setting (`OLLAMA_SMALLER_MODEL`), which is empty by default.
- This laptop (measured 2026-11-15): Intel Core i5-12450H, 63.7 GB RAM, NVIDIA GeForce GTX 1650 (video memory not measured). The requirements name a 24 GB RTX 3090 or 4090. Models present on the machine: `qwen3:1.7b` (about 1.4 GB), `phi4-mini` (about 2.5 GB), `smollm2:360m` (about 0.7 GB).
- FR-INFER-02 and NFR-PERF-01 already stay "unverified on target hardware" in the test plan (section 2) and in `docs/rc-exit-criteria.md` line 1. Rejecting this change does not move those two; it records why.

## Ben's disposition (expanded from his words)

| Field | Value |
|---|---|
| Disposition | **REJECT** |
| Decided by | Ben (Dranzer Rogue) |
| Date | 2026-11-15 (the date of the decision, confirmed by the author on 2026-12-10) |
| What is accepted instead | One demo model right now, `qwen3:1.7b`, which this laptop can host. |
| Rationale | I cannot host models big enough to justify several of them or a large one, so I am rejecting the hardware-target sections in exchange for something feasible. The rest of the model work I accept (CR-011). |
| Reversal | Rejected, not deferred. It would be reopened only if suitable hardware becomes available (assistant; approved by the author on 2026-12-10) |

## Impact assessment

| Line | Assessment |
|---|---|
| Cost (hours) | None: nothing is built; the decision saves the hours that hosting several or larger models would have cost |
| Blast radius | FR-INFER-02 and NFR-PERF-01 stay unverified on target hardware (test plan section 2, `docs/rc-exit-criteria.md`); `docs/architecture.md` section 9 describes one demo model plus an optional smaller second tier |
| Risk if rejected, and risk if accepted | If rejected: two Must requirements are disclosed as unverified (README, release notes, defect log). If accepted: a 24 GB GPU would have been needed and was not available |

## Point settled by Ben on 2026-11-15
On 2026-11-12 Ben asked for `smollm2:360m` as a smaller second tier. That fits "one demo model" only if the second tier stays a disabled option. **Ben's decision (2026-11-15, in chat, to be rewritten in his words): it stays as a disabled option** (`OLLAMA_SMALLER_MODEL`, empty by default; it was a one-time-use model).

## Ben's notes as written (verbatim, 2026-11-15)

> I'm rejecting using multiple local hosted models in exchange for 1 demo model right now, as I cannot host big enough models, so we are rejecting the hardware sections in exchange for something more feasible. But I'm accepting most of the other items currently.

## Applied
- [x] Wording approved by the author on 2026-12-10
- [x] Row in the `CHANGELOG.md` change table
- [x] Marked in `docs/requirements.md` where FR-INFER-02 and NFR-PERF-01 name the target hardware (with date and this CR)
