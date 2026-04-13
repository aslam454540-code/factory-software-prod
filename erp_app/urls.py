from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Authentication
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Password reset
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='registration/password_reset.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'), name='password_reset_complete'),

    # Sponsors
    path('sponsors/', views.sponsor_list, name='sponsor_list'),
    path('sponsors/create/', views.sponsor_create, name='sponsor_create'),
    path('sponsors/<int:pk>/edit/', views.sponsor_edit, name='sponsor_edit'),
    path('sponsors/<int:pk>/delete/', views.sponsor_delete, name='sponsor_delete'),
    path('sponsors/<int:pk>/', views.sponsor_detail, name='sponsor_detail'),
    path('sponsors/<int:sponsor_pk>/transaction/add/', views.transaction_create, name='transaction_create'),
    path('sponsors/<int:pk>/report/pdf/', views.sponsor_report_pdf, name='sponsor_report_pdf'),
    path('sponsors/<int:pk>/report/excel/', views.sponsor_report_excel, name='sponsor_report_excel'),

    # Create Superuser
    path('create-superuser/', views.create_superuser, name='create_superuser'),

    # Profit Distribution
    path('distribute-profit/', views.distribute_monthly_profit, name='distribute_profit'),

    # Raw Materials
    path('raw-materials/', views.raw_material_list, name='raw_material_list'),
    path('raw-materials/create/', views.raw_material_create, name='raw_material_create'),
    path('raw-materials/<int:pk>/edit/', views.raw_material_edit, name='raw_material_edit'),
    path('raw-materials/<int:pk>/delete/', views.raw_material_delete, name='raw_material_delete'),

    # Purchases
    path('purchases/', views.purchase_list, name='purchase_list'),
    path('purchases/add/', views.purchase_create, name='purchase_add'),

    # Processing
    path('processing/', views.processing_list, name='processing_list'),
    path('processing/add/', views.processing_create, name='processing_add'),

    # Final Materials
    path('final-materials/', views.final_material_list, name='final_material_list'),
    path('final-materials/create/', views.final_material_create, name='final_material_create'),
    path('final-materials/<int:pk>/edit/', views.final_material_edit, name='final_material_edit'),
    path('final-materials/<int:pk>/delete/', views.final_material_delete, name='final_material_delete'),

    # Sales
    path('sales/', views.sale_list, name='sale_list'),
    path('sales/add/', views.sale_create, name='sale_add'),

    # Employees
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/create/', views.employee_create, name='employee_create'),
    path('employees/<int:pk>/edit/', views.employee_edit, name='employee_edit'),
    path('employees/<int:pk>/delete/', views.employee_delete, name='employee_delete'),

    # Attendance
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('attendance/add/', views.attendance_create, name='attendance_add'),

    # Salary
    path('salary/', views.salary_list, name='salary_list'),
    path('salary/add/', views.salary_create, name='salary_add'),

    # Expenses
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/add/', views.expense_create, name='expense_add'),

    # Reports (placeholders)
    path('reports/profit-loss/', views.profit_loss_report, name='profit_loss_report'),
    path('reports/sponsor-transactions/', views.sponsor_transactions_report, name='sponsor_transactions_report'),
path('raw-materials/combined/', views.raw_materials_combined, name='raw_materials_combined'),

path('purchase-order/create/', views.create_purchase_order, name='create_purchase_order'),
path('purchase-orders/', views.purchase_order_list, name='purchase_order_list'),

path('purchase-order/create/', views.create_purchase_order, name='create_purchase_order'),
path('purchase-orders/', views.purchase_order_list, name='purchase_order_list'),
path('purchase-order/<int:pk>/pdf/', views.purchase_order_pdf, name='purchase_order_pdf'),
path('purchase-order/<int:pk>/excel/', views.purchase_order_excel, name='purchase_order_excel'),
path('stock/', views.stock_list, name='stock_list'),

path('purchase-order/create/', views.create_purchase_order, name='create_purchase_order'),
path('purchase-orders/', views.purchase_order_list, name='purchase_order_list'),
path('purchase-order/<int:pk>/pdf/', views.purchase_order_pdf, name='purchase_order_pdf'),
path('purchase-order/<int:pk>/excel/', views.purchase_order_excel, name='purchase_order_excel'),
path('stock/', views.stock_list, name='stock_list'),
path('processing/', views.processing_list, name='processing_list'),
path('processing/add/', views.processing_create, name='processing_add'),
path('final-materials/', views.final_material_list, name='final_material_list'),
path('final-materials/create/', views.final_material_create, name='final_material_create'),
path('final-materials/<int:pk>/edit/', views.final_material_edit, name='final_material_edit'),
path('final-materials/<int:pk>/delete/', views.final_material_delete, name='final_material_delete'),
path('sales/', views.sale_list, name='sale_list'),
path('sales/add/', views.sale_create, name='sale_add'),
path('sales/<int:pk>/edit/', views.sale_edit, name='sale_edit'),
path('sales/<int:pk>/delete/', views.sale_delete, name='sale_delete'),

# Employees
path('employees/', views.employee_list, name='employee_list'),
path('employees/create/', views.employee_create, name='employee_create'),
path('employees/<int:pk>/edit/', views.employee_edit, name='employee_edit'),
path('employees/<int:pk>/delete/', views.employee_delete, name='employee_delete'),

# Attendance
path('attendance/', views.attendance_list, name='attendance_list'),
path('attendance/add/', views.attendance_create, name='attendance_add'),

# Salary
path('salary/', views.salary_list, name='salary_list'),
path('salary/add/', views.salary_create, name='salary_add'),
path('attendance/', views.attendance_list, name='attendance_list'),

# Attendance enhancements
path('attendance/bulk/', views.bulk_attendance, name='bulk_attendance'),
path('attendance/calendar/', views.attendance_calendar, name='attendance_calendar'),
path('attendance/calendar/<int:year>/<int:month>/', views.attendance_calendar, name='attendance_calendar'),

# Leave management
path('leaves/', views.leave_list, name='leave_list'),
path('leaves/create/', views.leave_create, name='leave_create'),

# Salary deduction (optional, but used in template)
path('salary/deduction/<int:employee_id>/<int:year>/<int:month>/', views.salary_deduction, name='salary_deduction'),

path('attendance/add/', views.attendance_create, name='attendance_add'),

path('leaves/<int:pk>/edit/', views.leave_edit, name='leave_edit'),
path('leaves/<int:pk>/delete/', views.leave_delete, name='leave_delete'),
path('leaves/<int:pk>/approve/', views.leave_approve, name='leave_approve'),
path('leaves/<int:pk>/reject/', views.leave_reject, name='leave_reject'),

path('salary/generate/<int:employee_id>/<int:year>/<int:month>/', views.generate_salary, name='generate_salary'),
path('salary/generate/', views.generate_salary_form, name='generate_salary_form'),

path('salary/generate/', views.generate_salary_form, name='generate_salary_form'),
path('salary/generate/<int:employee_id>/<int:year>/<int:month>/', views.generate_salary, name='generate_salary'),

path('salary/<int:pk>/edit/', views.salary_edit, name='salary_edit'),
path('salary/<int:pk>/delete/', views.salary_delete, name='salary_delete'),

path('expenses/', views.expense_list, name='expense_list'),
path('expenses/add/', views.expense_create, name='expense_add'),
path('expenses/<int:pk>/edit/', views.expense_edit, name='expense_edit'),
path('expenses/<int:pk>/delete/', views.expense_delete, name='expense_delete'),

path('reports/profit-loss/', views.profit_loss_report, name='profit_loss_report'),

path('profile/', views.user_profile, name='user_profile'),

path('raw-materials/<int:pk>/edit/', views.raw_material_edit, name='raw_material_edit'),

path('sales/<int:pk>/edit/', views.sale_edit, name='sale_edit'),
path('sales/<int:pk>/delete/', views.sale_delete, name='sale_delete'),

path('users/', views.UserListView.as_view(), name='user_list'),
    path('users/add/', views.UserCreateView.as_view(), name='user_add'),
    path('users/<int:pk>/edit/', views.UserUpdateView.as_view(), name='user_edit'),
    path('users/<int:pk>/delete/', views.UserDeleteView.as_view(), name='user_delete'),

    path('processing/<int:pk>/', views.ProcessingEntryDetailView.as_view(), name='processing_detail'),

    # Daily processing entry CRUD (note: processing_pk is used to link)
    path('processing/<int:processing_pk>/daily/add/', views.DailyProcessingEntryCreateView.as_view(),
         name='daily_processing_add'),
    path('processing/daily/<int:pk>/edit/', views.DailyProcessingEntryUpdateView.as_view(),
         name='daily_processing_edit'),
    path('processing/daily/<int:pk>/delete/', views.DailyProcessingEntryDeleteView.as_view(),
         name='daily_processing_delete'),
    # ... existing URLs ...
    path('processing/<int:pk>/edit/', views.ProcessingEntryUpdateView.as_view(), name='processing_edit'),
    path('processing/<int:pk>/delete/', views.ProcessingEntryDeleteView.as_view(), name='processing_delete'),
path('raw-material/<int:pk>/delete/', views.RawMaterialDeleteView.as_view(), name='raw_material_delete'),
]

