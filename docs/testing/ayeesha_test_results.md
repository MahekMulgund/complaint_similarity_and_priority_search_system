# Member 1 Test Execution Results: Ayeesha N

**Project:** Complaint Similarity Search and Priority Search System  
**Tester:** Ayeesha N (USN: `01FE24ICA024`)  
**Branch:** `feature/member1-web-management`  
**Environment:** Python 3.12.10, Flask 3.0.3, SQLAlchemy 2.0.48, MySQL 8.0  
**Test Framework:** Python `unittest` Test Runner

---

## Summary of Test Suites

| Suite Name | Module Scope | Total Tests | Passed | Failed | Errors | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `tests/test_module1_auth.py` | Stage 1: Authentication & User Accounts | 9 | 9 | 0 | 0 | **PASSED** |
| `tests/test_module1_complaint_submission.py` | Stage 2: Complaint Submission & Pipeline Trigger | 7 | 7 | 0 | 0 | **PASSED** |
| `tests/test_module1_dashboard.py` | Stage 3: User Dashboard & Complaint Tracking | 10 | 10 | 0 | 0 | **PASSED** |
| `tests/test_module2_admin.py` | Stage 4: Admin Dashboard & Complaint Management | 17 | 17 | 0 | 0 | **PASSED** |
| `tests/test_priority_rules.py` | Common Foundation: Priority Engine Constraints | 5 | 5 | 0 | 0 | **PASSED** |
| **Combined Execution** | **Total Project Tests** | **48** | **48** | **0** | **0** | **100% PASS** |

---

## Detailed Execution Results: Stage 4 (Admin Dashboard & Complaint Management)

* **Execution Command:** `python -m unittest tests/test_module2_admin.py`
* **Execution Timestamp:** 2026-11-28 19:57:15
* **Result:** `Ran 14 tests in 12.956s â€” OK`

| Test ID | Method Name | Tested Scenario | Observed Output | Result |
| :--- | :--- | :--- | :--- | :---: |
| **TC-ADM-01** | `test_01_admin_dashboard_access_and_stats` | Admin dashboard access and statistics calculation | HTTP 200; rendered KPI counters and Chart.js priority/status payloads compute accurately. | **PASS** |
| **TC-ADM-02** | `test_02_admin_complaint_list_default_sorting_by_priority` | Default sorting by priority score descending | HTTP 200; Critical priority issue (Score 92.50) rendered before High priority issue (Score 80.00). | **PASS** |
| **TC-ADM-03** | `test_03_admin_search_and_filtering` | Multi-attribute search, category, and priority filtering | HTTP 200; filtered query matches exact targeted records; non-matching complaints excluded. | **PASS** |
| **TC-ADM-04** | `test_04_admin_can_view_complaint_details` | Full administrative complaint detail view | HTTP 200; issue description, author info, location, and intelligence metrics displayed. | **PASS** |
| **TC-ADM-05** | `test_05_admin_can_update_status_with_history` | Status update with mandatory remarks and audit history | Status updated to `'In Progress'`; immutable `ComplaintHistory` row created with `actor_id`. | **PASS** |
| **TC-ADM-06** | `test_06_staff_department_filtering_dashboard_and_list` | Staff department-level scoping in dashboard & complaints list | HTTP 200; Staff IT sees strictly IT complaints; Hostel complaints excluded in SQL queries. | **PASS** |
| **TC-ADM-07** | `test_07_unauthenticated_user_redirected_to_login` | Unauthenticated access redirection to `/auth/login` | HTTP 302 redirect for dashboard, complaints list, detail view, and status update. | **PASS** |
| **TC-ADM-08** | `test_08_regular_user_denied_access_403` | Regular user access prevention | HTTP 403 Forbidden returned when user with `role='user'` accesses any `/admin/*` route. | **PASS** |
| **TC-ADM-09** | `test_09_staff_cannot_view_or_update_other_department_complaint` | Staff cross-department access prevention | HTTP 403 Forbidden returned when Staff IT attempts to view or update Hostel complaint. | **PASS** |
| **TC-ADM-10** | `test_10_staff_with_no_department_denied_403` | Staff with `department_id=None` access denial | HTTP 403 Forbidden returned when staff user lacks an assigned department. | **PASS** |
| **TC-ADM-11** | `test_11_invalid_status_or_empty_remarks_rejected` | Invalid status or short remarks input validation | Form rejected with danger alert; database remains unchanged; zero history created. | **PASS** |
| **TC-ADM-12** | `test_12_no_duplicate_history_when_status_unchanged` | Submitting unchanged status duplicate prevention | Informative alert displayed; zero duplicate rows added to `complaint_history`. | **PASS** |
| **TC-ADM-13** | `test_13_filter_zero_results_empty_state` | Search query matching zero records empty-state UI | HTTP 200; clean empty-state card rendered without database or template errors. | **PASS** |
| **TC-ADM-14** | `test_14_nonexistent_complaint_id_404` | Nonexistent complaint ID access error handling | HTTP 404 Not Found returned for `/admin/complaint/999999` and status update. | **PASS** |

---

## Detailed Execution Results: Stage 3 (User Dashboard & Complaint Tracking)

* **Execution Command:** `python -m unittest tests/test_module1_dashboard.py`
* **Execution Timestamp:** 2026-11-28 19:24:20
* **Result:** `Ran 10 tests in 2.915s â€” OK`

| Test ID | Method Name | Tested Scenario | Observed Output | Result |
| :--- | :--- | :--- | :--- | :---: |
| **TC-DASH-01** | `test_01_authenticated_user_dashboard_access_and_stats` | Dashboard access and KPI summary counters | HTTP 200; rendered stats cards show exact counts: Total (2), Open (1), In Progress (1), Resolved (0). | **PASS** |
| **TC-DASH-02** | `test_02_dashboard_lists_only_current_user_complaints_newest_first` | Ownership isolation and reverse chronological order | HTTP 200; User A complaints rendered newest first; User B complaints strictly omitted. | **PASS** |
| **TC-DASH-03** | `test_03_authenticated_user_can_open_own_complaint_details` | Detailed view of owned complaint with all attributes | HTTP 200; title, description, location, severity, affected count, priority score (65.50), and department displayed. | **PASS** |
| **TC-DASH-04** | `test_04_authenticated_user_can_view_own_complaint_history` | Chronological tracking timeline and audit log | HTTP 200; current statuses rendered; history entries displayed in chronological order with timestamps and remarks. | **PASS** |
| **TC-DASH-05** | `test_05_unauthenticated_user_redirected_to_login` | Unauthenticated access protection on dashboard/details/track | HTTP 302 redirect to `/auth/login` for all endpoints; unauthenticated access prevented. | **PASS** |
| **TC-DASH-06** | `test_06_user_cannot_access_another_user_complaint_details` | Ownership isolation on `/user/complaint/<id>` | HTTP 403 Forbidden returned when User A attempts to view User B's complaint. | **PASS** |
| **TC-DASH-07** | `test_07_user_cannot_view_another_user_complaint_history` | Ownership isolation on `/user/track/<id>` | HTTP 403 Forbidden returned when User A attempts to track User B's complaint. | **PASS** |
| **TC-DASH-08** | `test_08_user_with_zero_complaints_empty_state` | Empty state rendering for user with zero complaints | HTTP 200; KPI counters show 0; friendly *"No complaints submitted yet"* card with action link displayed. | **PASS** |
| **TC-DASH-09** | `test_09_complaint_with_no_history_handled_gracefully` | Graceful rendering when complaint has zero history logs | HTTP 200; status card renders cleanly; timeline displays *"No status history records found yet"*. | **PASS** |
| **TC-DASH-10** | `test_10_invalid_nonexistent_complaint_id_handled_safely` | Nonexistent complaint ID access on detail and track | HTTP 404 Not Found returned for `/user/complaint/999999` and `/user/track/999999`. | **PASS** |

---

## Detailed Execution Results: Stage 2 (Complaint Submission)

* **Execution Command:** `python -m unittest tests/test_module1_complaint_submission.py`
* **Execution Timestamp:** 2026-11-24 12:52:00
* **Result:** `Ran 7 tests in 2.148s â€” OK`

| Test ID | Method Name | Tested Scenario | Observed Output | Result |
| :--- | :--- | :--- | :--- | :---: |
| **TC-SUB-01** | `test_01_successful_complaint_submission` | Valid complaint submission, MySQL persistence, and pipeline invocation | Complaint saved in MySQL, `queue_status = 'Processed'`, priority calculated, level assigned, HTTP 200 with success alert. | **PASS** |
| **TC-SUB-02** | `test_02_missing_required_fields` | Submitting form with empty title | Rejected with alert *"All required fields must be filled out"*, no database record created. | **PASS** |
| **TC-SUB-03** | `test_03_invalid_complaint_data` | Title $<5$, Description $<10$, Severity not 1â€“5, Affected $<1$, invalid Category ID | All 5 validation rules triggered respective rejection alerts; zero invalid rows persisted. | **PASS** |
| **TC-SUB-04** | `test_04_unauthenticated_submission` | Unauthenticated user POST to `/user/submit` | HTTP 302 redirect to `/auth/login`; anonymous submission prevented. | **PASS** |
| **TC-SUB-05** | `test_05_complaint_ownership_association` | Verifies `complaint.user_id` strictly equals active user | `complaint.user_id == current_user.user_id`; author relationship correctly resolved. | **PASS** |
| **TC-SUB-06** | `test_06_pipeline_invocation_after_submission` | Pipeline execution creates similarity and history trace | `SimilarityRecord` and `ComplaintHistory` audit records successfully created; priority score $>0$. | **PASS** |
| **TC-SUB-07** | `test_07_pipeline_failure_handling` | Pipeline raises simulated error during intake | Complaint safely committed in DB; user receives safe warning message without crash. | **PASS** |

---

## Detailed Execution Results: Stage 1 (Authentication)

* **Execution Command:** `python -m unittest tests/test_module1_auth.py`
* **Result:** `Ran 9 tests in 1.381s â€” OK`

| Test ID | Method Name | Tested Scenario | Result |
| :--- | :--- | :--- | :---: |
| **TC-AUTH-01** | `test_01_successful_registration` | Valid registration, Werkzeug hash, role `'user'` | **PASS** |
| **TC-AUTH-02** | `test_02_duplicate_email_registration` | Rejects existing email address | **PASS** |
| **TC-AUTH-03** | `test_03_password_confirmation_mismatch` | Rejects mismatched confirm password | **PASS** |
| **TC-AUTH-04** | `test_04_missing_registration_fields` | Rejects missing required registration fields | **PASS** |
| **TC-AUTH-05** | `test_05_successful_login` | Valid login and session establishment | **PASS** |
| **TC-AUTH-06** | `test_06_incorrect_password` | Rejects incorrect password | **PASS** |
| **TC-AUTH-07** | `test_07_unknown_email` | Rejects unregistered email | **PASS** |
| **TC-AUTH-08** | `test_08_logout` | Destroys session and redirects | **PASS** |
| **TC-AUTH-09** | `test_09_protected_page_access_when_logged_out` | Blocks unauthenticated access to protected routes | **PASS** |

---

## Detailed Execution Results: Common Priority Rules

* **Execution Command:** `python -m unittest tests/test_priority_rules.py`
* **Result:** `Ran 5 tests in 0.004s â€” OK`

| Test ID | Method Name | Tested Scenario | Result |
| :--- | :--- | :--- | :---: |
| **TC-PRIO-01** | `test_weights_sum_to_one` | Validates $w_1 + w_2 + w_3 + w_4 = 1.0$ | **PASS** |
| **TC-PRIO-02** | `test_factor_normalization_bounds` | Validates all normalized factors $\in [0, 100]$ | **PASS** |
| **TC-PRIO-03** | `test_final_score_bounds` | Validates final score $\in [0.00, 100.00]$ | **PASS** |
| **TC-PRIO-04** | `test_priority_classifications` | Validates Low/Medium/High/Critical boundaries | **PASS** |
| **TC-PRIO-05** | `test_recency_decay` | Validates recency elapsed hours calculation | **PASS** |


---

## Latest Regression Execution: 02-12-2026

**Execution Command:**
`.\venv\Scripts\python.exe -m unittest tests/test_module2_admin.py tests/test_module1_dashboard.py tests/test_module1_complaint_submission.py tests/test_module1_auth.py tests/test_priority_rules.py -v`

| Test Suite | Tests Passed | Failed |
| :--- | :---: | :---: |
| Module 2 - Admin Management | 17/17 | 0 |
| Module 1 - User Dashboard | 10/10 | 0 |
| Module 1 - Complaint Submission | 7/7 | 0 |
| Module 1 - Authentication | 9/9 | 0 |
| Common Priority Rules | 5/5 | 0 |
| **Combined Regression** | **48/48** | **0** |

**Execution Time:** 17.538 seconds  
**Overall Result:** PASS

Warnings observed: `datetime.utcnow()` deprecation and legacy `Query.get()` usage in existing shared code. These did not cause test failures.

## Latest Manual Integration Testing: Complaint #615

**Date:** 02-12-2026  
**Test Complaint:** Wi-Fi not working in Computer Lab  
**Account Roles Tested:** Normal User and Admin

| Test Scenario | Expected / Verified Behaviour | Result |
| :--- | :--- | :---: |
| User dashboard visibility | User can see their complaint with Closed status | **PASS** |
| User complaint details | Correct title, description, location, severity, affected users and department are displayed | **PASS** |
| Processing timeline | Queue status Processed and resolution status Closed are displayed | **PASS** |
| Status history | Queue and resolution transitions appear in chronological order | **PASS** |
| Closed status display | Tracking page correctly displays Closed instead of incorrectly falling back to Open | **PASS** |
| Admin dashboard counts | Total 1, Open 0, In Progress 0, Resolved 1 | **PASS** |
| Admin complaint list | Complaint #615 appears as Closed with Medium priority | **PASS** |

### Defect Identified and Fixed

The user tracking template did not contain a separate condition for `Closed`. As a result, a closed complaint incorrectly displayed the fallback status `Open`.

**File corrected:** `app/templates/user/track.html`  
**Fix:** Added an explicit `Closed` status branch.  
**Retest:** Refreshed the tracking page and confirmed that `Closed` is displayed correctly.

### Outstanding Test Limitations

- Sorting with multiple complaints remains unverified because only one complaint was available during the manual test.
- Module 3 (Similarity Search) and Module 4 (Priority Search and Ranking) remain Not Tested pending implementation and verification.
- Detailed individual priority-factor scores were not displayed in the tested interface; no factor-level results are claimed.

