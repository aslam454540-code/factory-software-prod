from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models import Sum

# ===================== SPONSORS =====================
class Sponsor(models.Model):
    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    profit_percentage = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=0,
        help_text="% of monthly profit to distribute to this sponsor"
    )
    loss_percentage = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=0,
        help_text="% of monthly loss to deduct from this sponsor"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def net_profit_loss(self):
        """Calculate cumulative profit/loss for this sponsor."""
        credits = self.transactions.filter(type='credit').aggregate(Sum('amount'))['amount__sum'] or 0
        debits = self.transactions.filter(type='debit').aggregate(Sum('amount'))['amount__sum'] or 0
        return credits - debits


class SponsorTransaction(models.Model):
    TRANSACTION_TYPES = [
        ('deposit', 'Deposit'),
        ('credit', 'Credit'),
        ('debit', 'Debit'),
    ]
    sponsor = models.ForeignKey(Sponsor, on_delete=models.CASCADE, related_name='transactions')
    type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(default=timezone.now)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.sponsor.name} - {self.type} - {self.amount}"


# ===================== RAW MATERIAL =====================
class RawMaterial(models.Model):
    name = models.CharField(max_length=200, unique=True)
    unit = models.CharField(max_length=20, default='kg')  # base unit
    current_stock = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class PurchaseOrder(models.Model):
    PAYMENT_CHOICES = [
        ('cash', 'Cash'),
        ('online', 'Online'),
        ('card', 'Card'),
    ]
    order_date = models.DateField(default=timezone.now)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    vat = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    grand_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default='cash')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"PO-{self.id} - {self.order_date}"


class PurchaseOrderItem(models.Model):
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='items')
    item_name = models.CharField(max_length=200)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit = models.CharField(max_length=20, default='kg')
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        # Update or create raw material stock
        raw_material, created = RawMaterial.objects.get_or_create(name=self.item_name)
        raw_material.current_stock += self.quantity
        raw_material.unit = self.unit   # store the unit used
        raw_material.save()


class PurchaseEntry(models.Model):
    raw_material = models.ForeignKey(RawMaterial, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    date = models.DateField(default=timezone.now)
    invoice_no = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    purchase_unit = models.CharField(max_length=10, default='kg')

    def save(self, *args, **kwargs):
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        self.raw_material.current_stock += self.quantity
        self.raw_material.save()

    def __str__(self):
        return f"{self.raw_material.name} - {self.quantity} - {self.date}"


# ===================== PROCESSING =====================
class ProcessingEntry(models.Model):
    raw_material = models.ForeignKey(RawMaterial, on_delete=models.CASCADE)
    raw_quantity_consumed = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(default=timezone.now)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.raw_material.name} - {self.date}"

    def total_processing_cost(self):
        """Sum of all central daily costs."""
        return self.central_daily_costs.aggregate(total=models.Sum('amount'))['total'] or 0

class ProcessingOutput(models.Model):
    processing_entry = models.ForeignKey(ProcessingEntry, on_delete=models.CASCADE, related_name='outputs')
    final_material_name = models.CharField(max_length=200)
    quantity_produced = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.final_material_name} ({self.quantity_produced})"

    def total_daily_output(self):
        """Sum of all daily output quantities for this material."""
        from django.db.models import Sum
        return self.daily_outputs.aggregate(total=Sum('quantity'))['total'] or 0




class CentralDailyCost(models.Model):
    processing_entry = models.ForeignKey('ProcessingEntry', on_delete=models.CASCADE, related_name='central_daily_costs')
    date = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date']
        verbose_name_plural = "Central Daily Costs"

class DailyOutputEntry(models.Model):
    processing_output = models.ForeignKey('ProcessingOutput', on_delete=models.CASCADE, related_name='daily_outputs')
    date = models.DateField()
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date']
        verbose_name_plural = "Daily Output Entries"

# ===================== FINAL MATERIAL =====================
class FinalMaterial(models.Model):
    name = models.CharField(max_length=200, unique=True)
    unit = models.CharField(max_length=20, default='kg')
    current_stock = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# ===================== SELLING =====================
class SaleEntry(models.Model):
    final_material = models.ForeignKey(FinalMaterial, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    date = models.DateField(default=timezone.now)
    customer_name = models.CharField(max_length=200, blank=True)
    invoice_no = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        self.total_revenue = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        self.final_material.current_stock -= self.quantity
        self.final_material.save()

    def __str__(self):
        return f"{self.final_material.name} - {self.quantity} - {self.date}"


# ===================== EMPLOYEE MANAGEMENT =====================
class Employee(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=200)
    position = models.CharField(max_length=100)
    monthly_salary = models.DecimalField(max_digits=10, decimal_places=2)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    hire_date = models.DateField(default=timezone.now)

    def __str__(self):
        return self.name


class Attendance(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('leave', 'On Leave'),
    ]
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    join_time = models.TimeField(null=True, blank=True)
    exit_time = models.TimeField(null=True, blank=True)
    leave = models.ForeignKey('Leave', on_delete=models.SET_NULL, null=True, blank=True, related_name='attendance_records')

    class Meta:
        unique_together = ('employee', 'date')

    def __str__(self):
        return f"{self.employee.name} - {self.date} - {self.status}"


class SalaryPayment(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    month = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_date = models.DateField(default=timezone.now)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.employee.name} - {self.month.strftime('%B %Y')}"


# ===================== LEAVE MANAGEMENT =====================
class Leave(models.Model):
    LEAVE_TYPES = [
        ('sick', 'Sick Leave'),
        ('casual', 'Casual Leave'),
        ('paid', 'Paid Leave'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='leaves')
    leave_type = models.CharField(max_length=10, choices=LEAVE_TYPES)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee.name} - {self.leave_type} ({self.status})"


# ===================== EXTRA EXPENSES =====================
class ExtraExpense(models.Model):
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(default=timezone.now)
    category = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.description} - {self.amount}"