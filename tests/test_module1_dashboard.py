"""
Unit & Integration Tests for Module 1 - Stage 3 (User Dashboard & Complaint Tracking)
Tests:
Positive Scenarios:
1. Authenticated user can open dashboard.
2. Dashboard shows the logged-in user's complaints (and isolates from other users).
3. Authenticated user can open their own complaint details.
4. Authenticated user can view their complaint history.
Negative Scenarios:
5. Unauthenticated user is redirected to login.
6. User cannot access another user's complaint details (403 Forbidden).
7. User cannot view another user's complaint history (403 Forbidden).
Edge Cases:
8. User with zero complaints gets a valid empty-state dashboard.
9. Complaint with no history is handled gracefully.
10. Invalid/nonexistent complaint ID is handled safely (404 Not Found).
"""
import unittest
from datetime import datetime
from app import create_app
from app.models import db, User, Category, Complaint, ComplaintHistory


class TestModule1Dashboard(unittest.TestCase):

    def setUp(self):
        """Sets up test client and creates isolated test users and categories."""
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()

        self.user_a_email = "dash_user_a@kle.ac.in"
        self.user_b_email = "dash_user_b@kle.ac.in"
        self.user_empty_email = "dash_user_empty@kle.ac.in"
        self.password = "Password@123"

        with self.app.app_context():
            # Clean up prior test data
            test_users = User.query.filter(User.email.like('%dash_user%@kle.ac.in')).all()
            for u in test_users:
                complaints = Complaint.query.filter_by(user_id=u.user_id).all()
                for c in complaints:
                    ComplaintHistory.query.filter_by(complaint_id=c.complaint_id).delete()
                    db.session.delete(c)
                db.session.delete(u)
            db.session.commit()

            # Ensure category exists
            category = Category.query.first()
            self.category_id = category.category_id

            # User A
            self.user_a = User(
                full_name="User Alpha",
                email=self.user_a_email,
                role='user',
                is_active=True
            )
            self.user_a.set_password(self.password)
            db.session.add(self.user_a)

            # User B
            self.user_b = User(
                full_name="User Beta",
                email=self.user_b_email,
                role='user',
                is_active=True
            )
            self.user_b.set_password(self.password)
            db.session.add(self.user_b)

            # User with zero complaints
            self.user_empty = User(
                full_name="User Empty",
                email=self.user_empty_email,
                role='user',
                is_active=True
            )
            self.user_empty.set_password(self.password)
            db.session.add(self.user_empty)

            db.session.commit()

            # Create complaint for User A
            self.complaint_a = Complaint(
                user_id=self.user_a.user_id,
                category_id=self.category_id,
                title="User A Wifi Disconnection",
                description="Wifi keeps disconnecting in Library 2nd floor hall.",
                location="Central Library, Room 201",
                severity=3,
                affected_users=15,
                priority_score=65.50,
                priority_level='Medium',
                queue_status='Processed',
                resolution_status='In Progress'
            )
            db.session.add(self.complaint_a)

            # Create complaint for User B
            self.complaint_b = Complaint(
                user_id=self.user_b.user_id,
                category_id=self.category_id,
                title="User B Broken Window Glass",
                description="Window glass shattered in Hostel Block C room 102.",
                location="Hostel Block C, Room 102",
                severity=4,
                affected_users=4,
                priority_score=78.00,
                priority_level='High',
                queue_status='Processed',
                resolution_status='Open'
            )
            db.session.add(self.complaint_b)

            # Create complaint without history for User A
            self.complaint_no_history = Complaint(
                user_id=self.user_a.user_id,
                category_id=self.category_id,
                title="User A Clean Drinking Water Filter",
                description="Water filter needs periodic servicing and cleaning.",
                location="Academic Block 1",
                severity=2,
                affected_users=30,
                queue_status='Queued',
                resolution_status='Open'
            )
            db.session.add(self.complaint_no_history)

            db.session.commit()

            self.user_a_id = self.user_a.user_id
            self.user_b_id = self.user_b.user_id
            self.complaint_a_id = self.complaint_a.complaint_id
            self.complaint_b_id = self.complaint_b.complaint_id
            self.complaint_no_hist_id = self.complaint_no_history.complaint_id

            # Add History record for Complaint A
            hist_entry = ComplaintHistory(
                complaint_id=self.complaint_a_id,
                actor_id=self.user_a_id,
                status_type='resolution_status',
                old_value='Open',
                new_value='In Progress',
                remarks='Assigned technician to inspect access point.'
            )
            db.session.add(hist_entry)
            db.session.commit()

    def tearDown(self):
        """Cleans up created test records."""
        with self.app.app_context():
            test_users = User.query.filter(User.email.like('%dash_user%@kle.ac.in')).all()
            for u in test_users:
                complaints = Complaint.query.filter_by(user_id=u.user_id).all()
                for c in complaints:
                    ComplaintHistory.query.filter_by(complaint_id=c.complaint_id).delete()
                    db.session.delete(c)
                db.session.delete(u)
            db.session.commit()

    def login_as(self, email):
        """Helper to authenticate as a given test user."""
        return self.client.post('/auth/login', data={
            'email': email,
            'password': self.password
        }, follow_redirects=False)

    # --------------------------------------------------------------------------
    # Positive Scenarios
    # --------------------------------------------------------------------------
    def test_01_authenticated_user_can_open_dashboard(self):
        """Tests that an authenticated user can open the dashboard with HTTP 200."""
        self.login_as(self.user_a_email)
        response = self.client.get('/user/dashboard')
        self.assertEqual(response.status_code, 200)
        self.assertIn('My Complaints Dashboard', response.data.decode('utf-8'))
        self.assertIn('Submit New Complaint', response.data.decode('utf-8'))

    def test_02_dashboard_shows_logged_in_user_complaints(self):
        """Tests that dashboard shows only the logged-in user's complaints and isolates other users."""
        self.login_as(self.user_a_email)
        response = self.client.get('/user/dashboard')
        html = response.data.decode('utf-8')

        # User A's complaints must appear
        self.assertIn('User A Wifi Disconnection', html)
        self.assertIn(f'#{self.complaint_a_id}', html)
        self.assertIn('User A Clean Drinking Water Filter', html)

        # User B's complaint must NOT appear
        self.assertNotIn('User B Broken Window Glass', html)
        self.assertNotIn(f'#{self.complaint_b_id}', html)

    def test_03_authenticated_user_can_open_own_complaint_details(self):
        """Tests that user can view full details of their own complaint."""
        self.login_as(self.user_a_email)
        response = self.client.get(f'/user/complaint/{self.complaint_a_id}')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')

        self.assertIn(f'Complaint Details: #{self.complaint_a_id}', html)
        self.assertIn('User A Wifi Disconnection', html)
        self.assertIn('Central Library, Room 201', html)
        self.assertIn('Medium (Score: 65.50)', html)
        self.assertIn('In Progress', html)

    def test_04_authenticated_user_can_view_own_complaint_history(self):
        """Tests that user can view chronological status history of their own complaint."""
        self.login_as(self.user_a_email)
        response = self.client.get(f'/user/track/{self.complaint_a_id}')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')

        self.assertIn('Processing Timeline &amp; Status History', html)
        self.assertIn('Assigned technician to inspect access point', html)
        self.assertIn('Open', html)
        self.assertIn('In Progress', html)

    # --------------------------------------------------------------------------
    # Negative Scenarios
    # --------------------------------------------------------------------------
    def test_05_unauthenticated_user_redirected_to_login(self):
        """Verifies that unauthenticated access to dashboard/details/track redirects to login."""
        endpoints = [
            '/user/dashboard',
            f'/user/complaint/{self.complaint_a_id}',
            f'/user/track/{self.complaint_a_id}'
        ]
        for ep in endpoints:
            response = self.client.get(ep, follow_redirects=False)
            self.assertEqual(response.status_code, 302, f"Expected 302 redirect for {ep}")
            self.assertIn('/auth/login', response.headers.get('Location', ''))

    def test_06_user_cannot_access_another_user_complaint_details(self):
        """Verifies that User A cannot view User B's complaint details via URL tampering (403 Forbidden)."""
        self.login_as(self.user_a_email)
        response = self.client.get(f'/user/complaint/{self.complaint_b_id}')
        self.assertEqual(response.status_code, 403, "Access to another user's complaint must return 403 Forbidden")

    def test_07_user_cannot_view_another_user_complaint_history(self):
        """Verifies that User A cannot view User B's tracking timeline (403 Forbidden)."""
        self.login_as(self.user_a_email)
        response = self.client.get(f'/user/track/{self.complaint_b_id}')
        self.assertEqual(response.status_code, 403, "Tracking another user's complaint must return 403 Forbidden")

    # --------------------------------------------------------------------------
    # Edge Cases
    # --------------------------------------------------------------------------
    def test_08_user_with_zero_complaints_empty_state(self):
        """Verifies that a user with no complaints receives a clean, friendly empty-state page."""
        self.login_as(self.user_empty_email)
        response = self.client.get('/user/dashboard')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')

        self.assertIn('No complaints submitted yet', html)
        self.assertIn('Lodge Your First Complaint', html)

    def test_09_complaint_with_no_history_handled_gracefully(self):
        """Verifies that a complaint without any history entries renders a graceful empty-history state."""
        self.login_as(self.user_a_email)
        response = self.client.get(f'/user/track/{self.complaint_no_hist_id}')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')

        self.assertIn('No status history records found', html)

    def test_10_invalid_nonexistent_complaint_id_handled_safely(self):
        """Verifies that accessing a nonexistent complaint ID returns HTTP 404 Not Found."""
        self.login_as(self.user_a_email)
        res_detail = self.client.get('/user/complaint/999999')
        self.assertEqual(res_detail.status_code, 404)

        res_track = self.client.get('/user/track/999999')
        self.assertEqual(res_track.status_code, 404)


if __name__ == '__main__':
    unittest.main()
