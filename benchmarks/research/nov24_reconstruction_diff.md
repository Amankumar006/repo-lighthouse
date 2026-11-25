# November 24 Point-in-Time Differential Validation Report

**Validation Timestamp ($T_0$):** `2026-11-24T08:31:11.953669+00:00`  
**Execution Date:** 2026-11-25  
**Script:** `scripts/historical_collector.py --validate-nov24`  
**Raw Artifact:** [nov24_reconstruction_diff.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/research/nov24_reconstruction_diff.json)  
**Overall Result:** **PASS (`all_passed: true`)**

---

## Summary Results

The historical point-in-time reconstructor (`src/replay/collector.py`, `src/replay/reconstructor.py`) reconstructed all three Phase 1 repositories at the exact frozen Day 1 timestamp (`2026-11-24T08:31:11.953669+00:00`) purely from live read-only GitHub GraphQL/REST history and diffed the reconstructed open items against frozen [delgan_loguru_t0.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/snapshots/delgan_loguru_t0.json), [fastapi_typer_t0.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/snapshots/fastapi_typer_t0.json), and [pallets_flask_t0.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/snapshots/pallets_flask_t0.json):

| Repository | Frozen Open Items | Reconstructed Open Items | Exact | Reconstructed | Tainted | Missing / Extra | Title / Label / Type Mismatches | Sample Comment Count Mismatches | Sample PR Check Mismatches | Head Commit & Latest Release Match | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Delgan/loguru` | `255` | `255` | `254` | `1` | `0` | `0 / 0` | `0 / 0 / 0` | `0` | `0` | `true / true` | **PASS** |
| `fastapi/typer` | `47` | `47` | `47` | `0` | `0` | `0 / 0` | `0 / 0 / 0` | `0` | `0` | `true / true` | **PASS** |
| `pallets/flask` | `4` | `4` | `4` | `0` | `0` | `0 / 0` | `0 / 0 / 0` | `0` | `0` | `true / true` | **PASS** |
| **Total** | **`306`** | **`306`** | **`305`** | **`1`** | **`0`** | **`0 / 0`** | **`0 / 0 / 0`** | **`0`** | **`0`** | **`100%`** | **ALL PASSED** |

---

## Notable Verified Reconstructions & Fixes Exercised

1. **Lifecycle & Label Time-Travel Inversion (`Delgan/loguru`):**
   - Item(s) created after $T_0$ (e.g., `#1549`–`#1552`) were excluded cleanly.
   - Item `#1548` (open at $T_0$, then closed as `COMPLETED` and labeled `enhancement` post-$T_0$) was replayed from GraphQL timeline events back to `"state_at_t0": "open"` with the post-$T_0$ label stripped (`reconstructed_count = 1`).
2. **Schema & Completeness Bugs Caught Before Full Collection:**
   - Fixed GitHub GraphQL timeline union/enum naming (`RenamedEvent` / `RENAMED_EVENT` $\to$ `RenamedTitleEvent` / `RENAMED_TITLE_EVENT`).
   - Added `createdAt` selection on `CommentDeletedEvent` so pre-$T_0$ deletions do not falsely taint snapshots while post-$T_0$ (or timestamp-missing) deletions remain strictly excluded.
   - Fixed `reviews_at_t0: None` handling on issues in `apply_shared_input_digest`.
   - Added pagination for $>100$ comments and $>50$ PR reviews plus automatic `is:issue`/`is:pr` splitting if GitHub Search approaches the 1,000-result cap.
