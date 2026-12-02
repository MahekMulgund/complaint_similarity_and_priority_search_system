"""
Unit & Integration Tests for Module 2 - Stage 4 (Admin Dashboard & Complaint Management)
Tester: Member 1 (Ayeesha N - USN: 01FE24ICA024)
Branch: feature/member1-web-management

Tests Cover:
Positive Scenarios:
1. Admin can access dashboard and view accurate KPI statistics.
2. Admin complaint list displays complaints ordered by priority score descending by default.
3. Multi-attribute search, category, status, and priority filtering return accurate records.
4. Admin can view full complaint details, author info, and intelligence metrics.
5. Admin can update complaint resolution status with remarks and verify ComplaintHistory entry.
6. Staff user dashboard and complaints list are strictly filtered to staff's assigned department.

Negative Scenarios:
7. Unauthenticated user accessing admin routes is redirected to login (HTTP 302).
8. Standard user (role='user') accessing any admin route receives HTTP 403 Forbidden.
9. Staff user attempting to view or update a complaint from another department receives HTTP 403 Forbidden.
10. Staff user with no assigned department (department_id=None) is denied access to dashboard & list (HTTP 403 Forbidden).
11. Status update with invalid status or empty remarks is rejected and preserves existing record.
12. Status update with unchanged status does not create a duplicate ComplaintHistory record.

Edge Cases & Extended Coverage:
13. Multi-attribute search yielding zero records displays graceful empty state.
14. Nonexistent complaint ID returns HTTP 404 Not Found for detail and status update endpoints.
15. Staff user with no assigned department (department_id=None) is denied access to detail & status update (HTTP 403 Forbidden).
16. Admin can filter complaints by department_id with complete department isolation.
17. Admin can filter complaints by resolution_status with complete status isolation.
"""
import unittest
from datetime import datetime
from app import create_app
from app.models import db, User, Department, Category, Complaint, ComplaintHistory


class TestModule2Admin(unittest.TestCase):

    def setUp(self):
        """Sets up test client, isolated test users (admin, staff, user), and test complaints."""
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()

        self.password = "Password@123"
        self.admin_email = "test_adm_ayeesha@kle.ac.in"
        self.staff_it_email = "test_staff_it@kle.ac.in"
        self.staff_hostel_email = "test_staff_hostel@kle.ac.in"
        self.staff_nodept_email = "test_staff_nodept@kle.ac.in"
        self.user_email = "test_regular_student@kle.ac.in"

        with self.app.app_context():
            # Clean up prior test data
            test_users = User.query.filter(User.email.like('test_%@kle.ac.in')).all()
            for u in test_users:
                user_complaints = Complaint.query.filter_by(user_id=u.user_id).all()
                for c in user_complaints:
                    ComplaintHistory.query.filter_by(complaint_id=c.complaint_id).delete()
                    db.session.delete(c)
                db.session.delete(u)
            db.session.commit()

            # Retrieve departments and categories
            self.dept_it = Department.query.filter(Department.department_name.ilike('%IT%')).first()
            if not self.dept_it:
                self.dept_it = Department(department_name="IT Support Services", description="IT & Tech")
                db.session.add(self.dept_it)
                db.session.flush()

            self.dept_hostel = Department.query.filter(Department.department_name.ilike('%Hostel%')).first()
            if not self.dept_hostel:
                self.dept_hostel = Department(department_name="Hostel Administration", description="Residential")
                db.session.add(self.dept_hostel)
                db.session.flush()

            self.cat_it = Category.query.filter_by(department_id=self.dept_it.department_id).first()
            if not self.cat_it:
                self.cat_it = Category(
                    department_id=self.dept_it.department_id,
                    category_name="IT Network Issue",
                    description="Network"
                )
                db.session.add(self.cat_it)
                db.session.flush()

            self.cat_hostel = Category.query.filter_by(department_id=self.dept_hostel.department_id).first()
            if not self.cat_hostel:
                self.cat_hostel = Category(
                    department_id=self.dept_hostel.department_id,
                    category_name="Hostel Maintenance Issue",
                    description="Hostel"
                )
                db.session.add(self.cat_hostel)
                db.session.flush()

            # Create test users
            # 1. Admin
            self.admin = User(full_name="Admin Ayeesha", email=self.admin_email, role='admin')
            self.admin.set_password(self.password)
            db.session.add(self.admin)

            # 2. Staff IT
            self.staff_it = User(
                full_name="Staff IT Specialist",
                email=self.staff_it_email,
                role='staff',
                department_id=self.dept_it.department_id
            )
            self.staff_it.set_password(self.password)
            db.session.add(self.staff_it)

            # 3. Staff Hostel
            self.staff_hostel = User(
                full_name="Staff Hostel Warden",
                email=self.staff_hostel_email,
                role='staff',
                department_id=self.dept_hostel.department_id
            )
            self.staff_hostel.set_password(self.password)
            db.session.add(self.staff_hostel)

            # 4. Staff with no department
            self.staff_nodept = User(
                full_name="Staff Unassigned",
                email=self.staff_nodept_email,
                role='staff',
                department_id=None
            )
            self.staff_nodept.set_password(self.password)
            db.session.add(self.staff_nodept)

            # 5. Regular User
            self.regular_user = User(
                full_name="Student Regular",
                email=self.user_email,
                role='user'
            )
            self.regular_user.set_password(self.password)
            db.session.add(self.regular_user)

            db.session.flush()

            # Create test complaints
            # Complaint 1: IT Department, High Priority (Score 80.00)
            self.complaint_it = Complaint(
                user_id=self.regular_user.user_id,
                category_id=self.cat_it.category_id,
                title="Campus Wi-Fi AP 4 Failure in CSE Block",
                description="Entire CSE 3rd floor cannot connect to eduroam access point.",
                location="CSE Block Floor 3",
                severity=4,
                affected_users=60,
                priority_score=80.00,
                priority_level='High',
                similarity_score=0.8500,
                queue_status='Processed',
                resolution_status='Open'
            )
            db.session.add(self.complaint_it)

            # Complaint 2: Hostel Department, Critical Priority (Score 92.50)
            self.complaint_hostel = Complaint(
                user_id=self.regular_user.user_id,
                category_id=self.cat_hostel.category_id,
                title="Drinking Water Cooler Contamination in Block B",
                description="Hostel Block B water cooler dispenser is leaking and emitting odor.",
                location="Hostel Block B Ground Floor",
                severity=5,
                affected_users=120,
                priority_score=92.50,
                priority_level='Critical',
                similarity_score=0.9100,
                queue_status='Processed',
                resolution_status='Open'
            )
            db.session.add(self.complaint_hostel)

            db.session.commit()

            self.admin_id = self.admin.user_id
            self.complaint_it_id = self.complaint_it.complaint_id
            self.complaint_hostel_id = self.complaint_hostel.complaint_id
            self.cat_it_id = self.cat_it.category_id
            self.dept_it_id = self.dept_it.department_id
            self.dept_hostel_id = self.dept_hostel.department_id

    def tearDown(self):
        """Cleans up isolated test data from database."""
        with self.app.app_context():
            test_users = User.query.filter(User.email.like('test_%@kle.ac.in')).all()
            for u in test_users:
                user_complaints = Complaint.query.filter_by(user_id=u.user_id).all()
                for c in user_complaints:
                    ComplaintHistory.query.filter_by(complaint_id=c.complaint_id).delete()
                    db.session.delete(c)
                db.session.delete(u)
            db.session.commit()

    def login_as(self, email):
        """Helper to log in with session establishment."""
        return self.client.post('/auth/login', data={
            'email': email,
            'password': self.password
        }, follow_redirects=True)

    # ==========================================================================
    # POSITIVE SCENARIOS
    # ==========================================================================

    def test_01_admin_dashboard_access_and_stats(self):
        """TC-ADM-01: Admin can access dashboard and view accurate statistics."""
        self.login_as(self.admin_email)
        response = self.client.get('/admin/dashboard')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')

        self.assertIn('Institutional Operations &amp; Intelligence Dashboard', html)
        self.assertIn('Automated Priority Distribution', html)
        self.assertIn('Resolution Lifecycle Breakdown', html)
        self.assertIn('Urgent Unresolved Issues', html)

    def test_02_admin_complaint_list_default_sorting_by_priority(self):
        """TC-ADM-02: Admin complaints list sorts by priority score descending by default."""
        self.login_as(self.admin_email)
        response = self.client.get('/admin/complaints')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')

        # Critical (Score 92.50) must appear before High (Score 80.00)
        pos_critical = html.find('Drinking Water Cooler Contamination')
        pos_high = html.find('Campus Wi-Fi AP 4 Failure')
        self.assertNotEqual(pos_critical, -1)
        self.assertNotEqual(pos_high, -1)
        self.assertLess(pos_critical, pos_high, "Higher priority complaint must appear first in list")

    def test_03_admin_search_and_filtering(self):
        """TC-ADM-03: Multi-attribute search and filtering return accurate complaints."""
        self.login_as(self.admin_email)

        # Keyword Search
        res_search = self.client.get('/admin/complaints?q=Wi-Fi')
        self.assertEqual(res_search.status_code, 200)
        html_search = res_search.data.decode('utf-8')
        self.assertIn('Campus Wi-Fi AP 4 Failure', html_search)
        self.assertNotIn('Drinking Water Cooler Contamination', html_search)

        # Category Filter
        res_cat = self.client.get(f'/admin/complaints?category_id={self.cat_it_id}')
        self.assertEqual(res_cat.status_code, 200)
        html_cat = res_cat.data.decode('utf-8')
        self.assertIn('Campus Wi-Fi AP 4 Failure', html_cat)
        self.assertNotIn('Drinking Water Cooler Contamination', html_cat)

        # Priority Filter
        res_prio = self.client.get('/admin/complaints?priority=Critical')
        self.assertEqual(res_prio.status_code, 200)
        html_prio = res_prio.data.decode('utf-8')
        self.assertIn('Drinking Water Cooler Contamination', html_prio)
        self.assertNotIn('Campus Wi-Fi AP 4 Failure', html_prio)

    def test_04_admin_can_view_complaint_details(self):
        """TC-ADM-04: Admin can view full complaint details, author, and intelligence metrics."""
        self.login_as(self.admin_email)
        response = self.client.get(f'/admin/complaint/{self.complaint_it_id}')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')

        self.assertIn('Campus Wi-Fi AP 4 Failure in CSE Block', html)
        self.assertIn('Student Regular', html)
        self.assertIn('CSE Block Floor 3', html)
        self.assertIn('80.00 / 100.00', html)
        self.assertIn('Update Resolution Status', html)

    def test_05_admin_can_update_status_with_history(self):
        """TC-ADM-05: Admin can update complaint resolution status and verify audit history."""
        self.login_as(self.admin_email)
        post_data = {
            'resolution_status': 'In Progress',
            'remarks': 'Assigned network engineer to replace damaged access point router.'
        }
        response = self.client.post(
            f'/admin/complaint/{self.complaint_it_id}/status',
            data=post_data,
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')

        self.assertIn('resolution status updated to', html)
        self.assertIn('In Progress', html)

        # Verify database mutation and ComplaintHistory entry
        with self.app.app_context():
            updated = db.session.get(Complaint, self.complaint_it_id)
            self.assertEqual(updated.resolution_status, 'In Progress')

            history_entry = ComplaintHistory.query.filter_by(
                complaint_id=self.complaint_it_id,
                status_type='resolution_status'
            ).first()
            self.assertIsNotNone(history_entry)
            self.assertEqual(history_entry.actor_id, self.admin_id)
            self.assertEqual(history_entry.old_value, 'Open')
            self.assertEqual(history_entry.new_value, 'In Progress')
            self.assertEqual(history_entry.remarks, post_data['remarks'])

    def test_06_staff_department_filtering_dashboard_and_list(self):
        """TC-ADM-06: Staff users are strictly scoped to their assigned department in dashboard & list."""
        self.login_as(self.staff_it_email)

        # Dashboard Check: Staff sees their department overview
        dash_res = self.client.get('/admin/dashboard')
        self.assertEqual(dash_res.status_code, 200)
        dash_html = dash_res.data.decode('utf-8')
        self.assertIn('IT Support Services — Operations Dashboard', dash_html)
        self.assertIn('Campus Wi-Fi AP 4 Failure', dash_html)
        self.assertNotIn('Drinking Water Cooler Contamination', dash_html)

        # Complaints List Check: Only IT complaints rendered
        list_res = self.client.get('/admin/complaints')
        self.assertEqual(list_res.status_code, 200)
        list_html = list_res.data.decode('utf-8')
        self.assertIn('Campus Wi-Fi AP 4 Failure', list_html)
        self.assertNotIn('Drinking Water Cooler Contamination', list_html)

    # ==========================================================================
    # NEGATIVE SCENARIOS
    # ==========================================================================

    def test_07_unauthenticated_user_redirected_to_login(self):
        """TC-ADM-07: Unauthenticated access to admin endpoints redirects to login (HTTP 302)."""
        endpoints = [
            '/admin/dashboard',
            '/admin/complaints',
            f'/admin/complaint/{self.complaint_it_id}',
        ]
        for ep in endpoints:
            res = self.client.get(ep, follow_redirects=False)
            self.assertEqual(res.status_code, 302, f"Expected 302 redirect for {ep}")
            self.assertIn('/auth/login', res.headers.get('Location', ''))

        # POST without auth
        post_res = self.client.post(
            f'/admin/complaint/{self.complaint_it_id}/status',
            data={'resolution_status': 'In Progress', 'remarks': 'Test'},
            follow_redirects=False
        )
        self.assertEqual(post_res.status_code, 302)

    def test_08_regular_user_denied_access_403(self):
        """TC-ADM-08: Standard authenticated user (role='user') receives HTTP 403 Forbidden."""
        self.login_as(self.user_email)

        endpoints = [
            '/admin/dashboard',
            '/admin/complaints',
            f'/admin/complaint/{self.complaint_it_id}',
        ]
        for ep in endpoints:
            res = self.client.get(ep)
            self.assertEqual(res.status_code, 403, f"Expected 403 Forbidden for {ep}")

        post_res = self.client.post(
            f'/admin/complaint/{self.complaint_it_id}/status',
            data={'resolution_status': 'In Progress', 'remarks': 'Test'}
        )
        self.assertEqual(post_res.status_code, 403)

    def test_09_staff_cannot_view_or_update_other_department_complaint(self):
        """TC-ADM-09: Staff user attempting to view or update cross-department complaint gets 403."""
        # Staff IT attempts to access Hostel complaint
        self.login_as(self.staff_it_email)

        # GET detail of other department's complaint
        res_view = self.client.get(f'/admin/complaint/{self.complaint_hostel_id}')
        self.assertEqual(res_view.status_code, 403, "Staff must not view other department's complaints")

        # POST status update to other department's complaint
        res_update = self.client.post(
            f'/admin/complaint/{self.complaint_hostel_id}/status',
            data={'resolution_status': 'Resolved', 'remarks': 'Unauthorized update attempt'}
        )
        self.assertEqual(res_update.status_code, 403, "Staff must not modify other department's complaints")

        # Verify no database mutation
        with self.app.app_context():
            unchanged = db.session.get(Complaint, self.complaint_hostel_id)
            self.assertEqual(unchanged.resolution_status, 'Open')

    def test_10_staff_with_no_department_denied_403(self):
        """TC-ADM-10: Staff user without an assigned department receives HTTP 403 Forbidden."""
        self.login_as(self.staff_nodept_email)

        dash_res = self.client.get('/admin/dashboard')
        self.assertEqual(dash_res.status_code, 403)

        list_res = self.client.get('/admin/complaints')
        self.assertEqual(list_res.status_code, 403)

    def test_11_invalid_status_or_empty_remarks_rejected(self):
        """TC-ADM-11: Invalid resolution status or short remarks (<5 chars) rejected safely."""
        self.login_as(self.admin_email)

        # Invalid status string
        res_inv_status = self.client.post(
            f'/admin/complaint/{self.complaint_it_id}/status',
            data={'resolution_status': 'NonExistentStatus', 'remarks': 'Valid remarks here'},
            follow_redirects=True
        )
        self.assertEqual(res_inv_status.status_code, 200)
        self.assertIn('Invalid resolution status selected.', res_inv_status.data.decode('utf-8'))

        # Short remarks (<5 characters)
        res_short_rem = self.client.post(
            f'/admin/complaint/{self.complaint_it_id}/status',
            data={'resolution_status': 'In Progress', 'remarks': 'Done'},
            follow_redirects=True
        )
        self.assertEqual(res_short_rem.status_code, 200)
        self.assertIn('at least 5 characters', res_short_rem.data.decode('utf-8'))

        # Verify complaint resolution status remains Open
        with self.app.app_context():
            complaint = db.session.get(Complaint, self.complaint_it_id)
            self.assertEqual(complaint.resolution_status, 'Open')

    def test_12_no_duplicate_history_when_status_unchanged(self):
        """TC-ADM-12: Submitting identical status does not create duplicate history record."""
        self.login_as(self.admin_email)

        # Initial status is 'Open', submit 'Open' again
        response = self.client.post(
            f'/admin/complaint/{self.complaint_it_id}/status',
            data={'resolution_status': 'Open', 'remarks': 'Re-confirming issue is still open.'},
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('resolution status is already', response.data.decode('utf-8'))
        self.assertIn('Open', response.data.decode('utf-8'))

        with self.app.app_context():
            # Ensure zero ComplaintHistory entries for this complaint
            history_count = ComplaintHistory.query.filter_by(
                complaint_id=self.complaint_it_id,
                status_type='resolution_status'
            ).count()
            self.assertEqual(history_count, 0, "No duplicate history record should be created")

    # ==========================================================================
    # EDGE CASES
    # ==========================================================================

    def test_13_filter_zero_results_empty_state(self):
        """TC-ADM-13: Filtering yielding zero matches renders clean empty-state UI."""
        self.login_as(self.admin_email)
        response = self.client.get('/admin/complaints?q=CompletelyNonExistentKeywordXYZ123')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')

        self.assertIn('No Complaints Match Your Criteria', html)
        self.assertIn('Reset All Filters', html)

    def test_14_nonexistent_complaint_id_404(self):
        """TC-ADM-14: Accessing nonexistent complaint ID returns HTTP 404 Not Found."""
        self.login_as(self.admin_email)

        res_detail = self.client.get('/admin/complaint/999999')
        self.assertEqual(res_detail.status_code, 404)

        res_status = self.client.post(
            '/admin/complaint/999999/status',
            data={'resolution_status': 'Resolved', 'remarks': 'Valid remarks here'}
        )
        self.assertEqual(res_status.status_code, 404)

    def test_15_staff_with_no_department_denied_detail_and_status_update_403(self):
        """TC-ADM-15: Staff with department_id=None receives HTTP 403 on complaint detail and status update."""
        self.login_as(self.staff_nodept_email)

        # 1. Attempt to open individual complaint detail page
        res_detail = self.client.get(f'/admin/complaint/{self.complaint_it_id}')
        self.assertEqual(res_detail.status_code, 403, "Staff without department must receive 403 on complaint detail")

        # 2. Attempt to submit a complaint status update
        res_status = self.client.post(
            f'/admin/complaint/{self.complaint_it_id}/status',
            data={'resolution_status': 'In Progress', 'remarks': 'Unauthorized staff update attempt'}
        )
        self.assertEqual(res_status.status_code, 403, "Staff without department must receive 403 on status update")

    def test_16_admin_department_filtering(self):
        """TC-ADM-16: Admin can filter complaints by department_id; only matching complaints appear."""
        self.login_as(self.admin_email)

        # 1. Filter by IT department
        res_it = self.client.get(f'/admin/complaints?department_id={self.dept_it_id}')
        self.assertEqual(res_it.status_code, 200)
        html_it = res_it.data.decode('utf-8')
        self.assertIn('Campus Wi-Fi AP 4 Failure', html_it)
        self.assertNotIn('Drinking Water Cooler Contamination', html_it)

        # 2. Filter by Hostel department
        res_hostel = self.client.get(f'/admin/complaints?department_id={self.dept_hostel_id}')
        self.assertEqual(res_hostel.status_code, 200)
        html_hostel = res_hostel.data.decode('utf-8')
        self.assertIn('Drinking Water Cooler Contamination', html_hostel)
        self.assertNotIn('Campus Wi-Fi AP 4 Failure', html_hostel)

    def test_17_admin_resolution_status_filtering(self):
        """TC-ADM-17: Admin can filter complaints by status; only matching complaints appear."""
        # Update complaint_hostel to 'Resolved' so we have two distinct resolution statuses
        with self.app.app_context():
            c_hostel = db.session.get(Complaint, self.complaint_hostel_id)
            c_hostel.resolution_status = 'Resolved'
            db.session.commit()

        self.login_as(self.admin_email)

        # 1. Filter by status='Open' (should show complaint_it, hide complaint_hostel)
        res_open = self.client.get('/admin/complaints?status=Open')
        self.assertEqual(res_open.status_code, 200)
        html_open = res_open.data.decode('utf-8')
        self.assertIn('Campus Wi-Fi AP 4 Failure', html_open)
        self.assertNotIn('Drinking Water Cooler Contamination', html_open)

        # 2. Filter by status='Resolved' (should show complaint_hostel, hide complaint_it)
        res_resolved = self.client.get('/admin/complaints?status=Resolved')
        self.assertEqual(res_resolved.status_code, 200)
        html_resolved = res_resolved.data.decode('utf-8')
        self.assertIn('Drinking Water Cooler Contamination', html_resolved)
        self.assertNotIn('Campus Wi-Fi AP 4 Failure', html_resolved)


if __name__ == '__main__':
    unittest.main()
