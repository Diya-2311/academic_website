"""Tests for the common layout, home page, authentication, and order requests."""

from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import AssignmentOrder

User = get_user_model()


class PublicWebsiteLayoutTests(TestCase):
    """Verify template inheritance, shared layout partials, and all routes."""

    ROUTE_NAMES = [
        'core:home',
        'core:services',
        'core:pricing',
        'core:order',
        'core:faqs',
        'core:contact',
        'core:about',
        'core:login',
        'core:register',
    ]

    def test_all_routes_return_200_and_share_common_layout(self):
        """Every public and account placeholder route renders the shared layout."""
        for route_name in self.ROUTE_NAMES:
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, 'base.html')
                self.assertTemplateUsed(response, 'includes/header.html')
                self.assertTemplateUsed(response, 'includes/navbar.html')
                self.assertTemplateUsed(response, 'includes/footer.html')
                self.assertContains(response, 'Class Assignment Help')
                self.assertContains(response, 'support@classassignmenthelp.com')

    def test_home_page_contains_all_required_sections_and_ctas(self):
        """Home page displays all 8 planned sections and key navigation CTAs."""
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/home.html')

        expected_phrases = [
            'Academic guidance built for',          # 1. Main banner
            'A smoother way for students to manage', # 2. Short introduction
            'Support across every stage of your coursework', # 3. Service highlights
            'Why Students Choose Us',                # 4. Benefits
            'Four straightforward steps from brief to delivery', # 5. Process
            'Fair, student-friendly rates with zero hidden fees', # 6. Pricing CTA
            'Quick answers to common questions',     # 7. FAQs preview
            'Talk to our student support team anytime', # 8. Contact CTA
        ]
        for phrase in expected_phrases:
            with self.subTest(phrase=phrase):
                self.assertContains(response, phrase)

        # Verify links to Services, Pricing, Order, Login, and Register exist
        for target in ('core:services', 'core:pricing', 'core:order', 'core:login', 'core:register', 'core:faqs', 'core:contact'):
            self.assertContains(response, f'href="{reverse(target)}"')

        # Verify hero & intro static imagery are referenced
        self.assertContains(response, 'images/hero-study.jpg')
        self.assertContains(response, 'images/student-support.jpg')
        self.assertContains(response, 'images/logo-mark.svg')

    def test_active_navigation_sets_aria_current_page(self):
        """Current page link in the shared navbar uses aria-current='page'."""
        response = self.client.get(reverse('core:pricing'))
        self.assertContains(
            response,
            f'href="{reverse("core:pricing")}" aria-current="page"',
        )

        login_response = self.client.get(reverse('core:login'))
        self.assertContains(
            login_response,
            f'href="{reverse("core:login")}" aria-current="page"',
        )

    def test_account_entry_points_open_auth_forms(self):
        """Login and Register pages render real working forms with autofill hints."""
        login_res = self.client.get(reverse('core:login'))
        self.assertTemplateUsed(login_res, 'core/login.html')
        self.assertContains(login_res, 'Sign in to your account')
        self.assertContains(login_res, 'autocomplete="current-password"')
        self.assertContains(login_res, 'autocomplete="username"')

        register_res = self.client.get(reverse('core:register'))
        self.assertTemplateUsed(register_res, 'core/register.html')
        self.assertContains(register_res, 'Create your account')
        self.assertContains(register_res, 'autocomplete="new-password"')
        self.assertContains(register_res, 'autocomplete="name"')


class AuthenticationFlowTests(TestCase):
    """Verify student registration, login, logout, dashboard protection, and redirects."""

    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse('core:register'),
            {
                'full_name': 'Jordan Patel',
                'email': 'Jordan.Patel@University.edu',
                'password': 'StrongCoursePassword!9',
            },
            follow=True,
        )
        self.assertRedirects(response, reverse('core:dashboard'))
        self.assertTrue(response.context['user'].is_authenticated)

        user = User.objects.get(email='jordan.patel@university.edu')
        self.assertEqual(user.username, 'jordan.patel@university.edu')
        self.assertEqual(user.first_name, 'Jordan')
        self.assertEqual(user.last_name, 'Patel')
        self.assertTrue(user.check_password('StrongCoursePassword!9'))
        self.assertContains(response, 'Logout')
        self.assertContains(response, 'Dashboard')

    def test_register_rejects_duplicate_email_case_insensitively(self):
        User.objects.create_user(
            username='student@university.edu',
            email='student@university.edu',
            password='ValidPassword!42',
            first_name='Alex',
        )
        response = self.client.post(
            reverse('core:register'),
            {
                'full_name': 'Alex Rivera',
                'email': 'STUDENT@university.edu',
                'password': 'AnotherValidPassword!42',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'An account with this email already exists')
        self.assertEqual(User.objects.count(), 1)

    def test_register_rejects_weak_password(self):
        response = self.client.post(
            reverse('core:register'),
            {
                'full_name': 'Taylor Kim',
                'email': 'taylor@university.edu',
                'password': '123',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors['password'])
        self.assertEqual(User.objects.count(), 0)

    def test_login_authenticates_case_insensitively_and_handles_remember_me(self):
        User.objects.create_user(
            username='maya@university.edu',
            email='maya@university.edu',
            password='SecureStudyPassword!7',
            first_name='Maya',
        )
        response = self.client.post(
            reverse('core:login'),
            {
                'email': 'Maya@University.edu',
                'password': 'SecureStudyPassword!7',
                # remember_me omitted => expire session at browser close
            },
            follow=True,
        )
        self.assertRedirects(response, reverse('core:dashboard'))
        self.assertTrue(response.context['user'].is_authenticated)
        self.assertTrue(self.client.session.get_expire_at_browser_close())

    def test_login_rejects_invalid_credentials(self):
        User.objects.create_user(
            username='sam@university.edu',
            email='sam@university.edu',
            password='CorrectPassword!9',
        )
        response = self.client.post(
            reverse('core:login'),
            {
                'email': 'sam@university.edu',
                'password': 'WrongPassword!1',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid email or password')
        self.assertFalse(response.context['user'].is_authenticated)

    def test_login_honors_safe_next_and_blocks_external_next(self):
        User.objects.create_user(
            username='nina@university.edu',
            email='nina@university.edu',
            password='SafeRedirectPassword!5',
        )
        safe_res = self.client.post(
            reverse('core:login'),
            {
                'email': 'nina@university.edu',
                'password': 'SafeRedirectPassword!5',
                'next': reverse('core:order'),
            },
        )
        self.assertRedirects(safe_res, reverse('core:order'))

        self.client.logout()
        unsafe_res = self.client.post(
            reverse('core:login'),
            {
                'email': 'nina@university.edu',
                'password': 'SafeRedirectPassword!5',
                'next': 'https://evil.example/phish',
            },
        )
        self.assertRedirects(unsafe_res, reverse('core:dashboard'))

    def test_dashboard_requires_login_and_logout_is_post_only(self):
        anon_res = self.client.get(reverse('core:dashboard'))
        self.assertRedirects(
            anon_res,
            f"{reverse('core:login')}?next={reverse('core:dashboard')}",
        )

        user = User.objects.create_user(
            username='leo@university.edu',
            email='leo@university.edu',
            password='LogoutCheckPassword!3',
            first_name='Leo',
        )
        self.client.force_login(user)

        get_logout = self.client.get(reverse('core:logout'))
        self.assertEqual(get_logout.status_code, 405)

        post_logout = self.client.post(reverse('core:logout'), follow=True)
        self.assertRedirects(post_logout, reverse('core:home'))
        self.assertFalse(post_logout.context['user'].is_authenticated)
        self.assertContains(post_logout, 'You have been signed out safely.')

    def test_authenticated_user_redirected_away_from_login_and_register(self):
        user = User.objects.create_user(
            username='zoe@university.edu',
            email='zoe@university.edu',
            password='AlreadySignedIn!8',
        )
        self.client.force_login(user)
        self.assertRedirects(self.client.get(reverse('core:login')), reverse('core:dashboard'))
        self.assertRedirects(self.client.get(reverse('core:register')), reverse('core:dashboard'))


class AssignmentOrderFlowTests(TestCase):
    """Verify services-to-order preselection, submission, confirmation, and dashboard."""

    def test_services_links_preselect_service_on_order_page(self):
        services_res = self.client.get(reverse('core:services'))
        self.assertContains(services_res, '?service=Research%20Papers')
        self.assertContains(services_res, '?service=Essay%20Writing')

        order_res = self.client.get(f"{reverse('core:order')}?service=Research%20Papers")
        self.assertEqual(order_res.status_code, 200)
        self.assertContains(order_res, 'Submit an Assignment Request')
        self.assertContains(order_res, 'Submitted Requests')
        self.assertNotContains(order_res, 'Create Free Account')
        self.assertNotContains(order_res, 'Order Submission Form Coming Soon')
        self.assertContains(order_res, '<option value="Research Papers" selected>')

    def test_guest_can_submit_order_and_see_it_in_submitted_requests(self):
        deadline = (date.today() + timedelta(days=5)).isoformat()
        res = self.client.post(
            reverse('core:order'),
            {
                'service_type': 'Case Studies',
                'academic_level': 'Undergraduate',
                'title': 'Healthcare Supply Chain Analysis',
                'pages': 3,
                'deadline': deadline,
                'contact_email': 'guest@university.edu',
                'instructions': 'Analyze resilience strategies with APA references and three peer-reviewed sources.',
            },
            follow=True,
        )
        self.assertEqual(res.status_code, 200)
        order = AssignmentOrder.objects.get()
        self.assertEqual(order.service_type, 'Case Studies')
        self.assertEqual(order.estimated_price, Decimal('48.00'))
        self.assertIsNone(order.user)
        self.assertContains(res, f'Request Submitted — {order.reference_code}')
        self.assertContains(res, 'Healthcare Supply Chain Analysis')
        self.assertContains(res, '$48.00')
        self.assertContains(res, 'Submitted')

    def test_authenticated_user_order_appears_on_dashboard(self):
        user = User.objects.create_user(
            username='aria@university.edu',
            email='aria@university.edu',
            password='OrderFlowPassword!9',
            first_name='Aria',
        )
        self.client.force_login(user)

        deadline = (date.today() + timedelta(days=4)).isoformat()
        res = self.client.post(
            reverse('core:order'),
            {
                'service_type': 'Programming & Lab Work',
                'academic_level': 'Graduate & Capstone',
                'title': 'Django REST API Lab Assignment',
                'pages': 2,
                'deadline': deadline,
                'contact_email': 'aria@university.edu',
                'instructions': 'Implement serializers, viewsets, and unit tests for the sample project.',
            },
            follow=True,
        )
        self.assertEqual(res.status_code, 200)
        order = AssignmentOrder.objects.get()
        self.assertEqual(order.user, user)
        self.assertEqual(order.estimated_price, Decimal('44.00'))

        dashboard_res = self.client.get(reverse('core:dashboard'))
        self.assertContains(dashboard_res, order.reference_code)
        self.assertContains(dashboard_res, 'Django REST API Lab Assignment')
        self.assertContains(dashboard_res, '$44.00')

    def test_order_rejects_past_deadline_and_disallowed_file(self):
        past_deadline = (date.today() - timedelta(days=1)).isoformat()
        bad_file = SimpleUploadedFile('malware.exe', b'not allowed', content_type='application/octet-stream')
        res = self.client.post(
            reverse('core:order'),
            {
                'service_type': 'Essay Writing',
                'academic_level': 'Undergraduate',
                'title': 'Valid Topic Title',
                'pages': 2,
                'deadline': past_deadline,
                'contact_email': 'student@university.edu',
                'instructions': 'Detailed essay prompt description for testing validation rules.',
                'attachment': bad_file,
            },
        )
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'today or a future date')
        self.assertContains(res, 'Unsupported file type')
        self.assertEqual(AssignmentOrder.objects.count(), 0)
