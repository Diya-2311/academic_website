"""Site-wide template context shared by the common website layout."""

from datetime import datetime


def site_info(request):
    """Provide brand metadata, navigation links, and contact details to templates."""
    return {
        'site_name': 'Class Assignment Help',
        'site_tagline': 'Structured Academic Support',
        'site_description': (
            'An educational support platform helping students explore academic '
            'services, review transparent pricing, upload requirements, and track orders.'
        ),
        'site_contact': {
            'email': 'support@classassignmenthelp.com',
            'phone': '+1 (555) 234-5678',
            'hours': 'Mon–Sun · 24/7 Student Support',
            'address': '120 University Ave, Suite 400, Boston, MA 02115',
        },
        'nav_links': [
            {'label': 'Home', 'url_name': 'home'},
            {'label': 'Services', 'url_name': 'services'},
            {'label': 'Pricing', 'url_name': 'pricing'},
            {'label': 'Submit Order', 'url_name': 'order'},
            {'label': 'FAQs', 'url_name': 'faqs'},
            {'label': 'Contact', 'url_name': 'contact'},
        ],
        'footer_service_links': [
            {'label': 'Essay Writing', 'url_name': 'services'},
            {'label': 'Research Papers', 'url_name': 'services'},
            {'label': 'Case Studies', 'url_name': 'services'},
            {'label': 'Programming Help', 'url_name': 'services'},
            {'label': 'Editing & Proofreading', 'url_name': 'services'},
        ],
        'current_year': datetime.now().year,
    }
