"""
Unit & Integration Tests for Module 1 - Stage 2 (Complaint Submission & Pipeline Trigger)
Tests:
1. Successful complaint submission
2. Missing required fields validation
3. Invalid or empty complaint data validation (short title, description, invalid severity, negative affected users)
4. Unauthenticated submission prevention
5. Complaint ownership association (user_id strictly matches logged-in user)
6. Pipeline invocation and processing verification (queue_status, priority_score, priority_level)
7. Pipeline exception handling without losing saved complaint record
"""
import unittest
from unittest.mock import patch
from app import create_app
from app.models import db, User, Category, Complaint, IssueGroup, SimilarityRecord, ComplaintHistory


class TestModule1ComplaintSubmission(unittest.TestCase):

    def setUp(self):
        """Sets up test client and creates a test user for authenticated submission."""
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()

        self.test_email = "stage2_user@kle.ac.in"
        self.test_password = "Password@123"
        self.test_name = "Stage 2 Submitter"

        with self.app.app_context():
            # Clean up prior test complaints and test users
            test_users = User.query.filter(User.email.like('%stage2%@kle.ac.in')).all()
            for u in test_users:
                # Delete complaints submitted by test user
                Complaint.query.filter_by(user_id=u.user_id).delete()
                db.session.delete(u)
            db.session.commit()

            # Create authenticated test user
            self.user = User(
                full_name=self.test_name,
                email=self.test_email,
                role='user',
                is_active=True
            )
            self.user.set_password(self.test_password)
            db.session.add(self.user)
            db.session.commit()

            # Ensure at least one Category exists
            self.category = Category.query.first()
            self.assertIsNotNone(self.category, "Pre-seeded category required for testing")
            self.category_id = self.category.category_id

        # Log in the test client
        self.client.post('/auth/login', data={
            'email': self.test_email,
            'password': self.test_password
        })

    def tearDown(self):
        """Cleans up test data generated during testing."""
        with self.app.app_context():
            test_users = User.query.filter(User.email.like('%stage2%@kle.ac.in')).all()
            for u in test_users:
                # Delete any created complaints, histories, similarity records
                complaints = Complaint.query.filter_by(user_id=u.user_id).all()
                for c in complaints:
                    SimilarityRecord.query.filter_by(complaint_id=c.complaint_id).delete()
                    ComplaintHistory.query.filter_by(complaint_id=c.complaint_id).delete()
                    db.session.delete(c)
                db.session.delete(u)
            db.session.commit()

    def test_01_successful_complaint_submission(self):
        """Tests submitting a valid complaint, database persistence, and pipeline execution."""
        payload = {
            'title': 'Broken water pipe in hostel block A',
            'description': 'Water is constantly dripping from ceiling pipe in room 204 causing flooding on floor.',
            'category_id': str(self.category_id),
            'location': 'Hostel Block A, 2nd Floor, Room 204',
            'severity': '4',
            'affected_users': '12'
        }

        response = self.client.post('/user/submit', data=payload, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn('submitted successfully', response.data.decode('utf-8'))

        with self.app.app_context():
            complaint = Complaint.query.filter_by(title=payload['title']).first()
            self.assertIsNotNone(complaint, "Complaint was not saved to database")
            self.assertEqual(complaint.location, payload['location'])
            self.assertEqual(complaint.severity, 4)
            self.assertEqual(complaint.affected_users, 12)
            self.assertEqual(complaint.queue_status, 'Processed', "Pipeline must mark status as Processed")
            self.assertIsNotNone(complaint.priority_score, "Priority score must be calculated")
            self.assertIsNotNone(complaint.priority_level, "Priority level must be assigned")

    def test_02_missing_required_fields(self):
        """Tests that submitting forms with missing fields is rejected with validation alert."""
        payload = {
            'title': '',  # missing title
            'description': 'Valid description with more than 10 characters',
            'category_id': str(self.category_id),
            'location': 'Hostel Block A',
            'severity': '3',
            'affected_users': '1'
        }

        response = self.client.post('/user/submit', data=payload, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn('All required fields must be filled out', response.data.decode('utf-8'))

        with self.app.app_context():
            complaint = Complaint.query.filter_by(description=payload['description']).first()
            self.assertIsNone(complaint, "Complaint must not be saved when required fields are missing")

    def test_03_invalid_complaint_data(self):
        """Tests validation rules: short title, short description, invalid severity, negative affected users, non-existent category."""
        # 1. Title too short (< 5 chars)
        res1 = self.client.post('/user/submit', data={
            'title': 'Pipe',
            'description': 'Valid long description for complaint test',
            'category_id': str(self.category_id),
            'location': 'Hostel Block A',
            'severity': '3',
            'affected_users': '1'
        }, follow_redirects=True)
        self.assertIn('Title must be between 5 and 150 characters', res1.data.decode('utf-8'))

        # 2. Description too short (< 10 chars)
        res2 = self.client.post('/user/submit', data={
            'title': 'Valid Title Here',
            'description': 'Too short',
            'category_id': str(self.category_id),
            'location': 'Hostel Block A',
            'severity': '3',
            'affected_users': '1'
        }, follow_redirects=True)
        self.assertIn('at least 10 characters', res2.data.decode('utf-8'))

        # 3. Invalid severity (< 1 or > 5)
        res3 = self.client.post('/user/submit', data={
            'title': 'Valid Title Here',
            'description': 'Valid description for the complaint submission test',
            'category_id': str(self.category_id),
            'location': 'Hostel Block A',
            'severity': '9',  # invalid
            'affected_users': '1'
        }, follow_redirects=True)
        self.assertIn('between 1 (Low) and 5 (Critical)', res3.data.decode('utf-8'))

        # 4. Negative / zero affected users
        res4 = self.client.post('/user/submit', data={
            'title': 'Valid Title Here',
            'description': 'Valid description for the complaint submission test',
            'category_id': str(self.category_id),
            'location': 'Hostel Block A',
            'severity': '3',
            'affected_users': '-5'
        }, follow_redirects=True)
        self.assertIn('Affected users count must be at least 1', res4.data.decode('utf-8'))

        # 5. Non-existent category ID
        res5 = self.client.post('/user/submit', data={
            'title': 'Valid Title Here',
            'description': 'Valid description for the complaint submission test',
            'category_id': '99999',  # non-existent
            'location': 'Hostel Block A',
            'severity': '3',
            'affected_users': '1'
        }, follow_redirects=True)
        self.assertIn('select a valid category', res5.data.decode('utf-8'))

    def test_04_unauthenticated_submission(self):
        """Verifies that an unauthenticated client cannot submit complaints."""
        # Log out client
        self.client.get('/auth/logout')

        payload = {
            'title': 'Unauthenticated Complaint Attempt',
            'description': 'This should be rejected because user is not signed in.',
            'category_id': str(self.category_id),
            'location': 'Library Hall',
            'severity': '2',
            'affected_users': '5'
        }

        response = self.client.post('/user/submit', data=payload, follow_redirects=False)
        self.assertEqual(response.status_code, 302, "Unauthenticated POST must redirect to login")
        self.assertIn('/auth/login', response.headers.get('Location', ''))

        with self.app.app_context():
            complaint = Complaint.query.filter_by(title=payload['title']).first()
            self.assertIsNone(complaint, "Unauthenticated submission must not be saved to DB")

    def test_05_complaint_ownership_association(self):
        """Verifies that the saved complaint is strictly associated with current_user.user_id."""
        payload = {
            'title': 'Ownership Verification Complaint',
            'description': 'Valid detailed description confirming ownership of complaint record.',
            'category_id': str(self.category_id),
            'location': 'Academic Block 2',
            'severity': '3',
            'affected_users': '4'
        }

        self.client.post('/user/submit', data=payload, follow_redirects=True)

        with self.app.app_context():
            user = User.query.filter_by(email=self.test_email).first()
            complaint = Complaint.query.filter_by(title=payload['title']).first()
            self.assertIsNotNone(complaint)
            self.assertEqual(complaint.user_id, user.user_id, "Complaint user_id must strictly match logged-in user")
            self.assertEqual(complaint.author.email, self.test_email, "Author relationship must resolve correctly")

    def test_06_pipeline_invocation_after_submission(self):
        """Verifies that the automated pipeline is invoked, updating queue status and calculating priority."""
        payload = {
            'title': 'Pipeline Invocation Test Complaint',
            'description': 'Testing that pipeline runs automatically and produces similarity & priority trace.',
            'category_id': str(self.category_id),
            'location': 'Computer Lab 3',
            'severity': '5',
            'affected_users': '30'
        }

        self.client.post('/user/submit', data=payload, follow_redirects=True)

        with self.app.app_context():
            complaint = Complaint.query.filter_by(title=payload['title']).first()
            self.assertIsNotNone(complaint)
            self.assertEqual(complaint.queue_status, 'Processed')
            self.assertEqual(complaint.resolution_status, 'Open')
            self.assertIsNotNone(complaint.group_id, "Complaint must be assigned to an IssueGroup")
            self.assertGreater(float(complaint.priority_score), 0.0, "Priority score must be > 0")
            self.assertIn(complaint.priority_level, ['Low', 'Medium', 'High', 'Critical'])

            # Verify audit records created by pipeline
            sim_records = SimilarityRecord.query.filter_by(complaint_id=complaint.complaint_id).all()
            self.assertGreaterEqual(len(sim_records), 1, "Pipeline must generate SimilarityRecord")

            hist_records = ComplaintHistory.query.filter_by(complaint_id=complaint.complaint_id).all()
            self.assertGreaterEqual(len(hist_records), 1, "Pipeline must generate ComplaintHistory entry")

    def test_07_pipeline_failure_handling(self):
        """Verifies that if the pipeline encounters an exception, the complaint remains saved and user receives safe warning."""
        payload = {
            'title': 'Pipeline Failure Recovery Test',
            'description': 'Complaint must be preserved in database even if automated processing fails.',
            'category_id': str(self.category_id),
            'location': 'Hostel Block B',
            'severity': '3',
            'affected_users': '2'
        }

        # Mock process_complaint_pipeline to raise an intentional error
        with patch('app.routes.user_routes.process_complaint_pipeline', side_effect=RuntimeError("Simulated pipeline outage")):
            response = self.client.post('/user/submit', data=payload, follow_redirects=True)
            self.assertEqual(response.status_code, 200)
            self.assertIn('automated processing encountered an error', response.data.decode('utf-8'))

        with self.app.app_context():
            complaint = Complaint.query.filter_by(title=payload['title']).first()
            self.assertIsNotNone(complaint, "Complaint must be preserved in DB even if pipeline fails")
            self.assertEqual(complaint.title, payload['title'])


if __name__ == '__main__':
    unittest.main()
