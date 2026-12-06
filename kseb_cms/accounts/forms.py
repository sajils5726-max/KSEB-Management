from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User


class CitizenRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=15, required=True, label="Mobile Number")
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=True)
    consumer_number = forms.CharField(max_length=30, required=False, label="Consumer Number (optional)")
    area = forms.ModelChoiceField(queryset=None, required=True, label="Service Area / Section")

    class Meta:
        model = User
        fields = [
            'username', 'first_name', 'last_name', 'email', 'phone_number',
            'address', 'consumer_number', 'area', 'password1', 'password2',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from locations.models import Area
        self.fields['area'].queryset = Area.objects.select_related('district').all()
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.CITIZEN
        user.email = self.cleaned_data['email']
        user.phone_number = self.cleaned_data['phone_number']
        user.address = self.cleaned_data['address']
        user.consumer_number = self.cleaned_data.get('consumer_number', '')
        user.area = self.cleaned_data['area']
        if commit:
            user.save()
        return user


class KsebLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone_number', 'address',
                  'consumer_number', 'profile_photo']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != 'profile_photo':
                field.widget.attrs.setdefault('class', 'form-control')


class StaffCreationForm(UserCreationForm):
    """Used by Admin to create Officer / Technician accounts."""
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=15, required=True)
    role = forms.ChoiceField(choices=[(User.Role.OFFICER, 'Officer'), (User.Role.TECHNICIAN, 'Technician')])
    area = forms.ModelChoiceField(queryset=None, required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone_number',
                  'role', 'area', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from locations.models import Area
        self.fields['area'].queryset = Area.objects.select_related('district').all()
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = self.cleaned_data['role']
        user.email = self.cleaned_data['email']
        user.phone_number = self.cleaned_data['phone_number']
        user.area = self.cleaned_data['area']
        if commit:
            user.save()
        return user
