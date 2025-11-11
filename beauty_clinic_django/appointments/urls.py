from django.urls import path
from . import views
from . import admin_views
from . import admin_sms_views
from . import template_views

app_name = 'appointments'

urlpatterns = [
    # Patient URLs
    path('', views.my_appointments, name='my_appointments'),
    path('book/service/<int:service_id>/', views.book_service, name='book_service'),
    path('book/product/<int:product_id>/', views.book_product, name='book_product'),
    path('book/package/<int:package_id>/', views.book_package, name='book_package'),
    path('notifications/', views.notifications, name='notifications'),
    path('request-cancellation/<int:appointment_id>/', views.request_cancellation, name='request_cancellation'),
    
    # API endpoints for notifications
    path('notifications/get_notifications.php', views.get_notifications_api, name='get_notifications_api'),
    path('notifications/update_notifications.php', views.update_notifications_api, name='update_notifications_api'),
    
    # Admin URLs
    path('admin/dashboard/', admin_views.admin_dashboard, name='admin_dashboard'),
    path('admin/maintenance/', admin_views.admin_maintenance, name='admin_maintenance'),
    path('admin/appointments/', admin_views.admin_appointments, name='admin_appointments'),
    path('admin/patients/', admin_views.admin_patients, name='admin_patients'),
    path('admin/notifications/', admin_views.admin_notifications, name='admin_notifications'),
    path('admin/settings/', admin_views.admin_settings, name='admin_settings'),
    path('admin/appointment/<int:appointment_id>/', admin_views.admin_appointment_detail, name='admin_appointment_detail'),
    path('admin/confirm/<int:appointment_id>/', admin_views.admin_confirm_appointment, name='admin_confirm'),
    path('admin/complete/<int:appointment_id>/', admin_views.admin_complete_appointment, name='admin_complete'),
    path('admin/cancel/<int:appointment_id>/', admin_views.admin_cancel_appointment, name='admin_cancel'),
    
    # Additional Admin URLs
    path('admin/add-attendant/', admin_views.admin_add_attendant, name='admin_add_attendant'),
    path('admin/delete-attendant/<int:attendant_id>/', admin_views.admin_delete_attendant, name='admin_delete_attendant'),
    path('admin/delete-notification/<int:notification_id>/', admin_views.admin_delete_notification, name='admin_delete_notification'),
    
    # Admin Image Management URLs
    path('admin/manage-service-images/', admin_views.admin_manage_service_images, name='admin_manage_service_images'),
    path('admin/manage-product-images/', admin_views.admin_manage_product_images, name='admin_manage_product_images'),
    path('admin/delete-service-image/<int:image_id>/', admin_views.admin_delete_service_image, name='admin_delete_service_image'),
    path('admin/delete-product-image/<int:image_id>/', admin_views.admin_delete_product_image, name='admin_delete_product_image'),
    path('admin/set-primary-service-image/<int:image_id>/', admin_views.admin_set_primary_service_image, name='admin_set_primary_service_image'),
    path('admin/set-primary-product-image/<int:image_id>/', admin_views.admin_set_primary_product_image, name='admin_set_primary_product_image'),
    path('admin/patient/<int:patient_id>/', admin_views.admin_view_patient, name='admin_view_patient'),
    path('admin/edit-patient/<int:patient_id>/', admin_views.admin_edit_patient, name='admin_edit_patient'),
    path('admin/delete-patient/<int:patient_id>/', admin_views.admin_delete_patient, name='admin_delete_patient'),
    path('admin/add-closed-day/', admin_views.admin_add_closed_day, name='admin_add_closed_day'),
    path('admin/delete-closed-day/<int:closed_day_id>/', admin_views.admin_delete_closed_day, name='admin_delete_closed_day'),
    path('admin/cancellation-requests/', admin_views.admin_cancellation_requests, name='admin_cancellation_requests'),
    path('admin/approve-cancellation/<int:request_id>/', admin_views.admin_approve_cancellation, name='admin_approve_cancellation'),
    path('admin/reject-cancellation/<int:request_id>/', admin_views.admin_reject_cancellation, name='admin_reject_cancellation'),
    
    # Admin SMS Testing URLs
    path('admin/sms-test/', admin_sms_views.admin_sms_test, name='admin_sms_test'),
    path('admin/send-test-sms/', admin_sms_views.admin_send_test_sms, name='admin_send_test_sms'),
]
