from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Service, ServiceCategory
from .forms import ServiceForm


def services_list(request):
    """List all services with optional category filtering"""
    category_id = request.GET.get('category')
    
    if category_id:
        services = Service.objects.filter(category_id=category_id).order_by('service_name')
        category = get_object_or_404(ServiceCategory, id=category_id)
    else:
        services = Service.objects.all().order_by('service_name')
        category = None
    
    categories = ServiceCategory.objects.all()
    
    context = {
        'services': services,
        'categories': categories,
        'selected_category': category,
    }
    
    return render(request, 'services/services_list.html', context)


def service_detail(request, service_id):
    """Service detail view"""
    service = get_object_or_404(Service, id=service_id)
    
    context = {
        'service': service,
    }
    
    return render(request, 'services/service_detail.html', context)


@login_required
def upload_service(request):
    """Upload a new service with image"""
    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES)
        if form.is_valid():
            service = form.save()
            messages.success(request, f'Service "{service.service_name}" has been added successfully!')
            return redirect('services:detail', service_id=service.id)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ServiceForm()
    
    context = {
        'form': form,
    }
    
    return render(request, 'services/upload_service.html', context)