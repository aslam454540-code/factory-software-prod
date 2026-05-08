from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from erp_app.delete_helper import delete_processing_record
from erp_app.delete_fix import delete_processing_fixed

from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from erp_app.delete_helper import delete_processing_record
from erp_app.delete_fix import delete_processing_fixed


urlpatterns = [
    path('delete-final/<int:pk>/', views.delete_processing_final, name='delete_final'),
    path('delete-fixed/<int:pk>/', delete_processing_fixed, name='delete_fixed'),

    # Authentication
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),

    # Password reset
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='registration/password_reset.html'),
         name='password_reset'),
    path('password-reset/done/',
         auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'),
         name='password_reset_done'),
    path('reset/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'),
         name='password_reset_confirm'),
    path('reset/done/',
         auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'),
         name='password_reset_complete'),

    # Create Superuser
    path('create-superuser/', views.create_superuser, name='create_superuser'),
    path('profile/', views.user_profile, name='user_profile'),

    # Profit Distribution
    path('distribute-profit/', views.distribute_profit_enhanced, name='distribute_profit'),

    # User Management
    path('users/', views.UserListView.as_view(), name='user_list'),
    path('users/add/', views.UserCreateView.as_view(), name='user_add'),
    path('users/<int:pk>/edit/', views.UserUpdateView.as_view(), name='user_edit'),
    path('users/<int:pk>/delete/', views.UserDeleteView.as_view(), name='user_delete'),

    # Sponsors
    path('sponsors/', views.sponsor_list, name='sponsor_list'),
    path('sponsors/create/', views.sponsor_create, name='sponsor_create'),
    path('sponsors/<int:pk>/edit/', views.sponsor_edit, name='sponsor_edit'),
    path('sponsors/<int:pk>/delete/', views.sponsor_delete, name='sponsor_delete'),
    path('sponsors/<int:pk>/', views.sponsor_detail, name='sponsor_detail'),
    path('sponsors/<int:sponsor_pk>/transaction/add/', views.transaction_create, name='transaction_create'),
    path('sponsors/<int:pk>/report/pdf/', views.sponsor_report_pdf, name='sponsor_report_pdf'),
    path('sponsors/<int:pk>/report/excel/', views.sponsor_report_excel, name='sponsor_report_excel'),

    # Raw Materials
    path('raw-materials/', views.raw_material_list, name='raw_material_list'),
    path('raw-materials/create/', views.raw_material_create, name='raw_material_create'),
    path('raw-materials/<int:pk>/edit/', views.raw_material_edit, name='raw_material_edit'),
    path('raw-materials/<int:pk>/delete/', views.RawMaterialDeleteView.as_view(), name='raw_material_delete'),
    path('raw-materials/combined/', views.raw_materials_combined, name='raw_materials_combined'),
    path('stock/', views.stock_list, name='stock_list'),

    # Purchases (Legacy)
    path('purchases/', views.purchase_list, name='purchase_list'),
    path('purchases/add/', views.purchase_create, name='purchase_add'),

    # Purchase Orders
    path('purchase-order/create/', views.create_purchase_order, name='create_purchase_order'),
    path('purchase-orders/', views.purchase_order_list, name='purchase_order_list'),
    path('purchase-order/<int:pk>/edit/', views.purchase_order_edit, name='purchase_order_edit'),
    path('purchase-order/<int:pk>/delete/', views.purchase_order_delete, name='purchase_order_delete'),
    path('purchase-order/<int:pk>/pdf/', views.purchase_order_pdf, name='purchase_order_pdf'),
    path('purchase-order/<int:pk>/excel/', views.purchase_order_excel, name='purchase_order_excel'),
    path('purchase-order/delete-all/', views.purchase_order_delete_all, name='purchase_order_delete_all'),
    path('purchase-order/renumber/', views.renumber_purchase_orders, name='renumber_purchase_orders'),

    # Processing
    path('processing/', views.processing_list, name='processing_list'),
    path('processing/add/', views.processing_create, name='processing_add'),
    path('processing/<int:pk>/', views.ProcessingEntryDetailView.as_view(), name='processing_detail'),
    path('processing/<int:pk>/edit/', views.ProcessingEntryUpdateView.as_view(), name='processing_edit'),
    path('processing/<int:pk>/delete/', views.processing_delete, name='processing_delete'),
    path('processing/<int:pk>/pdf/', views.processing_pdf_report, name='processing_pdf_report'),
    # DIRECT DELETE - Use this for testing
    path('delete-now/<int:pk>/', delete_processing_record, name='delete_now'),

    path('processing/<int:pk>/add-output/', views.add_processing_output, name='add_processing_output'),
    path('processing/output/<int:pk>/edit/', views.ProcessingOutputUpdateView.as_view(), name='processing_output_edit'),
    path('processing/output/<int:pk>/delete/', views.ProcessingOutputDeleteView.as_view(),
         name='processing_output_delete'),
    path('processing/output/<int:output_pk>/daily-output/add/', views.DailyOutputEntryCreateView.as_view(),
         name='daily_output_add'),
    path('processing/daily-output/<int:pk>/edit/', views.DailyOutputEntryUpdateView.as_view(),
         name='daily_output_edit'),
    path('processing/daily-output/<int:pk>/delete/', views.DailyOutputEntryDeleteView.as_view(),
         name='daily_output_delete'),
    path('processing/<int:pk>/central-cost/add/', views.CentralDailyCostCreateView.as_view(), name='central_cost_add'),
    path('processing/central-cost/<int:pk>/edit/', views.CentralDailyCostUpdateView.as_view(),
         name='central_cost_edit'),
    path('processing/central-cost/<int:pk>/delete/', views.CentralDailyCostDeleteView.as_view(),
         name='central_cost_delete'),

    # Final Materials
    path('final-materials/', views.final_material_list, name='final_material_list'),
    path('final-materials/create/', views.final_material_create, name='final_material_create'),
    path('final-materials/<int:pk>/edit/', views.final_material_edit, name='final_material_edit'),
    path('final-materials/<int:pk>/delete/', views.final_material_delete, name='final_material_delete'),
    path('final-materials/transactions/', views.final_material_transactions, name='final_material_transactions'),
    # Sales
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
    path('attendance/bulk/', views.bulk_attendance, name='bulk_attendance'),
    path('attendance/calendar/', views.attendance_calendar, name='attendance_calendar'),
    path('attendance/calendar/<int:year>/<int:month>/', views.attendance_calendar, name='attendance_calendar'),
    path('salary/deduction/<int:employee_id>/<int:year>/<int:month>/', views.salary_deduction, name='salary_deduction'),

    # Leave Management
    path('leaves/', views.leave_list, name='leave_list'),
    path('leaves/create/', views.leave_create, name='leave_create'),
    path('leaves/<int:pk>/edit/', views.leave_edit, name='leave_edit'),
    path('leaves/<int:pk>/delete/', views.leave_delete, name='leave_delete'),
    path('leaves/<int:pk>/approve/', views.leave_approve, name='leave_approve'),
    path('leaves/<int:pk>/reject/', views.leave_reject, name='leave_reject'),

    # Salary
    path('salary/', views.salary_list, name='salary_list'),
    path('salary/add/', views.salary_create, name='salary_add'),
    path('salary/<int:pk>/edit/', views.salary_edit, name='salary_edit'),
    path('salary/<int:pk>/delete/', views.salary_delete, name='salary_delete'),
    path('salary/generate/', views.generate_salary_form, name='generate_salary_form'),
    path('salary/generate/<int:employee_id>/<int:year>/<int:month>/', views.generate_salary, name='generate_salary'),

    # Expenses
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/add/', views.expense_create, name='expense_add'),
    path('expenses/<int:pk>/edit/', views.expense_edit, name='expense_edit'),
    path('expenses/<int:pk>/delete/', views.expense_delete, name='expense_delete'),

    # Reports
    path('reports/profit-loss/', views.profit_loss_enhanced, name='profit_loss_report'),
    path('reports/sponsor-transactions/', views.sponsor_transactions_report, name='sponsor_transactions_report'),
    path('reports/profit-loss-enhanced/', views.profit_loss_enhanced, name='profit_loss_enhanced'),
    path('reports/material-detail/<int:material_id>/', views.material_profit_detail, name='material_profit_detail'),
    path('reports/profit-history/', views.profit_loss_history, name='profit_loss_history'),
    path('distribute-profit/', views.distribute_profit_enhanced, name='distribute_profit'),

    # API Endpoints
    path('api/material-profit/', views.api_material_profit, name='api_material_profit'),
    path('api/material-detail/<int:material_id>/', views.api_material_detail, name='api_material_detail'),
]