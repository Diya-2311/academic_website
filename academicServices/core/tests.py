"""Tests for the Week 2 common layout, home page, and customer entry points."""

from django.test import TestCase
from django.urls import reverse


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

    def test_account_entry_points_open_placeholders(self):
        """Login and Register placeholders load clearly without errors."""
        login_res = self.client.get(reverse('core:login'))
        self.assertTemplateUsed(login_res, 'core/login.html')
        self.assertContains(login_res, 'Student Login')

        register_res = self.client.get(reverse('core:register'))
        self.assertTemplateUsed(register_res, 'core/register.html')
        self.assertContains(register_res, 'Create a Student Account')
