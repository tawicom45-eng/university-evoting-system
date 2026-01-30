from django import forms
from django.contrib.auth import get_user_model
from .models import Profile
from django.core.exceptions import ValidationError
import re
from django.contrib.auth.models import Group


class RegistrationForm(forms.Form):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    student_id = forms.CharField(max_length=64)
    admin_id = forms.CharField(max_length=64, required=False)
    email = forms.EmailField(required=False)
    department = forms.CharField(max_length=200, required=False)
    year_of_study = forms.CharField(max_length=50, required=False)
    # Derive choices from the Profile model to stay in sync
    role = forms.ChoiceField(choices=Profile.ROLE_CHOICES, required=False)

    def __init__(self, *args, allowed_roles=None, **kwargs):
        super().__init__(*args, **kwargs)
        # If allowed_roles provided, use them to restrict choices
        if allowed_roles:
            try:
                # allowed_roles expected as list of (val,label)
                self.fields['role'].choices = allowed_roles
            except Exception:
                pass
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)
    terms = forms.BooleanField()

    def clean_student_id(self):
        raw = (self.cleaned_data.get('student_id') or '').strip()
        sid = raw.upper()
        role = (self.data.get('role') or self.cleaned_data.get('role') or '').lower()
        User = get_user_model()
        # Admins/staff do not require student IDs
        if role in ('admin', 'staff'):
            return sid or None
        if not sid:
            raise forms.ValidationError('Student ID is required')
        # Pattern: letters/digits/dash/slash, length 8-25
        import re
        # Allow common formats like:
        # CIT-01-1234/2024, BSC-CS-045/2023, ENG-2021-0789, SCI/ICT/1123/22
        # Pattern: alphanumeric program/faculty code (2-6 chars), optional second code block,
        # followed by 1-3 numeric segments (admission/sequence/year). Examples:
        # CIT-01-1234/2024, BSC-CS-045/2023, ENG-2021-0789, SCI/ICT/1123/22, C027/404747/2024
        student_pattern = r'^(?=.{8,25}$)[A-Z0-9]{2,6}(?:[-/][A-Z0-9]{2,6})?(?:[-/]\d{2,6}){1,3}$'
        if not re.fullmatch(student_pattern, sid):
            raise forms.ValidationError('Invalid student ID format (use e.g., CIT-01-1234/2024)')
        if Profile.objects.filter(student_id=sid).exists():
            raise forms.ValidationError('A profile with this student ID already exists')
        if User.objects.filter(institution_id__iexact=sid).exists():
            raise forms.ValidationError('An account with this ID already exists')
        return sid

    def clean_admin_id(self):
        admin_id = (self.cleaned_data.get('admin_id') or '').strip()
        role = (self.data.get('role') or self.cleaned_data.get('role') or '').lower()
        if role in ('admin', 'staff'):
            if not admin_id:
                raise forms.ValidationError('Unique ID is required for this account')
            import re
            if role == 'admin':
                # letters, digits, underscore, 3-32 chars
                if not re.fullmatch(r'[A-Za-z0-9_]{3,32}', admin_id):
                    raise forms.ValidationError('Admin ID must be 3-32 chars (letters, digits, underscore)')
            else:
                # staff/payroll: upper, letters/digits/dash, 4-20
                admin_id = admin_id.upper()
                if not re.fullmatch(r'[A-Z0-9\\-]{4,20}', admin_id):
                    raise forms.ValidationError('Staff ID must be 4-20 chars (letters, digits, dash)')
            # Ensure uniqueness across usernames and student_id field
            User = get_user_model()
            if User.objects.filter(username__iexact=admin_id).exists():
                raise forms.ValidationError('This ID is already in use')
            if User.objects.filter(institution_id__iexact=admin_id).exists():
                raise forms.ValidationError('An account with this ID already exists')
            if Profile.objects.filter(student_id=admin_id).exists():
                raise forms.ValidationError('A profile with this ID already exists')
        return admin_id

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            User = get_user_model()
            if User.objects.filter(email__iexact=email).exists():
                raise ValidationError('A user with this email already exists')
        return email

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        role = (cleaned.get('role') or '').lower()
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Passwords do not match')
        # Stronger password policy
        if p1:
            if len(p1) < 8:
                raise forms.ValidationError('Password must be at least 8 characters')
            if not re.search(r"[A-Z]", p1):
                raise forms.ValidationError('Password must include at least one uppercase letter')
            if not re.search(r"[a-z]", p1):
                raise forms.ValidationError('Password must include at least one lowercase letter')
            if not re.search(r"[0-9]", p1):
                raise forms.ValidationError('Password must include at least one digit')
            if not re.search(r"[^A-Za-z0-9]", p1):
                raise forms.ValidationError('Password must include at least one special character')
        # Admin-specific checks
        if role == 'admin':
            if len(p1 or '') < 12:
                raise forms.ValidationError('Admin passwords must be at least 12 characters')
            if not cleaned.get('email'):
                raise forms.ValidationError('Email is required for admin accounts')
            if not cleaned.get('admin_id'):
                raise forms.ValidationError('Unique Admin ID is required for admin accounts')
            # Ignore student fields for admins
            cleaned['student_id'] = None
            cleaned['department'] = ''
            cleaned['year_of_study'] = ''
        if role == 'staff':
            if not cleaned.get('admin_id'):
                raise forms.ValidationError('Staff number is required')
            # Staff do not need student fields
            cleaned['student_id'] = None
            cleaned['department'] = ''
            cleaned['year_of_study'] = ''
        return cleaned

    def save(self):
        User = get_user_model()
        role = (self.cleaned_data.get('role') or '').lower() or 'student'
        # Determine username / identifier
        if role in ('admin', 'staff'):
            username = self.cleaned_data.get('admin_id')
        else:
            username = self.cleaned_data.get('email') or self.cleaned_data.get('student_id')

        institution_id = (
            self.cleaned_data.get('admin_id')
            or self.cleaned_data.get('student_id')
            or self.cleaned_data.get('email')
            or username
        )

        email = self.cleaned_data.get('email') or ''
        user = User.objects.create_user(
            username=username,
            email=email,
            password=self.cleaned_data.get('password1'),
            institution_id=institution_id,
            role=role,
        )
        user.first_name = self.cleaned_data.get('first_name')
        user.last_name = self.cleaned_data.get('last_name')
        if role == 'admin':
            user.is_staff = True
            user.is_superuser = False
        if role == 'staff':
            user.is_staff = True
        user.save()
        # create profile
        if role == 'student':
            profile_student_id = self.cleaned_data.get('student_id')
        else:
            profile_student_id = self.cleaned_data.get('admin_id') or None
        p = Profile.objects.create(user=user, student_id=profile_student_id)
        # set role if provided
        try:
            role_val = role or self.cleaned_data.get('role')
            if role_val:
                p.role = role_val
        except Exception:
            pass
        # Assign user to a group matching the role (create if missing)
        try:
            role_name = (p.role or '').capitalize()
            if role_name:
                g, _ = Group.objects.get_or_create(name=role_name)
                user.groups.add(g)
        except Exception:
            pass
        # Store extra attributes only for students
        if role == 'student':
            p.attributes = p.attributes or {}
            p.attributes.update({
                'department': self.cleaned_data.get('department'),
                'year_of_study': self.cleaned_data.get('year_of_study')
            })
        p.save()
        return user

# Government ID Upload Forms

class GovernmentIDUploadForm(forms.Form):
    """
    Form for uploading both front and back sides of a Kenyan Government ID.
    """
    
    front_image = forms.ImageField(
        required=True,
        label='ID Card Front Side',
        help_text='Upload a clear photo of the front of your ID card',
        widget=forms.FileInput(attrs={
            'accept': 'image/*',
            'class': 'form-control',
            'id': 'id_front_image',
        })
    )
    
    back_image = forms.ImageField(
        required=True,
        label='ID Card Back Side',
        help_text='Upload a clear photo of the back of your ID card',
        widget=forms.FileInput(attrs={
            'accept': 'image/*',
            'class': 'form-control',
            'id': 'id_back_image',
        })
    )
    
    consent_two_sided = forms.BooleanField(
        required=True,
        label='I understand that both sides of my ID card are required for verification',
        initial=False,
    )
    
    consent_data_usage = forms.BooleanField(
        required=True,
        label='I consent to the use of my ID data for identity verification purposes only',
        initial=False,
    )
    
    def clean_front_image(self):
        """Validate front image."""
        front_image = self.cleaned_data.get('front_image')
        if front_image:
            self._validate_image(front_image, 'Front')
        return front_image
    
    def clean_back_image(self):
        """Validate back image."""
        back_image = self.cleaned_data.get('back_image')
        if back_image:
            self._validate_image(back_image, 'Back')
        return back_image
    
    def _validate_image(self, image, side_name='Image'):
        """Validate image file properties."""
        import os
        from PIL import Image
        
        # Check file size (max 5MB)
        if image.size > 5 * 1024 * 1024:
            raise ValidationError(
                f"{side_name} image is too large (max 5MB)"
            )
        
        # Check file extension
        valid_extensions = ['.jpg', '.jpeg', '.png', '.gif']
        ext = os.path.splitext(image.name)[1].lower()
        if ext not in valid_extensions:
            raise ValidationError(
                f"{side_name} image must be JPG, PNG, or GIF format"
            )
        
        # Check image dimensions
        try:
            img = Image.open(image)
            width, height = img.size
            
            if width < 400 or height < 300:
                raise ValidationError(
                    f"{side_name} image resolution too low (min: 400x300)"
                )
        except ValidationError:
            raise
        except Exception as e:
            raise ValidationError(f"Could not read {side_name.lower()} image")
    
    def clean(self):
        """Validate form overall."""
        cleaned_data = super().clean()
        front = cleaned_data.get('front_image')
        back = cleaned_data.get('back_image')
        
        if front and back:
            if front.name == back.name and front.size == back.size:
                raise ValidationError(
                    "Front and back images cannot be the same"
                )
        
        return cleaned_data


class GovernmentIDFrontUploadForm(forms.Form):
    """
    Form for uploading just the front side of a Kenyan Government ID.
    """
    
    front_image = forms.ImageField(
        required=True,
        label='ID Card Front Side',
        help_text='Upload a clear photo of the front of your ID card',
        widget=forms.FileInput(attrs={
            'accept': 'image/*',
            'class': 'form-control',
            'id': 'id_front_image',
        })
    )
    
    def clean_front_image(self):
        """Validate front image."""
        front_image = self.cleaned_data.get('front_image')
        if front_image:
            self._validate_image(front_image, 'Front')
        return front_image
    
    def _validate_image(self, image, side_name='Image'):
        """Validate image file properties."""
        import os
        from PIL import Image
        
        if image.size > 5 * 1024 * 1024:
            raise ValidationError(f"{side_name} image is too large (max 5MB)")
        
        valid_extensions = ['.jpg', '.jpeg', '.png', '.gif']
        ext = os.path.splitext(image.name)[1].lower()
        if ext not in valid_extensions:
            raise ValidationError(f"{side_name} image must be JPG, PNG, or GIF")
        
        try:
            img = Image.open(image)
            width, height = img.size
            if width < 400 or height < 300:
                raise ValidationError(f"{side_name} resolution too low (min: 400x300)")
        except ValidationError:
            raise
        except Exception:
            raise ValidationError(f"Could not read {side_name.lower()} image")


class GovernmentIDBackUploadForm(forms.Form):
    """
    Form for uploading just the back side of a Kenyan Government ID.
    """
    
    back_image = forms.ImageField(
        required=True,
        label='ID Card Back Side',
        help_text='Upload a clear photo of the back of your ID card',
        widget=forms.FileInput(attrs={
            'accept': 'image/*',
            'class': 'form-control',
            'id': 'id_back_image',
        })
    )
    
    def clean_back_image(self):
        """Validate back image."""
        back_image = self.cleaned_data.get('back_image')
        if back_image:
            self._validate_image(back_image, 'Back')
        return back_image
    
    def _validate_image(self, image, side_name='Image'):
        """Validate image file properties."""
        import os
        from PIL import Image
        
        if image.size > 5 * 1024 * 1024:
            raise ValidationError(f"{side_name} image is too large (max 5MB)")
        
        valid_extensions = ['.jpg', '.jpeg', '.png', '.gif']
        ext = os.path.splitext(image.name)[1].lower()
        if ext not in valid_extensions:
            raise ValidationError(f"{side_name} image must be JPG, PNG, or GIF")
        
        try:
            img = Image.open(image)
            width, height = img.size
            if width < 400 or height < 300:
                raise ValidationError(f"{side_name} resolution too low (min: 400x300)")
        except ValidationError:
            raise
        except Exception:
            raise ValidationError(f"Could not read {side_name.lower()} image")