from django import forms
from django.contrib.auth.forms import UserChangeForm
from django.contrib.auth.models import User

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


class SponsorForm(forms.ModelForm):
    class Meta:
        model = Sponsor
        fields = ['name', 'contact_person', 'phone', 'email', 'address', 'profit_percentage', 'loss_percentage']


class SponsorTransactionForm(forms.ModelForm):
    class Meta:
        model = SponsorTransaction
        fields = ['type', 'amount', 'date', 'description']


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
            'payment_method': forms.Select(attrs={'class': 'form-control'}),
        }


class PurchaseOrderItemForm(forms.ModelForm):
    item_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter item name'}))

    class Meta:
        model = PurchaseOrderItem
        fields = ['item_name', 'quantity', 'unit', 'unit_price']


class FinalMaterialForm(forms.ModelForm):
    class Meta:
        model = FinalMaterial
        fields = ['name', 'unit']


class ProcessingEntryForm(forms.ModelForm):
    class Meta:
        model = ProcessingEntry
        fields = ['raw_material', 'raw_quantity_consumed', 'date', 'notes']
        widgets = {
            'raw_material': forms.Select(attrs={'class': 'form-control'}),
            'raw_quantity_consumed': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ProcessingOutputForm(forms.ModelForm):
    class Meta:
        model = ProcessingOutput
        fields = ['final_material_name']  # Removed quantity_produced
        widgets = {
            'final_material_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Copper'}),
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


class CentralDailyCostForm(forms.ModelForm):
    class Meta:
        model = CentralDailyCost
        fields = ['date', 'amount', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Optional'}),
        }


class SaleEntryForm(forms.ModelForm):
    final_material = forms.ModelChoiceField(
        queryset=FinalMaterial.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    quantity = forms.DecimalField(widget=forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}))
    unit_price = forms.DecimalField(widget=forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}))
    date = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}))
    customer_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    invoice_no = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    notes = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2}), required=False)

    class Meta:
        model = SaleEntry
        fields = ['final_material', 'quantity', 'unit_price', 'date', 'customer_name', 'invoice_no', 'notes']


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