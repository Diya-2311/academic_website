"""Forms for Class Assignment Help student accounts and assignment orders."""

import os
from datetime import date

from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import AssignmentOrder

User = get_user_model()

ALLOWED_UPLOAD_EXTENSIONS = {
    '.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt',
    '.ppt', '.pptx', '.xls', '.xlsx', '.csv',
    '.zip', '.py', '.jpg', '.jpeg', '.png',
}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


class StudentRegistrationForm(forms.Form):
    """Streamlined registration using full name, email, and a single password field."""

    full_name = forms.CharField(
        label='Full name',
        max_length=150,
        required=True,
        widget=forms.TextInput(
            attrs={
                'id': 'id_full_name',
                'class': 'form-input',
                'autocomplete': 'name',
                'enterkeyhint': 'next',
                'placeholder': 'e.g., Jordan Patel',
            }
        ),
    )
    email = forms.EmailField(
        label='Email address',
        max_length=254,
        required=True,
        widget=forms.EmailInput(
            attrs={
                'id': 'id_email',
                'class': 'form-input',
                'autocomplete': 'username',
                'spellcheck': 'false',
                'enterkeyhint': 'next',
                'placeholder': 'you@university.edu',
            }
        ),
    )
    password = forms.CharField(
        label='Password',
        required=True,
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'id': 'id_password',
                'class': 'form-input form-input-password',
                'autocomplete': 'new-password',
                'minlength': '8',
                'enterkeyhint': 'done',
            }
        ),
    )

    def clean_full_name(self):
        name = ' '.join(self.cleaned_data['full_name'].split())
        if len(name) < 2:
            raise ValidationError('Please enter your full name (at least 2 characters).')
        return name

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists() or User.objects.filter(
            username__iexact=email
        ).exists():
            raise ValidationError(
                'An account with this email already exists. Please sign in instead.'
            )
        return email

    def clean_password(self):
        password = self.cleaned_data['password']
        # Validate against Django's configured AUTH_PASSWORD_VALIDATORS
        temp_user = User(
            username=self.cleaned_data.get('email', ''),
            email=self.cleaned_data.get('email', ''),
            first_name=self.cleaned_data.get('full_name', ''),
        )
        validate_password(password, user=temp_user)
        return password

    def save(self):
        full_name = self.cleaned_data['full_name']
        parts = full_name.split(None, 1)
        first_name = parts[0]
        last_name = parts[1] if len(parts) > 1 else ''
        email = self.cleaned_data['email']
        password = self.cleaned_data['password']

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )
        return user


class StudentLoginForm(forms.Form):
    """Student sign-in form using email address and password."""

    email = forms.EmailField(
        label='Email address',
        max_length=254,
        required=True,
        widget=forms.EmailInput(
            attrs={
                'id': 'id_login_email',
                'class': 'form-input',
                'autocomplete': 'username',
                'spellcheck': 'false',
                'enterkeyhint': 'next',
                'placeholder': 'you@university.edu',
            }
        ),
    )
    password = forms.CharField(
        label='Password',
        required=True,
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'id': 'id_login_password',
                'class': 'form-input form-input-password',
                'autocomplete': 'current-password',
                'enterkeyhint': 'done',
            }
        ),
    )
    remember_me = forms.BooleanField(
        label='Keep me signed in on this device',
        required=False,
        initial=True,
        widget=forms.CheckboxInput(
            attrs={
                'id': 'id_remember_me',
                'class': 'form-checkbox',
            }
        ),
    )

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')

        if email and password:
            normalized_email = email.strip().lower()
            user = authenticate(
                self.request,
                username=normalized_email,
                password=password,
            )

            # Support accounts created in /admin/ with a custom username matching this email
            if user is None:
                matched = User.objects.filter(email__iexact=normalized_email).first()
                if matched is not None:
                    user = authenticate(
                        self.request,
                        username=matched.get_username(),
                        password=password,
                    )

            if user is None:
                raise ValidationError(
                    'Invalid email or password. Please check your details and try again.',
                    code='invalid_login',
                )
            if not user.is_active:
                raise ValidationError(
                    'This account is inactive. Please contact support for help.',
                    code='inactive',
                )
            self.user_cache = user

        return cleaned_data

    def get_user(self):
        return self.user_cache


class AssignmentOrderForm(forms.ModelForm):
    """Form allowing students to submit an assignment request or order."""

    class Meta:
        model = AssignmentOrder
        fields = [
            'service_type',
            'academic_level',
            'title',
            'pages',
            'deadline',
            'contact_email',
            'instructions',
            'attachment',
        ]
        labels = {
            'service_type': 'Service type',
            'academic_level': 'Academic level',
            'title': 'Assignment title / topic',
            'pages': 'Estimated pages',
            'deadline': 'Target deadline',
            'contact_email': 'Contact email',
            'instructions': 'Assignment instructions & rubric details',
            'attachment': 'Reference file or prompt (optional)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['pages'].min_value = 1
        self.fields['pages'].max_value = 200
        self.fields['attachment'].required = False

    def clean_title(self):
        title = ' '.join(self.cleaned_data['title'].split())
        if len(title) < 4:
            raise ValidationError('Please enter a descriptive assignment title (at least 4 characters).')
        return title

    def clean_instructions(self):
        instructions = self.cleaned_data['instructions'].strip()
        if len(instructions) < 10:
            raise ValidationError('Please provide at least a short description of your requirements (10+ characters).')
        return instructions

    def clean_pages(self):
        pages = self.cleaned_data['pages']
        if pages < 1 or pages > 200:
            raise ValidationError('Please enter a page count between 1 and 200.')
        return pages

    def clean_deadline(self):
        deadline = self.cleaned_data['deadline']
        if deadline < date.today():
            raise ValidationError('Please choose today or a future date for your deadline.')
        return deadline

    def clean_attachment(self):
        uploaded = self.cleaned_data.get('attachment')
        if not uploaded:
            return uploaded
        ext = os.path.splitext(uploaded.name)[1].lower()
        if ext not in ALLOWED_UPLOAD_EXTENSIONS:
            raise ValidationError(
                'Unsupported file type. Allowed formats: PDF, Word, Text, PowerPoint, Excel, CSV, ZIP, Python, JPG, or PNG.'
            )
        if uploaded.size > MAX_UPLOAD_BYTES:
            raise ValidationError('File size must be 10 MB or smaller.')
        return uploaded
