from django.db import models
from django.conf import settings
from django.utils import timezone

class Appointment(models.Model):
    """Appointment model"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    
    # Foreign Keys
    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='appointments')
    attendant = models.ForeignKey('accounts.Attendant', on_delete=models.CASCADE, related_name='appointments')
    service = models.ForeignKey('services.Service', on_delete=models.CASCADE, related_name='appointments', blank=True, null=True)
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, related_name='appointments', blank=True, null=True)
    package = models.ForeignKey('packages.Package', on_delete=models.CASCADE, related_name='appointments', blank=True, null=True)
    
    class Meta:
        db_table = 'appointments'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Appointment {self.id} - {self.patient.get_full_name()}"
    
    def get_service_name(self):
        """Get the name of the service, product, or package"""
        if self.service:
            return self.service.service_name
        elif self.product:
            return self.product.product_name
        elif self.package:
            return self.package.package_name
        else:
            return "No service assigned"

class CancellationRequest(models.Model):
    """Cancellation request model"""
    APPOINTMENT_TYPE_CHOICES = [
        ('regular', 'Regular'),
        ('package', 'Package'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    appointment_id = models.IntegerField()
    appointment_type = models.CharField(max_length=10, choices=APPOINTMENT_TYPE_CHOICES)
    reason = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Foreign Keys
    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cancellation_requests')
    
    class Meta:
        db_table = 'cancellation_requests'
    
    def __str__(self):
        return f"Cancellation Request {self.id} - {self.patient.get_full_name()}"

class Feedback(models.Model):
    """Feedback model"""
    rating = models.IntegerField()
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Foreign Keys
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name='feedback')
    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='feedback')
    
    class Meta:
        db_table = 'feedback'
    
    def __str__(self):
        return f"Feedback {self.id} - Rating: {self.rating}"

class Notification(models.Model):
    """Notification model"""
    TYPE_CHOICES = [
        ('appointment', 'Appointment'),
        ('package', 'Package'),
        ('confirmation', 'Confirmation'),
        ('cancellation', 'Cancellation'),
        ('reschedule', 'Reschedule'),
    ]
    
    type = models.CharField(max_length=15, choices=TYPE_CHOICES)
    appointment_id = models.IntegerField(blank=True, null=True)
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Foreign Keys
    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications', blank=True, null=True)
    
    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Notification {self.id} - {self.title}"

class Request(models.Model):
    """Request model"""
    TYPE_CHOICES = [
        ('reschedule', 'Reschedule'),
        ('cancellation', 'Cancellation'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('denied', 'Denied'),
    ]
    
    type = models.CharField(max_length=15, choices=TYPE_CHOICES)
    requested_date = models.DateField(blank=True, null=True)
    requested_time = models.TimeField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    admin_response_at = models.DateTimeField(blank=True, null=True)
    
    # Foreign Keys
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name='requests')
    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='requests')
    admin = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, related_name='admin_requests', blank=True, null=True)
    
    class Meta:
        db_table = 'requests'
    
    def __str__(self):
        return f"Request {self.id} - {self.type}"

class ClosedDay(models.Model):
    """Closed day model"""
    date = models.DateField(unique=True)
    reason = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'closed_days'
        ordering = ['-date']
    
    def __str__(self):
        return f"Closed Day - {self.date}"

class SMSTemplate(models.Model):
    """SMS Template model for customizable message templates"""
    TEMPLATE_TYPE_CHOICES = [
        ('confirmation', 'Appointment Confirmation'),
        ('reminder', 'Appointment Reminder'),
        ('cancellation', 'Cancellation Notification'),
        ('package_confirmation', 'Package Confirmation'),
        ('custom', 'Custom Template'),
    ]
    
    name = models.CharField(max_length=100, help_text="Template name for easy identification")
    template_type = models.CharField(max_length=30, choices=TEMPLATE_TYPE_CHOICES)
    subject = models.CharField(max_length=200, blank=True, help_text="Optional subject line")
    message = models.TextField(help_text="Message template with variables like {patient_name}, {appointment_date}, {appointment_time}, {service_name}")
    is_active = models.BooleanField(default=True, help_text="Whether this template is currently active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='created_sms_templates')
    
    class Meta:
        db_table = 'sms_templates'
        ordering = ['template_type', 'name']
        unique_together = ['template_type', 'name']
        verbose_name = 'SMS Template'
        verbose_name_plural = 'SMS Templates'
    
    def __str__(self):
        return f"{self.get_template_type_display()} - {self.name}"
    
    def get_available_variables(self):
        """Return list of available variables for this template type"""
        variables = {
            'confirmation': [
                '{patient_name}', '{appointment_date}', '{appointment_time}', 
                '{service_name}', '{clinic_name}', '{clinic_phone}', '{clinic_address}'
            ],
            'reminder': [
                '{patient_name}', '{appointment_date}', '{appointment_time}', 
                '{service_name}', '{clinic_name}', '{clinic_phone}'
            ],
            'cancellation': [
                '{patient_name}', '{appointment_date}', '{appointment_time}', 
                '{service_name}', '{cancellation_reason}', '{clinic_name}', '{clinic_phone}'
            ],
            'package_confirmation': [
                '{patient_name}', '{package_name}', '{package_price}', 
                '{package_sessions}', '{package_duration}', '{clinic_name}', '{clinic_phone}'
            ],
            'custom': [
                '{patient_name}', '{appointment_date}', '{appointment_time}', 
                '{service_name}', '{package_name}', '{clinic_name}', '{clinic_phone}', '{clinic_address}'
            ]
        }
        return variables.get(self.template_type, variables['custom'])

class SMSHistory(models.Model):
    """Model to store SMS sending history"""
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_sms')
    phone_number = models.CharField(max_length=15)
    message = models.TextField()
    template_used = models.ForeignKey(SMSTemplate, on_delete=models.SET_NULL, null=True, blank=True, related_name='sent_messages')
    status = models.CharField(max_length=20, choices=[
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('pending', 'Pending')
    ], default='sent')
    message_id = models.CharField(max_length=100, blank=True, null=True)
    api_response = models.JSONField(blank=True, null=True)
    sent_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'sms_history'
        ordering = ['-sent_at']
        verbose_name = 'SMS History'
        verbose_name_plural = 'SMS Histories'
    
    def __str__(self):
        return f"SMS to {self.phone_number} - {self.sent_at.strftime('%Y-%m-%d %H:%M')}"
    
    @property
    def formatted_sent_at(self):
        """Return formatted timestamp"""
        return self.sent_at.strftime('%Y-%m-%d %H:%M:%S')
    
    @property
    def time_ago(self):
        """Return human-readable time ago"""
        now = timezone.now()
        diff = now - self.sent_at
        
        if diff.days > 0:
            return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours > 1 else ''} ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
        else:
            return "Just now"