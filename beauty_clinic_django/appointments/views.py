from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Appointment, Notification
from accounts.models import Attendant
from services.models import Service
from products.models import Product
from packages.models import Package
from services.utils import send_appointment_sms
import json


@login_required
def my_appointments(request):
    """User's appointments"""
    appointments = Appointment.objects.filter(patient=request.user).order_by('-appointment_date', '-appointment_time')
    
    context = {
        'appointments': appointments,
    }
    
    return render(request, 'appointments/my_appointments.html', context)


@login_required
def book_service(request, service_id):
    """Book a service appointment"""
    service = get_object_or_404(Service, id=service_id)
    
    if request.method == 'POST':
        appointment_date = request.POST.get('appointment_date')
        appointment_time = request.POST.get('appointment_time')
        attendant_id = request.POST.get('attendant', '1')  # Default to attendant 1
        
        if appointment_date and appointment_time:
            # Check for existing appointments at the same time slot
            existing_appointments = Appointment.objects.filter(
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                attendant_id=attendant_id,
                status__in=['pending', 'confirmed']
            ).count()
            
            # Maximum 3 patients per time slot
            if existing_appointments >= 3:
                messages.error(request, 'This time slot is fully booked. Please choose another time.')
                context = {
                    'service': service,
                }
                return render(request, 'appointments/book_service.html', context)
            
            # Get the attendant
            attendant = get_object_or_404(Attendant, id=attendant_id)
            
            # Generate transaction ID
            import uuid
            transaction_id = str(uuid.uuid4())[:8].upper()
            
            appointment = Appointment.objects.create(
                patient=request.user,
                service=service,
                attendant=attendant,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                status='pending',
                transaction_id=transaction_id
            )
            
            # Create notification
            Notification.objects.create(
                type='appointment',
                appointment_id=appointment.id,
                title='Appointment Booked',
                message=f'Your {service.service_name} appointment has been booked for {appointment_date} at {appointment_time}. Transaction ID: {transaction_id}',
                patient=request.user
            )
            
            # Send SMS confirmation
            sms_result = send_appointment_sms(appointment, 'confirmation')
            if sms_result['success']:
                messages.success(request, f'Appointment booked successfully! SMS confirmation sent. Transaction ID: {transaction_id}')
            else:
                messages.success(request, f'Appointment booked successfully! (SMS notification failed) Transaction ID: {transaction_id}')
            return redirect('appointments:my_appointments')
        else:
            messages.error(request, 'Please fill in all required fields.')
    
    context = {
        'service': service,
    }
    
    return render(request, 'appointments/book_service.html', context)


@login_required
def book_product(request, product_id):
    """Book a product pre-order"""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        appointment_date = request.POST.get('appointment_date')
        appointment_time = request.POST.get('appointment_time')
        
        if appointment_date and appointment_time:
            # Get the default attendant for product pre-orders
            attendant = get_object_or_404(Attendant, id=1)
            
            appointment = Appointment.objects.create(
                patient=request.user,
                product=product,
                attendant=attendant,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                status='pending'
            )
            
            # Create notification
            Notification.objects.create(
                type='appointment',
                appointment_id=appointment.id,
                title='Product Pre-Ordered',
                message=f'Your {product.product_name} has been pre-ordered for pickup on {appointment_date} at {appointment_time}',
                patient=request.user
            )
            
            # Send SMS confirmation
            sms_result = send_appointment_sms(appointment, 'confirmation')
            if sms_result['success']:
                messages.success(request, 'Product pre-ordered successfully! SMS confirmation sent.')
            else:
                messages.success(request, 'Product pre-ordered successfully! (SMS notification failed)')
            return redirect('appointments:my_appointments')
        else:
            messages.error(request, 'Please fill in all required fields.')
    
    context = {
        'product': product,
    }
    
    return render(request, 'appointments/book_product.html', context)


@login_required
def book_package(request, package_id):
    """Book a package"""
    package = get_object_or_404(Package, id=package_id)
    
    if request.method == 'POST':
        appointment_date = request.POST.get('appointment_date')
        appointment_time = request.POST.get('appointment_time')
        attendant_id = request.POST.get('attendant', '1')  # Default to attendant 1
        
        if appointment_date and appointment_time:
            # Check for existing appointments at the same time slot
            existing_appointments = Appointment.objects.filter(
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                attendant_id=attendant_id,
                status__in=['pending', 'confirmed']
            ).count()
            
            # Maximum 3 patients per time slot
            if existing_appointments >= 3:
                messages.error(request, 'This time slot is fully booked. Please choose another time.')
                context = {
                    'package': package,
                }
                return render(request, 'appointments/book_package.html', context)
            
            # Get the attendant
            attendant = get_object_or_404(Attendant, id=attendant_id)
            
            # Generate transaction ID
            import uuid
            transaction_id = str(uuid.uuid4())[:8].upper()
            
            appointment = Appointment.objects.create(
                patient=request.user,
                package=package,
                attendant=attendant,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                status='pending',
                transaction_id=transaction_id
            )
            
            # Create notification
            Notification.objects.create(
                type='appointment',
                appointment_id=appointment.id,
                title='Package Booked',
                message=f'Your {package.package_name} package has been booked for {appointment_date} at {appointment_time}. Transaction ID: {transaction_id}',
                patient=request.user
            )
            
            messages.success(request, f'Package booked successfully! Transaction ID: {transaction_id}')
            return redirect('appointments:my_appointments')
        else:
            messages.error(request, 'Please fill in all required fields.')
    
    context = {
        'package': package,
    }
    
    return render(request, 'appointments/book_package.html', context)


@login_required
def notifications(request):
    """User's notifications"""
    notifications = Notification.objects.filter(patient=request.user).order_by('-created_at')
    
    # Mark notifications as read
    notifications.update(is_read=True)
    
    context = {
        'notifications': notifications,
    }
    
    return render(request, 'appointments/notifications.html', context)


@login_required
def request_cancellation(request, appointment_id):
    """Request cancellation for an appointment"""
    if request.method == 'POST':
        appointment = get_object_or_404(Appointment, id=appointment_id, patient=request.user)
        reason = request.POST.get('reason', '')
        
        # Check if appointment can be cancelled
        if appointment.status not in ['pending', 'confirmed']:
            messages.error(request, 'This appointment cannot be cancelled.')
            return redirect('appointments:my_appointments')
        
        # Create cancellation request
        from .models import CancellationRequest
        
        # Determine appointment type
        appointment_type = 'regular'
        if appointment.package:
            appointment_type = 'package'
        
        cancellation_request = CancellationRequest.objects.create(
            appointment_id=appointment.id,
            appointment_type=appointment_type,
            patient=request.user,
            reason=reason,
            status='pending'
        )
        
        # Create notification for admin
        Notification.objects.create(
            type='cancellation',
            appointment_id=appointment.id,
            title='Cancellation Request',
            message=f'Patient {request.user.full_name} has requested to cancel their appointment for {appointment.get_service_name()} on {appointment.appointment_date} at {appointment.appointment_time}. Reason: {reason}',
            patient=None  # Admin notification
        )
        
        messages.success(request, 'Your cancellation request has been submitted. The admin will review it shortly.')
        return redirect('appointments:my_appointments')
    
    # GET request - show cancellation form
    appointment = get_object_or_404(Appointment, id=appointment_id, patient=request.user)
    
    context = {
        'appointment': appointment,
    }
    
    return render(request, 'appointments/request_cancellation.html', context)


@csrf_exempt
@require_http_methods(["GET"])
def get_notifications_api(request):
    """API endpoint to get notifications (replaces get_notifications.php)"""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Not authenticated'})
    
    try:
        if request.user.user_type == 'admin':
            # For admin, show all notifications
            notifications = Notification.objects.filter(patient__isnull=True).order_by('-created_at')[:10]
        else:
            # For patients, show their notifications
            notifications = Notification.objects.filter(patient=request.user).order_by('-created_at')[:10]
        
        # Count unread notifications
        unread_count = notifications.filter(is_read=False).count()
        
        # Format notifications
        notifications_data = []
        for notification in notifications:
            notifications_data.append({
                'notification_id': notification.id,
                'title': notification.title,
                'message': notification.message,
                'is_read': notification.is_read,
                'created_at_formatted': notification.created_at.strftime('%Y-%m-%d %H:%M')
            })
        
        return JsonResponse({
            'success': True,
            'notifications': notifications_data,
            'unread_count': unread_count
        })
    
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@csrf_exempt
@require_http_methods(["POST"])
def update_notifications_api(request):
    """API endpoint to update notifications (replaces update_notifications.php)"""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Not authenticated'})
    
    try:
        # Handle both JSON and form data
        if request.content_type == 'application/json':
            import json
            data = json.loads(request.body)
            action = data.get('action')
            notification_id = data.get('notification_id')
        else:
            action = request.POST.get('action')
            notification_id = request.POST.get('notification_id')
        
        if action == 'mark_read':
            if notification_id:
                notification = get_object_or_404(Notification, id=notification_id)
                if request.user.user_type == 'admin' or notification.patient == request.user:
                    notification.is_read = True
                    notification.save()
                    return JsonResponse({'success': True})
        
        elif action == 'mark_all_read':
            if request.user.user_type == 'admin':
                Notification.objects.filter(patient__isnull=True).update(is_read=True)
            else:
                Notification.objects.filter(patient=request.user).update(is_read=True)
            return JsonResponse({'success': True})
        
        return JsonResponse({'success': False, 'error': 'Invalid action'})
    
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})