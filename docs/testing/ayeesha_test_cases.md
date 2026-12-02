# Member 1 Test Cases Specification: Ayeesha N

**Project:** Complaint Similarity Search and Priority Search System  
**Role:** Member 1 (USN: `01FE24ICA024`)  
**Scope:** Module 1 (User & Complaint Management) & Module 2 (Admin & Complaint Management)  
**Branch:** `feature/member1-web-management`

---

## 1. Authentication & User Accounts (Stage 1)

| Test ID | Module | Test Scenario | Input Data | Expected Output | Pass / Fail Criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-AUTH-01** | Module 1 | Successful user registration | Full Name: Valid, Email: New unique email, Password: $\ge 6$ chars, Confirm: Match | Account created with role `'user'`, hashed password in DB, redirect to `/auth/login` with success alert. | User saved in MySQL with role `'user'`. |
| **TC-AUTH-02** | Module 1 | Duplicate email registration rejection | Email: Existing registered email in DB | Rejection alert *"already exists"*, form re-rendered, no duplicate record in DB. | HTTP 200 with flash message; DB remains unchanged. |
| **TC-AUTH-03** | Module 1 | Password confirmation mismatch | Password: `Password@123`, Confirm: `Mismatch@123` | Rejection alert *"Passwords do not match"*, no user created. | DB has no user record created. |
| **TC-AUTH-04** | Module 1 | Missing registration fields | Empty Full Name or Email or Password | Rejection alert *"All fields are required"*, no user created. | DB has no user record created. |
| **TC-AUTH-05** | Module 1 | Successful user login | Valid registered email and matching password | Session established (`_user_id`), redirect to `/user/dashboard` (HTTP 302). | Session contains user ID; role redirect succeeds. |
| **TC-AUTH-06** | Module 1 | Incorrect password rejection | Valid email, incorrect password | Rejection alert *"Invalid email or password"*, no session created. | HTTP 200 with flash error; no session cookie. |
| **TC-AUTH-07** | Module 1 | Non-existent user login | Email not in DB | Rejection alert *"Invalid email or password"*, no session created. | HTTP 200 with flash error. |
| **TC-AUTH-08** | Module 1 | User logout | Active session, call `/auth/logout` | Session destroyed, redirect to `/auth/login` with info flash *"logged out successfully"*. | Session is terminated; protected pages blocked. |
| **TC-AUTH-09** | Module 1 | Protected route access control | Unauthenticated GET to `/user/dashboard`, `/user/submit`, `/admin/*` | HTTP 302 redirect to `/auth/login?next=...` | No access granted to unauthenticated users. |

---

## 2. Complaint Submission & Pipeline Trigger (Stage 2)

| Test ID | Module | Test Scenario | Input Data | Expected Output | Pass / Fail Criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-SUB-01** | Module 1 | Successful complaint submission | Title: 5–150 chars, Desc: $\ge 10$ chars, Valid Category ID, Location: $\ge 3$ chars, Severity: 1–5, Affected: $\ge 1$ | Complaint stored in MySQL with `user_id = current_user.user_id`, pipeline invoked, status updated to `'Processed'`, priority calculated, success alert displayed. | Record exists in `complaints` table, `priority_score > 0`, `queue_status = 'Processed'`. |
| **TC-SUB-02** | Module 1 | Missing required fields validation | Missing title, description, category, or location | Rejection alert *"All required fields must be filled out"*, form re-rendered with preserved inputs, no complaint record created. | DB record count unchanged; HTTP 200 with danger flash. |
| **TC-SUB-03** | Module 1 | Invalid input validation boundaries | Short title ($<5$), short description ($<10$), severity $<1$ or $>5$, affected users $<1$, invalid category ID | Specific validation alert for each rule; submission rejected; no database record created. | Rejection alert matches violation; DB record count unchanged. |
| **TC-SUB-04** | Module 1 | Unauthenticated complaint submission | Unauthenticated POST to `/user/submit` | HTTP 302 redirect to `/auth/login`; submission rejected; no DB record created. | Anonymous submission blocked by `@login_required`. |
| **TC-SUB-05** | Module 1 | Complaint ownership association | Authenticated user lodges complaint | `complaint.user_id` strictly equals `current_user.user_id`; author relationship resolves to logged-in user. | Foreign key `user_id` matches active user. |
| **TC-SUB-06** | Module 1 | Pipeline invocation after submission | Valid complaint submitted | `process_complaint_pipeline` executes: `queue_status = 'Processed'`, `priority_score` calculated, `priority_level` assigned, `SimilarityRecord` and `ComplaintHistory` created. | Pipeline trace records exist in MySQL. |
| **TC-SUB-07** | Module 1 | Pipeline failure recovery | Pipeline raises simulated error during execution | Complaint record remains safely committed in MySQL; user receives safe warning alert without application crash. | Record preserved in DB; safe warning feedback displayed. |

---

## 3. User Dashboard & Complaint Tracking (Stage 3)

| Test ID | Module | Test Scenario | Input Data | Expected Output | Pass / Fail Criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-DASH-01** | Module 1 | User dashboard access and KPI counter accuracy | Authenticated user with complaints across multiple resolution statuses | HTTP 200; rendered dashboard displays correct total, open, in-progress, and resolved counters. | All KPI badge values match user database counts. |
| **TC-DASH-02** | Module 1 | Complaint list ownership isolation and newest-first order | Authenticated User A with multiple complaints; User B with separate complaint | HTTP 200; dashboard lists User A's complaints in reverse chronological order (`created_at.desc()`); User B's complaints are strictly omitted. | Zero data leakage between distinct users; newest complaints first. |
| **TC-DASH-03** | Module 1 | Authorized complaint details view | Authenticated user accesses `/user/complaint/<id>` for owned complaint | HTTP 200; page renders title, description, location, severity, affected count, calculated priority level/score, category, and department. | Full complaint record visible to author with navigation links. |
| **TC-DASH-04** | Module 1 | Chronological status history timeline view | Authenticated user accesses `/user/track/<id>` for owned complaint with history | HTTP 200; page renders current resolution status, queue status, and ordered transition log (`changed_at.asc()`) with notes and timestamps. | Complete transition audit trail rendered chronologically. |
| **TC-DASH-05** | Module 1 | Unauthenticated access redirection to login | Unauthenticated GET to `/user/dashboard`, `/user/complaint/<id>`, `/user/track/<id>` | HTTP 302 redirect to `/auth/login` for all three endpoints. | Anonymous access strictly prevented by `@login_required`. |
| **TC-DASH-06** | Module 1 | Unauthorized complaint details access prevention | Authenticated User A attempts to view User B's complaint at `/user/complaint/<id_b>` | HTTP 403 Forbidden; access blocked immediately without exposing complaint data. | Strict data isolation enforced via ownership check. |
| **TC-DASH-07** | Module 1 | Unauthorized complaint tracking timeline access prevention | Authenticated User A attempts to view User B's timeline at `/user/track/<id_b>` | HTTP 403 Forbidden; access blocked immediately without exposing history logs. | Strict audit log isolation enforced via ownership check. |
| **TC-DASH-08** | Module 1 | Empty state display for user with zero complaints | Authenticated user with no submitted complaints visits `/user/dashboard` | HTTP 200; summary counters show 0; friendly empty-state card rendered with *"Lodge Your First Complaint"* button. | Clean zero-state UI rendered without database or template errors. |
| **TC-DASH-09** | Module 1 | Graceful handling of complaint with no history records | Authenticated user visits `/user/track/<id>` for complaint without history entries | HTTP 200; summary status card rendered; timeline section displays clean alert *"No status history records found yet"*. | Safe template rendering without exceptions. |
| **TC-DASH-10** | Module 1 | Nonexistent / invalid complaint ID error handling | Authenticated user requests `/user/complaint/999999` and `/user/track/999999` | HTTP 404 Not Found returned for both invalid endpoints. | Nonexistent resource requests rejected with standard 404. |

---

## 4. Admin Dashboard & Complaint Management (Stage 4)

| Test ID | Module | Test Scenario | Input Data | Expected Output | Pass / Fail Criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-ADM-01** | Module 2 | Admin dashboard access and statistics calculation | Authenticated admin visits `/admin/dashboard` | HTTP 200; KPI metrics and Chart.js priority/status payloads accurately match database counts. | Dashboard loads with full metric integrity. |
| **TC-ADM-02** | Module 2 | Complaint list default sorting by priority score | Authenticated admin visits `/admin/complaints` | HTTP 200; complaints are rendered in descending order of priority score (`priority_score.desc()`). | Critical priority issues appear before High/Medium/Low. |
| **TC-ADM-03** | Module 2 | Multi-attribute search and filtering | Admin submits query with search keyword, category, and priority filter | HTTP 200; returned table contains strictly complaints matching all filter constraints. | Exact filtered subset rendered without data leakage. |
| **TC-ADM-04** | Module 2 | Detailed complaint inspection by administrator | Admin accesses `/admin/complaint/<id>` | HTTP 200; page renders title, description, location, impact metrics, submitter info, and algorithmic priority scores. | Complete administrative complaint inspector loaded. |
| **TC-ADM-05** | Module 2 | Complaint resolution status update with remarks and audit history | Admin submits POST to `/admin/complaint/<id>/status` with new status and remarks | HTTP 200 / 302 redirect; status updated in DB; immutable `ComplaintHistory` row created with `actor_id = current_user.user_id`. | Status transition persisted; audit history entry created. |
| **TC-ADM-06** | Module 2 | Staff department-level scoping in dashboard and listing | Authenticated staff user with assigned department visits dashboard and complaint list | HTTP 200; dashboard stats and complaint list strictly filter complaints to staff's assigned department; other department complaints omitted. | Backend SQL queries enforce department boundary. |
| **TC-ADM-07** | Module 2 | Unauthenticated access redirection to login | Unauthenticated GET/POST to `/admin/dashboard`, `/admin/complaints`, `/admin/complaint/<id>`, and status update | HTTP 302 redirect to `/auth/login` for all administrative endpoints. | Anonymous access prevented by `@login_required`. |
| **TC-ADM-08** | Module 2 | Regular user access prevention (HTTP 403 Forbidden) | Authenticated standard user (`role='user'`) accesses any `/admin/*` route | HTTP 403 Forbidden returned; standard users strictly blocked from administrative functionality. | Access control decorator enforces 403 status. |
| **TC-ADM-09** | Module 2 | Staff cross-department access prevention (HTTP 403 Forbidden) | Staff of Department A attempts to view or update complaint in Department B | HTTP 403 Forbidden returned; database remains unchanged. | Backend query and route authorization enforce department boundary. |
| **TC-ADM-10** | Module 2 | Staff without assigned department access denial | Staff user with `department_id=None` attempts to access admin routes | HTTP 403 Forbidden returned; unassigned staff denied department access. | Safe denial of access when department association is missing. |
| **TC-ADM-11** | Module 2 | Invalid status or empty remarks input validation | Admin submits invalid resolution status or remarks $<5$ characters | Error flash message displayed; complaint status unchanged; zero history records created. | Server-side validation prevents corrupt status transitions. |
| **TC-ADM-12** | Module 2 | Duplicate status update prevention | Admin submits status update selecting the status currently active | Informative flash message displayed; zero duplicate history records added to `complaint_history`. | ComplaintHistory remains free of redundant duplicate entries. |
| **TC-ADM-13** | Module 2 | Search filter yielding zero results (empty state) | Admin searches with non-matching keywords | HTTP 200; table renders clean empty-state card *"No Complaints Match Your Criteria"* with reset link. | Graceful UI display without exceptions. |
| **TC-ADM-14** | Module 2 | Nonexistent complaint ID error handling | Admin requests detail or status update for invalid ID (`999999`) | HTTP 404 Not Found returned for both endpoints. | Nonexistent resource requests safely rejected. |
