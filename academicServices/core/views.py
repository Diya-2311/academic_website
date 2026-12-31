"""Views for the Class Assignment Help public website and entry points."""

from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import AssignmentOrderForm, StudentLoginForm, StudentRegistrationForm
from .models import AssignmentOrder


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


def _get_visible_orders(request):
    """Return submitted orders for the current signed-in user or guest session."""
    if request.user.is_authenticated:
        return AssignmentOrder.objects.filter(user=request.user)
    session_ids = request.session.get('submitted_order_ids', [])
    if session_ids:
        return AssignmentOrder.objects.filter(pk__in=session_ids)
    return AssignmentOrder.objects.none()


def order(request):
    """Submit a new assignment request/order and display submitted orders."""
    valid_services = {choice[0] for choice in AssignmentOrder.SERVICE_CHOICES}
    requested_service = request.GET.get('service', '').strip()
    initial_service = requested_service if requested_service in valid_services else 'Essay Writing'
    default_deadline = (date.today() + timedelta(days=3)).isoformat()

    if request.method == 'POST':
        form = AssignmentOrderForm(data=request.POST, files=request.FILES)
        if form.is_valid():
            new_order = form.save(commit=False)
            if request.user.is_authenticated:
                new_order.user = request.user
            new_order.save()

            # Track guest orders in session so submitters see them right away
            if not request.user.is_authenticated:
                session_ids = list(request.session.get('submitted_order_ids', []))
                if new_order.pk not in session_ids:
                    session_ids.insert(0, new_order.pk)
                    request.session['submitted_order_ids'] = session_ids[:20]

            messages.success(
                request,
                f'Request {new_order.reference_code} ("{new_order.title}") has been submitted successfully!',
            )
            return redirect(f"{reverse('core:order')}?submitted={new_order.reference_code}")
    else:
        initial = {
            'service_type': initial_service,
            'academic_level': 'Undergraduate',
            'pages': 1,
            'deadline': default_deadline,
        }
        if request.user.is_authenticated and request.user.email:
            initial['contact_email'] = request.user.email
        form = AssignmentOrderForm(initial=initial)

    submitted_orders = _get_visible_orders(request)
    latest_ref = request.GET.get('submitted', '')
    latest_order = None
    if latest_ref:
        for item in submitted_orders:
            if item.reference_code == latest_ref:
                latest_order = item
                break

    return render(
        request,
        'core/order.html',
        {
            'form': form,
            'submitted_orders': submitted_orders,
            'latest_order': latest_order,
            'today_iso': date.today().isoformat(),
            'pricing_tiers': PRICING_TIERS,
        },
    )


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


def _safe_next_url(request, default_route='core:dashboard'):
    """Return a validated same-host redirect URL, falling back to default_route."""
    next_url = request.POST.get('next') or request.GET.get('next')
    if next_url and url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return reverse(default_route)


def login_view(request):
    """Handle student sign-in with email and password."""
    if request.user.is_authenticated:
        return redirect('core:dashboard')

    next_url = request.GET.get('next', '')

    if request.method == 'POST':
        form = StudentLoginForm(request=request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if not form.cleaned_data.get('remember_me'):
                request.session.set_expiry(0)
            display_name = user.first_name or user.email or user.get_username()
            messages.success(request, f'Welcome back, {display_name}!')
            return redirect(_safe_next_url(request))
        next_url = request.POST.get('next', '')
    else:
        form = StudentLoginForm(request=request)

    return render(
        request,
        'core/login.html',
        {
            'form': form,
            'next': next_url,
        },
    )


def register_view(request):
    """Handle new student account registration and automatic sign-in."""
    if request.user.is_authenticated:
        return redirect('core:dashboard')

    next_url = request.GET.get('next', '')

    if request.method == 'POST':
        form = StudentRegistrationForm(data=request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            display_name = user.first_name or user.email
            messages.success(
                request,
                f'Your account is ready, {display_name}. Welcome to Class Assignment Help!',
            )
            return redirect(_safe_next_url(request))
        next_url = request.POST.get('next', '')
    else:
        form = StudentRegistrationForm()

    return render(
        request,
        'core/register.html',
        {
            'form': form,
            'next': next_url,
        },
    )


@require_POST
def logout_view(request):
    """Sign out the current user via POST and return to the home page."""
    logout(request)
    messages.info(request, 'You have been signed out safely.')
    return redirect('core:home')


@login_required(login_url='core:login')
def dashboard_view(request):
    """Authenticated student dashboard showing account info and submitted orders."""
    orders = AssignmentOrder.objects.filter(user=request.user)
    return render(
        request,
        'core/dashboard.html',
        {'orders': orders},
    )
