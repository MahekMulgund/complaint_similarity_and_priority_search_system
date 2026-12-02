"""
Unit & Integration Tests for Module 1 - Stage 1 (Authentication & User Accounts)
Tests:
1. Successful registration
2. Duplicate email registration rejection
3. Password confirmation mismatch
4. Missing registration fields validation
5. Successful login & session establishment
6. Incorrect password rejection
7. Unknown email rejection
8. Logout & session termination
9. Access to protected pages when logged out
"""
import unittest
from app import create_app
from app.models import db, User


class TestModule1Auth(unittest.TestCase):

    def setUp(self):
        """Prepares test client and cleans up any previous test accounts."""
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()

        self.test_email = "ayeesha_test@kle.ac.in"
        self.test_password = "Password@123"
        self.test_name = "Ayeesha Test"

        with self.app.app_context():
            # Clean up test accounts if previously left over
            old_users = User.query.filter(User.email.like('%test@kle.ac.in')).all()
            for u in old_users:
                db.session.delete(u)
            db.session.commit()

    def tearDown(self):
        """Cleans up test accounts created during test execution."""
        with self.app.app_context():
            old_users = User.query.filter(User.email.like('%test@kle.ac.in')).all()
            for u in old_users:
                db.session.delete(u)
            db.session.commit()

    def test_01_successful_registration(self):
        """Tests valid registration and verifies DB persistence with role='user'."""
        response = self.client.post('/auth/register', data={
            'full_name': self.test_name,
            'email': self.test_email,
            'password': self.test_password,
            'confirm_password': self.test_password
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn('Account created successfully', response.data.decode('utf-8'))

        with self.app.app_context():
            user = User.query.filter_by(email=self.test_email).first()
            self.assertIsNotNone(user, "User was not saved to database")
            self.assertEqual(user.full_name, self.test_name)
            self.assertEqual(user.role, 'user', "Role must strictly be 'user'")
            self.assertTrue(user.check_password(self.test_password))

    def test_02_duplicate_email_registration(self):
        """Tests that duplicate email registration is rejected with appropriate message."""
        # First registration
        self.client.post('/auth/register', data={
            'full_name': self.test_name,
            'email': self.test_email,
            'password': self.test_password,
            'confirm_password': self.test_password
        })

        # Second registration with identical email
        response = self.client.post('/auth/register', data={
            'full_name': 'Duplicate User',
            'email': self.test_email,
            'password': 'DifferentPassword',
            'confirm_password': 'DifferentPassword'
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn('already exists', response.data.decode('utf-8'))

    def test_03_password_confirmation_mismatch(self):
        """Tests that mismatched password and confirm_password is rejected."""
        response = self.client.post('/auth/register', data={
            'full_name': self.test_name,
            'email': self.test_email,
            'password': self.test_password,
            'confirm_password': 'MismatchedPassword'
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn('Passwords do not match', response.data.decode('utf-8'))

        with self.app.app_context():
            user = User.query.filter_by(email=self.test_email).first()
            self.assertIsNone(user, "User must not be saved on mismatched password")

    def test_04_missing_registration_fields(self):
        """Tests that submitting missing required fields is rejected."""
        response = self.client.post('/auth/register', data={
            'full_name': '',
            'email': self.test_email,
            'password': self.test_password,
            'confirm_password': self.test_password
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn('All fields are required', response.data.decode('utf-8'))

    def test_05_successful_login(self):
        """Tests successful login with correct credentials and role-based redirect."""
        # Register user first
        self.client.post('/auth/register', data={
            'full_name': self.test_name,
            'email': self.test_email,
            'password': self.test_password,
            'confirm_password': self.test_password
        })

        # Login with valid credentials
        response = self.client.post('/auth/login', data={
            'email': self.test_email,
            'password': self.test_password
        }, follow_redirects=False)

        # Must redirect to user dashboard
        self.assertEqual(response.status_code, 302)
        self.assertIn('/user/dashboard', response.headers.get('Location', ''))

        # Verify session is established
        with self.client.session_transaction() as session:
            self.assertIn('_user_id', session)

    def test_06_incorrect_password(self):
        """Tests login rejection when password does not match hash."""
        self.client.post('/auth/register', data={
            'full_name': self.test_name,
            'email': self.test_email,
            'password': self.test_password,
            'confirm_password': self.test_password
        })

        response = self.client.post('/auth/login', data={
            'email': self.test_email,
            'password': 'WrongPassword123'
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn('Invalid email or password', response.data.decode('utf-8'))

    def test_07_unknown_email(self):
        """Tests login rejection for unregistered email addresses."""
        response = self.client.post('/auth/login', data={
            'email': 'nonexistent_user@kle.ac.in',
            'password': 'AnyPassword'
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn('Invalid email or password', response.data.decode('utf-8'))

    def test_08_logout(self):
        """Tests terminating an active user session."""
        # Register and login
        self.client.post('/auth/register', data={
            'full_name': self.test_name,
            'email': self.test_email,
            'password': self.test_password,
            'confirm_password': self.test_password
        })
        self.client.post('/auth/login', data={
            'email': self.test_email,
            'password': self.test_password
        })

        # Logout redirects to login page
        response = self.client.get('/auth/logout', follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/auth/login', response.headers.get('Location', ''))

        # Following redirect confirms the flash message on login page
        follow_response = self.client.get('/auth/login')
        self.assertIn('You have been logged out successfully', follow_response.data.decode('utf-8'))

    def test_09_protected_page_access_when_logged_out(self):
        """Verifies that unauthenticated requests to protected pages are redirected to login."""
        protected_routes = [
            '/user/dashboard',
            '/user/submit',
            '/user/track/1',
            '/admin/dashboard',
            '/admin/complaints'
        ]

        for route in protected_routes:
            response = self.client.get(route, follow_redirects=False)
            self.assertEqual(
                response.status_code, 302,
                f"Unauthenticated user was not redirected for protected route {route}"
            )
            self.assertIn('/auth/login', response.headers.get('Location', ''))


if __name__ == '__main__':
    unittest.main()
