from django import forms
from .models import EquipmentItem, StockTransaction


class EquipmentItemForm(forms.ModelForm):
    class Meta:
        model = EquipmentItem
        fields = ['name', 'code', 'unit', 'quantity_in_stock', 'minimum_threshold']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')


class StockTransactionForm(forms.ModelForm):
    class Meta:
        model = StockTransaction
        fields = ['item', 'transaction_type', 'quantity', 'technician', 'complaint', 'remarks']
        widgets = {
            'remarks': forms.TextInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import User
        self.fields['technician'].queryset = User.objects.filter(role=User.Role.TECHNICIAN)
        self.fields['technician'].required = False
        self.fields['complaint'].required = False
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')
