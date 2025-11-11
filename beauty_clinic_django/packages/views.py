from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Package, PackageBooking, PackageAppointment


def packages_list(request):
    """List all packages with filtering"""
    packages = Package.objects.all().order_by('package_name')
    
    # Get filter parameters
    price_filter = request.GET.get('price', '')
    category_filter = request.GET.get('category', '')
    
    # Apply price filter
    if price_filter:
        if price_filter == 'under_2000':
            packages = packages.filter(price__lt=2000)
        elif price_filter == '2000_3000':
            packages = packages.filter(price__gte=2000, price__lt=3000)
        elif price_filter == '3000_4000':
            packages = packages.filter(price__gte=3000, price__lt=4000)
        elif price_filter == 'over_4000':
            packages = packages.filter(price__gte=4000)
    
    # Apply category filter
    if category_filter:
        if category_filter == 'whitening':
            packages = packages.filter(package_name__icontains='whitening')
        elif category_filter == 'ipl':
            packages = packages.filter(package_name__icontains='IPL')
        elif category_filter == 'facial':
            packages = packages.filter(package_name__icontains='facial')
        elif category_filter == 'cavitation':
            packages = packages.filter(package_name__icontains='cavitation')
        elif category_filter == 'laser':
            packages = packages.filter(package_name__icontains='laser')
        elif category_filter == 'infusion':
            packages = packages.filter(package_name__icontains='infusion')
    
    context = {
        'packages': packages,
        'price_filter': price_filter,
        'category_filter': category_filter,
    }
    
    return render(request, 'packages/packages_list.html', context)


def package_detail(request, package_id):
    """Package detail view"""
    package = get_object_or_404(Package, id=package_id)
    
    context = {
        'package': package,
    }
    
    return render(request, 'packages/package_detail.html', context)


@login_required
def my_packages(request):
    """User's package bookings"""
    bookings = PackageBooking.objects.filter(patient=request.user).order_by('-created_at')
    
    context = {
        'bookings': bookings,
    }
    
    return render(request, 'packages/my_packages.html', context)