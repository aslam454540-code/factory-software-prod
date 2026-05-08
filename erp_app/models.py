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
    investment_amount = models.DecimalField(
        max_digits=15, decimal_places=2,
        default=0,
        help_text="Current total investment amount (deposits + profits - withdrawals - losses)"
    )
    total_profit_loss = models.DecimalField(
        max_digits=15, decimal_places=2,
        default=0,
        help_text="Cumulative profit/loss (profits - losses)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def calculate_total_investment(self):
        """
        Calculate total investment:
        = Deposits (initial/additional)
        + Credits (profit reinvested)
        - Debits (withdrawals)
        - Debits (losses deducted from investment)
        """
        deposits = self.transactions.filter(type='deposit').aggregate(Sum('amount'))['amount__sum'] or 0
        credits = self.transactions.filter(type='credit').aggregate(Sum('amount'))['amount__sum'] or 0
        debits = self.transactions.filter(type='debit').aggregate(Sum('amount'))['amount__sum'] or 0

        return deposits + credits - debits

    def calculate_total_profit_loss(self):
        """
        Calculate cumulative profit/loss:
        = Credits (profit distributions)
        - Debits (loss deductions)
        """
        credits = self.transactions.filter(type='credit').aggregate(Sum('amount'))['amount__sum'] or 0
        # Only count debits that are marked as loss in description or separate loss type
        loss_debits = self.transactions.filter(
            type='debit',
            description__icontains='loss'
        ).aggregate(Sum('amount'))['amount__sum'] or 0

        return credits - loss_debits

    def get_net_profit_loss(self):
        """Alias for calculate_total_profit_loss for template compatibility"""
        return self.calculate_total_profit_loss()

    def update_calculated_fields(self):
        """Sync both investment_amount and total_profit_loss fields"""
        self.investment_amount = self.calculate_total_investment()
        self.total_profit_loss = self.calculate_total_profit_loss()
        self.save(update_fields=['investment_amount', 'total_profit_loss'])

    @property
    def total_invested(self):
        """Property for template compatibility"""
        return self.calculate_total_investment()


class SponsorTransaction(models.Model):
    TRANSACTION_TYPES = [
        ('deposit', '💰 Deposit - Initial/Additional Investment'),
        ('credit', '📈 Credit - Profit Distribution'),
        ('debit', '📉 Debit - Withdrawal'),
        ('loss', '🔻 Loss - Loss Deduction'),
    ]

    sponsor = models.ForeignKey(
        Sponsor,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(default=timezone.now)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.sponsor.name} - {self.get_type_display()} - ₹{self.amount}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update sponsor's calculated fields after each transaction
        self.sponsor.update_calculated_fields()

    def delete(self, *args, **kwargs):
        sponsor = self.sponsor
        super().delete(*args, **kwargs)
        # Recalculate after deletion
        sponsor.update_calculated_fields()


# ===================== RAW MATERIAL =====================
class RawMaterial(models.Model):
    name = models.CharField(max_length=200, unique=True)
    unit = models.CharField(max_length=20, default='kg')
    current_stock = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# ===================== PURCHASE ORDER (FIXED SEQUENCE) =====================
class PurchaseOrder(models.Model):
    PAYMENT_CHOICES = [
        ('cash', 'Cash'),
        ('online', 'Online'),
        ('card', 'Card'),
    ]

    order_number = models.CharField(max_length=50, unique=True, blank=True, null=True)
    order_date = models.DateField(default=timezone.now)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    gst = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    grand_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default='cash')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-order_date']

    def __str__(self):
        return f"{self.order_number or 'PO-' + str(self.id)} - {self.order_date}"

    def save(self, *args, **kwargs):
        # Only generate order_number for NEW records (not updates)
        if not self.pk and not self.order_number:
            current_year = timezone.now().year

            # Get ALL existing order numbers for current year
            existing_orders = PurchaseOrder.objects.filter(
                order_number__startswith=f"PO-{current_year}-"
            ).exclude(order_number__isnull=True).order_by('order_number')

            if existing_orders.exists():
                # Find the next available sequence number
                existing_numbers = []
                for order in existing_orders:
                    if order.order_number:
                        try:
                            seq = int(order.order_number.split('-')[-1])
                            existing_numbers.append(seq)
                        except (ValueError, IndexError):
                            continue

                # Find the smallest missing number starting from 1
                next_seq = 1
                existing_numbers.sort()
                for num in existing_numbers:
                    if num == next_seq:
                        next_seq += 1
                    else:
                        break
            else:
                next_seq = 1

            self.order_number = f"PO-{current_year}-{next_seq:04d}"

        super().save(*args, **kwargs)

    @classmethod
    def renumber_all_orders(cls):
        """Renumber all orders sequentially without gaps"""
        current_year = timezone.now().year

        # Get all orders for current year ordered by date
        orders = cls.objects.filter(
            order_number__startswith=f"PO-{current_year}-"
        ).order_by('order_date', 'created_at')

        seq = 1
        for order in orders:
            new_number = f"PO-{current_year}-{seq:04d}"
            if order.order_number != new_number:
                order.order_number = new_number
                order.save(update_fields=['order_number'])
            seq += 1

        return seq - 1  # Return count of orders

class PurchaseOrderItem(models.Model):
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='items')
    item_name = models.CharField(max_length=200)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit = models.CharField(max_length=20, default='kg')
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        # Calculate total price
        self.total_price = self.quantity * self.unit_price

        # Handle stock updates properly
        is_new = self.pk is None

        if not is_new:
            # Get old quantity before update
            try:
                old_item = PurchaseOrderItem.objects.get(pk=self.pk)
                quantity_difference = self.quantity - old_item.quantity
            except PurchaseOrderItem.DoesNotExist:
                quantity_difference = self.quantity
        else:
            quantity_difference = self.quantity

        super().save(*args, **kwargs)

        # Update raw material stock
        raw_material, created = RawMaterial.objects.get_or_create(name=self.item_name)
        raw_material.current_stock += quantity_difference
        raw_material.unit = self.unit
        raw_material.save()

    def __str__(self):
        return f"{self.item_name} - {self.quantity} {self.unit}"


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
        """
        Calculate total processing cost for this batch:
        = (Raw Material Cost) + (Central Daily Costs)

        Raw Material Cost = raw_quantity_consumed × latest purchase price per unit
        Central Daily Costs = sum of all CentralDailyCost.amount
        """
        from decimal import Decimal
        from django.db.models import Sum, Avg

        # Get raw material cost
        # Method 1: Use average purchase price of this raw material
        avg_price = PurchaseEntry.objects.filter(
            raw_material=self.raw_material
        ).aggregate(avg_price=Avg('unit_price'))['avg_price']

        if avg_price is None:
            # Fallback: if no purchase entries, use 0
            raw_material_cost = Decimal('0')
        else:
            raw_material_cost = Decimal(str(self.raw_quantity_consumed)) * Decimal(str(avg_price))

        # Get central daily costs
        central_costs = self.central_daily_costs.aggregate(total=Sum('amount'))['total']
        if central_costs is None:
            central_costs = Decimal('0')

        total = raw_material_cost + central_costs
        return total  # Returns Decimal

    # ADD THIS METHOD
    def get_original_stock(self):
        """Get stock before this processing"""
        return self.raw_material.current_stock + self.raw_quantity_consumed





class ProcessingOutput(models.Model):
    processing_entry = models.ForeignKey(ProcessingEntry, on_delete=models.CASCADE, related_name='outputs')
    final_material_name = models.CharField(max_length=200)
    quantity_produced = models.DecimalField(max_digits=12, decimal_places=2)
    unit = models.CharField(max_length=20, default='kg')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.final_material_name} ({self.quantity_produced})"

    def total_daily_output(self):
        """Sum of all daily output quantities for this material."""
        from django.db.models import Sum
        return self.daily_outputs.aggregate(total=Sum('quantity'))['total'] or 0


class CentralDailyCost(models.Model):
    processing_entry = models.ForeignKey('ProcessingEntry', on_delete=models.CASCADE,
                                         related_name='central_daily_costs')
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
        # Calculate total revenue
        self.total_revenue = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        # NOTE: Stock deduction moved to views.py for better control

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
    leave = models.ForeignKey('Leave', on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='attendance_records')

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

# ===================== MonthlyProfitArchive =====================
class ProfitArchive(models.Model):
    """Archive of monthly profit/loss data"""
    month = models.IntegerField()
    year = models.IntegerField()
    period_start = models.DateField()
    period_end = models.DateField()
    total_sales = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_purchases = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_salaries = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_expenses = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    profit_loss = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    distributed_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    remaining_wallet = models.DecimalField(max_digits=15, decimal_places=2, default=0)  # ← ADD THIS LINE
    distribution_date = models.DateTimeField(auto_now_add=True)
    material_breakdown = models.JSONField(default=dict)
    is_closed = models.BooleanField(default=False)

    class Meta:
        unique_together = ['month', 'year']
        ordering = ['-year', '-month']

    def __str__(self):
        return f"{self.month}/{self.year} - {'Profit' if self.profit_loss >= 0 else 'Loss'}: {abs(self.profit_loss)}"

# ===================== WALLET =====================
class Wallet(models.Model):
    """Company wallet for remaining profits after distribution"""
    balance = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Wallet"

    def __str__(self):
        return f"Wallet Balance: ₹{self.balance:,.2f}"

    @classmethod
    def get_balance(cls):
        wallet, created = cls.objects.get_or_create(id=1)
        return wallet.balance

    @classmethod
    def add_balance(cls, amount):
        wallet, created = cls.objects.get_or_create(id=1)
        wallet.balance += amount
        wallet.save()
        return wallet.balance