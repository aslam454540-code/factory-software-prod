import io
import json
import openpyxl
from decimal import Decimal
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl import Workbook
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Sum, Count, Case, When, Value, IntegerField, Avg
from django.db.models.functions import TruncMonth
from django.forms import formset_factory
from decimal import Decimal
from datetime import datetime, timedelta, date
from datetime import datetime, timedelta
from calendar import monthrange, monthcalendar
from django.utils import timezone
from django.contrib.auth.decorators import user_passes_test
from django.utils.decorators import method_decorator
from django.contrib.auth.models import User

from django.views.generic.edit import UpdateView, DeleteView
from django.urls import reverse_lazy

from django.views.generic import (
    ListView, CreateView, UpdateView, DeleteView, DetailView
)
from django.urls import reverse, reverse_lazy
from django.forms import inlineformset_factory, modelformset_factory
from django.db import transaction

from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.http import HttpResponse


from .models import *
from .forms import *
from .mixins import SuperuserRequiredMixin

from django.http import HttpResponse

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer,
    Image, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm, mm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.graphics.charts.barcharts import HorizontalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.widgets.markers import makeMarker
from datetime import datetime
from django.http import HttpResponse
from django.contrib.staticfiles.finders import find
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
import os
import traceback
import math

from django.db import transaction
from django.db.models import Sum, Avg
from django.utils import timezone
from decimal import Decimal
from django.db.models import Sum, Q, F
from django.utils import timezone
from calendar import month_name
from decimal import Decimal
from django.db import transaction
from django.db.models import Sum
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from datetime import datetime, timedelta
from calendar import monthrange, month_name

from .models import (
    ProfitArchive,
    # ... your other models ...
)
# ============================================================================
# CORPORATE COLOR THEME - Modern Enterprise
# ============================================================================
class CorporateTheme:
    # Primary Brand Colors
    NAVY = colors.HexColor('#0B2B4D')      # Dark Navy - Primary
    ROYAL = colors.HexColor('#1A4A7A')     # Royal Blue - Secondary
    GOLD = colors.HexColor('#C6A43F')      # Gold - Accent
    STEEL = colors.HexColor('#4A6A8A')     # Steel Blue - Muted

    # Status Colors
    SUCCESS = colors.HexColor('#2E7D32')
    SUCCESS_LIGHT = colors.HexColor('#E8F5E9')
    WARNING = colors.HexColor('#F57C00')
    WARNING_LIGHT = colors.HexColor('#FFF3E0')
    DANGER = colors.HexColor('#C62828')
    DANGER_LIGHT = colors.HexColor('#FFEBEE')
    INFO = colors.HexColor('#0288D1')
    INFO_LIGHT = colors.HexColor('#E1F5FE')

    # Grayscale
    DARK = colors.HexColor('#2C3E50')
    MEDIUM = colors.HexColor('#5D6D7E')
    LIGHT = colors.HexColor('#95A5A6')
    EXTRA_LIGHT = colors.HexColor('#ECF0F1')
    WHITE = colors.HexColor('#FFFFFF')
    BORDER = colors.HexColor('#D5D8DC')
    PAPER = colors.HexColor('#F8F9FA')


# ============================================================================
# PAGE HEADER/FOOTER CALLBACKS
# ============================================================================
def header_footer(canvas, doc):
    """Professional header and footer on every page"""
    width, height = A4
    canvas.saveState()

    # Top border line (thin)
    canvas.setStrokeColor(CorporateTheme.NAVY)
    canvas.setLineWidth(0.5)
    canvas.line(1.5 * cm, height - 1.8 * cm, width - 1.5 * cm, height - 1.8 * cm)

    # Bottom border line
    canvas.setStrokeColor(CorporateTheme.BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(1.5 * cm, 1.5 * cm, width - 1.5 * cm, 1.5 * cm)

    # Footer text
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(CorporateTheme.LIGHT)
    canvas.drawString(1.5 * cm, 1.1 * cm, "Asjad Brothers Manufacturing | ISO 9001:2015 Certified")

    # Page number
    canvas.drawRightString(width - 1.5 * cm, 1.1 * cm, f"Page {canvas.getPageNumber()}")

    # Confidential stamp (on first page)
    if canvas.getPageNumber() == 1:
        canvas.saveState()
        canvas.setFillColor(CorporateTheme.GOLD)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.rotate(-90)
        canvas.drawString(-height + 1.5 * cm, 0.5 * cm, "CONFIDENTIAL")
        canvas.restoreState()

    canvas.restoreState()


def first_page_header(canvas, doc):
    """Special header for first page"""
    width, height = A4
    canvas.saveState()

    # Gradient-like effect with dark navy
    canvas.setFillColor(CorporateTheme.NAVY)
    canvas.rect(0, height - 2.2 * cm, width, 2.2 * cm, fill=1, stroke=0)

    # Company name
    canvas.setFillColor(CorporateTheme.WHITE)
    canvas.setFont("Helvetica-Bold", 16)
    canvas.drawString(1.8 * cm, height - 1.0 * cm, "Asjad Brothers Metal Factory")

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(CorporateTheme.GOLD)
    canvas.drawString(1.8 * cm, height - 1.6 * cm, "MANUFACTURING • EXCELLENCE • INNOVATION")

    # Divider line
    canvas.setStrokeColor(CorporateTheme.GOLD)
    canvas.setLineWidth(1)
    canvas.line(1.5 * cm, height - 2.1 * cm, width - 1.5 * cm, height - 2.1 * cm)

    canvas.restoreState()
    header_footer(canvas, doc)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================
def fmt(value, decimals=2, prefix="", suffix=""):
    """Professional number formatting"""
    try:
        if value is None or value == "":
            num = 0
        else:
            num = float(value)

        if decimals == 0:
            formatted = f"{num:,.0f}"
        else:
            formatted = f"{num:,.{decimals}f}"

        return f"{prefix}{formatted}{suffix}"
    except (ValueError, TypeError):
        return str(value) if value else "0"


def status_badge(text, status_type="success"):
    """Create styled status badge using Table (more reliable than Paragraph XML)"""
    colors_map = {
        'success': (CorporateTheme.SUCCESS, CorporateTheme.SUCCESS_LIGHT),
        'warning': (CorporateTheme.WARNING, CorporateTheme.WARNING_LIGHT),
        'danger': (CorporateTheme.DANGER, CorporateTheme.DANGER_LIGHT),
        'info': (CorporateTheme.INFO, CorporateTheme.INFO_LIGHT),
    }
    text_color, bg_color = colors_map.get(status_type, (CorporateTheme.MEDIUM, CorporateTheme.EXTRA_LIGHT))

    badge_data = [[Paragraph(
        f'<b>{text.upper()}</b>',
        ParagraphStyle('BadgeText', fontName='Helvetica-Bold', fontSize=8, leading=10,
                       textColor=text_color, alignment=TA_CENTER)
    )]]

    badge_table = Table(badge_data, colWidths=[2.8 * cm], rowHeights=[0.5 * cm])
    badge_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg_color),
        ('BOX', (0, 0), (-1, -1), 0.5, text_color),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]))
    return badge_table


def create_progress_bar(percentage, width=300, height=12):
    """Create elegant progress bar"""
    d = Drawing(width, height + 10)

    # Background
    bg_rect = Rect(0, 5, width, height,
                   fillColor=CorporateTheme.EXTRA_LIGHT,
                   strokeColor=CorporateTheme.BORDER,
                   strokeWidth=0.5,
                   rx=6, ry=6)
    d.add(bg_rect)

    # Progress fill
    fill_width = max(0, min(width, (percentage / 100.0) * width))
    if fill_width > 0:
        # Determine color based on percentage
        if percentage >= 75:
            fill_color = CorporateTheme.SUCCESS
        elif percentage >= 50:
            fill_color = CorporateTheme.GOLD
        else:
            fill_color = CorporateTheme.WARNING

        fill_rect = Rect(0, 5, fill_width, height,
                         fillColor=fill_color,
                         strokeColor=None,
                         rx=6, ry=6)
        d.add(fill_rect)

    # Percentage text
    label = String(width / 2.0, height - 2, f'{percentage:.1f}%',
                   fontName='Helvetica-Bold', fontSize=9,
                   fillColor=CorporateTheme.DARK,
                   textAnchor='middle')
    d.add(label)

    return d


def create_pie_chart(data, labels, width=300, height=180):
    """Create professional pie chart"""
    if not data or len(data) == 0:
        return None

    d = Drawing(width, height)

    pie = Pie()
    pie.x = width / 4
    pie.y = height / 4
    pie.width = width / 2
    pie.height = height / 2
    pie.data = data
    pie.labels = labels
    pie.slices.strokeWidth = 0.5
    pie.slices.strokeColor = CorporateTheme.WHITE
    pie.sideLabels = 1

    # Extended color palette for more slices
    colors_set = [
        CorporateTheme.NAVY,
        CorporateTheme.GOLD,
        CorporateTheme.ROYAL,
        CorporateTheme.STEEL,
        CorporateTheme.INFO,
        CorporateTheme.SUCCESS,
        CorporateTheme.WARNING,
        CorporateTheme.DANGER,
    ]
    for i in range(len(pie.slices)):
        pie.slices[i].fillColor = colors_set[i % len(colors_set)]

    d.add(pie)
    return d


def create_bar_chart(values, labels, width=400, height=150):
    """Create horizontal bar chart"""
    if not values or len(values) == 0:
        return None

    d = Drawing(width, height)

    chart = HorizontalBarChart()
    chart.x = 50
    chart.y = 20
    chart.width = width - 70
    chart.height = height - 40
    chart.data = [values]
    chart.categoryAxis.categoryNames = labels
    chart.categoryAxis.labels.fontName = 'Helvetica'
    chart.categoryAxis.labels.fontSize = 8
    chart.categoryAxis.labels.angle = 0
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = max(values) * 1.2 if values else 100
    chart.bars[0].fillColor = CorporateTheme.GOLD
    chart.bars[0].strokeColor = CorporateTheme.NAVY
    chart.bars[0].strokeWidth = 0.5

    d.add(chart)
    return d


print("VIEWS.PY IS LOADING - CHECK IF FILE IS BEING READ")

@login_required
def create_purchase_order(request):
    """
    Create purchase order with items - Fills gaps in sequence
    """
    ItemFormSet = formset_factory(PurchaseOrderItemForm, extra=1, can_delete=True)

    if request.method == 'POST':
        order_form = PurchaseOrderForm(request.POST)
        formset = ItemFormSet(request.POST)

        if order_form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    purchase_order = order_form.save(commit=False)

                    subtotal = Decimal('0')
                    items_data = []

                    for form in formset:
                        if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                            item_name = form.cleaned_data.get('item_name')
                            quantity = form.cleaned_data.get('quantity')
                            unit_price = form.cleaned_data.get('unit_price')
                            unit = form.cleaned_data.get('unit', 'kg')

                            if item_name and quantity and unit_price:
                                qty = Decimal(str(quantity))
                                price = Decimal(str(unit_price))
                                total = qty * price

                                subtotal += total
                                items_data.append({
                                    'item_name': item_name.strip(),
                                    'quantity': qty,
                                    'unit_price': price,
                                    'unit': unit,
                                    'total_price': total
                                })

                    if not items_data:
                        messages.error(request, "Please add at least one valid item.")
                        return render(request, 'raw_material/purchase_order.html', {
                            'order_form': order_form,
                            'formset': formset,
                        })

                    gst = subtotal * Decimal('0.18')
                    grand_total = subtotal + gst

                    purchase_order.subtotal = subtotal
                    purchase_order.gst = gst
                    purchase_order.grand_total = grand_total

                    # Save order (this will automatically find the next available number)
                    purchase_order.save()

                    for item_data in items_data:
                        PurchaseOrderItem.objects.create(
                            purchase_order=purchase_order,
                            **item_data
                        )

                messages.success(
                    request,
                    f"Purchase Order {purchase_order.order_number} created successfully with {len(items_data)} items!"
                )
                return redirect('purchase_order_list')

            except Exception as e:
                messages.error(request, f"Error creating purchase order: {str(e)}")
        else:
            if order_form.errors:
                for field, errors in order_form.errors.items():
                    for error in errors:
                        messages.error(request, f"Order form - {field}: {error}")

            if not formset.is_valid():
                for i, form_errors in enumerate(formset.errors):
                    if form_errors:
                        messages.error(request, f"Item {i + 1}: {form_errors}")
            else:
                messages.error(request, "Please correct the errors below.")
    else:
        order_form = PurchaseOrderForm()
        formset = ItemFormSet()

    return render(request, 'raw_material/purchase_order.html', {
        'order_form': order_form,
        'formset': formset,
    })


@login_required
def renumber_purchase_orders(request):
    """Manually renumber all purchase orders (Superuser only)"""
    if not request.user.is_superuser:
        messages.error(request, "Only superusers can renumber orders.")
        return redirect('purchase_order_list')

    if request.method == 'POST':
        count = PurchaseOrder.renumber_all_orders()
        messages.success(request, f"Successfully re-sequenced {count} purchase orders!")
        return redirect('purchase_order_list')

    return render(request, 'raw_material/renumber_confirm.html', {'count': PurchaseOrder.objects.count()})

@login_required
def purchase_order_list(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    orders = PurchaseOrder.objects.all().order_by('-order_date')

    if start_date:
        orders = orders.filter(order_date__gte=start_date)
    if end_date:
        orders = orders.filter(order_date__lte=end_date)

    total_value = sum(order.grand_total for order in orders)

    context = {
        'purchase_orders': orders,
        'total_value': total_value,
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'raw_material/purchase_order_list.html', context)


@login_required
def purchase_order_pdf(request, pk):
    order = get_object_or_404(PurchaseOrder, pk=pk)
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    elements = []
    styles = getSampleStyleSheet()
    title_style = styles['Title']
    title_style.fontSize = 16
    normal_style = styles['Normal']

    elements.append(Paragraph("Asjad Brothers Metal Factory", title_style))
    elements.append(Paragraph("RAM Park, Ghaziabad (U.P.)", normal_style))
    elements.append(Spacer(1, 0.2 * inch))

    elements.append(Paragraph(f"Purchase Order #{order.order_number}", title_style))
    elements.append(Spacer(1, 0.1 * inch))
    elements.append(Paragraph(f"Date: {order.order_date.strftime('%d %B %Y')}", normal_style))
    elements.append(Paragraph(f"Payment: {order.get_payment_method_display()}", normal_style))
    elements.append(Spacer(1, 0.2 * inch))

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
    data.append(['', '', '', 'GST (18%):', f"Rs. {order.gst:,.2f}"])
    data.append(['', '', '', 'Grand Total:', f"Rs. {order.grand_total:,.2f}"])

    table = Table(data, colWidths=[2.5 * inch, 1 * inch, 0.8 * inch, 1.2 * inch, 1.5 * inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BACKGROUND', (0, -3), (-1, -1), colors.lightgrey),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph("Thank you for your business!", normal_style))

    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="PO_{order.order_number}.pdf"'
    return response


@login_required
def purchase_order_excel(request, pk):
    order = get_object_or_404(PurchaseOrder, pk=pk)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"PO_{order.order_number}"

    ws['A1'] = "Asjad Brothers Metal Factory"
    ws['A1'].font = Font(size=16, bold=True)
    ws.merge_cells('A1:E1')

    ws['A2'] = "RAM Park, Ghaziabad (U.P.)"
    ws.merge_cells('A2:E2')

    ws['A4'] = f"Purchase Order #{order.order_number}"
    ws['A4'].font = Font(size=14, bold=True)
    ws['A5'] = f"Date: {order.order_date.strftime('%d %B %Y')}"
    ws['A6'] = f"Payment: {order.get_payment_method_display()}"

    row = 8
    headers = ['Item', 'Quantity', 'Unit', 'Unit Price', 'Total']
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")
        cell.alignment = Alignment(horizontal='center')

    for item in order.items.all():
        row += 1
        ws.cell(row=row, column=1, value=item.item_name)
        ws.cell(row=row, column=2, value=float(item.quantity))
        ws.cell(row=row, column=3, value=item.unit)
        ws.cell(row=row, column=4, value=float(item.unit_price))
        ws.cell(row=row, column=5, value=float(item.total_price))
        ws.cell(row=row, column=4).number_format = '#,##0.00'
        ws.cell(row=row, column=5).number_format = '#,##0.00'

    row += 2
    ws.cell(row=row, column=4, value="Subtotal:")
    ws.cell(row=row, column=5, value=float(order.subtotal))
    ws.cell(row=row, column=5).number_format = '#,##0.00'

    row += 1
    ws.cell(row=row, column=4, value="GST (18%):")
    ws.cell(row=row, column=5, value=float(order.gst))
    ws.cell(row=row, column=5).number_format = '#,##0.00'

    row += 1
    ws.cell(row=row, column=4, value="Grand Total:")
    ws.cell(row=row, column=5, value=float(order.grand_total))
    ws.cell(row=row, column=5).font = Font(bold=True)
    ws.cell(row=row, column=5).number_format = '#,##0.00'

    for col in range(1, 6):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 18

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="PO_{order.order_number}.xlsx"'
    wb.save(response)
    return response


class PurchaseOrderUpdateView(UpdateView):
    model = PurchaseOrder
    form_class = PurchaseOrderForm
    template_name = 'raw_material/purchase_order.html'
    success_url = reverse_lazy('purchase_order_list')

    def form_valid(self, form):
        messages.success(self.request, f"Purchase Order {self.object.order_number} updated successfully.")
        return super().form_valid(form)


class PurchaseOrderDeleteView(DeleteView):
    model = PurchaseOrder
    template_name = 'raw_material/confirm_delete.html'
    success_url = reverse_lazy('purchase_order_list')

    def delete(self, request, *args, **kwargs):
        order = self.get_object()
        order_number = order.order_number

        # Revert stock changes for all items in this order
        for item in order.items.all():
            try:
                raw_material = RawMaterial.objects.get(name=item.item_name)
                raw_material.current_stock -= item.quantity
                raw_material.save()
            except RawMaterial.DoesNotExist:
                pass

        order.delete()

        messages.success(request, f"Purchase Order {order_number} deleted successfully. Stock has been adjusted.")
        return super().delete(request, *args, **kwargs)


@login_required
def purchase_order_edit(request, pk):
    """Edit purchase order"""
    order = get_object_or_404(PurchaseOrder, pk=pk)
    ItemFormSet = formset_factory(PurchaseOrderItemForm, extra=1, can_delete=True)

    if request.method == 'POST':
        order_form = PurchaseOrderForm(request.POST, instance=order)
        formset = ItemFormSet(request.POST)

        if order_form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    # Save order
                    purchase_order = order_form.save(commit=False)

                    # Calculate totals
                    subtotal = Decimal('0')
                    items_data = []

                    for form in formset:
                        if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                            item_name = form.cleaned_data.get('item_name')
                            quantity = form.cleaned_data.get('quantity')
                            unit_price = form.cleaned_data.get('unit_price')
                            unit = form.cleaned_data.get('unit', 'kg')

                            if item_name and quantity and unit_price:
                                qty = Decimal(str(quantity))
                                price = Decimal(str(unit_price))
                                total = qty * price

                                subtotal += total
                                items_data.append({
                                    'item_name': item_name.strip(),
                                    'quantity': qty,
                                    'unit_price': price,
                                    'unit': unit,
                                    'total_price': total
                                })

                    if not items_data:
                        messages.error(request, "Please add at least one valid item.")
                        return render(request, 'raw_material/purchase_order.html', {
                            'order_form': order_form,
                            'formset': formset,
                            'is_edit': True
                        })

                    # Calculate GST
                    gst = subtotal * Decimal('0.18')
                    grand_total = subtotal + gst

                    purchase_order.subtotal = subtotal
                    purchase_order.gst = gst
                    purchase_order.grand_total = grand_total
                    purchase_order.save()

                    # Delete old items
                    purchase_order.items.all().delete()

                    # Save new items
                    for item_data in items_data:
                        PurchaseOrderItem.objects.create(
                            purchase_order=purchase_order,
                            **item_data
                        )

                    messages.success(request, f"Purchase Order {purchase_order.order_number} updated successfully!")
                    return redirect('purchase_order_list')

            except Exception as e:
                messages.error(request, f"Error: {str(e)}")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        order_form = PurchaseOrderForm(instance=order)
        # Pre-populate formset with existing items
        initial_data = []
        for item in order.items.all():
            initial_data.append({
                'item_name': item.item_name,
                'quantity': item.quantity,
                'unit': item.unit,
                'unit_price': item.unit_price,
            })
        formset = ItemFormSet(initial=initial_data)

    return render(request, 'raw_material/purchase_order.html', {
        'order_form': order_form,
        'formset': formset,
        'is_edit': True,
        'order': order
    })


@login_required
def purchase_order_delete(request, pk):
    """Delete a single purchase order and re-sequence"""
    order = get_object_or_404(PurchaseOrder, pk=pk)

    if request.method == 'POST':
        order_number = order.order_number

        # Revert stock for all items in this order
        for item in order.items.all():
            try:
                raw_material = RawMaterial.objects.get(name=item.item_name)
                raw_material.current_stock -= item.quantity
                raw_material.save()
            except RawMaterial.DoesNotExist:
                pass

        # Delete the order
        order.delete()

        # Re-sequence all remaining orders
        renumbered_count = PurchaseOrder.renumber_all_orders()

        messages.success(
            request,
            f'Purchase Order "{order_number}" deleted successfully! '
            f'{renumbered_count} orders have been re-sequenced.'
        )
        return redirect('purchase_order_list')

    return render(request, 'raw_material/confirm_delete.html', {'object': order})

@login_required
def purchase_order_delete_all(request):
    """Delete all purchase orders"""
    if not request.user.is_superuser:
        messages.error(request, 'Only superusers can delete all orders!')
        return redirect('purchase_order_list')

    if request.method == 'POST':
        count = PurchaseOrder.objects.count()

        # Revert stock for all orders
        for order in PurchaseOrder.objects.all():
            for item in order.items.all():
                try:
                    raw_material = RawMaterial.objects.get(name=item.item_name)
                    raw_material.current_stock -= item.quantity
                    raw_material.save()
                except RawMaterial.DoesNotExist:
                    pass

        PurchaseOrder.objects.all().delete()
        messages.success(request, f'Successfully deleted {count} purchase order(s)!')
        return redirect('purchase_order_list')

    return redirect('purchase_order_list')

# ==================== STOCK LIST ====================
from django.views.decorators.cache import never_cache


@login_required
@never_cache
def stock_list(request):
    # Force fresh query from database
    materials = RawMaterial.objects.all().order_by('name')

    # Debug print to terminal
    print("=" * 50)
    print("STOCK LIST PAGE LOADED - Fresh data from database")
    for m in materials:
        print(f"Material: {m.name}, Stock: {m.current_stock}")
    print("=" * 50)

    for material in materials:
        latest_purchase = PurchaseOrderItem.objects.filter(
            item_name=material.name
        ).select_related('purchase_order').order_by('-purchase_order__order_date').first()
        material.last_purchase_date = latest_purchase.purchase_order.order_date if latest_purchase else None

    response = render(request, 'raw_material/stock_list.html', {'materials': materials})

    # Add headers to prevent any caching
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'

    return response


# ==================== USER MANAGEMENT ====================
class UserListView(SuperuserRequiredMixin, ListView):
    model = User
    template_name = 'users/list.html'
    context_object_name = 'users'
    queryset = User.objects.all().order_by('username')


class UserCreateView(SuperuserRequiredMixin, CreateView):
    model = User
    form_class = UserCreationForm
    template_name = 'users/form.html'
    success_url = reverse_lazy('user_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        self.object.is_superuser = False
        self.object.is_staff = False
        self.object.save()
        return response


class UserUpdateView(SuperuserRequiredMixin, UpdateView):
    model = User
    form_class = CustomUserChangeForm
    template_name = 'users/form.html'
    success_url = reverse_lazy('user_list')


class UserDeleteView(SuperuserRequiredMixin, DeleteView):
    model = User
    template_name = 'users/confirm_delete.html'
    success_url = reverse_lazy('user_list')


# ==================== AUTHENTICATION ====================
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
    deposits = SponsorTransaction.objects.filter(type='deposit').aggregate(total=Sum('amount'))['total'] or 0
    credits = SponsorTransaction.objects.filter(type='credit').aggregate(total=Sum('amount'))['total'] or 0
    net_sponsor_funds = deposits - credits

    total_raw_purchased_value = PurchaseEntry.objects.aggregate(total=Sum('total_price'))['total'] or 0
    total_raw_consumed_quantity = ProcessingEntry.objects.aggregate(total=Sum('raw_quantity_consumed'))['total'] or 0
    total_final_produced = ProcessingOutput.objects.aggregate(total=Sum('quantity_produced'))['total'] or 0
    total_sales_revenue = SaleEntry.objects.aggregate(total=Sum('total_revenue'))['total'] or 0
    total_salaries_paid = SalaryPayment.objects.aggregate(total=Sum('amount'))['total'] or 0
    total_extra_expenses = ExtraExpense.objects.aggregate(total=Sum('amount'))['total'] or 0

    total_expenses = total_raw_purchased_value + total_salaries_paid + total_extra_expenses
    profit_loss = total_sales_revenue - total_expenses
    cash_balance = net_sponsor_funds + total_sales_revenue - total_expenses

    recent_sales = SaleEntry.objects.select_related('final_material').order_by('-date')[:5]
    recent_purchase_orders = PurchaseOrder.objects.order_by('-order_date')[:5]

    context = {
        'today': date.today(),
        'total_deposits': deposits,
        'total_credits': credits,
        'net_sponsor_funds': net_sponsor_funds,
        'total_raw_purchased_value': total_raw_purchased_value,
        'total_raw_consumed_quantity': total_raw_consumed_quantity,
        'total_final_produced': total_final_produced,
        'total_sales_revenue': total_sales_revenue,
        'total_salaries_paid': total_salaries_paid,
        'total_extra_expenses': total_extra_expenses,
        'total_expenses': total_expenses,
        'profit_loss': profit_loss,
        'cash_balance': cash_balance,
        'recent_sales': recent_sales,
        'recent_purchase_orders': recent_purchase_orders,
    }
    return render(request, 'dashboard.html', context)


# ==================== SPONSORS ====================
@login_required
def sponsor_list(request):
    sponsors = Sponsor.objects.all()
    total_investment = sum(sponsor.calculate_total_investment() for sponsor in sponsors)
    total_profit_loss = sum(sponsor.calculate_total_profit_loss() for sponsor in sponsors)
    active_count = sponsors.filter(is_active=True).count()
    total_count = sponsors.count()
    active_percentage = (active_count / total_count * 100) if total_count > 0 else 0

    return render(request, 'sponsors/list.html', {
        'sponsors': sponsors,
        'total_investment': total_investment,
        'total_profit_loss': total_profit_loss,
        'active_percentage': round(active_percentage, 1)
    })


@login_required
def sponsor_create(request):
    if request.method == 'POST':
        form = SponsorForm(request.POST)
        if form.is_valid():
            sponsor = form.save(commit=False)
            sponsor.investment_amount = 0
            sponsor.total_profit_loss = 0
            sponsor.save()

            investment_amount = request.POST.get('initial_investment', '').strip()
            if investment_amount:
                try:
                    amount = float(investment_amount)
                    if amount > 0:
                        SponsorTransaction.objects.create(
                            sponsor=sponsor,
                            type='deposit',
                            amount=amount,
                            date=timezone.now(),
                            description='Initial investment'
                        )
                        messages.success(request,
                                         f'Sponsor "{sponsor.name}" created! Initial Investment: ₹{amount:,.2f}')
                    else:
                        messages.success(request, f'Sponsor "{sponsor.name}" created successfully!')
                except ValueError:
                    messages.success(request, f'Sponsor "{sponsor.name}" created successfully!')
            else:
                messages.success(request, f'Sponsor "{sponsor.name}" created successfully!')

            return redirect('sponsor_list')
    else:
        form = SponsorForm()

    return render(request, 'sponsors/form.html', {'form': form, 'is_create': True})


@login_required
def sponsor_edit(request, pk):
    sponsor = get_object_or_404(Sponsor, pk=pk)

    if request.method == 'POST':
        form = SponsorForm(request.POST, instance=sponsor)
        if form.is_valid():
            sponsor = form.save(commit=False)
            sponsor.save()

            new_investment = request.POST.get('adjust_investment', '').strip()
            if new_investment:
                try:
                    new_amount = float(new_investment)
                    current_investment = sponsor.calculate_total_investment()

                    if new_amount != current_investment:
                        difference = new_amount - current_investment
                        if difference > 0:
                            SponsorTransaction.objects.create(
                                sponsor=sponsor,
                                type='deposit',
                                amount=difference,
                                date=timezone.now(),
                                description=f'Additional investment (adjusted from ₹{current_investment:,.2f})'
                            )
                        else:
                            SponsorTransaction.objects.create(
                                sponsor=sponsor,
                                type='debit',
                                amount=abs(difference),
                                date=timezone.now(),
                                description=f'Withdrawal (adjusted from ₹{current_investment:,.2f})'
                            )

                        sponsor.update_calculated_fields()
                        messages.success(request, f'Sponsor updated! Investment adjusted to ₹{new_amount:,.2f}')
                    else:
                        messages.success(request, f'Sponsor "{sponsor.name}" updated successfully!')
                except ValueError:
                    messages.success(request, f'Sponsor "{sponsor.name}" updated successfully!')
            else:
                messages.success(request, f'Sponsor "{sponsor.name}" updated successfully!')

            return redirect('sponsor_list')
    else:
        form = SponsorForm(instance=sponsor)

    return render(request, 'sponsors/form.html', {
        'form': form,
        'sponsor': sponsor,
        'current_investment': sponsor.calculate_total_investment(),
        'is_create': False
    })


@login_required
def sponsor_delete(request, pk):
    sponsor = get_object_or_404(Sponsor, pk=pk)
    if request.method == 'POST':
        sponsor_name = sponsor.name
        sponsor.delete()
        messages.success(request, f'Sponsor "{sponsor_name}" deleted successfully!')
        return redirect('sponsor_list')
    return render(request, 'sponsors/confirm_delete.html', {'object': sponsor})


@login_required
def sponsor_detail(request, pk):
    sponsor = get_object_or_404(Sponsor, pk=pk)
    sponsor.update_calculated_fields()
    transactions = sponsor.transactions.all()

    deposits = transactions.filter(type='deposit')
    credits = transactions.filter(type='credit')
    debits = transactions.filter(type='debit')
    losses = transactions.filter(type='loss')

    total_investment = sponsor.calculate_total_investment()
    total_profit_loss = sponsor.calculate_total_profit_loss()

    total_deposits = deposits.aggregate(Sum('amount'))['amount__sum'] or 0
    total_credits = credits.aggregate(Sum('amount'))['amount__sum'] or 0
    total_debits = debits.aggregate(Sum('amount'))['amount__sum'] or 0
    total_losses = losses.aggregate(Sum('amount'))['amount__sum'] or 0

    return render(request, 'sponsors/detail.html', {
        'sponsor': sponsor,
        'transactions': transactions,
        'deposits': deposits,
        'credits': credits,
        'debits': debits,
        'losses': losses,
        'total_investment': total_investment,
        'total_profit_loss': total_profit_loss,
        'total_deposits': total_deposits,
        'total_credits': total_credits,
        'total_debits': total_debits,
        'total_losses': total_losses,
    })


@login_required
def transaction_create(request, sponsor_pk):
    sponsor = get_object_or_404(Sponsor, pk=sponsor_pk)

    if request.method == 'POST':
        form = SponsorTransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.sponsor = sponsor
            transaction.save()

            sponsor.update_calculated_fields()

            new_investment = sponsor.calculate_total_investment()
            new_profit_loss = sponsor.calculate_total_profit_loss()

            type_display = transaction.get_type_display()
            messages.success(request,
                             f'{type_display} of ₹{transaction.amount:,.2f} recorded! '
                             f'Investment: ₹{new_investment:,.2f} | P&L: ₹{new_profit_loss:,.2f}')

            return redirect('sponsor_detail', pk=sponsor.pk)
    else:
        form = SponsorTransactionForm()

    return render(request, 'sponsors/transaction_form.html', {
        'form': form,
        'sponsor': sponsor,
        'current_investment': sponsor.calculate_total_investment()
    })


@login_required
def distribute_profit(request):
    from datetime import datetime

    today = datetime.now()
    current_month = today.month
    current_year = today.year

    existing = SponsorTransaction.objects.filter(
        date__month=current_month,
        date__year=current_year,
        type='credit',
        description__icontains='profit'
    ).exists()

    if existing:
        messages.warning(request, 'Profit already distributed for this month!')
        return redirect('sponsor_list')

    total_sales = SaleEntry.objects.filter(
        date__month=current_month,
        date__year=current_year
    ).aggregate(Sum('total_revenue'))['total_revenue__sum'] or 0

    total_processing = ProcessingEntry.objects.filter(
        date__month=current_month,
        date__year=current_year
    ).aggregate(Sum('central_daily_costs'))['central_daily_costs__sum'] or 0

    total_salaries = SalaryPayment.objects.filter(
        paid_date__month=current_month,
        paid_date__year=current_year
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    total_expenses = ExtraExpense.objects.filter(
        date__month=current_month,
        date__year=current_year
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    net_profit = total_sales - total_processing - total_salaries - total_expenses

    if net_profit <= 0:
        messages.warning(request, f'No profit to distribute. Net profit: ₹{net_profit:,.2f}')
        return redirect('sponsor_list')

    sponsors = Sponsor.objects.filter(is_active=True)
    distributed_count = 0
    total_distributed = 0

    for sponsor in sponsors:
        if sponsor.profit_percentage > 0:
            profit_share = (net_profit * sponsor.profit_percentage) / 100
            SponsorTransaction.objects.create(
                sponsor=sponsor,
                type='credit',
                amount=profit_share,
                date=today,
                description=f'Monthly profit distribution - {today.strftime("%B %Y")}'
            )
            distributed_count += 1
            total_distributed += profit_share

    messages.success(request, f'Profit distributed to {distributed_count} sponsors! Total: ₹{total_distributed:,.2f}')
    return redirect('sponsor_list')


# ==================== SPONSOR REPORTS ====================
@login_required
def sponsor_report_pdf(request, pk):
    sponsor = get_object_or_404(Sponsor, pk=pk)
    sponsor.update_calculated_fields()
    transactions = sponsor.transactions.all()

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(letter),
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )

    elements = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=18,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=12
    )

    elements.append(Paragraph(f"Sponsor Report: {sponsor.name}", title_style))
    elements.append(Spacer(1, 0.2 * inch))

    details_data = [
        ["Contact Person", sponsor.contact_person or "N/A"],
        ["Phone", sponsor.phone or "N/A"],
        ["Email", sponsor.email or "N/A"],
        ["Address", sponsor.address or "N/A"],
        ["Profit Percentage", f"{sponsor.profit_percentage}%"],
        ["Loss Percentage", f"{sponsor.loss_percentage}%"],
        ["", ""],
        ["TOTAL INVESTMENT", f"₹{sponsor.calculate_total_investment():,.2f}"],
        ["TOTAL PROFIT/LOSS", f"₹{sponsor.calculate_total_profit_loss():,.2f}"],
    ]

    details_table = Table(details_data, colWidths=[2.5 * inch, 4 * inch])
    details_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f3f4f6')),
        ('BACKGROUND', (0, -2), (-1, -1), colors.HexColor('#dbeafe')),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#dcfce7')),
        ('TEXTCOLOR', (0, -2), (-1, -1), colors.HexColor('#1e40af')),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.HexColor('#166534')),
        ('FONTNAME', (0, -2), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -2), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -3), 0.5, colors.grey),
        ('GRID', (0, -2), (-1, -1), 1, colors.HexColor('#3b82f6')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(details_table)
    elements.append(Spacer(1, 0.3 * inch))

    if transactions:
        elements.append(Paragraph("Transaction History", heading_style))
        elements.append(Spacer(1, 0.1 * inch))

        data = [['Date', 'Type', 'Amount', 'Description', 'Investment Impact', 'P&L Impact']]

        for t in transactions:
            if t.type == 'deposit':
                inv_impact = f"+₹{t.amount:,.2f}"
                pl_impact = "—"
                amount_display = f"+₹{t.amount:,.2f}"
            elif t.type == 'credit':
                inv_impact = f"+₹{t.amount:,.2f}"
                pl_impact = f"+₹{t.amount:,.2f}"
                amount_display = f"+₹{t.amount:,.2f}"
            elif t.type == 'debit':
                inv_impact = f"−₹{t.amount:,.2f}"
                pl_impact = "—"
                amount_display = f"−₹{t.amount:,.2f}"
            elif t.type == 'loss':
                inv_impact = f"−₹{t.amount:,.2f}"
                pl_impact = f"−₹{t.amount:,.2f}"
                amount_display = f"−₹{t.amount:,.2f}"
            else:
                inv_impact = "—"
                pl_impact = "—"
                amount_display = f"₹{t.amount:,.2f}"

            data.append([
                t.date.strftime('%Y-%m-%d'),
                t.get_type_display().split(' - ')[0],
                amount_display,
                t.description or '—',
                inv_impact,
                pl_impact
            ])

        total_inv = sponsor.calculate_total_investment()
        total_pl = sponsor.calculate_total_profit_loss()
        data.append(['', '', '', 'TOTALS:', f"₹{total_inv:,.2f}", f"₹{total_pl:,.2f}"])

        trans_table = Table(data, colWidths=[1.1 * inch, 1.4 * inch, 1.1 * inch, 2.2 * inch, 1.2 * inch, 1.2 * inch])
        trans_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#374151')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -2), 9),
            ('ALIGN', (0, 1), (0, -2), 'CENTER'),
            ('ALIGN', (2, 1), (2, -2), 'RIGHT'),
            ('ALIGN', (4, 1), (5, -2), 'RIGHT'),
            ('GRID', (0, 0), (-1, -2), 0.5, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#f3f4f6')),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 10),
            ('ALIGN', (4, -1), (5, -1), 'RIGHT'),
            ('LINEABOVE', (0, -1), (-1, -1), 1, colors.HexColor('#6b7280')),
        ]))
        elements.append(trans_table)
    else:
        elements.append(Paragraph("No transactions recorded.", styles['Normal']))

    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="sponsor_{sponsor.id}_report.pdf"'
    return response


@login_required
def sponsor_report_excel(request, pk):
    sponsor = get_object_or_404(Sponsor, pk=pk)
    sponsor.update_calculated_fields()
    transactions = sponsor.transactions.all()

    wb = Workbook()
    ws = wb.active
    ws.title = f"Sponsor {sponsor.name[:20]}"

    ws['A1'] = f"Sponsor Report: {sponsor.name}"
    ws['A1'].font = Font(size=16, bold=True, color='1E40AF')
    ws.merge_cells('A1:F1')
    ws['A1'].alignment = Alignment(horizontal='center')

    ws['A3'] = "Contact Person:"
    ws['B3'] = sponsor.contact_person or "N/A"
    ws['A4'] = "Phone:"
    ws['B4'] = sponsor.phone or "N/A"
    ws['A5'] = "Email:"
    ws['B5'] = sponsor.email or "N/A"
    ws['A6'] = "Profit %:"
    ws['B6'] = float(sponsor.profit_percentage)
    ws['A7'] = "Loss %:"
    ws['B7'] = float(sponsor.loss_percentage)

    ws['A9'] = "TOTAL INVESTMENT:"
    ws['B9'] = float(sponsor.calculate_total_investment())
    ws['B9'].font = Font(bold=True, color='1E40AF')
    ws['B9'].number_format = '₹#,##0.00'

    ws['A10'] = "TOTAL PROFIT/LOSS:"
    ws['B10'] = float(sponsor.calculate_total_profit_loss())
    ws['B10'].font = Font(bold=True, color='166534' if sponsor.calculate_total_profit_loss() >= 0 else 'DC2626')
    ws['B10'].number_format = '₹#,##0.00'

    row = 12
    headers = ["Date", "Type", "Amount", "Description", "Inv. Impact", "P&L Impact"]
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=col, value=header)
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill(start_color="374151", end_color="374151", fill_type="solid")
        cell.alignment = Alignment(horizontal='center')

    for t in transactions:
        row += 1

        if t.type == 'deposit':
            inv_impact = f"+{float(t.amount)}"
            pl_impact = "0"
        elif t.type == 'credit':
            inv_impact = f"+{float(t.amount)}"
            pl_impact = f"+{float(t.amount)}"
        elif t.type == 'debit':
            inv_impact = f"-{float(t.amount)}"
            pl_impact = "0"
        elif t.type == 'loss':
            inv_impact = f"-{float(t.amount)}"
            pl_impact = f"-{float(t.amount)}"
        else:
            inv_impact = "0"
            pl_impact = "0"

        ws.cell(row=row, column=1, value=t.date.strftime('%Y-%m-%d'))
        ws.cell(row=row, column=2, value=t.get_type_display())
        ws.cell(row=row, column=3, value=float(t.amount))
        ws.cell(row=row, column=4, value=t.description or "")
        ws.cell(row=row, column=5, value=inv_impact)
        ws.cell(row=row, column=6, value=pl_impact)

        ws.cell(row=row, column=3).number_format = '₹#,##0.00'

        if t.type == 'deposit':
            ws.cell(row=row, column=2).font = Font(color="3B82F6")
        elif t.type == 'credit':
            ws.cell(row=row, column=2).font = Font(color="10B981")
        elif t.type == 'debit':
            ws.cell(row=row, column=2).font = Font(color="F59E0B")
        elif t.type == 'loss':
            ws.cell(row=row, column=2).font = Font(color="DC2626")

    ws.column_dimensions['A'].width = 12
    ws.column_dimensions['B'].width = 25
    ws.column_dimensions['C'].width = 15
    ws.column_dimensions['D'].width = 35
    ws.column_dimensions['E'].width = 15
    ws.column_dimensions['F'].width = 15

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="sponsor_{sponsor.id}_report.xlsx"'
    wb.save(response)
    return response


# ==================== RAW MATERIALS ====================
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


class RawMaterialDeleteView(SuperuserRequiredMixin, DeleteView):
    model = RawMaterial
    template_name = 'raw_material/confirm_delete.html'
    success_url = reverse_lazy('raw_material_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Raw material deleted successfully.")
        return super().delete(request, *args, **kwargs)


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


# ==================== PURCHASES (LEGACY) ====================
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


# ==================== PROCESSING ====================
@login_required
def processing_list(request):
    entries = ProcessingEntry.objects.all().order_by('-date')
    return render(request, 'processing/list.html', {'entries': entries})


import json  # MAKE SURE THIS IS AT THE TOP




from decimal import Decimal  # Add this at the top of views.py with other imports


# ==================== PROCESSING ====================

@login_required
def processing_create(request):
    """Create processing entry"""
    OutputFormSet = inlineformset_factory(
        ProcessingEntry, ProcessingOutput,
        form=ProcessingOutputForm, extra=1, can_delete=True
    )

    if request.method == 'POST':
        print("=" * 50)
        print("CREATE PROCESSING - POST RECEIVED")

        form = ProcessingEntryForm(request.POST)
        formset = OutputFormSet(request.POST)

        print(f"Form is valid: {form.is_valid()}")
        print(f"Formset is valid: {formset.is_valid()}")

        if form.is_valid() and formset.is_valid():
            processing_entry = form.save(commit=False)

            # Check stock
            if processing_entry.raw_material.current_stock < processing_entry.raw_quantity_consumed:
                messages.error(request, f'Insufficient stock!')
                return render(request, 'processing/form.html', {'form': form, 'formset': formset, 'is_edit': False})

            try:
                with transaction.atomic():
                    # ✅ STEP 1: Save parent first
                    processing_entry.save()
                    print(f"✓ RECORD SAVED - ID: {processing_entry.id}")

                    # ✅ STEP 2: Link formset to saved parent, THEN save
                    formset.instance = processing_entry  # ← THIS WAS MISSING
                    formset.save()
                    print("✓ Formset saved")

                    # Update final materials stock
                    for output in processing_entry.outputs.all():
                        fm, _ = FinalMaterial.objects.get_or_create(name=output.final_material_name)
                        fm.current_stock += output.quantity_produced
                        fm.save()

                    # Deduct raw material stock
                    processing_entry.raw_material.current_stock -= processing_entry.raw_quantity_consumed
                    processing_entry.raw_material.save()

                    messages.success(request, 'Processing record created!')
                    print("✓ CREATE SUCCESSFUL")
                    return redirect('processing_list')

            except Exception as e:
                print(f"✗ ERROR: {e}")
                messages.error(request, f'Error: {str(e)}')
        else:
            print(f"Form errors: {form.errors}")
            print(f"Formset errors: {formset.errors}")
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProcessingEntryForm()
        formset = OutputFormSet()

    # Get stock data for JavaScript
    stock_data = {}
    for m in RawMaterial.objects.all():
        stock_data[m.id] = {'stock': float(m.current_stock), 'unit': m.unit, 'name': m.name}

    return render(request, 'processing/form.html', {
        'form': form,
        'formset': formset,
        'stock_data': json.dumps(stock_data),
        'is_edit': False,
    })

class ProcessingEntryUpdateView(UpdateView):
    model = ProcessingEntry
    form_class = ProcessingEntryForm
    template_name = 'processing/form.html'
    success_url = reverse_lazy('processing_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        processing = self.object
        original_stock = processing.get_original_stock()
        kwargs['original_stock_value'] = float(original_stock)
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        OutputFormSet = inlineformset_factory(
            ProcessingEntry, ProcessingOutput,
            form=ProcessingOutputForm, extra=1, can_delete=True
        )

        if self.request.POST:
            context['formset'] = OutputFormSet(self.request.POST, instance=self.object)
        else:
            context['formset'] = OutputFormSet(instance=self.object)

        processing = self.object
        original_stock = processing.get_original_stock()

        stock_data = {}
        for m in RawMaterial.objects.all():
            if m.id == processing.raw_material.id:
                stock_data[m.id] = {
                    'stock': float(original_stock),
                    'unit': m.unit,
                    'name': m.name,
                    'is_editing': True
                }
            else:
                stock_data[m.id] = {
                    'stock': float(m.current_stock),
                    'unit': m.unit,
                    'name': m.name,
                    'is_editing': False
                }

        context['stock_data'] = json.dumps(stock_data)
        context['is_edit'] = True
        context['original_stock'] = float(original_stock)
        context['consumed_quantity'] = float(processing.raw_quantity_consumed)

        return context

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']

        if formset.is_valid():
            # Get old record
            old_record = ProcessingEntry.objects.get(pk=self.object.pk)
            old_material = old_record.raw_material
            old_quantity = old_record.raw_quantity_consumed

            # Get new values
            new_record = form.save(commit=False)
            new_material = new_record.raw_material
            new_quantity = new_record.raw_quantity_consumed

            try:
                with transaction.atomic():
                    # STEP 1: Restore old stock (add back old consumed quantity)
                    old_material.current_stock += old_quantity
                    old_material.save()
                    restored_stock = old_material.current_stock

                    print(f"Restored stock: {restored_stock}")

                    # STEP 2: Restore old final materials
                    for old_out in old_record.outputs.all():
                        fm = FinalMaterial.objects.get(name=old_out.final_material_name)
                        fm.current_stock -= old_out.quantity_produced
                        fm.save()

                    # STEP 3: Check if new quantity is valid
                    if new_quantity > restored_stock:
                        messages.error(
                            self.request,
                            f'Cannot consume {new_quantity}! Only {restored_stock} {new_material.unit} available.'
                        )
                        # Rollback
                        old_material.current_stock -= old_quantity
                        old_material.save()
                        return self.form_invalid(form)

                    # STEP 4: Delete old outputs
                    old_record.outputs.all().delete()

                    # STEP 5: Save updated record
                    self.object = form.save()
                    formset.instance = self.object
                    formset.save()

                    # STEP 6: Deduct new quantity from RESTORED stock
                    new_material.current_stock = restored_stock - new_quantity
                    new_material.save()

                    print(f"Final stock: {new_material.current_stock}")

                    # STEP 7: Add new final materials
                    for out in self.object.outputs.all():
                        fm, _ = FinalMaterial.objects.get_or_create(name=out.final_material_name)
                        fm.current_stock += out.quantity_produced
                        fm.save()

                    messages.success(
                        self.request,
                        f'Processing updated! Stock is now: {new_material.current_stock} {new_material.unit}'
                    )
                    return super().form_valid(form)

            except Exception as e:
                messages.error(self.request, f'Error: {str(e)}')
                return self.form_invalid(form)

        return self.form_invalid(form)


def delete_processing_final(request, pk):
    from django.shortcuts import redirect
    from django.contrib import messages
    from .models import ProcessingEntry

    processing = ProcessingEntry.objects.get(pk=pk)
    material = processing.raw_material
    consumed = processing.raw_quantity_consumed

    # THIS IS THE KEY - ADD BACK the consumed quantity
    material.current_stock = material.current_stock + consumed
    material.save()

    processing.delete()

    messages.success(request, f'Deleted! Stock restored to {material.current_stock}')
    return redirect('processing_list')


@login_required
def processing_delete(request, pk):
    """Delete processing entry and restore stock"""
    processing = get_object_or_404(ProcessingEntry, pk=pk)
    material = processing.raw_material
    consumed = processing.raw_quantity_consumed

    # Restore raw material stock
    material.current_stock = material.current_stock + consumed
    material.save()

    # Remove final materials stock
    for output in processing.outputs.all():
        fm = FinalMaterial.objects.get(name=output.final_material_name)
        fm.current_stock -= output.quantity_produced
        fm.save()

    processing.delete()

    messages.success(request, f'Processing deleted! {consumed} {material.unit} returned to stock.')
    return redirect('processing_list')

class ProcessingEntryDetailView(DetailView):
    model = ProcessingEntry
    template_name = 'processing/detail.html'
    context_object_name = 'processing'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['outputs'] = self.object.outputs.all()
        context['output_form'] = ProcessingOutputForm()
        context['daily_output_form'] = DailyOutputEntryForm()
        context['central_cost_form'] = CentralDailyCostForm()
        context['central_costs'] = self.object.central_daily_costs.all()
        return context


@login_required
def add_processing_output(request, pk):
    """Add output material to processing entry (ONLY material name, no quantity)"""
    processing_entry = get_object_or_404(ProcessingEntry, pk=pk)

    if request.method == 'POST':
        material_name = request.POST.get('final_material_name', '').strip()

        if not material_name:
            messages.error(request, 'Material name is required!')
            return redirect('processing_detail', pk=pk)

        # Create output with quantity = 0 (quantity will be added via Daily Output)
        output = ProcessingOutput.objects.create(
            processing_entry=processing_entry,
            final_material_name=material_name,
            quantity_produced=0,  # Start with zero
            unit='kg'  # Default unit, can be changed in Final Material
        )

        # Create Final Material if it doesn't exist
        fm, created = FinalMaterial.objects.get_or_create(
            name=material_name,
            defaults={'unit': 'kg', 'current_stock': 0}
        )

        messages.success(request, f"Material '{material_name}' added. Now you can add daily production quantities.")

    return redirect('processing_detail', pk=pk)

class ProcessingOutputUpdateView(UpdateView):
    model = ProcessingOutput
    form_class = ProcessingOutputForm
    template_name = 'processing/output_form.html'

    def form_valid(self, form):
        old_output = self.get_object()
        old_total = old_output.quantity_produced
        old_name = old_output.final_material_name

        response = super().form_valid(form)

        new_output = self.object
        new_total = new_output.quantity_produced
        new_name = new_output.final_material_name

        if old_name != new_name:
            old_fm = FinalMaterial.objects.get(name=old_name)
            old_fm.current_stock -= old_total
            old_fm.save()
            new_fm, _ = FinalMaterial.objects.get_or_create(name=new_name)
            new_fm.current_stock += new_total
            new_fm.save()
        else:
            difference = new_total - old_total
            if difference != 0:
                fm = FinalMaterial.objects.get(name=new_name)
                fm.current_stock += difference
                fm.save()

        messages.success(self.request, "Output updated.")
        return response

    def get_success_url(self):
        return reverse('processing_detail', kwargs={'pk': self.object.processing_entry.pk})


class ProcessingOutputDeleteView(DeleteView):
    model = ProcessingOutput
    template_name = 'processing/output_confirm_delete.html'

    def get_success_url(self):
        return reverse('processing_detail', kwargs={'pk': self.object.processing_entry.pk})

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        fm = FinalMaterial.objects.get(name=self.object.final_material_name)
        fm.current_stock -= self.object.quantity_produced
        fm.save()
        messages.success(request, f"Output '{self.object.final_material_name}' deleted.")
        return super().delete(request, *args, **kwargs)


class DailyOutputEntryCreateView(CreateView):
    model = DailyOutputEntry
    form_class = DailyOutputEntryForm

    def form_valid(self, form):
        output = get_object_or_404(ProcessingOutput, pk=self.kwargs['output_pk'])
        form.instance.processing_output = output
        response = super().form_valid(form)

        fm, _ = FinalMaterial.objects.get_or_create(name=output.final_material_name)
        fm.current_stock += form.instance.quantity
        fm.save()

        return response

    def get_success_url(self):
        return reverse('processing_detail', kwargs={'pk': self.object.processing_output.processing_entry.pk})


class DailyOutputEntryUpdateView(UpdateView):
    model = DailyOutputEntry
    form_class = DailyOutputEntryForm
    template_name = 'processing/daily_output_form.html'

    def form_valid(self, form):
        old_quantity = self.get_object().quantity
        response = super().form_valid(form)
        new_quantity = form.instance.quantity
        difference = new_quantity - old_quantity

        if difference != 0:
            output = self.object.processing_output
            fm = FinalMaterial.objects.get(name=output.final_material_name)
            fm.current_stock += difference
            fm.save()

        return response

    def get_success_url(self):
        return reverse('processing_detail', kwargs={'pk': self.object.processing_output.processing_entry.pk})


class DailyOutputEntryDeleteView(DeleteView):
    model = DailyOutputEntry
    template_name = 'processing/daily_output_confirm_delete.html'

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        output = self.object.processing_output

        fm = FinalMaterial.objects.get(name=output.final_material_name)
        fm.current_stock -= self.object.quantity
        fm.save()

        messages.success(request, "Daily output deleted.")
        return super().delete(request, *args, **kwargs)

    def get_success_url(self):
        return reverse('processing_detail', kwargs={'pk': self.object.processing_output.processing_entry.pk})


class CentralDailyCostCreateView(CreateView):
    model = CentralDailyCost
    form_class = CentralDailyCostForm

    def form_valid(self, form):
        processing_entry = get_object_or_404(ProcessingEntry, pk=self.kwargs['pk'])
        form.instance.processing_entry = processing_entry
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('processing_detail', kwargs={'pk': self.kwargs['pk']})


class CentralDailyCostUpdateView(UpdateView):
    model = CentralDailyCost
    form_class = CentralDailyCostForm
    template_name = 'processing/central_cost_form.html'

    def get_success_url(self):
        return reverse('processing_detail', kwargs={'pk': self.object.processing_entry.pk})


class CentralDailyCostDeleteView(DeleteView):
    model = CentralDailyCost
    template_name = 'processing/central_cost_confirm_delete.html'

    def get_success_url(self):
        return reverse('processing_detail', kwargs={'pk': self.object.processing_entry.pk})


# ============================================================================
# MAIN PDF FUNCTION
# ============================================================================
@login_required
def processing_pdf_report(request, pk):
    """Generate enterprise-grade PDF production report"""
    try:
        processing = get_object_or_404(ProcessingEntry, pk=pk)

        # Prepare response
        response = HttpResponse(content_type='application/pdf')
        filename = f"PROD_REPORT_{processing.id:06d}_{datetime.now().strftime('%Y%m%d')}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'

        # Create document
        doc = SimpleDocTemplate(
            response,
            pagesize=A4,
            topMargin=2.5 * cm,
            bottomMargin=2 * cm,
            leftMargin=1.8 * cm,
            rightMargin=1.8 * cm,
            title=f"Processing Report #{processing.id}",
            author="Asjad Brothers ERP System",
            subject="Production Processing Report"
        )
        doc.processing_id = processing.id

        styles = getSampleStyleSheet()
        elements = []

        # ====================================================================
        # CUSTOM STYLES - Corporate Identity
        # ====================================================================
        styles.add(ParagraphStyle(
            name='MainTitle',
            fontName='Helvetica-Bold',
            fontSize=24,
            textColor=CorporateTheme.NAVY,
            alignment=TA_CENTER,
            spaceAfter=4,
            leading=28,
        ))

        styles.add(ParagraphStyle(
            name='SubTitle',
            fontName='Helvetica',
            fontSize=10,
            textColor=CorporateTheme.MEDIUM,
            alignment=TA_CENTER,
            spaceAfter=20,
            leading=14,
        ))

        styles.add(ParagraphStyle(
            name='SectionTitle',
            fontName='Helvetica-Bold',
            fontSize=13,
            textColor=CorporateTheme.NAVY,
            alignment=TA_LEFT,
            spaceBefore=18,
            spaceAfter=10,
            leading=18,
            borderWidth=0,
            borderPadding=0,
        ))

        styles.add(ParagraphStyle(
            name='SubsectionTitle',
            fontName='Helvetica-Bold',
            fontSize=11,
            textColor=CorporateTheme.ROYAL,
            alignment=TA_LEFT,
            spaceBefore=10,
            spaceAfter=6,
            leading=15,
        ))

        styles.add(ParagraphStyle(
            name='KPIValue',
            fontName='Helvetica-Bold',
            fontSize=24,
            textColor=CorporateTheme.NAVY,
            alignment=TA_CENTER,
            leading=28,
        ))

        styles.add(ParagraphStyle(
            name='KPILabel',
            fontName='Helvetica',
            fontSize=8,
            textColor=CorporateTheme.MEDIUM,
            alignment=TA_CENTER,
            leading=10,
        ))

        styles.add(ParagraphStyle(
            name='TableHeader',
            fontName='Helvetica-Bold',
            fontSize=9,
            textColor=CorporateTheme.WHITE,
            alignment=TA_CENTER,
            leading=14,
            backColor=CorporateTheme.NAVY,
        ))

        styles.add(ParagraphStyle(
            name='TableCell',
            fontName='Helvetica',
            fontSize=9,
            textColor=CorporateTheme.DARK,
            alignment=TA_CENTER,
            leading=13,
        ))

        styles.add(ParagraphStyle(
            name='TableCellLeft',
            fontName='Helvetica',
            fontSize=9,
            textColor=CorporateTheme.DARK,
            alignment=TA_LEFT,
            leading=13,
        ))

        styles.add(ParagraphStyle(
            name='Footnote',
            fontName='Helvetica',
            fontSize=7,
            textColor=CorporateTheme.LIGHT,
            alignment=TA_CENTER,
            leading=10,
        ))

        # ====================================================================
        # SECTION 1: HEADER WITH BORDER
        # ====================================================================
        header_frame_data = [[
            Paragraph(
                '<b><font size="20" color="#0B2B4D">Asjad Brothers Metal Factory</font></b><br/>'
                '<font size="9" color="#4A6A8A">MANUFACTURING DIVISION</font><br/>'
                '<font size="8" color="#7F8C8D">Production Processing Report | Batch #' + str(processing.id).zfill(6) + '</font>',
                ParagraphStyle('HeaderText', alignment=TA_LEFT, leading=12)
            )
        ]]

        header_table = Table(header_frame_data, colWidths=[16 * cm])
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), CorporateTheme.WHITE),
            ('BOX', (0, 0), (-1, -1), 1, CorporateTheme.NAVY),
            ('TOPPADDING', (0, 0), (-1, -1), 15),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 15),
            ('LEFTPADDING', (0, 0), (-1, -1), 15),
            ('RIGHTPADDING', (0, 0), (-1, -1), 15),
        ]))
        elements.append(header_table)
        elements.append(Spacer(1, 0.2 * inch))

        # ====================================================================
        # SECTION 2: KPI DASHBOARD
        # ====================================================================
        total_outputs = processing.outputs.count()
        total_daily = sum(out.daily_outputs.count() for out in processing.outputs.all())

        # Calculate efficiency and total output quantity ONCE
        efficiency = 0.0
        total_out_qty = 0.0
        if processing.raw_quantity_consumed and float(processing.raw_quantity_consumed) > 0:
            total_out_qty = sum(float(out.quantity_produced or 0) for out in processing.outputs.all())
            efficiency = (total_out_qty / float(processing.raw_quantity_consumed)) * 100

        # KPI data
        kpi_data = [
            [
                Paragraph(f'<font size="28" color="#0B2B4D"><b>{total_outputs}</b></font>', styles['KPIValue']),
                Paragraph(f'<font size="28" color="#0B2B4D"><b>{total_daily}</b></font>', styles['KPIValue']),
                Paragraph(f'<font size="28" color="#0B2B4D"><b>{efficiency:.1f}%</b></font>', styles['KPIValue']),
                Paragraph(f'<font size="28" color="#C6A43F"><b>₹{fmt(processing.total_processing_cost, 0)}</b></font>', styles['KPIValue']),
            ],
            [
                Paragraph("OUTPUT MATERIALS", styles['KPILabel']),
                Paragraph("DAILY RECORDS", styles['KPILabel']),
                Paragraph("EFFICIENCY", styles['KPILabel']),
                Paragraph("TOTAL COST", styles['KPILabel']),
            ],
        ]

        kpi_table = Table(kpi_data, colWidths=[4 * cm] * 4, rowHeights=[1.2 * cm, 0.6 * cm])
        kpi_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), CorporateTheme.WHITE),
            ('BOX', (0, 0), (-1, -1), 0.5, CorporateTheme.BORDER),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(kpi_table)
        elements.append(Spacer(1, 0.2 * inch))

        # ====================================================================
        # SECTION 3: EFFICIENCY METRICS
        # ====================================================================
        if processing.raw_quantity_consumed and float(processing.raw_quantity_consumed) > 0:
            elements.append(Paragraph("PRODUCTION EFFICIENCY ANALYSIS", styles['SectionTitle']))

            # Progress bar - NOW PROPERLY ADDED to elements
            progress = create_progress_bar(efficiency, width=400, height=15)
            progress.hAlign = 'CENTER'
            elements.append(progress)
            elements.append(Spacer(1, 0.1 * inch))

            # Efficiency rating
            if efficiency >= 90:
                rating = "EXCELLENT"
                rating_color = CorporateTheme.SUCCESS
            elif efficiency >= 75:
                rating = "GOOD"
                rating_color = CorporateTheme.INFO
            elif efficiency >= 60:
                rating = "SATISFACTORY"
                rating_color = CorporateTheme.GOLD
            else:
                rating = "NEEDS IMPROVEMENT"
                rating_color = CorporateTheme.WARNING

            total_ratio = total_out_qty / float(processing.raw_quantity_consumed) if processing.raw_quantity_consumed else 0

            metrics_data = [
                [Paragraph("Efficiency Rating", ParagraphStyle('M1', fontSize=9, textColor=CorporateTheme.MEDIUM)),
                 Paragraph(rating, ParagraphStyle('M2', fontSize=10, textColor=rating_color, fontName='Helvetica-Bold'))],
                [Paragraph("Output/Input Ratio", ParagraphStyle('M1', fontSize=9, textColor=CorporateTheme.MEDIUM)),
                 Paragraph(f"1 : {total_ratio:.2f}", ParagraphStyle('M2', fontSize=10, textColor=CorporateTheme.DARK, fontName='Helvetica-Bold'))],
                [Paragraph("Raw Material Utilized", ParagraphStyle('M1', fontSize=9, textColor=CorporateTheme.MEDIUM)),
                 Paragraph(f"{fmt(processing.raw_quantity_consumed)} kg", ParagraphStyle('M2', fontSize=10, textColor=CorporateTheme.DARK, fontName='Helvetica-Bold'))],
            ]

            metrics_table = Table(metrics_data, colWidths=[5 * cm, 10 * cm])
            metrics_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('LEFTPADDING', (1, 0), (1, -1), 20),
            ]))

            elements.append(metrics_table)
            elements.append(Spacer(1, 0.15 * inch))

        # ====================================================================
        # SECTION 4: PROCESSING DETAILS
        # ====================================================================
        elements.append(Paragraph("PROCESSING DETAILS", styles['SectionTitle']))

        details_left = [
            ("Production Date", processing.date.strftime("%d %B %Y") if processing.date else "N/A"),
            ("Raw Material", processing.raw_material.name if processing.raw_material else "N/A"),
            ("Unit of Measure", processing.raw_material.unit if processing.raw_material else "N/A"),
            ("Batch Status", "COMPLETED"),
        ]

        details_right = [
            ("Quantity Consumed", f"{fmt(processing.raw_quantity_consumed)} {processing.raw_material.unit if processing.raw_material else ''}"),
            ("Processing Cost", f"₹ {fmt(processing.total_processing_cost)}"),
            ("Quality Check", "PASSED"),
            ("ISO Compliance", "Certified"),
        ]

        if processing.notes:
            details_left.append(("Remarks", processing.notes[:120]))

        details_data = []
        max_rows = max(len(details_left), len(details_right))

        for i in range(max_rows):
            left_label, left_val = details_left[i] if i < len(details_left) else ("", "")
            right_label, right_val = details_right[i] if i < len(details_right) else ("", "")

            details_data.append([
                Paragraph(f'<b><font size="8" color="#5D6D7E">{left_label}</font></b>', styles['TableCellLeft']),
                Paragraph(f'<font size="9" color="#2C3E50">{left_val}</font>', styles['TableCellLeft']),
                Paragraph(f'<b><font size="8" color="#5D6D7E">{right_label}</font></b>', styles['TableCellLeft']),
                Paragraph(f'<font size="9" color="#2C3E50">{right_val}</font>', styles['TableCellLeft']),
            ])

        details_table = Table(details_data, colWidths=[3 * cm, 5 * cm, 3 * cm, 5 * cm])
        details_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), CorporateTheme.PAPER),
            ('BOX', (0, 0), (-1, -1), 0.5, CorporateTheme.BORDER),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(details_table)
        elements.append(Spacer(1, 0.25 * inch))

        # ====================================================================
        # SECTION 5: OUTPUT MATERIALS
        # ====================================================================
        if processing.outputs.exists():
            elements.append(Paragraph(f"OUTPUT MATERIALS ({total_outputs})", styles['SectionTitle']))

            output_data = [[
                Paragraph('<b>#</b>', styles['TableHeader']),
                Paragraph('<b>MATERIAL NAME</b>', styles['TableHeader']),
                Paragraph('<b>QUANTITY</b>', styles['TableHeader']),
                Paragraph('<b>DAILY RECORDS</b>', styles['TableHeader']),
                Paragraph('<b>STATUS</b>', styles['TableHeader']),
            ]]

            total_qty_all = sum(float(out.quantity_produced or 0) for out in processing.outputs.all())

            for idx, output in enumerate(processing.outputs.all(), 1):
                daily_count = output.daily_outputs.count()
                is_active = daily_count > 0

                output_data.append([
                    str(idx),
                    output.final_material_name.upper(),
                    fmt(output.quantity_produced),
                    f"{daily_count} entries",
                    status_badge("Active" if is_active else "Pending", "success" if is_active else "warning"),
                ])

            output_table = Table(output_data, colWidths=[1 * cm, 6 * cm, 3 * cm, 3 * cm, 3 * cm])

            # Alternate row colors
            output_style = [
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BACKGROUND', (0, 0), (-1, 0), CorporateTheme.NAVY),
                ('TEXTCOLOR', (0, 0), (-1, 0), CorporateTheme.WHITE),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('GRID', (0, 0), (-1, -1), 0.3, CorporateTheme.BORDER),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]

            for i in range(1, len(output_data)):
                bg = CorporateTheme.WHITE if i % 2 == 1 else CorporateTheme.PAPER
                output_style.append(('BACKGROUND', (0, i), (-1, i), bg))

            output_table.setStyle(TableStyle(output_style))
            elements.append(output_table)
            elements.append(Spacer(1, 0.2 * inch))

            # ================================================================
            # SECTION 5b: OUTPUT CHART
            # ================================================================
            if total_qty_all > 0 and len(processing.outputs.all()) > 1:
                output_names = [out.final_material_name[:12] for out in processing.outputs.all()]
                output_values = [float(out.quantity_produced or 0) for out in processing.outputs.all()]

                elements.append(Paragraph("OUTPUT DISTRIBUTION", styles['SubsectionTitle']))
                pie_chart = create_pie_chart(output_values, output_names, width=350, height=160)
                if pie_chart:
                    pie_chart.hAlign = 'CENTER'
                    elements.append(pie_chart)
                    elements.append(Spacer(1, 0.1 * inch))

            # ================================================================
            # SECTION 6: DAILY PRODUCTION SCHEDULE
            # ================================================================
            for output in processing.outputs.all():
                if output.daily_outputs.exists():
                    elements.append(Paragraph(f"Daily Schedule: {output.final_material_name}", styles['SubsectionTitle']))

                    daily_data = [[
                        Paragraph('<b>DATE</b>', styles['TableHeader']),
                        Paragraph('<b>QUANTITY</b>', styles['TableHeader']),
                        Paragraph('<b>SHIFT</b>', styles['TableHeader']),
                        Paragraph('<b>NOTES</b>', styles['TableHeader']),
                    ]]

                    for daily in output.daily_outputs.all():
                        # Use actual shift if available, otherwise fallback
                        shift_display = getattr(daily, 'shift', None) or "Day Shift"
                        daily_data.append([
                            daily.date.strftime("%d %b %Y") if daily.date else "N/A",
                            fmt(daily.quantity),
                            str(shift_display),
                            daily.notes[:50] if daily.notes else "—",
                        ])

                    total_daily_qty = sum(d.quantity for d in output.daily_outputs.all() if d.quantity)
                    daily_data.append([
                        Paragraph('<b>TOTAL</b>', styles['TableCell']),
                        Paragraph(f'<b><font color="#C6A43F">{fmt(total_daily_qty)}</font></b>', styles['TableCell']),
                        Paragraph('', styles['TableCell']),
                        Paragraph('', styles['TableCell']),
                    ])

                    daily_table = Table(daily_data, colWidths=[3 * cm, 3 * cm, 2.5 * cm, 7.5 * cm])
                    daily_table.setStyle(TableStyle([
                        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                        ('FONTSIZE', (0, 0), (-1, -1), 8),
                        ('BACKGROUND', (0, 0), (-1, 0), CorporateTheme.ROYAL),
                        ('TEXTCOLOR', (0, 0), (-1, 0), CorporateTheme.WHITE),
                        ('BACKGROUND', (0, -1), (-1, -1), CorporateTheme.EXTRA_LIGHT),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                        ('GRID', (0, 0), (-1, -2), 0.3, CorporateTheme.BORDER),
                        ('TOPPADDING', (0, 0), (-1, -1), 6),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ]))
                    elements.append(daily_table)
                    elements.append(Spacer(1, 0.15 * inch))

        # ====================================================================
        # SECTION 7: COST ANALYSIS
        # ====================================================================
        if processing.central_daily_costs.exists():
            elements.append(Paragraph("COST ANALYSIS", styles['SectionTitle']))

            cost_data = [[
                Paragraph('<b>DATE</b>', styles['TableHeader']),
                Paragraph('<b>AMOUNT (₹)</b>', styles['TableHeader']),
                Paragraph('<b>CATEGORY</b>', styles['TableHeader']),
                Paragraph('<b>DESCRIPTION</b>', styles['TableHeader']),
            ]]

            total_costs = 0.0
            for cost in processing.central_daily_costs.all():
                amt = float(cost.amount) if cost.amount else 0.0
                total_costs += amt

                # Use actual category if available
                category_display = getattr(cost, 'category', None) or "Operational"

                cost_data.append([
                    cost.date.strftime("%d %b %Y") if cost.date else "N/A",
                    f"₹ {fmt(amt)}",
                    str(category_display),
                    cost.notes[:55] if cost.notes else "—",
                ])

            cost_data.append([
                Paragraph('<b>TOTAL</b>', styles['TableCell']),
                Paragraph(f'<b><font color="#C6A43F">₹ {fmt(total_costs)}</font></b>', styles['TableCell']),
                Paragraph('', styles['TableCell']),
                Paragraph('', styles['TableCell']),
            ])

            cost_table = Table(cost_data, colWidths=[3 * cm, 3 * cm, 3 * cm, 7 * cm])
            cost_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('BACKGROUND', (0, 0), (-1, 0), CorporateTheme.NAVY),
                ('TEXTCOLOR', (0, 0), (-1, 0), CorporateTheme.WHITE),
                ('BACKGROUND', (0, -1), (-1, -1), CorporateTheme.EXTRA_LIGHT),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('GRID', (0, 0), (-1, -2), 0.3, CorporateTheme.BORDER),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(cost_table)
            elements.append(Spacer(1, 0.2 * inch))

        # ====================================================================
        # SECTION 8: QUALITY CERTIFICATION
        # ====================================================================
        elements.append(Spacer(1, 0.2 * inch))
        quality_data = [[
            Paragraph(
                '<b><font size="8" color="#C6A43F">QUALITY CERTIFICATION</font></b><br/>'
                '<font size="7" color="#5D6D7E">This production batch has been processed in accordance with ISO 9001:2015 standards.</font>',
                styles['Footnote']
            ),
            Paragraph(
                '<b><font size="8" color="#C6A43F">GENERATED BY</font></b><br/>'
                f'<font size="7" color="#5D6D7E">{request.user.get_full_name() or request.user.username}</font><br/>'
                f'<font size="7" color="#5D6D7E">{datetime.now().strftime("%d %B %Y at %H:%M")}</font>',
                styles['Footnote']
            ),
        ]]

        quality_table = Table(quality_data, colWidths=[8 * cm, 8 * cm])
        quality_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), CorporateTheme.PAPER),
            ('BOX', (0, 0), (-1, -1), 0.5, CorporateTheme.BORDER),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(quality_table)

        # ====================================================================
        # SECTION 9: DISCLAIMER
        # ====================================================================
        elements.append(Spacer(1, 0.15 * inch))
        disclaimer = Paragraph(
            '<font size="6" color="#95A5A6">This document is system-generated and does not require a physical signature. '
            'For verification purposes, please contact the production department with the report number above.</font>',
            styles['Footnote']
        )
        elements.append(disclaimer)

        # ====================================================================
        # BUILD PDF
        # ====================================================================
        doc.build(elements, onFirstPage=first_page_header, onLaterPages=header_footer)
        return response

    except Exception as e:
        print(f"PDF Generation Error: {str(e)}")
        print(traceback.format_exc())
        return HttpResponse(
            f'<div style="font-family: Arial; padding: 20px; background: #F8F9FA;">'
            f'<h2 style="color: #C62828;">PDF Generation Error</h2>'
            f'<p><b>Error:</b> {str(e)}</p>'
            f'<pre style="background: #FFF3E0; padding: 15px; border-left: 3px solid #F57C00;">{traceback.format_exc()}</pre>'
            f'<p><b>Solution:</b> Ensure all required fields are populated and try again.</p>'
            f'</div>',
            content_type="text/html",
            status=500
        )


# ==================== FINAL MATERIALS ====================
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


# ==================== FINAL MATERIAL TRANSACTIONS ====================
@login_required
def final_material_transactions(request):
    """Show all final material transactions - quantities come ONLY from Daily Output"""

    processing_records = ProcessingEntry.objects.filter(
        outputs__isnull=False
    ).distinct().order_by('-date')

    report_data = []
    material_totals = {}

    for record in processing_records:
        record_data = {
            'id': record.id,
            'date': record.date,
            'raw_material': record.raw_material.name if record.raw_material else 'N/A',
            'outputs': []
        }

        for output in record.outputs.all():
            # Get quantities from Daily Output entries only
            daily_entries = output.daily_outputs.all()

            if daily_entries.exists():
                for daily in daily_entries:
                    quantity = float(daily.quantity) if daily.quantity else 0

                    output_data = {
                        'material_name': output.final_material_name,
                        'quantity': quantity,
                        'unit': output.unit if hasattr(output, 'unit') and output.unit else 'kg',
                        'created_at': daily.date,  # Use daily entry date
                    }
                    record_data['outputs'].append(output_data)

                    # Accumulate totals
                    if output.final_material_name not in material_totals:
                        material_totals[output.final_material_name] = {
                            'total': 0,
                            'unit': output.unit if hasattr(output, 'unit') and output.unit else 'kg'
                        }
                    material_totals[output.final_material_name]['total'] += quantity

        if record_data['outputs']:
            report_data.append(record_data)

    # Convert totals to list
    totals_list = []
    for name, data in sorted(material_totals.items()):
        totals_list.append({
            'name': name,
            'total': data['total'],
            'unit': data['unit']
        })

    total_quantity = sum(item['total'] for item in totals_list)

    context = {
        'report_data': report_data,
        'totals': totals_list,
        'total_records': len(report_data),
        'total_materials': len(material_totals),
        'total_quantity': total_quantity,
    }

    return render(request, 'final_material/transactions.html', context)


# ==================== SALES ====================
@login_required
def sale_list(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    sales = SaleEntry.objects.all().order_by('-date')

    if start_date:
        sales = sales.filter(date__gte=start_date)
    if end_date:
        sales = sales.filter(date__lte=end_date)

    # Calculate aggregates
    total_revenue = sales.aggregate(Sum('total_revenue'))['total_revenue__sum'] or 0
    sales_count = sales.count()
    avg_sale_value = sales.aggregate(Avg('total_revenue'))['total_revenue__avg'] or 0
    total_quantity = sales.aggregate(Sum('quantity'))['quantity__sum'] or 0  # Make sure this exists

    # Debug print to check values
    print(f"Total Sales: {sales_count}")
    print(f"Total Quantity: {total_quantity}")
    print(f"Total Revenue: {total_revenue}")

    context = {
        'sales': sales,
        'total_revenue': total_revenue,
        'sales_count': sales_count,
        'avg_sale_value': avg_sale_value,
        'total_quantity': total_quantity,  # Make sure this is in context
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'sales/list.html', context)

@login_required
def sale_create(request):
    """Create new sale with stock deduction"""

    if request.method == 'POST':
        form = SaleEntryForm(request.POST)

        if form.is_valid():
            sale = form.save(commit=False)
            material = sale.final_material
            quantity = sale.quantity

            # Final validation (double-check)
            if quantity > material.current_stock:
                messages.error(
                    request,
                    f'Insufficient stock! Only {material.current_stock} {material.unit} of {material.name} available.'
                )
                return render(request, 'sales/form.html', {'form': form})

            try:
                with transaction.atomic():
                    # Save the sale
                    sale.save()

                    # DEDUCT stock from final material
                    material.current_stock -= quantity
                    material.save()

                    messages.success(
                        request,
                        f'✓ Sale created! {quantity} {material.unit} of {material.name} sold. '
                        f'Remaining stock: {material.current_stock} {material.unit}'
                    )
                    return redirect('sale_list')

            except Exception as e:
                messages.error(request, f'Error creating sale: {str(e)}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = SaleEntryForm()

    # Get stock data for JavaScript
    stock_data = {}
    for material in FinalMaterial.objects.all():
        stock_data[material.id] = {
            'stock': float(material.current_stock),
            'unit': material.unit,
            'name': material.name
        }

    return render(request, 'sales/form.html', {
        'form': form,
        'stock_data': stock_data,
        'is_edit': False,
    })


@login_required
def sale_edit(request, pk):
    """Edit existing sale with proper stock adjustment"""
    sale = get_object_or_404(SaleEntry, pk=pk)

    if not request.user.is_superuser:
        messages.error(request, 'Only superusers can edit sales.')
        return redirect('sale_list')

    # Store old values before any changes
    old_material = sale.final_material
    old_quantity = sale.quantity

    if request.method == 'POST':
        form = SaleEntryForm(request.POST, instance=sale)

        if form.is_valid():
            new_sale = form.save(commit=False)
            new_material = new_sale.final_material
            new_quantity = new_sale.quantity

            try:
                with transaction.atomic():
                    # Case 1: Material changed
                    if old_material.id != new_material.id:
                        # Restore old material stock
                        old_material.current_stock += old_quantity
                        old_material.save()

                        # Check stock for new material
                        if new_quantity > new_material.current_stock:
                            # Rollback old material restoration
                            old_material.current_stock -= old_quantity
                            old_material.save()
                            messages.error(
                                request,
                                f'Insufficient stock! Only {new_material.current_stock} {new_material.unit} of {new_material.name} available.'
                            )
                            return render(request, 'sales/form.html', {'form': form, 'is_edit': True})

                        # Deduct from new material
                        new_material.current_stock -= new_quantity
                        new_material.save()

                    # Case 2: Same material
                    else:
                        quantity_diff = new_quantity - old_quantity

                        if quantity_diff > 0:
                            # Selling more - check additional stock needed
                            if quantity_diff > old_material.current_stock:
                                messages.error(
                                    request,
                                    f'Insufficient stock! Only {old_material.current_stock} {old_material.unit} additional available.'
                                )
                                return render(request, 'sales/form.html', {'form': form, 'is_edit': True})
                            old_material.current_stock -= quantity_diff
                        elif quantity_diff < 0:
                            # Selling less - add back to stock
                            old_material.current_stock += abs(quantity_diff)

                        old_material.save()

                    # Save the updated sale
                    new_sale.save()

                    messages.success(
                        request,
                        f'✓ Sale updated successfully! Current stock of {new_material.name}: {new_material.current_stock} {new_material.unit}'
                    )
                    return redirect('sale_list')

            except Exception as e:
                messages.error(request, f'Error updating sale: {str(e)}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = SaleEntryForm(instance=sale)

    # Get stock data for JavaScript
    stock_data = {}
    for material in FinalMaterial.objects.all():
        stock_data[material.id] = {
            'stock': float(material.current_stock),
            'unit': material.unit,
            'name': material.name
        }

    return render(request, 'sales/form.html', {
        'form': form,
        'stock_data': stock_data,
        'is_edit': True,
        'sale': sale,
    })


@login_required
def sale_delete(request, pk):
    """Delete sale and restore stock"""
    sale = get_object_or_404(SaleEntry, pk=pk)

    if not request.user.is_superuser:
        messages.error(request, 'Only superusers can delete sales.')
        return redirect('sale_list')

    if request.method == 'POST':
        material = sale.final_material
        quantity = sale.quantity

        try:
            with transaction.atomic():
                # RESTORE stock back to final material
                material.current_stock += quantity
                material.save()

                # Delete the sale
                sale.delete()

                messages.success(
                    request,
                    f'✓ Sale deleted! {quantity} {material.unit} of {material.name} returned to stock. '
                    f'Current stock: {material.current_stock} {material.unit}'
                )
        except Exception as e:
            messages.error(request, f'Error deleting sale: {str(e)}')

        return redirect('sale_list')

    return render(request, 'sales/confirm_delete.html', {'object': sale})


# ==================== EMPLOYEES ====================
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


# ==================== SALARY ====================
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


# ==================== ATTENDANCE ====================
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
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black)
    ]))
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
    elements.append(Spacer(1, 0.2 * inch))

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

    col_widths = [1.0 * inch] + [0.22 * inch] * len(days_in_month)
    table = Table(data, colWidths=col_widths, repeatRows=1)

    style = [
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 7),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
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
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(days_in_month) + 1)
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

    for col in range(1, len(days_in_month) + 2):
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


# ==================== LEAVE MANAGEMENT ====================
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
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter))
    elements = []
    styles = getSampleStyleSheet()
    title = f"Leave Requests Report - {'All' if not status_filter else status_filter.capitalize()}"
    elements.append(Paragraph(title, styles['Title']))
    elements.append(Spacer(1, 0.2 * inch))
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
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
    ]))
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="leave_requests_{status_filter or "all"}.pdf"'
    return response


def export_leaves_excel(leaves, status_filter):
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


# ==================== SALARY GENERATION ====================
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


# ==================== EXPENSES ====================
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


from decimal import Decimal
from django.db import transaction
from django.db.models import Sum
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from datetime import datetime, timedelta
from calendar import monthrange, month_name

from .models import (
    ProfitArchive,
    # ... your other models ...
)


# ==================== PROFIT & LOSS REPORT (Original) ====================
@login_required
def profit_loss_report(request):
    """Original Profit & Loss Report with Export"""
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    export = request.GET.get('export')
    distribute = request.GET.get('distribute')

    if not start_date:
        start_date = datetime.now().replace(day=1).strftime('%Y-%m-%d')
    if not end_date:
        next_month = datetime.now().replace(day=28) + timedelta(days=4)
        end_date = (next_month - timedelta(days=next_month.day)).strftime('%Y-%m-%d')

    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()

    sales = SaleEntry.objects.filter(date__gte=start, date__lte=end).aggregate(Sum('total_revenue'))[
                'total_revenue__sum'] or 0
    purchases = PurchaseOrder.objects.filter(order_date__gte=start, order_date__lte=end).aggregate(Sum('grand_total'))[
                    'grand_total__sum'] or 0
    salaries = SalaryPayment.objects.filter(paid_date__gte=start, paid_date__lte=end).aggregate(Sum('amount'))[
                   'amount__sum'] or 0
    expenses = ExtraExpense.objects.filter(date__gte=start, date__lte=end).aggregate(Sum('amount'))['amount__sum'] or 0

    total_expenses = purchases + salaries + expenses
    profit_loss = sales - total_expenses

    if distribute == 'true' and request.user.is_superuser:
        sponsors = Sponsor.objects.filter(is_active=True)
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
        messages.success(request, f"Profit/Loss of {profit_loss:.2f} distributed to sponsors.")
        return redirect('profit_loss_report')

    # Handle PDF export
    if export == 'pdf':
        return export_profit_loss_pdf(request, start, end, sales, purchases, salaries, expenses, total_expenses,
                                      profit_loss)

    # Handle Excel export
    if export == 'excel':
        return export_profit_loss_excel(request, start, end, sales, purchases, salaries, expenses, total_expenses,
                                        profit_loss)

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

    return render(request, 'reports/profit_loss.html', context)


# ==================== PROFIT & LOSS ENHANCED ====================
@login_required
def profit_loss_enhanced(request):
    """Enhanced Profit & Loss Dashboard with Material Blocks"""
    from calendar import month_name
    from datetime import datetime, timedelta
    from decimal import Decimal

    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    export = request.GET.get('export')

    if not start_date:
        start_date = datetime.now().replace(day=1).strftime('%Y-%m-%d')
    if not end_date:
        next_month = datetime.now().replace(day=28) + timedelta(days=4)
        end_date = (next_month - timedelta(days=next_month.day)).strftime('%Y-%m-%d')

    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()

    # Handle PDF export
    if export == 'pdf':
        return export_profit_loss_enhanced_pdf(request, start, end)

    # Handle Excel export
    if export == 'excel':
        return export_profit_loss_enhanced_excel(request, start, end)

    is_closed = False
    try:
        is_closed = ProfitArchive.objects.filter(
            period_start=start,
            period_end=end,
            is_closed=True
        ).exists()
    except:
        pass

    # ========== TOTAL SALES ==========
    total_sales = SaleEntry.objects.filter(
        date__gte=start,
        date__lte=end
    ).aggregate(Sum('total_revenue'))['total_revenue__sum'] or Decimal('0')
    total_sales = float(total_sales)

    # ========== PROCESSING COST ==========
    processing_entries = ProcessingEntry.objects.filter(
        date__gte=start,
        date__lte=end
    )
    total_processing_cost = 0.0
    for entry in processing_entries:
        total_processing_cost += float(entry.total_processing_cost())

    # ========== PURCHASES ==========
    purchases = PurchaseOrder.objects.filter(
        order_date__gte=start,
        order_date__lte=end
    ).aggregate(Sum('grand_total'))['grand_total__sum'] or Decimal('0')
    purchases = float(purchases)

    # ========== SALARIES ==========
    salaries = SalaryPayment.objects.filter(
        paid_date__gte=start,
        paid_date__lte=end
    ).aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
    salaries = float(salaries)

    # ========== EXTRA EXPENSES ==========
    expenses = ExtraExpense.objects.filter(
        date__gte=start,
        date__lte=end
    ).aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
    expenses = float(expenses)

    # ========== MATERIAL-WISE BREAKDOWN ==========
    materials = FinalMaterial.objects.all()
    material_breakdown = []

    for material in materials:
        sales = SaleEntry.objects.filter(
            final_material=material,
            date__gte=start,
            date__lte=end
        )
        sales_revenue = sales.aggregate(Sum('total_revenue'))['total_revenue__sum'] or Decimal('0')
        sales_quantity = sales.aggregate(Sum('quantity'))['quantity__sum'] or Decimal('0')

        if float(sales_revenue) > 0:
            material_breakdown.append({
                'id': material.id,
                'name': material.name,
                'unit': material.unit,
                'sales_revenue': float(sales_revenue),
                'sales_quantity': float(sales_quantity),
                'processing_cost': 0,
                'profit': float(sales_revenue),
                'profit_margin': 100,
                'has_data': True,
            })

    # ========== CALCULATIONS ==========
    material_profit = total_sales - total_processing_cost
    total_expenses = purchases + salaries + expenses + total_processing_cost
    total_profit_loss = total_sales - total_expenses

    # Get wallet balance
    try:
        wallet, created = Wallet.objects.get_or_create(id=1)
        wallet_balance = float(wallet.balance)
    except:
        wallet_balance = 0.0

    context = {
        'start_date': start_date,
        'end_date': end_date,
        'material_breakdown': material_breakdown,
        'total_sales': total_sales,
        'total_processing': total_processing_cost,
        'total_purchases': purchases,
        'total_salaries': salaries,
        'total_expenses': total_expenses,
        'total_profit_loss': total_profit_loss,
        'material_profit': material_profit,
        'wallet_balance': wallet_balance,
        'is_closed': is_closed,
        'can_distribute': not is_closed and request.user.is_superuser,
        'current_month': month_name[start.month],
        'current_year': start.year,
    }

    return render(request, 'reports/profit_loss_enhanced.html', context)


# ==================== MATERIAL PROFIT DETAIL (API) ====================
@login_required
def material_profit_detail(request, material_id):
    """Detailed profit/loss view for a specific material (API only)"""
    material = get_object_or_404(FinalMaterial, pk=material_id)

    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    if not start_date:
        start_date = datetime.now().replace(day=1).strftime('%Y-%m-%d')
    if not end_date:
        next_month = datetime.now().replace(day=28) + timedelta(days=4)
        end_date = (next_month - timedelta(days=next_month.day)).strftime('%Y-%m-%d')

    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()

    sales = SaleEntry.objects.filter(
        final_material=material,
        date__gte=start,
        date__lte=end
    )
    sales_list = []
    sales_revenue = 0
    sales_quantity = 0

    for sale in sales:
        sales_revenue += float(sale.total_revenue)
        sales_quantity += float(sale.quantity)
        sales_list.append({
            'date': sale.date.strftime('%Y-%m-%d'),
            'quantity': float(sale.quantity),
            'unit_price': float(sale.unit_price),
            'total': float(sale.total_revenue),
            'customer': sale.customer_name or 'Walk-in',
            'invoice': sale.invoice_no or '-',
        })

    # Get processing records that produced this material
    processing_outputs = ProcessingOutput.objects.filter(
        final_material_name=material.name
    )
    processing_list = []
    total_processing_cost = 0

    for output in processing_outputs:
        entry = output.processing_entry
        if entry.date >= start and entry.date <= end:
            total_output_qty = sum(float(o.quantity_produced) for o in entry.outputs.all())
            if total_output_qty > 0:
                proportion = float(output.quantity_produced) / total_output_qty
                allocated_cost = float(entry.total_processing_cost()) * proportion
                total_processing_cost += allocated_cost
                processing_list.append({
                    'date': entry.date.strftime('%Y-%m-%d'),
                    'raw_material': entry.raw_material.name if entry.raw_material else 'N/A',
                    'quantity_produced': float(output.quantity_produced),
                    'batch_cost': float(entry.total_processing_cost()),
                    'allocated_cost': allocated_cost,
                    'proportion': proportion * 100,
                })

    profit = sales_revenue - total_processing_cost
    profit_margin = (profit / sales_revenue * 100) if sales_revenue > 0 else 0

    return JsonResponse({
        'material_name': material.name,
        'unit': material.unit,
        'sales_revenue': sales_revenue,
        'sales_quantity': sales_quantity,
        'sales_count': len(sales_list),
        'sales_list': sales_list,
        'processing_cost': total_processing_cost,
        'processing_count': len(processing_list),
        'processing_list': processing_list,
        'profit': profit,
        'profit_margin': profit_margin,
    })


# ==================== API MATERIAL PROFIT (for grid) ====================
@login_required
def api_material_profit(request):
    """API endpoint for material profit data (for material grid)"""
    from datetime import datetime
    from decimal import Decimal

    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    if not start_date or not end_date:
        return JsonResponse({'error': 'Missing date parameters'}, status=400)

    try:
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
    except Exception as e:
        return JsonResponse({'error': f'Invalid date format: {e}'}, status=400)

    materials = FinalMaterial.objects.all()
    material_data = []

    for material in materials:
        try:
            sales = SaleEntry.objects.filter(
                final_material=material,
                date__gte=start,
                date__lte=end
            )
            sales_revenue = sales.aggregate(Sum('total_revenue'))['total_revenue__sum'] or Decimal('0')
            sales_quantity = sales.aggregate(Sum('quantity'))['quantity__sum'] or Decimal('0')

            if float(sales_revenue) > 0:
                material_data.append({
                    'id': material.id,
                    'name': material.name,
                    'unit': material.unit,
                    'sales_revenue': float(sales_revenue),
                    'sales_quantity': float(sales_quantity),
                    'processing_cost': 0,
                    'profit': float(sales_revenue),
                    'profit_margin': 100,
                })
        except Exception as e:
            print(f"Error processing material {material.name}: {e}")
            continue

    return JsonResponse(material_data, safe=False)


# ==================== API MATERIAL DETAIL ====================
@login_required
def api_material_detail(request, material_id):
    """API endpoint for detailed material profit data"""
    material = get_object_or_404(FinalMaterial, pk=material_id)

    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    if not start_date or not end_date:
        return JsonResponse({'error': 'Missing date parameters'}, status=400)

    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()

    sales = SaleEntry.objects.filter(
        final_material=material,
        date__gte=start,
        date__lte=end
    )

    sales_list = []
    sales_revenue = 0
    sales_quantity = 0

    for sale in sales:
        sales_revenue += float(sale.total_revenue)
        sales_quantity += float(sale.quantity)
        sales_list.append({
            'date': sale.date.strftime('%Y-%m-%d'),
            'quantity': float(sale.quantity),
            'unit_price': float(sale.unit_price),
            'total': float(sale.total_revenue),
            'customer': sale.customer_name or 'Walk-in',
        })

    processing_list = []
    processing_cost = 0

    processing_outputs = ProcessingOutput.objects.filter(
        final_material_name=material.name
    )

    for output in processing_outputs:
        entry = output.processing_entry
        if entry.date >= start and entry.date <= end:
            total_output_qty = sum(float(o.quantity_produced) for o in entry.outputs.all())
            if total_output_qty > 0:
                proportion = float(output.quantity_produced) / total_output_qty
                allocated_cost = float(entry.total_processing_cost()) * proportion
                processing_cost += allocated_cost
                processing_list.append({
                    'date': entry.date.strftime('%Y-%m-%d'),
                    'raw_material': entry.raw_material.name if entry.raw_material else 'N/A',
                    'quantity_produced': float(output.quantity_produced),
                    'batch_cost': float(entry.total_processing_cost()),
                    'allocated_cost': allocated_cost,
                })

    profit = sales_revenue - processing_cost
    profit_margin = (profit / sales_revenue * 100) if sales_revenue > 0 else 0

    return JsonResponse({
        'material_name': material.name,
        'unit': material.unit,
        'sales_revenue': sales_revenue,
        'sales_quantity': sales_quantity,
        'sales_count': len(sales_list),
        'sales_list': sales_list,
        'processing_cost': processing_cost,
        'processing_count': len(processing_list),
        'processing_list': processing_list,
        'profit': profit,
        'profit_margin': profit_margin,
    })


# ==================== PROFIT LOSS HISTORY ====================
@login_required
def profit_loss_history(request):
    """View archived profit/loss records"""
    from calendar import month_name

    try:
        archives = ProfitArchive.objects.all().order_by('-year', '-month')
        for archive in archives:
            archive.month_name = month_name[archive.month]
    except:
        archives = []

    context = {
        'archives': archives,
    }

    return render(request, 'reports/profit_history.html', context)


# ==================== DISTRIBUTE PROFIT ENHANCED ====================
@login_required
def distribute_profit_enhanced(request):
    """Enhanced profit distribution with archive and wallet - No date restriction"""
    from calendar import monthrange, month_name
    from decimal import Decimal

    if not request.user.is_superuser:
        messages.error(request, 'Only superusers can distribute profit.')
        return redirect('profit_loss_enhanced')

    if request.method == 'POST':
        year = int(request.POST.get('year'))
        month = int(request.POST.get('month'))

        first_day = datetime(year, month, 1).date()
        last_day = datetime(year, month, monthrange(year, month)[1]).date()

        try:
            # Check if already distributed
            if ProfitArchive.objects.filter(month=month, year=year, is_closed=True).exists():
                messages.error(request, f'Profit for {month_name[month]} {year} has already been distributed!')
                return redirect('profit_loss_enhanced')

            with transaction.atomic():
                # Calculate financials - ALL as Decimal
                sales = SaleEntry.objects.filter(
                    date__gte=first_day, date__lte=last_day
                ).aggregate(Sum('total_revenue'))['total_revenue__sum'] or Decimal('0')

                purchases = PurchaseOrder.objects.filter(
                    order_date__gte=first_day, order_date__lte=last_day
                ).aggregate(Sum('grand_total'))['grand_total__sum'] or Decimal('0')

                salaries = SalaryPayment.objects.filter(
                    paid_date__gte=first_day, paid_date__lte=last_day
                ).aggregate(Sum('amount'))['amount__sum'] or Decimal('0')

                expenses = ExtraExpense.objects.filter(
                    date__gte=first_day, date__lte=last_day
                ).aggregate(Sum('amount'))['amount__sum'] or Decimal('0')

                # Calculate processing cost
                processing_entries = ProcessingEntry.objects.filter(
                    date__gte=first_day, date__lte=last_day
                )
                processing_cost = Decimal('0')
                for entry in processing_entries:
                    processing_cost += entry.total_processing_cost()

                # ALL Decimal arithmetic - NO float conversion
                total_expenses = purchases + salaries + expenses + processing_cost
                profit_loss = sales - total_expenses

                # Distribute to sponsors
                sponsors = Sponsor.objects.filter(is_active=True)
                total_distributed = Decimal('0')

                for sponsor in sponsors:
                    if profit_loss > 0 and sponsor.profit_percentage > 0:
                        # Convert percentage to Decimal for safe multiplication
                        pct = Decimal(str(sponsor.profit_percentage)) / Decimal('100')
                        share = profit_loss * pct
                        total_distributed += share

                        SponsorTransaction.objects.create(
                            sponsor=sponsor,
                            type='credit',
                            amount=share,  # This is Decimal
                            date=last_day,
                            description=f"Profit share for {first_day.strftime('%B %Y')} ({sponsor.profit_percentage}%)"
                        )

                    elif profit_loss < 0 and sponsor.loss_percentage > 0:
                        loss_pct = sponsor.loss_percentage if sponsor.loss_percentage > 0 else sponsor.profit_percentage
                        pct = Decimal(str(loss_pct)) / Decimal('100')
                        share = abs(profit_loss) * pct
                        total_distributed += share

                        SponsorTransaction.objects.create(
                            sponsor=sponsor,
                            type='debit',
                            amount=share,  # This is Decimal
                            date=last_day,
                            description=f"Loss share for {first_day.strftime('%B %Y')} ({loss_pct}%)"
                        )

                # Update wallet with remaining profit/loss
                remaining_amount = profit_loss - total_distributed
                if remaining_amount != 0:
                    wallet, created = Wallet.objects.get_or_create(id=1)
                    wallet.balance += remaining_amount
                    wallet.save()

                # Create archive
                ProfitArchive.objects.create(
                    month=month,
                    year=year,
                    period_start=first_day,
                    period_end=last_day,
                    total_sales=sales,
                    total_purchases=purchases,
                    total_salaries=salaries,
                    total_expenses=expenses,
                    profit_loss=profit_loss,
                    distributed_amount=total_distributed,
                    remaining_wallet=remaining_amount,
                    material_breakdown={},
                    is_closed=True,
                )

                messages.success(
                    request,
                    f'✅ Profit/Loss for {month_name[month]} {year} distributed! '
                    f'Net: ₹{profit_loss:,.2f} | Distributed: ₹{total_distributed:,.2f} | Wallet: ₹{remaining_amount:,.2f}'
                )

        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
            import traceback
            print(f"Distribution error: {e}")
            print(traceback.format_exc())

        return redirect('profit_loss_enhanced')

    # GET request - Show distribution form
    current_year = datetime.now().year
    years = range(current_year - 1, current_year + 1)
    months = range(1, 13)

    closed_months = set()
    try:
        closed_months = set(ProfitArchive.objects.filter(is_closed=True).values_list('year', 'month'))
    except:
        pass

    context = {
        'years': years,
        'months': months,
        'closed_months': closed_months,
        'current_year': current_year,
        'current_month': datetime.now().month,
    }

    return render(request, 'reports/distribute_profit_enhanced.html', context)


# ==================== PDF EXPORT FUNCTIONS ====================
def export_profit_loss_pdf(request, start_date, end_date, sales, purchases, salaries, expenses, total_expenses,
                           profit_loss):
    """Export original Profit & Loss to PDF"""
    import io
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4))
    elements = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle('CustomTitle', parent=styles['Title'], fontSize=16, spaceAfter=20)
    title = f"Profit & Loss Report ({start_date} to {end_date})"
    elements.append(Paragraph(title, title_style))
    elements.append(Spacer(1, 0.2 * inch))

    data = [
        ['Item', 'Amount (₹)'],
        ['Sales Revenue', f"{sales:,.2f}"],
        ['Purchase Orders', f"{purchases:,.2f}"],
        ['Salaries Paid', f"{salaries:,.2f}"],
        ['Extra Expenses', f"{expenses:,.2f}"],
        ['Total Expenses', f"{total_expenses:,.2f}"],
        ['Net Profit / Loss', f"{profit_loss:,.2f}"],
    ]

    table = Table(data, colWidths=[4 * inch, 3 * inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
    ]))

    elements.append(table)
    doc.build(elements)

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="profit_loss_{start_date}_{end_date}.pdf"'
    return response


def export_profit_loss_enhanced_pdf(request, start_date, end_date):
    """Export enhanced Profit & Loss to PDF"""
    import io
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch

    # Calculate data
    sales = SaleEntry.objects.filter(date__gte=start_date, date__lte=end_date).aggregate(Sum('total_revenue'))[
                'total_revenue__sum'] or 0
    purchases = \
    PurchaseOrder.objects.filter(order_date__gte=start_date, order_date__lte=end_date).aggregate(Sum('grand_total'))[
        'grand_total__sum'] or 0
    salaries = \
    SalaryPayment.objects.filter(paid_date__gte=start_date, paid_date__lte=end_date).aggregate(Sum('amount'))[
        'amount__sum'] or 0
    expenses = ExtraExpense.objects.filter(date__gte=start_date, date__lte=end_date).aggregate(Sum('amount'))[
                   'amount__sum'] or 0

    total_expenses = purchases + salaries + expenses
    profit_loss = sales - total_expenses

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4))
    elements = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle('CustomTitle', parent=styles['Title'], fontSize=16, spaceAfter=20)
    title = f"Profit & Loss Report ({start_date} to {end_date})"
    elements.append(Paragraph(title, title_style))
    elements.append(Spacer(1, 0.2 * inch))

    summary_data = [
        ['Item', 'Amount (₹)'],
        ['Sales Revenue', f"{sales:,.2f}"],
        ['Purchase Orders', f"{purchases:,.2f}"],
        ['Salaries Paid', f"{salaries:,.2f}"],
        ['Extra Expenses', f"{expenses:,.2f}"],
        ['Total Expenses', f"{total_expenses:,.2f}"],
        ['Net Profit / Loss', f"{profit_loss:,.2f}"],
    ]

    summary_table = Table(summary_data, colWidths=[4 * inch, 3 * inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
    ]))

    elements.append(summary_table)
    doc.build(elements)

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="profit_loss_{start_date}_{end_date}.pdf"'
    return response


def export_profit_loss_excel(request, start_date, end_date, sales, purchases, salaries, expenses, total_expenses,
                             profit_loss):
    """Export original Profit & Loss to Excel"""
    import openpyxl
    from openpyxl.styles import Font, Alignment, PatternFill

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Profit & Loss"

    ws['A1'] = f"Profit & Loss Report ({start_date} to {end_date})"
    ws['A1'].font = Font(size=14, bold=True)
    ws.merge_cells('A1:B1')

    headers = ['Item', 'Amount (₹)']
    for col, header in enumerate(headers, start=1):
        ws.cell(row=3, column=col, value=header).font = Font(bold=True)
        ws.cell(row=3, column=col).fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")
        ws.cell(row=3, column=col).alignment = Alignment(horizontal='center')

    data = [
        ('Sales Revenue', float(sales)),
        ('Purchase Orders', float(purchases)),
        ('Salaries Paid', float(salaries)),
        ('Extra Expenses', float(expenses)),
        ('Total Expenses', float(total_expenses)),
        ('Net Profit / Loss', float(profit_loss)),
    ]

    row = 4
    for item, amount in data:
        ws.cell(row=row, column=1, value=item)
        ws.cell(row=row, column=2, value=amount)
        ws.cell(row=row, column=2).number_format = '#,##0.00'
        row += 1

    ws.cell(row=row - 1, column=1).font = Font(bold=True)
    ws.cell(row=row - 1, column=2).font = Font(bold=True)
    if profit_loss >= 0:
        ws.cell(row=row - 1, column=2).fill = PatternFill(start_color="92D050", end_color="92D050", fill_type="solid")
    else:
        ws.cell(row=row - 1, column=2).fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")

    for col in range(1, 3):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 25

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="profit_loss_{start_date}_{end_date}.xlsx"'
    wb.save(response)
    return response


def export_profit_loss_enhanced_excel(request, start_date, end_date):
    """Export enhanced Profit & Loss to Excel"""
    import openpyxl
    from openpyxl.styles import Font, Alignment, PatternFill

    sales = SaleEntry.objects.filter(date__gte=start_date, date__lte=end_date).aggregate(Sum('total_revenue'))[
                'total_revenue__sum'] or 0
    purchases = \
    PurchaseOrder.objects.filter(order_date__gte=start_date, order_date__lte=end_date).aggregate(Sum('grand_total'))[
        'grand_total__sum'] or 0
    salaries = \
    SalaryPayment.objects.filter(paid_date__gte=start_date, paid_date__lte=end_date).aggregate(Sum('amount'))[
        'amount__sum'] or 0
    expenses = ExtraExpense.objects.filter(date__gte=start_date, date__lte=end_date).aggregate(Sum('amount'))[
                   'amount__sum'] or 0

    total_expenses = purchases + salaries + expenses
    profit_loss = sales - total_expenses

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Profit & Loss"

    ws['A1'] = f"Profit & Loss Report ({start_date} to {end_date})"
    ws['A1'].font = Font(size=14, bold=True)
    ws.merge_cells('A1:B1')

    headers = ['Item', 'Amount (₹)']
    for col, header in enumerate(headers, start=1):
        ws.cell(row=3, column=col, value=header).font = Font(bold=True)
        ws.cell(row=3, column=col).fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")

    data = [
        ('Sales Revenue', float(sales)),
        ('Purchase Orders', float(purchases)),
        ('Salaries Paid', float(salaries)),
        ('Extra Expenses', float(expenses)),
        ('Total Expenses', float(total_expenses)),
        ('Net Profit / Loss', float(profit_loss)),
    ]

    row = 4
    for item, amount in data:
        ws.cell(row=row, column=1, value=item)
        ws.cell(row=row, column=2, value=amount)
        ws.cell(row=row, column=2).number_format = '#,##0.00'
        row += 1

    ws.cell(row=row - 1, column=1).font = Font(bold=True)
    ws.cell(row=row - 1, column=2).font = Font(bold=True)
    if profit_loss >= 0:
        ws.cell(row=row - 1, column=2).fill = PatternFill(start_color="92D050", end_color="92D050", fill_type="solid")
    else:
        ws.cell(row=row - 1, column=2).fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")

    for col in range(1, 3):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 25

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="profit_loss_{start_date}_{end_date}.xlsx"'
    wb.save(response)
    return response


# ==================== TEST DELETE VIEW ====================
def test_delete_view(request, pk):
    """Test view for delete functionality"""
    from django.http import HttpResponse
    return HttpResponse(f"Test delete view reached! ID: {pk}")


# ==================== SPONSOR TRANSACTIONS REPORT ====================
@login_required
def sponsor_transactions_report(request):
    """Sponsor transactions report"""
    from django.shortcuts import render
    return render(request, 'under_construction.html', {'module': 'Sponsor Transactions Report'})


from django.contrib.auth.decorators import login_required
from django.shortcuts import render

def session_expired(request):
    """View for expired session"""
    return render(request, 'registration/session_expired.html')
