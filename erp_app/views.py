import io
import openpyxl
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl import Workbook
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Sum, Max, Q, Count, Case, When, Value, IntegerField, F
from django.db.models.functions import TruncMonth
from django.forms import formset_factory
from decimal import Decimal
from datetime import datetime, timedelta
from calendar import monthrange, monthcalendar
from django.utils import timezone

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import user_passes_test
from django.utils.decorators import method_decorator


from datetime import datetime, timedelta
from django.db.models import Sum, Count, Avg

from .models import *
from .forms import *

# Add these imports at the top of erp_app/views.py
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .mixins import SuperuserRequiredMixin
from .forms import CustomUserChangeForm  # We'll create this form next
# erp_app/views.py - Add these imports at the top
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import DetailView, CreateView, UpdateView, DeleteView
from django.contrib import messages
from .models import ProcessingEntry, DailyProcessingEntry
from .forms import DailyProcessingEntryForm
from .mixins import SuperuserRequiredMixin  # if you want superuser restriction, optional

# Add these views after the imports
class UserListView(SuperuserRequiredMixin, ListView):
    """Display all normal users (non-superuser, non-staff)."""
    model = User
    template_name = 'users/list.html'
    context_object_name = 'users'
    queryset = User.objects.filter(is_superuser=False, is_staff=False).order_by('username')


class UserCreateView(SuperuserRequiredMixin, CreateView):
    """Create a new normal user."""
    model = User
    form_class = UserCreationForm
    template_name = 'users/form.html'
    success_url = reverse_lazy('user_list')

    def form_valid(self, form):
        # Ensure new user is not superuser/staff by default
        response = super().form_valid(form)
        self.object.is_superuser = False
        self.object.is_staff = False
        self.object.save()
        return response


class UserUpdateView(SuperuserRequiredMixin, UpdateView):
    """Edit an existing user."""
    model = User
    form_class = CustomUserChangeForm  # Custom form to limit editable fields
    template_name = 'users/form.html'
    success_url = reverse_lazy('user_list')


class UserDeleteView(SuperuserRequiredMixin, DeleteView):
    """Delete a user."""
    model = User
    template_name = 'users/confirm_delete.html'
    success_url = reverse_lazy('user_list')

# erp_app/views.py
class UserListView(SuperuserRequiredMixin, ListView):
    """Display all users (superusers, staff, and normal users)."""
    model = User
    template_name = 'users/list.html'
    context_object_name = 'users'
    queryset = User.objects.all().order_by('username')   # Show all users


# ==================== Authentication ====================
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def superuser_required(view_func):
    return user_passes_test(lambda u: u.is_superuser)(view_func)

# For class‑based views
class SuperuserRequiredMixin:
    @method_decorator(user_passes_test(lambda u: u.is_superuser))
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

@login_required
def create_superuser(request):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_superuser = True
            user.is_staff = True
            user.save()
            messages.success(request, f'Superuser "{user.username}" created successfully!')
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/create_superuser.html', {'form': form})

@login_required
def user_profile(request):
    return render(request, 'registration/profile.html', {'user': request.user})

@login_required
def dashboard(request):
    deposits = SponsorTransaction.objects.filter(type='deposit').aggregate(Sum('amount'))['amount__sum'] or 0
    credits = SponsorTransaction.objects.filter(type='credit').aggregate(Sum('amount'))['amount__sum'] or 0
    net_sponsor_funds = deposits - credits
    total_raw_purchased_value = PurchaseEntry.objects.aggregate(Sum('total_price'))['total_price__sum'] or 0
    total_raw_consumed_quantity = ProcessingEntry.objects.aggregate(Sum('raw_quantity_consumed'))['raw_quantity_consumed__sum'] or 0
    total_final_produced = ProcessingEntry.objects.aggregate(Sum('final_quantity_produced'))['final_quantity_produced__sum'] or 0
    total_sales_revenue = SaleEntry.objects.aggregate(Sum('total_revenue'))['total_revenue__sum'] or 0
    total_salaries_paid = SalaryPayment.objects.aggregate(Sum('amount'))['amount__sum'] or 0
    total_extra_expenses = ExtraExpense.objects.aggregate(Sum('amount'))['amount__sum'] or 0
    total_expenses = total_raw_purchased_value + total_salaries_paid + total_extra_expenses
    profit_loss = total_sales_revenue - total_expenses
    cash_balance = net_sponsor_funds + total_sales_revenue - total_expenses
    # Get the 5 most recent sales
    recent_sales = SaleEntry.objects.all().order_by('-date')[:5]

    # Get the 5 most recent purchase orders
    recent_purchase_orders = PurchaseOrder.objects.all().order_by('-order_date')[:5]

    context = {
        'total_deposits': deposits,
        'total_credits': credits,
        'net_sponsor_funds': net_sponsor_funds,
        'total_raw_purchased_value': total_raw_purchased_value,
        'total_raw_consumed_quantity': total_raw_consumed_quantity,
        'total_final_produced': total_final_produced,
        'total_sales_revenue': total_sales_revenue,
        'total_salaries_paid': total_salaries_paid,
        'total_extra_expenses': total_extra_expenses,
        'profit_loss': profit_loss,
        'cash_balance': cash_balance,
        'recent_sales': recent_sales,  # <-- add this line
        'recent_purchase_orders': recent_purchase_orders,
    }
    return render(request, 'dashboard.html', context)

# ==================== Sponsors ====================
@login_required
def sponsor_list(request):
    sponsors = Sponsor.objects.all()
    total_net_pl = sum(sponsor.net_profit_loss() for sponsor in sponsors)
    return render(request, 'sponsors/list.html', {'sponsors': sponsors, 'total_net_pl': total_net_pl})

@login_required
def sponsor_create(request):
    if request.method == 'POST':
        form = SponsorForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('sponsor_list')
    else:
        form = SponsorForm()
    return render(request, 'sponsors/form.html', {'form': form})

@login_required
def sponsor_edit(request, pk):
    sponsor = get_object_or_404(Sponsor, pk=pk)
    if request.method == 'POST':
        form = SponsorForm(request.POST, instance=sponsor)
        if form.is_valid():
            form.save()
            return redirect('sponsor_list')
    else:
        form = SponsorForm(instance=sponsor)
    return render(request, 'sponsors/form.html', {'form': form})

@login_required
def sponsor_delete(request, pk):
    sponsor = get_object_or_404(Sponsor, pk=pk)
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        sponsor.delete()
        return redirect('sponsor_list')
    return render(request, 'sponsors/confirm_delete.html', {'object': sponsor})

@login_required
def sponsor_detail(request, pk):
    sponsor = get_object_or_404(Sponsor, pk=pk)
    transactions = sponsor.transactions.all().order_by('-date')
    return render(request, 'sponsors/detail.html', {'sponsor': sponsor, 'transactions': transactions})

@login_required
def transaction_create(request, sponsor_pk):
    sponsor = get_object_or_404(Sponsor, pk=sponsor_pk)
    if request.method == 'POST':
        form = SponsorTransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.sponsor = sponsor
            transaction.save()
            return redirect('sponsor_detail', pk=sponsor.pk)
    else:
        form = SponsorTransactionForm()
    return render(request, 'sponsors/transaction_form.html', {'form': form, 'sponsor': sponsor})

# ==================== Sponsor Reports ====================
@login_required
def sponsor_report_pdf(request, pk):
    sponsor = get_object_or_404(Sponsor, pk=pk)
    transactions = sponsor.transactions.all().order_by('-date')
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter), rightMargin=72, leftMargin=72, topMargin=72,
                            bottomMargin=72)
    elements = []
    styles = getSampleStyleSheet()
    title_style = styles['Title']
    title_style.fontSize = 16
    heading_style = styles['Heading2']
    normal_style = styles['Normal']

    # Title
    elements.append(Paragraph(f"Sponsor Report: {sponsor.name}", title_style))
    elements.append(Spacer(1, 0.2 * inch))

    # Sponsor details in two columns
    details_data = [
        ["Contact Person", sponsor.contact_person or "N/A"],
        ["Phone", sponsor.phone or "N/A"],
        ["Email", sponsor.email or "N/A"],
        ["Address", sponsor.address or "N/A"],
        ["Profit Percentage", f"{sponsor.profit_percentage}%"],
        ["Loss Percentage", f"{sponsor.loss_percentage}%"],
        ["Net Profit/Loss", f"{sponsor.net_profit_loss():.2f}"],
    ]
    details_table = Table(details_data, colWidths=[2 * inch, 4 * inch])
    details_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
    ]))
    elements.append(details_table)
    elements.append(Spacer(1, 0.2 * inch))

    # Transactions table
    if transactions:
        data = [['Date', 'Type', 'Amount', 'Description']]
        for t in transactions:
            data.append([
                t.date.strftime('%Y-%m-%d'),
                t.get_type_display(),
                f"{'−' if t.type == 'debit' else '+'}{t.amount:,.2f}",
                t.description or ''
            ])
        trans_table = Table(data, colWidths=[1.2 * inch, 1.5 * inch, 1.2 * inch, 3 * inch])
        trans_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
        ]))
        elements.append(Paragraph("Transactions", heading_style))
        elements.append(Spacer(1, 0.1 * inch))
        elements.append(trans_table)
    else:
        elements.append(Paragraph("No transactions found.", normal_style))

    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="sponsor_{sponsor.id}_report.pdf"'
    return response


@login_required
def sponsor_report_excel(request, pk):
    sponsor = get_object_or_404(Sponsor, pk=pk)
    transactions = sponsor.transactions.all().order_by('-date')
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Sponsor {sponsor.name}"

    # Header
    ws['A1'] = f"Sponsor Report: {sponsor.name}"
    ws['A1'].font = Font(size=16, bold=True)
    ws.merge_cells('A1:D1')

    # Sponsor info
    ws['A3'] = "Contact Person:"
    ws['B3'] = sponsor.contact_person or "N/A"
    ws['A4'] = "Phone:"
    ws['B4'] = sponsor.phone or "N/A"
    ws['A5'] = "Email:"
    ws['B5'] = sponsor.email or "N/A"
    ws['A6'] = "Address:"
    ws['B6'] = sponsor.address or "N/A"
    ws['A7'] = "Profit Percentage:"
    ws['B7'] = f"{sponsor.profit_percentage}%"
    ws['A8'] = "Loss Percentage:"
    ws['B8'] = f"{sponsor.loss_percentage}%"
    ws['A9'] = "Net Profit/Loss:"
    ws['B9'] = sponsor.net_profit_loss()

    # Transactions header
    row = 11
    headers = ["Date", "Type", "Amount", "Description"]
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")
        cell.alignment = Alignment(horizontal='center')

    # Transactions data
    for t in transactions:
        row += 1
        ws.cell(row=row, column=1, value=t.date.strftime('%Y-%m-%d'))
        ws.cell(row=row, column=2, value=t.get_type_display())
        ws.cell(row=row, column=3, value=float(t.amount))
        ws.cell(row=row, column=4, value=t.description or "")
        ws.cell(row=row, column=3).number_format = '#,##0.00'
        # Color code positive/negative
        if t.type == 'debit':
            ws.cell(row=row, column=3).font = Font(color="FF0000")
        else:
            ws.cell(row=row, column=3).font = Font(color="008000")

    # Auto-adjust columns
    for col in range(1, 5):
        max_length = 0
        column_letter = openpyxl.utils.get_column_letter(col)
        for cell in ws[column_letter]:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = (max_length + 2)
        ws.column_dimensions[column_letter].width = adjusted_width

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="sponsor_{sponsor.id}_report.xlsx"'
    wb.save(response)
    return response

# ==================== Purchase Orders ====================
@login_required
def create_purchase_order(request):
    ItemFormSet = formset_factory(PurchaseOrderItemForm, extra=1, can_delete=True)
    if request.method == 'POST':
        order_form = PurchaseOrderForm(request.POST)
        formset = ItemFormSet(request.POST)
        if order_form.is_valid() and formset.is_valid():
            purchase_order = order_form.save(commit=False)
            subtotal = Decimal('0')
            for form in formset:
                if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                    item = form.save(commit=False)
                    qty = Decimal(str(item.quantity))
                    price = Decimal(str(item.unit_price))
                    item.total_price = qty * price
                    subtotal += item.total_price
            gst = subtotal * Decimal('0.18')
            grand_total = subtotal + gst
            purchase_order.subtotal = subtotal
            purchase_order.vat = gst
            purchase_order.grand_total = grand_total
            purchase_order.save()
            for form in formset:
                if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                    item = form.save(commit=False)
                    item.purchase_order = purchase_order
                    item.save()
            return redirect('purchase_order_list')
    else:
        order_form = PurchaseOrderForm()
        formset = ItemFormSet()
    return render(request, 'raw_material/purchase_order.html', {
        'order_form': order_form,
        'formset': formset,
    })

@login_required
def purchase_order_list(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    orders = PurchaseOrder.objects.all().order_by('-order_date')
    if start_date:
        orders = orders.filter(order_date__gte=start_date)
    if end_date:
        orders = orders.filter(order_date__lte=end_date)
    context = {
        'orders': orders,
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'raw_material/purchase_order_list.html', context)

@login_required
def purchase_order_pdf(request, pk):
    order = get_object_or_404(PurchaseOrder, pk=pk)
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
    elements = []
    styles = getSampleStyleSheet()
    title_style = styles['Title']
    title_style.fontSize = 16
    normal_style = styles['Normal']

    # Company header
    elements.append(Paragraph("Asjad Brothers Metal Factory", title_style))
    elements.append(Paragraph("RAM Park, Ghaziabad (U.P.)", normal_style))
    elements.append(Paragraph("Established 2026", normal_style))
    elements.append(Spacer(1, 0.2*inch))

    # Order title
    elements.append(Paragraph(f"Purchase Order #{order.id}", title_style))
    elements.append(Spacer(1, 0.1*inch))
    elements.append(Paragraph(f"Date: {order.order_date.strftime('%d %B %Y')}", normal_style))
    elements.append(Paragraph(f"Payment Method: {order.get_payment_method_display()}", normal_style))
    elements.append(Spacer(1, 0.2*inch))

    # Items table
    data = [['Item', 'Quantity', 'Unit', 'Unit Price', 'Total']]
    for item in order.items.all():
        data.append([
            item.item_name,
            str(item.quantity),
            item.unit,
            f"Rs. {item.unit_price:,.2f}",
            f"Rs. {item.total_price:,.2f}"
        ])
    data.append(['', '', '', 'Subtotal:', f"Rs. {order.subtotal:,.2f}"])
    data.append(['', '', '', 'GST (18%):', f"Rs. {order.vat:,.2f}"])
    data.append(['', '', '', 'Grand Total:', f"Rs. {order.grand_total:,.2f}"])

    table = Table(data, colWidths=[2.5*inch, 1*inch, 0.8*inch, 1.2*inch, 1.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BACKGROUND', (0,-3), (-1,-1), colors.lightgrey),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph("Thank you for your business!", normal_style))

    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="purchase_order_{order.id}.pdf"'
    return response

@login_required
def purchase_order_excel(request, pk):
    order = get_object_or_404(PurchaseOrder, pk=pk)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"PO_{order.id}"

    # Company header
    ws['A1'] = "Asjad Brothers Metal Factory"
    ws['A1'].font = Font(size=16, bold=True)
    ws.merge_cells('A1:E1')
    ws['A2'] = "RAM Park, Ghaziabad (U.P.)"
    ws.merge_cells('A2:E2')
    ws['A3'] = "Established 2026"
    ws.merge_cells('A3:E3')

    # Order details
    ws['A5'] = f"Purchase Order #{order.id}"
    ws['A5'].font = Font(size=14, bold=True)
    ws['A6'] = f"Date: {order.order_date.strftime('%d %B %Y')}"
    ws['A7'] = f"Payment: {order.get_payment_method_display()}"

    # Items header
    row = 9
    headers = ['Item', 'Quantity', 'Unit', 'Unit Price', 'Total']
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")
        cell.alignment = Alignment(horizontal='center')

    # Items data
    for item in order.items.all():
        row += 1
        ws.cell(row=row, column=1, value=item.item_name)
        ws.cell(row=row, column=2, value=float(item.quantity))
        ws.cell(row=row, column=3, value=item.unit)
        ws.cell(row=row, column=4, value=float(item.unit_price))
        ws.cell(row=row, column=5, value=float(item.total_price))
        ws.cell(row=row, column=4).number_format = '#,##0.00'
        ws.cell(row=row, column=5).number_format = '#,##0.00'

    # Totals
    row += 2
    ws.cell(row=row, column=4, value="Subtotal:")
    ws.cell(row=row, column=5, value=float(order.subtotal))
    ws.cell(row=row, column=5).number_format = '#,##0.00'
    row += 1
    ws.cell(row=row, column=4, value="GST (18%):")
    ws.cell(row=row, column=5, value=float(order.vat))
    ws.cell(row=row, column=5).number_format = '#,##0.00'
    row += 1
    ws.cell(row=row, column=4, value="Grand Total:")
    ws.cell(row=row, column=5, value=float(order.grand_total))
    ws.cell(row=row, column=5).font = Font(bold=True)
    ws.cell(row=row, column=5).number_format = '#,##0.00'

    # Adjust column widths
    for col in range(1, 6):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 20

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="purchase_order_{order.id}.xlsx"'
    wb.save(response)
    return response

@login_required
def stock_list(request):
    materials = RawMaterial.objects.all().order_by('name')
    for material in materials:
        latest_purchase = PurchaseOrderItem.objects.filter(
            item_name=material.name
        ).select_related('purchase_order').order_by('-purchase_order__order_date').first()
        material.last_purchase_date = latest_purchase.purchase_order.order_date if latest_purchase else None
    return render(request, 'raw_material/stock_list.html', {'materials': materials})

# ==================== Raw Materials (old purchase entries) ====================
@login_required
def raw_material_list(request):
    materials = RawMaterial.objects.all()
    return render(request, 'raw_material/list.html', {'materials': materials})

@login_required
def raw_material_create(request):
    if request.method == 'POST':
        form = RawMaterialForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('raw_material_list')
    else:
        form = RawMaterialForm()
    return render(request, 'raw_material/form.html', {'form': form})

@login_required
def raw_material_edit(request, pk):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    material = get_object_or_404(RawMaterial, pk=pk)
    if request.method == 'POST':
        form = RawMaterialForm(request.POST, instance=material)
        if form.is_valid():
            form.save()
            return redirect('stock_list')
    else:
        form = RawMaterialForm(instance=material)
    return render(request, 'raw_material/form.html', {'form': form})

@login_required
def raw_material_delete(request, pk):
    material = get_object_or_404(RawMaterial, pk=pk)
    if request.method == 'POST':
        material.delete()
        return redirect('raw_material_list')
    return render(request, 'raw_material/confirm_delete.html', {'object': material})

@login_required
def raw_materials_combined(request):
    materials = RawMaterial.objects.all().order_by('name')
    material_purchases = {}
    for material in materials:
        material_purchases[material.id] = PurchaseEntry.objects.filter(raw_material=material).order_by('-date')
    return render(request, 'raw_material/combined.html', {
        'materials': materials,
        'material_purchases': material_purchases,
    })

# ==================== Purchases (old) ====================
@login_required
def purchase_list(request):
    purchases = PurchaseEntry.objects.all().order_by('-date')
    return render(request, 'purchases/list.html', {'purchases': purchases})

@login_required
def purchase_create(request):
    if request.method == 'POST':
        form = PurchaseEntryForm(request.POST)
        if form.is_valid():
            purchase = form.save(commit=False)
            purchase_unit = form.cleaned_data.get('purchase_unit')
            purchase.purchase_unit = purchase_unit
            quantity_original = purchase.quantity
            if purchase_unit == 'ton':
                purchase.quantity = quantity_original * 1000
            elif purchase_unit == 'lb':
                purchase.quantity = quantity_original * 0.4536
            purchase.save()
            return redirect('purchase_list')
    else:
        form = PurchaseEntryForm()
    return render(request, 'purchases/form.html', {'form': form})

#erp_app/views.py
from django.views.generic import DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from .models import RawMaterial

class RawMaterialDeleteView(DeleteView):
    model = RawMaterial
    template_name = 'raw_material/confirm_delete.html'
    success_url = reverse_lazy('raw_material_list')  # adjust if your list URL name differs

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Raw material deleted successfully.")
        return super().delete(request, *args, **kwargs)

# ==================== Processing ====================
@login_required
def processing_list(request):
    entries = ProcessingEntry.objects.all().order_by('-date')
    return render(request, 'processing/list.html', {'entries': entries})

@login_required
def processing_create(request):
    if request.method == 'POST':
        form = ProcessingEntryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('processing_list')
    else:
        form = ProcessingEntryForm()
    return render(request, 'processing/form.html', {'form': form})


# --- Processing Detail View with Daily Entries ---
class ProcessingEntryDetailView(DetailView):
    model = ProcessingEntry
    template_name = 'processing/detail.html'
    context_object_name = 'processing'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['daily_entries'] = self.object.daily_entries.all()
        context['total_daily'] = self.object.total_daily_amount()
        context['form'] = DailyProcessingEntryForm()  # for adding new daily entry
        return context


# --- Create Daily Processing Entry ---
class DailyProcessingEntryCreateView(CreateView):
    model = DailyProcessingEntry
    form_class = DailyProcessingEntryForm

    def form_valid(self, form):
        processing_entry = get_object_or_404(ProcessingEntry, pk=self.kwargs['processing_pk'])
        form.instance.processing_entry = processing_entry
        response = super().form_valid(form)
        # Update the processing_cost on the parent ProcessingEntry
        total = processing_entry.total_daily_amount()
        processing_entry.processing_cost = total
        processing_entry.save()
        messages.success(self.request, "Daily processing entry added.")
        return response

    def get_success_url(self):
        return reverse('processing_detail', kwargs={'pk': self.kwargs['processing_pk']})


# --- Update Daily Processing Entry ---
class DailyProcessingEntryUpdateView(UpdateView):
    model = DailyProcessingEntry
    form_class = DailyProcessingEntryForm
    template_name = 'processing/daily_form.html'

    def get_success_url(self):
        processing_entry = self.object.processing_entry
        total = processing_entry.total_daily_amount()
        processing_entry.processing_cost = total
        processing_entry.save()
        messages.success(self.request, "Daily entry updated.")
        return reverse('processing_detail', kwargs={'pk': processing_entry.pk})


# --- Delete Daily Processing Entry ---
class DailyProcessingEntryDeleteView(DeleteView):
    model = DailyProcessingEntry
    template_name = 'processing/daily_confirm_delete.html'

    def get_success_url(self):
        processing_entry = self.object.processing_entry
        total = processing_entry.total_daily_amount()
        processing_entry.processing_cost = total
        processing_entry.save()
        messages.success(self.request, "Daily entry deleted.")
        return reverse('processing_detail', kwargs={'pk': processing_entry.pk})


from django.views.generic import UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import ProcessingEntry
from .forms import ProcessingEntryForm  # You likely already have this form

class ProcessingEntryUpdateView(UpdateView):
    model = ProcessingEntry
    form_class = ProcessingEntryForm  # Use your existing form for ProcessingEntry
    template_name = 'processing/form.html'  # Reuse the same form template as 'add'
    success_url = reverse_lazy('processing_list')

    def form_valid(self, form):
        messages.success(self.request, "Processing record updated successfully.")
        return super().form_valid(form)


class ProcessingEntryDeleteView(DeleteView):
    model = ProcessingEntry
    template_name = 'processing/confirm_delete.html'
    success_url = reverse_lazy('processing_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Processing record deleted successfully.")
        return super().delete(request, *args, **kwargs)




# ==================== Final Materials ====================
@login_required
def final_material_list(request):
    materials = FinalMaterial.objects.all().order_by('name')
    return render(request, 'final_material/list.html', {'materials': materials})

@login_required
def final_material_create(request):
    if request.method == 'POST':
        form = FinalMaterialForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('final_material_list')
    else:
        form = FinalMaterialForm()
    return render(request, 'final_material/form.html', {'form': form})

@login_required
def final_material_edit(request, pk):
    material = get_object_or_404(FinalMaterial, pk=pk)
    if request.method == 'POST':
        form = FinalMaterialForm(request.POST, instance=material)
        if form.is_valid():
            form.save()
            return redirect('final_material_list')
    else:
        form = FinalMaterialForm(instance=material)
    return render(request, 'final_material/form.html', {'form': form})

@login_required
def final_material_delete(request, pk):
    material = get_object_or_404(FinalMaterial, pk=pk)
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        material.delete()
        return redirect('final_material_list')
    return render(request, 'final_material/confirm_delete.html', {'object': material})

# ==================== Sales ====================
from datetime import datetime, timedelta
from django.db.models import Sum, Count, Avg

@login_required
def sale_list(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    sales = SaleEntry.objects.all().order_by('-date')
    if start_date:
        sales = sales.filter(date__gte=start_date)
    if end_date:
        sales = sales.filter(date__lte=end_date)

    total_revenue = sales.aggregate(Sum('total_revenue'))['total_revenue__sum'] or 0
    sales_count = sales.count()
    avg_sale_value = sales.aggregate(Avg('total_revenue'))['total_revenue__avg'] or 0

    context = {
        'sales': sales,
        'total_revenue': total_revenue,
        'sales_count': sales_count,
        'avg_sale_value': avg_sale_value,
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'sales/list.html', context)

@login_required
def sale_create(request):
    if request.method == 'POST':
        form = SaleEntryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('sale_list')
    else:
        form = SaleEntryForm()
    return render(request, 'sales/form.html', {'form': form})

@login_required
def sale_edit(request, pk):
    sale = get_object_or_404(SaleEntry, pk=pk)
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        form = SaleEntryForm(request.POST, instance=sale)
        if form.is_valid():
            form.save()
            return redirect('sale_list')
    else:
        form = SaleEntryForm(instance=sale)
    return render(request, 'sales/form.html', {'form': form})

@login_required
def sale_delete(request, pk):
    sale = get_object_or_404(SaleEntry, pk=pk)
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        sale.delete()
        return redirect('sale_list')
    return render(request, 'sales/confirm_delete.html', {'object': sale})

# ==================== Employees ====================
@login_required
def employee_list(request):
    employees = Employee.objects.all().order_by('name')
    return render(request, 'employees/list.html', {'employees': employees})

@login_required
def employee_create(request):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm()
    return render(request, 'employees/form.html', {'form': form})

@login_required
def employee_edit(request, pk):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm(instance=employee)
    return render(request, 'employees/form.html', {'form': form})

@login_required
def employee_delete(request, pk):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        employee.delete()
        return redirect('employee_list')
    return render(request, 'employees/confirm_delete.html', {'object': employee})

# ==================== Salary ====================
@login_required
def salary_list(request):
    salaries = SalaryPayment.objects.all().order_by('-paid_date')
    return render(request, 'salary/list.html', {'salaries': salaries})

@login_required
def salary_create(request):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        form = SalaryPaymentForm(request.POST)
        if form.is_valid():
            # Extract year and month from the form
            year = int(form.cleaned_data['year'])
            month = int(form.cleaned_data['month'])
            month_date = datetime(year, month, 1).date()
            salary = form.save(commit=False)
            salary.month = month_date
            salary.save()
            return redirect('salary_list')
    else:
        form = SalaryPaymentForm()
    return render(request, 'salary/form.html', {'form': form})

@login_required
def salary_edit(request, pk):
    salary = get_object_or_404(SalaryPayment, pk=pk)
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        form = SalaryPaymentForm(request.POST, instance=salary)
        if form.is_valid():
            form.save()
            return redirect('salary_list')
    else:
        form = SalaryPaymentForm(instance=salary)
    return render(request, 'salary/form.html', {'form': form})

@login_required
def salary_delete(request, pk):
    salary = get_object_or_404(SalaryPayment, pk=pk)
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        salary.delete()
        return redirect('salary_list')
    return render(request, 'salary/confirm_delete.html', {'object': salary})

# ==================== Attendance ====================
@login_required
def attendance_list(request):
    employees = Employee.objects.all().order_by('name')
    selected_employee_id = request.GET.get('employee')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    export = request.GET.get('export')

    attendances = None
    total_present = 0
    total_absent = 0
    month_summary = []
    attendance_percentage = 0

    if not start_date:
        start_date = datetime.now().replace(day=1).date()
    else:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    if not end_date:
        next_month = start_date.replace(day=28) + timedelta(days=4)
        end_date = next_month - timedelta(days=next_month.day)
    else:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()

    if selected_employee_id:
        attendances = Attendance.objects.filter(
            employee_id=selected_employee_id,
            date__gte=start_date,
            date__lte=end_date
        ).order_by('-date')
        total_present = attendances.filter(status='present').count()
        total_absent = attendances.filter(status='absent').count()
        total_days = total_present + total_absent
        attendance_percentage = (total_present / total_days * 100) if total_days > 0 else 0

        month_summary = (attendances
            .annotate(month=TruncMonth('date'))
            .values('month')
            .annotate(
                present=Count(Case(When(status='present', then=1), output_field=IntegerField())),
                absent=Count(Case(When(status='absent', then=1), output_field=IntegerField()))
            )
            .order_by('-month'))

        if export == 'pdf':
            return export_attendance_pdf(selected_employee_id, attendances, start_date, end_date)
        elif export == 'excel':
            return export_attendance_excel(selected_employee_id, attendances, start_date, end_date)

    context = {
        'employees': employees,
        'selected_employee_id': int(selected_employee_id) if selected_employee_id else None,
        'attendances': attendances,
        'total_present': total_present,
        'total_absent': total_absent,
        'attendance_percentage': round(attendance_percentage, 2),
        'month_summary': month_summary,
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
    }
    return render(request, 'attendance/list.html', context)

def export_attendance_pdf(employee_id, attendances, start_date, end_date):
    employee = get_object_or_404(Employee, pk=employee_id)
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter))
    elements = []
    styles = getSampleStyleSheet()
    title = f"Attendance Report for {employee.name} ({start_date} to {end_date})"
    elements.append(Paragraph(title, styles['Title']))
    data = [['Date', 'Status']]
    for att in attendances:
        data.append([att.date.strftime('%Y-%m-%d'), att.status.capitalize()])
    table = Table(data)
    table.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.grey),
                               ('GRID', (0,0), (-1,-1), 0.5, colors.black)]))
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="attendance_{employee.id}_{start_date}_{end_date}.pdf"'
    return response

def export_attendance_excel(employee_id, attendances, start_date, end_date):
    employee = get_object_or_404(Employee, pk=employee_id)
    wb = Workbook()
    ws = wb.active
    ws.title = "Attendance"
    ws['A1'] = f"Attendance Report for {employee.name}"
    ws['A2'] = f"Period: {start_date} to {end_date}"
    headers = ['Date', 'Status']
    for col, header in enumerate(headers, start=1):
        ws.cell(row=4, column=col, value=header).font = Font(bold=True)
    row = 5
    for att in attendances:
        ws.cell(row=row, column=1, value=att.date.strftime('%Y-%m-%d'))
        ws.cell(row=row, column=2, value=att.status.capitalize())
        row += 1
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="attendance_{employee.id}_{start_date}_{end_date}.xlsx"'
    wb.save(response)
    return response

@login_required
def attendance_create(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            employee = form.cleaned_data['employee']
            date = form.cleaned_data['date']
            status = form.cleaned_data['status']
            join_time = form.cleaned_data.get('join_time')
            exit_time = form.cleaned_data.get('exit_time')
            existing = Attendance.objects.filter(employee=employee, date=date).first()
            if existing:
                messages.error(request, f"Attendance for {employee.name} on {date} already exists.")
                return render(request, 'attendance/form.html', {'form': form})
            Attendance.objects.create(
                employee=employee,
                date=date,
                status=status,
                join_time=join_time,
                exit_time=exit_time
            )
            messages.success(request, f"Attendance marked for {employee.name} on {date}.")
            return redirect('attendance_list')
    else:
        form = AttendanceForm()
    return render(request, 'attendance/form.html', {'form': form})

@login_required
def bulk_attendance(request):
    if request.method == 'POST':
        date = request.POST.get('date')
        join_time = request.POST.get('join_time')
        exit_time = request.POST.get('exit_time')
        employees_data = []
        for key, value in request.POST.items():
            if key.startswith('status_'):
                emp_id = key.split('_')[1]
                if request.POST.get(f'employee_{emp_id}'):
                    employees_data.append({'id': emp_id, 'status': value})
        if not employees_data:
            return render(request, 'attendance/bulk_form.html', {
                'employees': Employee.objects.all().order_by('name'),
                'show_alert': True,
                'alert_message': 'No employees selected.'
            })
        employee_ids = [data['id'] for data in employees_data]
        existing = Attendance.objects.filter(employee_id__in=employee_ids, date=date).exists()
        if existing:
            return render(request, 'attendance/bulk_form.html', {
                'employees': Employee.objects.all().order_by('name'),
                'show_alert': True,
                'alert_message': f'Attendance already exists for some employees on {date}. Use single mark to update.'
            })
        for data in employees_data:
            emp = get_object_or_404(Employee, pk=data['id'])
            Attendance.objects.create(
                employee=emp,
                date=date,
                status=data['status'],
                join_time=join_time if join_time else None,
                exit_time=exit_time if exit_time else None
            )
        messages.success(request, f"Attendance marked for {len(employees_data)} employees on {date}.")
        return redirect('attendance_list')
    else:
        employees = Employee.objects.all().order_by('name')
        return render(request, 'attendance/bulk_form.html', {'employees': employees})

@login_required
def attendance_calendar(request, year=None, month=None):
    if request.GET.get('year'):
        year = int(request.GET.get('year'))
    elif not year:
        year = datetime.now().year
    if request.GET.get('month'):
        month = int(request.GET.get('month'))
    elif not month:
        month = datetime.now().month

    first_day = datetime(year, month, 1).date()
    last_day = datetime(year, month, monthrange(year, month)[1]).date()
    cal = monthcalendar(year, month)
    days_in_month = [day for week in cal for day in week if day != 0]

    employees = Employee.objects.all().order_by('name')
    attendance_data = {}
    for emp in employees:
        atts = Attendance.objects.filter(employee=emp, date__gte=first_day, date__lte=last_day)
        attendance_data[emp.id] = {att.date.day: att.status for att in atts}

    export_type = request.GET.get('export')
    if export_type == 'pdf':
        return export_calendar_pdf(year, month, employees, days_in_month, attendance_data)
    elif export_type == 'excel':
        return export_calendar_excel(year, month, employees, days_in_month, attendance_data)

    current_year = datetime.now().year
    years = range(current_year - 5, current_year + 6)
    months = range(1, 13)

    context = {
        'year': year,
        'month': month,
        'month_name': first_day.strftime('%B'),
        'calendar': cal,
        'days_in_month': days_in_month,
        'employees': employees,
        'attendance_data': attendance_data,
        'years': years,
        'months': months,
    }
    return render(request, 'attendance/calendar.html', context)

def export_calendar_pdf(year, month, employees, days_in_month, attendance_data):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter),
                            rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    elements = []
    styles = getSampleStyleSheet()
    title_style = styles['Title']
    title_style.fontSize = 14
    normal_style = styles['Normal']
    normal_style.fontSize = 8

    title = f"Attendance Calendar - {datetime(year, month, 1).strftime('%B %Y')}"
    elements.append(Paragraph(title, title_style))
    elements.append(Spacer(1, 0.2*inch))

    data = [['Employee'] + [str(day) for day in days_in_month]]
    cell_colors = []
    header_colors = [colors.lightgrey] * (len(days_in_month) + 1)
    cell_colors.append(header_colors)

    for emp in employees:
        row = [emp.name]
        row_colors = [None]
        for day in days_in_month:
            status = attendance_data.get(emp.id, {}).get(day)
            if status == 'present':
                row.append('P')
                row_colors.append(colors.green)
            elif status == 'absent':
                row.append('A')
                row_colors.append(colors.red)
            elif status == 'leave':
                row.append('L')
                row_colors.append(colors.blue)
            else:
                row.append('-')
                row_colors.append(colors.lightgrey)
        data.append(row)
        cell_colors.append(row_colors)

    col_widths = [1.0*inch] + [0.22*inch] * len(days_in_month)
    table = Table(data, colWidths=col_widths, repeatRows=1)

    style = [
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 7),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
    ]
    for row_idx, row_colors in enumerate(cell_colors):
        for col_idx, bg_color in enumerate(row_colors):
            if bg_color:
                style.append(('BACKGROUND', (col_idx, row_idx), (col_idx, row_idx), bg_color))

    table.setStyle(TableStyle(style))
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="attendance_calendar_{year}_{month}.pdf"'
    return response

def export_calendar_excel(year, month, employees, days_in_month, attendance_data):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Calendar_{year}_{month}"
    ws['A1'] = f"Attendance Calendar - {datetime(year, month, 1).strftime('%B %Y')}"
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(days_in_month)+1)
    ws['A1'].font = Font(size=14, bold=True)

    ws.cell(row=3, column=1, value="Employee").font = Font(bold=True)
    for col, day in enumerate(days_in_month, start=2):
        ws.cell(row=3, column=col, value=day).font = Font(bold=True)
        ws.cell(row=3, column=col).alignment = Alignment(horizontal='center')

    row = 4
    for emp in employees:
        ws.cell(row=row, column=1, value=emp.name)
        for col, day in enumerate(days_in_month, start=2):
            status = attendance_data.get(emp.id, {}).get(day)
            if status == 'present':
                cell = ws.cell(row=row, column=col, value='P')
                cell.fill = PatternFill(start_color="92D050", end_color="92D050", fill_type="solid")
            elif status == 'absent':
                cell = ws.cell(row=row, column=col, value='A')
                cell.fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")
            elif status == 'leave':
                cell = ws.cell(row=row, column=col, value='L')
                cell.fill = PatternFill(start_color="00B0F0", end_color="00B0F0", fill_type="solid")
            else:
                cell = ws.cell(row=row, column=col, value='-')
        row += 1

    for col in range(1, len(days_in_month)+2):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 12

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="attendance_calendar_{year}_{month}.xlsx"'
    wb.save(response)
    return response

@login_required
def salary_deduction(request, employee_id, year, month):
    employee = get_object_or_404(Employee, pk=employee_id)
    first_day = datetime(year, month, 1).date()
    last_day = datetime(year, month, monthrange(year, month)[1]).date()
    absent_days = Attendance.objects.filter(
        employee=employee,
        date__gte=first_day,
        date__lte=last_day,
        status='absent'
    ).count()
    daily_salary = employee.monthly_salary / 30
    deduction = absent_days * daily_salary
    net_salary = employee.monthly_salary - deduction
    return render(request, 'attendance/salary_deduction.html', {
        'employee': employee,
        'absent_days': absent_days,
        'deduction': deduction,
        'net_salary': net_salary,
        'month': first_day.strftime('%B %Y'),
    })

# ==================== Leave Management ====================
@login_required
def leave_list(request):
    status_filter = request.GET.get('status', '')
    leaves = Leave.objects.all().order_by('-start_date')
    if status_filter:
        leaves = leaves.filter(status=status_filter)
    export_type = request.GET.get('export')
    if export_type == 'pdf':
        return export_leaves_pdf(leaves, status_filter)
    elif export_type == 'excel':
        return export_leaves_excel(leaves, status_filter)
    context = {
        'leaves': leaves,
        'status_filter': status_filter,
    }
    return render(request, 'leave/list.html', context)

@login_required
def leave_create(request):
    if request.method == 'POST':
        form = LeaveForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('leave_list')
    else:
        form = LeaveForm()
    return render(request, 'leave/form.html', {'form': form})

@login_required
def leave_edit(request, pk):
    leave = get_object_or_404(Leave, pk=pk)
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        form = LeaveForm(request.POST, instance=leave)
        if form.is_valid():
            form.save()
            return redirect('leave_list')
    else:
        form = LeaveForm(instance=leave)
    return render(request, 'leave/form.html', {'form': form})

@login_required
def leave_delete(request, pk):
    leave = get_object_or_404(Leave, pk=pk)
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        leave.delete()
        return redirect('leave_list')
    return render(request, 'leave/confirm_delete.html', {'object': leave})

@login_required
def leave_approve(request, pk):
    leave = get_object_or_404(Leave, pk=pk)
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    leave.status = 'approved'
    leave.save()
    current_date = leave.start_date
    while current_date <= leave.end_date:
        Attendance.objects.update_or_create(
            employee=leave.employee,
            date=current_date,
            defaults={
                'status': 'leave',
                'leave': leave,
                'join_time': None,
                'exit_time': None,
            }
        )
        current_date += timedelta(days=1)
    messages.success(request, f"Leave request for {leave.employee.name} approved and attendance marked as 'On Leave'.")
    return redirect('leave_list')

@login_required
def leave_reject(request, pk):
    leave = get_object_or_404(Leave, pk=pk)
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    Attendance.objects.filter(leave=leave).delete()
    leave.status = 'rejected'
    leave.save()
    messages.success(request, f"Leave request for {leave.employee.name} rejected and attendance records removed.")
    return redirect('leave_list')

def export_leaves_pdf(leaves, status_filter):
    import io
    from reportlab.lib.pagesizes import landscape, letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter))
    elements = []
    styles = getSampleStyleSheet()
    title = f"Leave Requests Report - {'All' if not status_filter else status_filter.capitalize()}"
    elements.append(Paragraph(title, styles['Title']))
    elements.append(Spacer(1, 0.2*inch))
    data = [['Employee', 'Type', 'Start Date', 'End Date', 'Reason', 'Status']]
    for leave in leaves:
        data.append([
            leave.employee.name,
            leave.get_leave_type_display(),
            leave.start_date.strftime('%Y-%m-%d'),
            leave.end_date.strftime('%Y-%m-%d'),
            leave.reason,
            leave.get_status_display()
        ])
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
    ]))
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="leave_requests_{status_filter or "all"}.pdf"'
    return response

def export_leaves_excel(leaves, status_filter):
    import openpyxl
    from openpyxl.styles import Font, Alignment
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Leave Requests"
    ws['A1'] = f"Leave Requests - {status_filter.capitalize() if status_filter else 'All'}"
    ws.merge_cells('A1:F1')
    headers = ['Employee', 'Type', 'Start Date', 'End Date', 'Reason', 'Status']
    for col, header in enumerate(headers, start=1):
        ws.cell(row=3, column=col, value=header).font = Font(bold=True)
        ws.cell(row=3, column=col).alignment = Alignment(horizontal='center')
    row = 4
    for leave in leaves:
        ws.cell(row=row, column=1, value=leave.employee.name)
        ws.cell(row=row, column=2, value=leave.get_leave_type_display())
        ws.cell(row=row, column=3, value=leave.start_date.strftime('%Y-%m-%d'))
        ws.cell(row=row, column=4, value=leave.end_date.strftime('%Y-%m-%d'))
        ws.cell(row=row, column=5, value=leave.reason)
        ws.cell(row=row, column=6, value=leave.get_status_display())
        row += 1
    for col in range(1, 7):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 20
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="leave_requests_{status_filter or "all"}.xlsx"'
    wb.save(response)
    return response

# ==================== Salary Generation ====================
@login_required
def generate_salary_form(request):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        employee_id = request.POST.get('employee')
        year = int(request.POST.get('year'))
        month = int(request.POST.get('month'))
        return redirect('generate_salary', employee_id=employee_id, year=year, month=month)
    employees = Employee.objects.all().order_by('name')
    current_year = datetime.now().year
    years = range(current_year - 2, current_year + 1)
    months = range(1, 13)
    preselected_employee = request.GET.get('employee')
    if preselected_employee:
        preselected_employee = int(preselected_employee)
    return render(request, 'salary/generate_form.html', {
        'employees': employees,
        'years': years,
        'months': months,
        'preselected_employee': preselected_employee,
    })

@login_required
def generate_salary(request, employee_id, year, month):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    employee = get_object_or_404(Employee, pk=employee_id)
    first_day = datetime(year, month, 1).date()
    last_day = datetime(year, month, monthrange(year, month)[1]).date()
    total_days = (last_day - first_day).days + 1
    attendances = Attendance.objects.filter(employee=employee, date__gte=first_day, date__lte=last_day)
    paid_dates = set()
    for att in attendances:
        if att.status in ['present', 'leave']:
            paid_dates.add(att.date)
    absent_days = total_days - len(paid_dates)
    daily_salary = employee.monthly_salary / total_days
    deduction = absent_days * daily_salary
    net_salary = employee.monthly_salary - deduction
    existing = SalaryPayment.objects.filter(employee=employee, month=first_day).first()
    if existing:
        messages.warning(request, f"Salary for {employee.name} - {first_day.strftime('%B %Y')} already exists.")
        return redirect('salary_list')
    SalaryPayment.objects.create(
        employee=employee,
        month=first_day,
        amount=net_salary,
        paid_date=timezone.now().date(),
        notes=f"Auto-generated: {total_days} days, {absent_days} absent, deduction {deduction:.2f}"
    )
    messages.success(request, f"Salary for {employee.name} - {first_day.strftime('%B %Y')} generated: {net_salary:.2f}")
    return redirect('salary_list')

# ==================== Expenses ====================
@login_required
def expense_list(request):
    expenses = ExtraExpense.objects.all().order_by('-date')
    return render(request, 'expenses/list.html', {'expenses': expenses})

@login_required
def expense_create(request):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        form = ExtraExpenseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('expense_list')
    else:
        form = ExtraExpenseForm()
    return render(request, 'expenses/form.html', {'form': form})

@login_required
def expense_edit(request, pk):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    expense = get_object_or_404(ExtraExpense, pk=pk)
    if request.method == 'POST':
        form = ExtraExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect('expense_list')
    else:
        form = ExtraExpenseForm(instance=expense)
    return render(request, 'expenses/form.html', {'form': form})

@login_required
def expense_delete(request, pk):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    expense = get_object_or_404(ExtraExpense, pk=pk)
    if request.method == 'POST':
        expense.delete()
        return redirect('expense_list')
    return render(request, 'expenses/confirm_delete.html', {'object': expense})

# ==================== Profit & Loss Report ====================
@login_required
def profit_loss_report(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    export = request.GET.get('export')
    distribute = request.GET.get('distribute')   # if 'true', distribute profit/loss for the period

    if not start_date:
        start_date = datetime.now().replace(day=1).strftime('%Y-%m-%d')
    if not end_date:
        next_month = datetime.now().replace(day=28) + timedelta(days=4)
        end_date = (next_month - timedelta(days=next_month.day)).strftime('%Y-%m-%d')
    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()

    sales = SaleEntry.objects.filter(date__gte=start, date__lte=end).aggregate(Sum('total_revenue'))['total_revenue__sum'] or 0
    purchases = PurchaseOrder.objects.filter(order_date__gte=start, order_date__lte=end).aggregate(Sum('grand_total'))['grand_total__sum'] or 0
    salaries = SalaryPayment.objects.filter(paid_date__gte=start, paid_date__lte=end).aggregate(Sum('amount'))['amount__sum'] or 0
    expenses = ExtraExpense.objects.filter(date__gte=start, date__lte=end).aggregate(Sum('amount'))['amount__sum'] or 0
    total_expenses = purchases + salaries + expenses
    profit_loss = sales - total_expenses

    # Handle distribution request
    if distribute == 'true' and request.user.is_superuser:
        sponsors = Sponsor.objects.all()
        for sponsor in sponsors:
            if profit_loss > 0 and sponsor.profit_percentage > 0:
                share = profit_loss * (sponsor.profit_percentage / 100)
                SponsorTransaction.objects.create(
                    sponsor=sponsor,
                    type='credit',
                    amount=share,
                    date=end,
                    description=f"Profit share for period {start} to {end} ({sponsor.profit_percentage}%)"
                )
            elif profit_loss < 0 and sponsor.loss_percentage > 0:
                share = abs(profit_loss) * (sponsor.loss_percentage / 100)
                SponsorTransaction.objects.create(
                    sponsor=sponsor,
                    type='debit',
                    amount=share,
                    date=end,
                    description=f"Loss share for period {start} to {end} ({sponsor.loss_percentage}%)"
                )
        messages.success(request, f"Profit/Loss of {profit_loss:.2f} distributed to sponsors for period {start} to {end}.")
        return redirect('profit_loss_report')  # redirect to avoid re‑distribution on refresh

    context = {
        'start_date': start_date,
        'end_date': end_date,
        'sales': sales,
        'purchases': purchases,
        'salaries': salaries,
        'expenses': expenses,
        'total_expenses': total_expenses,
        'profit_loss': profit_loss,
    }
    if export == 'pdf':
        return export_profit_loss_pdf(context)
    elif export == 'excel':
        return export_profit_loss_excel(context)
    return render(request, 'reports/profit_loss.html', context)

def export_profit_loss_pdf(context):
    import io
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    title = f"Profit & Loss Report ({context['start_date']} to {context['end_date']})"
    elements.append(Paragraph(title, styles['Title']))
    elements.append(Spacer(1, 12))
    data = [
        ['Item', 'Amount'],
        ['Sales Revenue', f"{context['sales']:.2f}"],
        ['Purchase Orders', f"{context['purchases']:.2f}"],
        ['Salaries Paid', f"{context['salaries']:.2f}"],
        ['Extra Expenses', f"{context['expenses']:.2f}"],
        ['Total Expenses', f"{context['total_expenses']:.2f}"],
        ['Profit / Loss', f"{context['profit_loss']:.2f}"],
    ]
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
    ]))
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="profit_loss_{}_{}.pdf"'.format(context['start_date'],
                                                                                            context['end_date'])
    return response

def export_profit_loss_excel(context):
    import openpyxl
    from openpyxl.styles import Font, Alignment
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Profit & Loss"
    ws['A1'] = f"Profit & Loss Report ({context['start_date']} to {context['end_date']})"
    ws.merge_cells('A1:B1')
    ws['A1'].font = Font(size=14, bold=True)
    headers = ['Item', 'Amount']
    for col, header in enumerate(headers, start=1):
        ws.cell(row=3, column=col, value=header).font = Font(bold=True)
        ws.cell(row=3, column=col).alignment = Alignment(horizontal='center')
    data = [
        ('Sales Revenue', context['sales']),
        ('Purchase Orders', context['purchases']),
        ('Salaries Paid', context['salaries']),
        ('Extra Expenses', context['expenses']),
        ('Total Expenses', context['total_expenses']),
        ('Profit / Loss', context['profit_loss']),
    ]
    row = 4
    for item, amount in data:
        ws.cell(row=row, column=1, value=item)
        ws.cell(row=row, column=2, value=float(amount))
        ws.cell(row=row, column=2).number_format = '#,##0.00'
        row += 1
    for col in range(1, 3):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 25
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="profit_loss_{context['start_date']}_{context['end_date']}.xlsx"'
    wb.save(response)
    return response

# ==================== Sponsor Transactions Report (placeholder) ====================
@login_required
def sponsor_transactions_report(request):
    return render(request, 'under_construction.html', {'module': 'Sponsor Transactions Report'})

# ==================== Profit/Loss Distribution ====================
@login_required
def distribute_monthly_profit(request):
    if not request.user.is_superuser:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        year = int(request.POST.get('year'))
        month = int(request.POST.get('month'))
        first_day = datetime(year, month, 1).date()
        last_day = datetime(year, month, monthrange(year, month)[1]).date()
        sales = SaleEntry.objects.filter(date__gte=first_day, date__lte=last_day).aggregate(Sum('total_revenue'))['total_revenue__sum'] or 0
        purchases = PurchaseEntry.objects.filter(date__gte=first_day, date__lte=last_day).aggregate(Sum('total_price'))['total_price__sum'] or 0
        salaries = SalaryPayment.objects.filter(paid_date__gte=first_day, paid_date__lte=last_day).aggregate(Sum('amount'))['amount__sum'] or 0
        expenses = ExtraExpense.objects.filter(date__gte=first_day, date__lte=last_day).aggregate(Sum('amount'))['amount__sum'] or 0
        total_expenses = purchases + salaries + expenses
        profit_loss = sales - total_expenses
        sponsors = Sponsor.objects.all()
        for sponsor in sponsors:
            if profit_loss > 0 and sponsor.profit_percentage > 0:
                share = profit_loss * (sponsor.profit_percentage / 100)
                SponsorTransaction.objects.create(
                    sponsor=sponsor,
                    type='credit',
                    amount=share,
                    date=last_day,
                    description=f"Profit share for {first_day.strftime('%B %Y')} ({sponsor.profit_percentage}%)"
                )
            elif profit_loss < 0 and sponsor.loss_percentage > 0:
                share = abs(profit_loss) * (sponsor.loss_percentage / 100)
                SponsorTransaction.objects.create(
                    sponsor=sponsor,
                    type='debit',
                    amount=share,
                    date=last_day,
                    description=f"Loss share for {first_day.strftime('%B %Y')} ({sponsor.loss_percentage}%)"
                )
        messages.success(request, f"Distribution completed. Profit/Loss: {profit_loss}")
        return redirect('dashboard')
    current_year = datetime.now().year
    years = range(current_year - 2, current_year + 1)
    months = range(1, 13)
    return render(request, 'distribute_profit.html', {'years': years, 'months': months})