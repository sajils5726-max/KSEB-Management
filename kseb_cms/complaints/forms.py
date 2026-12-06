from django import forms
from .models import Complaint, Feedback, ServiceRequest, ComplaintCategory, SubCategory


class ComplaintForm(forms.ModelForm):
    sub_category = forms.ModelChoiceField(
        queryset=SubCategory.objects.all(), required=False, label="Sub Category",
        help_text="Select a category first to see relevant sub-categories."
    )

    class Meta:
        model = Complaint
        fields = ['category', 'sub_category', 'area', 'description', 'attachment', 'is_emergency']
        widgets = {
            'description': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Describe the issue in detail (location landmark, since when, etc.)'
            }),
        }
        labels = {
            'is_emergency': 'This is an emergency (fallen pole/wire, fire hazard, major outage)',
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != 'is_emergency':
                field.widget.attrs.setdefault('class', 'form-control')
        self.fields['category'].widget.attrs['id'] = 'id_category'
        self.fields['sub_category'].widget.attrs['id'] = 'id_sub_category'
        self.fields['category'].widget.attrs['data-subcategory-toggle'] = 'true'
        if user and getattr(user, 'area_id', None):
            self.fields['area'].initial = user.area_id

        # Restrict initial sub-category choices to the currently selected/bound category
        # so validation works correctly; JS re-populates the full list for display.
        selected_category_id = None
        if self.data.get('category'):
            selected_category_id = self.data.get('category')
        elif self.instance and self.instance.pk:
            selected_category_id = self.instance.category_id
        if selected_category_id:
            self.fields['sub_category'].queryset = SubCategory.objects.filter(category_id=selected_category_id)

    def clean(self):
        cleaned_data = super().clean()
        category = cleaned_data.get('category')
        sub_category = cleaned_data.get('sub_category')
        if sub_category and category and sub_category.category_id != category.id:
            self.add_error('sub_category', "Selected sub-category does not belong to the chosen category.")
        return cleaned_data


class ComplaintTrackForm(forms.Form):
    complaint_id = forms.CharField(
        max_length=20, label="Complaint ID",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. KSEB-2026-123456'})
    )


class AssignOfficerForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['assigned_officer', 'priority', 'status']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import User
        area = self.instance.area if self.instance and self.instance.area_id else None
        qs = User.objects.filter(role=User.Role.OFFICER)
        if area:
            qs = qs.filter(area=area) | User.objects.filter(role=User.Role.OFFICER, area__isnull=True)
        self.fields['assigned_officer'].queryset = qs.distinct()
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')


class AssignTechnicianForm(forms.ModelForm):
    remarks = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=False)

    class Meta:
        model = Complaint
        fields = ['assigned_technician', 'priority']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import User
        area = self.instance.area if self.instance and self.instance.area_id else None
        qs = User.objects.filter(role=User.Role.TECHNICIAN)
        if area:
            qs = qs.filter(area=area) | User.objects.filter(role=User.Role.TECHNICIAN, area__isnull=True)
        self.fields['assigned_technician'].queryset = qs.distinct()
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')


class TechnicianUpdateForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['status', 'resolution_remarks', 'completion_proof']
        widgets = {
            'resolution_remarks': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].choices = [
            (Complaint.Status.TECHNICIAN_ON_WAY, 'Technician On the Way'),
            (Complaint.Status.IN_PROGRESS, 'In Progress'),
            (Complaint.Status.RESOLVED, 'Resolved'),
        ]
        for name, field in self.fields.items():
            if name != 'completion_proof':
                field.widget.attrs.setdefault('class', 'form-control')


class OfficerStatusUpdateForm(forms.ModelForm):
    remarks = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=False)

    class Meta:
        model = Complaint
        fields = ['status', 'priority']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 3, 'class': 'form-control',
                                              'placeholder': 'Tell us about your experience'}),
            'rating': forms.Select(attrs={'class': 'form-control'}),
        }


class ServiceRequestForm(forms.ModelForm):
    class Meta:
        model = ServiceRequest
        fields = ['request_type', 'area', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')


class CategoryForm(forms.ModelForm):
    class Meta:
        model = ComplaintCategory
        fields = ['name', 'description', 'icon', 'default_priority']
        widgets = {
            'description': forms.TextInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')
