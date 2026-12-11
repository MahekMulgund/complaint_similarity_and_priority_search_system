# Mahek – Development Log

## Issue and Fix Log

| Date | Engine / Module | Issue or Task Description | How I Fixed / Implemented It |
|---|---|---|---|
| 02-12-2026 | Module 4 – Priority Calculation Engine | Priority calculation required standardized formulas, configurable weights and priority classifications. | Implemented the priority calculation logic in `app/services/pipeline.py` using count, severity, affected users and recency factors. Applied the configured weights (0.35, 0.25, 0.25 and 0.15) and priority classifications (Low, Medium, High and Critical). |
| 02-12-2026 | Module 4 – Input Validation | Invalid inputs could affect the correctness of priority calculations. | Added validation for count, severity, affected users, timestamps and priority weight configuration. Also added a check to reject a `current_time` earlier than `created_at`. |
| 02-12-2026 | Module 3 – Text Preprocessing | Complaint text needed normalization before similarity processing. | Created `app/services/text_preprocessing.py` to combine complaint title and description, convert text to lowercase, remove punctuation, tokenize using NLTK, remove English stopwords and apply Porter stemming. |
| 02-12-2026 | Module 3 – NLTK Resource Validation | Required NLTK resources must be available before preprocessing can run. | Implemented `ensure_nltk_resources()` to verify required resources and raise a clear error if they are missing, without automatically downloading resources at runtime. |
| 02-12-2026 | Module 3 and Module 4 – Unit Testing | Implemented functionality needed unit testing to verify expected behavior and input validation. | Created and executed unit tests for text preprocessing and priority calculation. All 18 tests passed in the recorded execution. |
| 03-12-2026 | Module 3 – TF-IDF Vectorization | Preprocessed complaint text needed to be converted into numerical vectors for similarity comparison. | Created `app/services/tfidf_vectorization.py` using Scikit-learn's TfidfVectorizer. Implemented vocabulary learning, TF-IDF vector generation, transformation of new complaints and input validation. Executed 9 unit tests; all passed. |

| 03-12-2026 | Module 3 – Cosine Similarity | TF-IDF complaint vectors needed to be compared to identify how similar complaints are. | Created `app/services/cosine_similarity.py` using Scikit-learn's `cosine_similarity`. Implemented pairwise similarity calculation, individual complaint comparison, input validation and error handling. Created 12 unit tests in `tests/test_cosine_similarity.py`; all 12 tests passed successfully. |


### 03-12-2026 – Module 3: Similarity Decision

**Work completed:**
- Created `app/services/similarity_decision.py`.
- Implemented similarity threshold-based grouping decisions.
- Scores greater than or equal to the threshold return `Merged`.
- Scores below the threshold return `New Group`.
- Added validation for invalid data types and score ranges.
- Kept the component independent of database and pipeline integration.

**Testing:**
- Created `tests/test_similarity_decision.py`.
- Executed 15 unit tests.
- Passed: 15
- Failed: 0
- Errors: 0

**Status:** Completed and independently tested.


| 04-12-2026 | Module 3 – Similarity Matching | The system needed to identify the existing complaint with the highest cosine similarity score and determine whether it meets the configured threshold for merging. | Created `app/services/similarity_matching.py`. Implemented highest similarity score selection, corresponding complaint ID identification, threshold-based grouping decisions using the Similarity Decision component, input validation and error handling. Created 15 unit tests in `tests/test_similarity_matching.py`; all 15 tests passed successfully. |

| 04-12-2026 | Module 3 – End-to-End Similarity Testing | All individual similarity components needed to be verified together to ensure the complete complaint similarity workflow functions correctly. | Created `tests/test_similarity_pipeline.py` to test the complete workflow, including text preprocessing, TF-IDF vectorization, cosine similarity calculation, best-match identification and threshold-based grouping decisions. Executed the end-to-end test successfully; 1 test passed with 0 failures. |

### 04-12-2026 - Module 4: Complaint Ranking

**Work completed:**
- Created `app/services/complaint_ranking.py`.
- Implemented default complaint ranking using SQLAlchemy query ordering.
- Added priority-level ordering: Critical, High, Medium and Low.
- Added similarity score descending order.
- Added creation date descending order.
- Added complaint ID ascending order as the final tie-breaker.
- Handled missing similarity values and cleared previous query ordering.

**Testing:**
- Created `tests/test_complaint_ranking.py`.
- Executed 6 unit tests.
- Passed: 6
- Failed: 0
- Errors: 0

**Status:** Completed and independently tested.

### 09-12-2026 - Module 3 and Module 4: Complete Unit Test Execution

**Work completed:**
- Reviewed the implemented Member 2 service components.
- Executed the consolidated test suite covering all eight Member 2 test files.
- Verified text preprocessing, TF-IDF vectorization, cosine similarity, similarity decisions, similarity matching, similarity workflow, priority calculation and complaint ranking.

**Testing:**

| Metric | Result |
|---|---:|
| Total tests | 76 |
| Passed | 76 |
| Failed | 0 |
| Errors | 0 |
| Success rate | 100% |

**Command executed:**
```powershell
python -m pytest tests/test_text_preprocessing.py tests/test_tfidf_vectorization.py tests/test_cosine_similarity.py tests/test_similarity_decision.py tests/test_similarity_matching.py tests/test_similarity_pipeline.py tests/test_priority_rules.py tests/test_complaint_ranking.py -v
```

**Status:** All 76 tests passed successfully.

### 09-12-2026 - Module 3 and Module 4: Pipeline Implementation Review

**Work completed:**
- Reviewed the complaint-processing pipeline in `app/services/pipeline.py`.
- Reviewed integration of text preprocessing, TF-IDF vectorization, cosine similarity and similarity matching.
- Reviewed the existing IssueGroup and Complaint model relationships.
- Reviewed the logic for assigning complaints to existing or new groups.
- Reviewed the logic for recalculating priority scores for complaints belonging to the same group.
- Verified Python syntax compilation of the pipeline.

**Status:** Implementation reviewed and unit tests passed. Actual MySQL integration testing and group-wide priority recalculation verification remain pending.

### 11-12-2026 - Module 3 & Module 4: Pipeline Integration Debugging, Fixes & Isolated Verification

**Work completed:**
- Inspected `app/services/pipeline.py` and `app/services/cosine_similarity.py` after `test_01_successful_complaint_submission` in `tests/test_module1_complaint_submission.py` failed with `queue_status = 'Failed'`.
- **Fixed exception handler indentation in `app/services/pipeline.py`:** Moved `old_queue` initialization before `try:`, indented the rollback/failure recovery block inside `except Exception as exc:`, added `logger.exception(...)` traceback logging, recorded a `ComplaintHistory` failure entry (`old_queue -> 'Failed'`), used `db.session.get` (with `Complaint.query.get` fallback), and ensured `raise` re-raises the original exception cleanly instead of triggering `RuntimeError: No active exception to reraise`.
- **Fixed MySQL `DATETIME(0)` rounding mismatch in `app/services/pipeline.py`:** Compensated in `process_complaint_pipeline()` only when `0 < (latest_created_at - now_utc).total_seconds() <= 1.0` so sub-second MySQL rounding of `created_at` does not trigger a false `ValueError("current_time cannot be earlier than created_at.")`, while preserving strict validation for genuinely future timestamps (`> 1.0s`).
- **Fixed cosine similarity float precision drift in `app/services/cosine_similarity.py`:** Clamped `score` in `compare_two_complaints()` only within `1e-9` around `0.0` and `1.0` so IEEE-754 rounding (e.g., `1.0000000000000002`) does not fail `ComplaintSimilarityDecision._validate_score`.
- Reviewed all 7 Member 2 service files (`text_preprocessing.py`, `tfidf_vectorization.py`, `cosine_similarity.py`, `similarity_decision.py`, `similarity_matching.py`, `complaint_ranking.py`, `pipeline.py`) and confirmed `tests/test_pipeline_group_recalculation.py` (5 mocked tests) plus all isolated Member 2 unit tests pass (`81 passed, 0 failed, 14 warnings`).

**Status:** Isolated Member 2 unit tests (`81/81`) and `py_compile` (`pipeline.py`, `cosine_similarity.py`) passed. Live MySQL integration verification (`tests/test_module1_complaint_submission.py` and full `pytest` suite) has **not** yet been executed after the fixes and remains pending.

## Pending Work

- Obtain approval and execute `tests/test_module1_complaint_submission.py` (and full `pytest` suite) against MySQL `complaint_db` to verify the live integration fix end-to-end.
- Verify live MySQL `IssueGroup` count increments, `SimilarityRecord` / `ComplaintHistory` persistence, and group-wide priority recalculation in `complaint_db`.
- Coordinate with Member 1 on optional wiring of `ComplaintRanking.apply_default_ranking()` into `admin_routes.py` without unapproved edits to Member 1's files.