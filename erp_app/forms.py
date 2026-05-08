from django import forms
from django.contrib.auth.forms import UserChangeForm
from django.contrib.auth.models import User
from django.forms import formset_factory, modelformset_factory
from decimal import Decimal
from .models import ProcessingOutput
from .models import (
    Sponsor, SponsorTransaction, RawMaterial, PurchaseEntry,
    PurchaseOrder, PurchaseOrderItem, FinalMaterial, ProcessingEntry, SaleEntry,
    Employee, Attendance, SalaryPayment, Leave, ExtraExpense,
    ProcessingOutput, DailyOutputEntry, CentralDailyCost
)


class CustomUserChangeForm(UserChangeForm):
    """Custom form for editing users - restricts fields shown."""
    password = None

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'is_active')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
        }


# ==================== SPONSOR FORMS ====================
class SponsorForm(forms.ModelForm):
    class Meta:
        model = Sponsor
        fields = ['name', 'contact_person', 'phone', 'email', 'address',
                  'profit_percentage', 'loss_percentage', 'is_active']
        widgets = {
            'name': forms.TextInput(
                attrs={'class': 'form-control premium-control', 'placeholder': 'Enter sponsor name'}),
            'contact_person': forms.TextInput(
                attrs={'class': 'form-control premium-control', 'placeholder': 'Contact person name'}),
            'phone': forms.TextInput(attrs={'class': 'form-control premium-control', 'placeholder': 'Phone number'}),
            'email': forms.EmailInput(attrs={'class': 'form-control premium-control', 'placeholder': 'Email address'}),
            'address': forms.Textarea(
                attrs={'class': 'form-control premium-control', 'rows': 3, 'placeholder': 'Full address'}),
            'profit_percentage': forms.NumberInput(
                attrs={'class': 'form-control premium-control', 'step': '0.01', 'placeholder': '0.00'}),
            'loss_percentage': forms.NumberInput(
                attrs={'class': 'form-control premium-control', 'step': '0.01', 'placeholder': '0.00'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class SponsorTransactionForm(forms.ModelForm):
    class Meta:
        model = SponsorTransaction
        fields = ['type', 'amount', 'date', 'description']
        widgets = {
            'type': forms.Select(attrs={
                'class': 'form-control form-control-lg',
                'style': 'border-radius: 10px; padding: 12px;'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control form-control-lg',
                'style': 'border-radius: 10px; padding: 12px;',
                'step': '0.01',
                'placeholder': '0.00'
            }),
            'date': forms.DateInput(attrs={
                'class': 'form-control form-control-lg',
                'style': 'border-radius: 10px; padding: 12px;',
                'type': 'date'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'style': 'border-radius: 10px; padding: 12px;',
                'rows': 3,
                'placeholder': 'Optional description...'
            }),
        }

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount and amount <= 0:
            raise forms.ValidationError("Amount must be greater than zero.")
        return amount

    def clean(self):
        cleaned_data = super().clean()
        transaction_type = cleaned_data.get('type')
        description = cleaned_data.get('description', '')

        # Auto-add description for loss transactions
        if transaction_type == 'loss' and 'loss' not in description.lower():
            cleaned_data['description'] = f"Loss deduction - {description}" if description else "Loss deduction"

        return cleaned_data


class RawMaterialForm(forms.ModelForm):
    class Meta:
        model = RawMaterial
        fields = ['name', 'unit', 'current_stock']


class PurchaseEntryForm(forms.ModelForm):
    UNIT_CHOICES = [
        ('kg', 'Kilogram (kg)'),
        ('ton', 'Ton (1 ton = 1000 kg)'),
        ('lb', 'Pound (1 lb = 0.4536 kg)'),
    ]
    purchase_unit = forms.ChoiceField(choices=UNIT_CHOICES, label='Unit', initial='kg')

    class Meta:
        model = PurchaseEntry
        fields = ['raw_material', 'quantity', 'unit_price', 'date', 'invoice_no', 'notes']


class PurchaseOrderForm(forms.ModelForm):
    class Meta:
        model = PurchaseOrder
        fields = ['order_date', 'payment_method']
        widgets = {
            'order_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
        }


class PurchaseOrderItemForm(forms.ModelForm):
    item_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter item name'}))

    class Meta:
        model = PurchaseOrderItem
        fields = ['item_name', 'quantity', 'unit', 'unit_price']
        widgets = {
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'unit': forms.TextInput(attrs={'class': 'form-control', 'value': 'kg'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }


class FinalMaterialForm(forms.ModelForm):
    class Meta:
        model = FinalMaterial
        fields = ['name', 'unit']


class ProcessingEntryForm(forms.ModelForm):
    class Meta:
        model = ProcessingEntry
        fields = ['raw_material', 'raw_quantity_consumed', 'date', 'notes']
        widgets = {
            'raw_material': forms.Select(attrs={'class': 'form-control', 'id': 'id_raw_material'}),
            'raw_quantity_consumed': forms.NumberInput(
                attrs={'class': 'form-control', 'step': '0.01', 'id': 'id_raw_quantity_consumed'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        original_stock_value = kwargs.pop('original_stock_value', None)
        super().__init__(*args, **kwargs)

        if 'raw_material' in self.fields:
            materials = RawMaterial.objects.all()
            choices = []
            for m in materials:
                if original_stock_value is not None and self.instance and self.instance.pk:
                    display = f"{m.name} (Original Stock: {original_stock_value} {m.unit})"
                else:
                    display = f"{m.name} (Stock: {m.current_stock} {m.unit})"
                choices.append((m.id, display))
            self.fields['raw_material'].choices = choices

    def clean(self):
        cleaned_data = super().clean()
        raw_material = cleaned_data.get('raw_material')
        quantity = cleaned_data.get('raw_quantity_consumed')

        if raw_material and quantity:
            if quantity <= 0:
                self.add_error('raw_quantity_consumed', 'Quantity must be greater than zero.')
            elif self.instance and self.instance.pk:
                # Edit mode - check against original stock
                original_stock = self.instance.get_original_stock()
                if quantity > original_stock:
                    self.add_error('raw_quantity_consumed',
                                   f'Cannot exceed original stock! Maximum allowed: {original_stock} {raw_material.unit}')
            else:
                # Create mode - check against current stock
                if raw_material.current_stock < quantity:
                    self.add_error('raw_quantity_consumed',
                                   f'Insufficient stock! Available: {raw_material.current_stock} {raw_material.unit}')
        return cleaned_data

# FIXED: ProcessingOutputForm - matches the actual model fields
class ProcessingOutputForm(forms.ModelForm):
    class Meta:
        model = ProcessingOutput
        fields = ['final_material_name' ]  # Added 'unit'
        widgets = {
            'final_material_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter final material name'
            }),
            'quantity_produced': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': '0.00'
            }),
            'unit': forms.TextInput(attrs={  # Added this widget
                'class': 'form-control',
                'placeholder': 'e.g., kg, pieces'
            }),
        }

class CentralDailyCostForm(forms.ModelForm):
    class Meta:
        model = CentralDailyCost
        fields = ['date', 'amount', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Optional'}),
        }


class DailyOutputEntryForm(forms.ModelForm):
    class Meta:
        model = DailyOutputEntry
        fields = ['date', 'quantity', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Optional'}),
        }


class SaleEntryForm(forms.ModelForm):
    final_material = forms.ModelChoiceField(
        queryset=FinalMaterial.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    quantity = forms.DecimalField(
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': 'any', 'id': 'id_quantity'})
    )
    unit_price = forms.DecimalField(
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'})
    )
    date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    customer_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'}), required=False
    )
    invoice_no = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'}), required=False
    )
    notes = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2}), required=False
    )

    class Meta:
        model = SaleEntry
        fields = ['final_material', 'quantity', 'unit_price', 'date', 'customer_name', 'invoice_no', 'notes']

    def clean_quantity(self):
        """Validate quantity against available stock"""
        quantity = self.cleaned_data.get('quantity')
        final_material = self.cleaned_data.get('final_material')

        # For existing sale (edit), we need to check differently
        if self.instance.pk:
            old_quantity = self.instance.quantity
            # Calculate how much additional stock is needed
            additional_needed = quantity - old_quantity

            if additional_needed > 0 and additional_needed > final_material.current_stock:
                raise forms.ValidationError(
                    f'Only {final_material.current_stock} {final_material.unit} available. '
                    f'You are trying to sell {additional_needed} more.'
                )
        else:
            # New sale
            if quantity > final_material.current_stock:
                raise forms.ValidationError(
                    f'Insufficient stock! Only {final_material.current_stock} {final_material.unit} available.'
                )

        return quantity

class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['name', 'position', 'monthly_salary', 'phone', 'email', 'hire_date']
        widgets = {
            'hire_date': forms.DateInput(attrs={'type': 'date'}),
        }


class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['employee', 'date', 'status', 'join_time', 'exit_time']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'join_time': forms.TimeInput(attrs={'type': 'time'}),
            'exit_time': forms.TimeInput(attrs={'type': 'time'}),
        }


class SalaryPaymentForm(forms.ModelForm):
    year = forms.ChoiceField(choices=[(y, y) for y in range(2020, 2031)], label='Year')
    month = forms.ChoiceField(choices=[(m, m) for m in range(1, 13)], label='Month')

    class Meta:
        model = SalaryPayment
        fields = ['employee', 'amount', 'paid_date', 'notes']
        widgets = {
            'paid_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }


class BulkAttendanceForm(forms.Form):
    date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    join_time = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time'}), required=False)
    exit_time = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time'}), required=False)
    employees = forms.ModelMultipleChoiceField(
        queryset=Employee.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    status = forms.ChoiceField(choices=[('present', 'Present'), ('absent', 'Absent')])


class LeaveForm(forms.ModelForm):
    class Meta:
        model = Leave
        fields = ['employee', 'leave_type', 'start_date', 'end_date', 'reason', 'status']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'reason': forms.Textarea(attrs={'rows': 2}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class ExtraExpenseForm(forms.ModelForm):
    class Meta:
        model = ExtraExpense
        fields = ['description', 'amount', 'date', 'category', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }


# At the bottom of forms.py, add:
PurchaseOrderItemFormSet = modelformset_factory(
    PurchaseOrderItem,
    form=PurchaseOrderItemForm,
    extra=1,
    can_delete=True
)