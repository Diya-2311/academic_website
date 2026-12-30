"""Views for the Class Assignment Help public website and entry points."""

from django.shortcuts import render


HOME_SERVICES = [
    {
        'title': 'Essay Writing',
        'description': (
            'Clear, well-structured analytical, argumentative, and reflective '
            'essays tailored to your rubric and academic level.'
        ),
        'turnaround': 'From 12 hours',
        'icon': 'book',
    },
    {
        'title': 'Research Papers',
        'description': (
            'Source-backed papers featuring literature reviews, proper APA, MLA, '
            'or Harvard citations, and disciplined formatting.'
        ),
        'turnaround': 'From 24 hours',
        'icon': 'search',
    },
    {
        'title': 'Case Studies',
        'description': (
            'Applied analysis for business, nursing, law, and social sciences '
            'with structured recommendations and evidence.'
        ),
        'turnaround': 'From 24 hours',
        'icon': 'layers',
    },
    {
        'title': 'Programming & Lab Work',
        'description': (
            'Clean, documented solutions and walkthroughs across Python, Java, '
            'SQL, web development, and data analysis tasks.'
        ),
        'turnaround': 'From 12 hours',
        'icon': 'code',
    },
    {
        'title': 'Editing & Proofreading',
        'description': (
            'Line-by-line review for grammar, flow, tone, citation accuracy, '
            'and rubric alignment before you submit.'
        ),
        'turnaround': 'From 6 hours',
        'icon': 'edit',
    },
    {
        'title': 'Presentations & Slides',
        'description': (
            'Concise slide decks paired with speaker notes designed to communicate '
            'complex research clearly in class.'
        ),
        'turnaround': 'From 12 hours',
        'icon': 'slides',
    },
]

HOME_BENEFITS = [
    {
        'title': 'Subject-Matter Specialists',
        'description': (
            'Work with qualified academic contributors matched directly to your '
            'course level and discipline.'
        ),
        'icon': 'award',
    },
    {
        'title': 'Original, Citation-Ready Work',
        'description': (
            'Every draft is prepared from scratch with properly formatted references '
            'to match your required citation style.'
        ),
        'icon': 'shield',
    },
    {
        'title': 'Reliable On-Time Delivery',
        'description': (
            'Clear milestone tracking keeps urgent deadlines predictable and gives '
            'you time to review before submission.'
        ),
        'icon': 'clock',
    },
    {
        'title': 'Transparent Student Pricing',
        'description': (
            'Upfront per-page estimates based on level, deadline, and complexity — '
            'no surprise fees at checkout.'
        ),
        'icon': 'tag',
    },
    {
        'title': 'Direct Order Tracking',
        'description': (
            'Monitor status updates from requirement upload through final delivery '
            'inside one organized student portal.'
        ),
        'icon': 'check-circle',
    },
    {
        'title': 'Free Revision Window',
        'description': (
            'Request refinements against your original instructions so the finished '
            'deliverable aligns with your expectations.'
        ),
        'icon': 'refresh',
    },
]

PROCESS_STEPS = [
    {
        'number': '01',
        'title': 'Share Your Requirements',
        'description': (
            'Choose your service type, academic level, deadline, and upload your '
            'assignment brief or rubric files.'
        ),
    },
    {
        'number': '02',
        'title': 'Review Pricing & Confirm',
        'description': (
            'See a clear cost breakdown before confirming your request and completing '
            'secure online payment.'
        ),
    },
    {
        'number': '03',
        'title': 'Track Your Progress',
        'description': (
            'Follow real-time milestones, clarify details with support, and receive '
            'updates as your draft progresses.'
        ),
    },
    {
        'number': '04',
        'title': 'Review & Download',
        'description': (
            'Inspect your completed files, request revisions if needed, and download '
            'with confidence ahead of your deadline.'
        ),
    },
]

PRICING_TIERS = [
    {
        'level': 'High School & Foundation',
        'price': '$12',
        'unit': '/ page',
        'note': 'Ideal for essays, summaries, and guided homework reviews.',
        'featured': False,
    },
    {
        'level': 'Undergraduate',
        'price': '$16',
        'unit': '/ page',
        'note': 'Research papers, case studies, lab reports, and presentations.',
        'featured': True,
    },
    {
        'level': 'Graduate & Capstone',
        'price': '$22',
        'unit': '/ page',
        'note': 'Advanced analysis, thesis chapters, and technical coursework.',
        'featured': False,
    },
]

HOME_FAQS = [
    {
        'question': 'How do I submit my assignment requirements?',
        'answer': (
            'Open the Submit Order page to select your subject, academic level, '
            'word count, and deadline, then attach your prompt, rubric, or class notes.'
        ),
    },
    {
        'question': 'How is pricing calculated before I place an order?',
        'answer': (
            'Estimates are calculated transparently from four factors: service type, '
            'academic level, deadline urgency, and total length or technical scope.'
        ),
    },
    {
        'question': 'Can I track the progress of my request?',
        'answer': (
            'Yes. Once customer accounts launch in the upcoming phase, you will be '
            'able to sign in to track order status, upload clarifications, and download '
            'completed files from one dashboard.'
        ),
    },
    {
        'question': 'Do you support revisions if my rubric needs adjustments?',
        'answer': (
            'Revisions aligned with your original brief are included within the '
            'review window so you can fine-tune structure, formatting, or citations.'
        ),
    },
]


def home(request):
    """Render the redesigned Class Assignment Help home page."""
    context = {
        'services': HOME_SERVICES,
        'benefits': HOME_BENEFITS,
        'process_steps': PROCESS_STEPS,
        'pricing_tiers': PRICING_TIERS,
        'faqs': HOME_FAQS,
    }
    return render(request, 'core/home.html', context)


def services(request):
    """Placeholder page for Academic Services catalog."""
    return render(
        request,
        'core/services.html',
        {'services': HOME_SERVICES},
    )


def pricing(request):
    """Placeholder page for Pricing overview."""
    return render(
        request,
        'core/pricing.html',
        {'pricing_tiers': PRICING_TIERS},
    )


def order(request):
    """Placeholder page for Assignment Order submission."""
    return render(request, 'core/order.html')


def faqs(request):
    """Placeholder page for Frequently Asked Questions."""
    return render(request, 'core/faqs.html', {'faqs': HOME_FAQS})


def contact(request):
    """Placeholder page for Contact & Support."""
    return render(request, 'core/contact.html')


def about(request):
    """Placeholder page for About Class Assignment Help."""
    return render(
        request,
        'core/about.html',
        {'benefits': HOME_BENEFITS[:4]},
    )


def login_view(request):
    """Placeholder page for customer Login entry point."""
    return render(request, 'core/login.html')


def register_view(request):
    """Placeholder page for customer Registration entry point."""
    return render(request, 'core/register.html')
