from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse, Http404
from .models import CustomerProfile, Product, MissingProductRequest, UserProfile, ProductHistory, HealthForm, Category
from .forms import (
    UserRegistrationForm, CustomerProfileForm, BarcodeScanForm,
    MissingProductForm, ProductForm, CompleteProfileForm, HealthForm
)
import cv2
import numpy as np
from pyzbar.pyzbar import decode
from PIL import Image
import io
from django.contrib.auth.models import User
from datetime import datetime
import json
from django.views.decorators.csrf import csrf_exempt
from pyzbar import pyzbar
import os
from django.conf import settings

def is_admin(user):
    return user.is_staff

def landing(request):
    """Landing page for all users"""
    return render(request, 'core/landing.html', {}, content_type='text/html')

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully! Please complete your profile.')
            return redirect('profile_setup')
    else:
        form = UserRegistrationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def profile_setup(request):
    try:
        profile = request.user.user_profile
        if profile.is_complete:
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        profile = None
    if request.method == 'POST':
        form = CompleteProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.is_complete = True
            profile.save()
            messages.success(request, 'Profile created successfully!')
            return redirect('dashboard')
    else:
        form = CompleteProfileForm(instance=profile)
    return render(request, 'core/profile_setup.html', {'form': form})

@login_required
def dashboard(request):
    try:
        profile = request.user.user_profile
    except UserProfile.DoesNotExist:
        return redirect('profile_setup')

    bmi = None
    if profile.weight and profile.height:
        bmi = round(profile.weight / ((profile.height / 100) ** 2), 1)

    calories_goal = None
    if profile.weight and profile.height and profile.dob:
        from datetime import date
        today = date.today()
        age = today.year - profile.dob.year - ((today.month, today.day) < (profile.dob.month, profile.dob.day))
        if profile.gender == 'male':
            bmr = 88.362 + (13.397 * profile.weight) + (4.799 * profile.height) - (5.677 * age)
        else:
            bmr = 447.593 + (9.247 * profile.weight) + (3.098 * profile.height) - (4.330 * age)
        activity_multipliers = {
            'sedentary': 1.2,
            'lightly-active': 1.375,
            'moderately-active': 1.55,
            'very-active': 1.725,
            'extremely-active': 1.9,
        }
        multiplier = activity_multipliers.get(profile.activity_level, 1.55)
        calories_goal = round(bmr * multiplier)

    recent_scans = ProductHistory.objects.filter(user=request.user).select_related('product').order_by('-scanned_at')[:5]
    total_scans = ProductHistory.objects.filter(user=request.user).count()

    search_query = request.GET.get('q', '').strip()
    categories = Category.objects.all()
    category_products = []
    for category in categories:
        products = category.products.all()
        if search_query:
            products = products.filter(name__icontains=search_query)
        category_products.append({
            'category': category,
            'products': products,
        })

    context = {
        'profile': profile,
        'user': request.user,
        'bmi': bmi,
        'calories_goal': calories_goal,
        'recent_scans': recent_scans,
        'total_scans': total_scans,
        'category_products': category_products,
        'search_query': search_query,
    }
    return render(request, 'core/dashboard.html', context)

@login_required
def scan_barcode(request):
    if request.method == 'POST':
        barcode_data = None
        
        if 'barcode_data' in request.POST:
            barcode_data = request.POST.get('barcode_data').strip()
        elif 'barcode_number' in request.POST:
            barcode_data = request.POST.get('barcode_number').strip()
        
        elif 'barcode_image' in request.FILES:
            uploaded_file = request.FILES['barcode_image']
            
            image_data = uploaded_file.read()
            nparr = np.frombuffer(image_data, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is not None:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                barcodes = pyzbar.decode(gray)
                
                if barcodes:
                    barcode_data = barcodes[0].data.decode('utf-8')
                else:
                    messages.error(request, 'No barcode found in the uploaded image. Please try again.')
                    return redirect('scan_barcode')
            else:
                messages.error(request, 'Invalid image format. Please upload a valid image.')
                return redirect('scan_barcode')
        
        if barcode_data:
            try:
                product = Product.objects.get(barcode=barcode_data)
                return redirect('product_result', product_id=product.id)
            except Product.DoesNotExist:
                messages.warning(request, f'Product with barcode {barcode_data} not found in our database. We will add it soon!')
                return redirect('dashboard')
        else:
            messages.error(request, 'No barcode data provided. Please try again.')
            return redirect('scan_barcode')
    
    return render(request, 'core/scan.html')

@login_required
def product_result(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # Record the scan in ProductHistory
    ProductHistory.objects.create(
        user=request.user,
        product=product
    )
    
    context = {
        'product': product,
        'user': request.user
    }
    return render(request, 'core/product_result.html', context)

@login_required
def scan_ingredients(request):
    if request.method == 'POST':
        ingredients_text = request.POST.get('ingredients', '').strip()
        
        if ingredients_text:
            # For now, just show a simple analysis
            # In a real implementation, you'd analyze the ingredients
            ingredients_list = [ing.strip() for ing in ingredients_text.split(',')]
            
            context = {
                'ingredients': ingredients_list,
                'analysis': {
                    'total_ingredients': len(ingredients_list),
                    'harmful_count': len([i for i in ingredients_list if any(harmful in i.lower() for harmful in ['sugar', 'syrup', 'artificial', 'preservative'])]),
                    'beneficial_count': len([i for i in ingredients_list if any(beneficial in i.lower() for beneficial in ['fiber', 'protein', 'vitamin', 'mineral'])]),
                }
            }
            return render(request, 'core/ingredient_analysis.html', context)
        else:
            messages.error(request, 'Please enter ingredients to analyze.')
            return redirect('scan')
    
    return redirect('scan')

@login_required
def complete_profile(request):
    try:
        profile = CustomerProfile.objects.get(user=request.user)
        form = CustomerProfileForm(instance=profile)
    except CustomerProfile.DoesNotExist:
        form = CustomerProfileForm()
    
    if request.method == 'POST':
        try:
            profile = CustomerProfile.objects.get(user=request.user)
            form = CustomerProfileForm(request.POST, request.FILES, instance=profile)
        except CustomerProfile.DoesNotExist:
            form = CustomerProfileForm(request.POST, request.FILES)
        
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()
            messages.success(request, 'Profile completed successfully!')
            return redirect('dashboard')
    
    return render(request, 'core/complete_profile.html', {'form': form})

@login_required
def health_form(request):
    try:
        health_data = HealthForm.objects.get(user=request.user)
        form = HealthForm(instance=health_data)
    except HealthForm.DoesNotExist:
        form = HealthForm()
    
    if request.method == 'POST':
        try:
            health_data = HealthForm.objects.get(user=request.user)
            form = HealthForm(request.POST, instance=health_data)
        except HealthForm.DoesNotExist:
            form = HealthForm(request.POST)
        
        if form.is_valid():
            health_data = form.save(commit=False)
            health_data.user = request.user
            health_data.save()
            messages.success(request, 'Health information saved successfully!')
            return redirect('dashboard')
    
    return render(request, 'core/health_form.html', {'form': form})

@login_required
def user_profile(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        profile = None

    from .forms import CompleteProfileForm
    if request.method == 'POST' and profile:
        form = CompleteProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('user_profile')
    else:
        form = CompleteProfileForm(instance=profile)

    context = {
        'profile': profile,
        'user': request.user,
        'form': form,
    }
    return render(request, 'core/user_profile.html', context)

@login_required
def update_profile_image(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('user_profile')

    if request.method == 'POST' and 'profile_image' in request.FILES:
        profile.profile_image = request.FILES['profile_image']
        profile.save()
    return redirect('user_profile')

@login_required
def edit_profile(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
        form = UserProfileForm(instance=profile)
    except UserProfile.DoesNotExist:
        form = UserProfileForm()
    
    if request.method == 'POST':
        try:
            profile = UserProfile.objects.get(user=request.user)
            form = UserProfileForm(request.POST, request.FILES, instance=profile)
        except UserProfile.DoesNotExist:
            form = UserProfileForm(request.POST, request.FILES)
        
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('user_profile')
    
    return render(request, 'core/edit_profile.html', {'form': form})

@user_passes_test(is_admin)
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')
    
    total_users = User.objects.count()
    total_products = Product.objects.count()
    recent_products = Product.objects.order_by('-created_at')[:5]
    
    context = {
        'total_users': total_users,
        'total_products': total_products,
        'recent_products': recent_products,
    }
    return render(request, 'core/admin_dashboard.html', context)

@user_passes_test(is_admin)
def add_product(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('dashboard')

    from .forms import ProductForm
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.categories = form.cleaned_data['categories']
            product.nutrition_tags = form.cleaned_data['nutrition_tags']
            product.save()
            messages.success(request, 'Product added successfully!')
            return redirect('admin_dashboard')
    else:
        form = ProductForm()
    return render(request, 'core/add_product.html', {'form': form})

def submit_missing_product(request):
    pass

@user_passes_test(is_admin)
def resolve_missing_product(request, pk):
    missing_product = get_object_or_404(MissingProductRequest, pk=pk)
    from .forms import ProductForm
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.categories = form.cleaned_data['categories']
            product.nutrition_tags = form.cleaned_data['nutrition_tags']
            product.save()
            missing_product.status = 'RESOLVED'
            missing_product.save()
            messages.success(request, 'Product added and request resolved!')
            return redirect('admin_dashboard')
    else:
        form = ProductForm(initial={'name': missing_product.product_name})
    return render(request, 'core/resolve_missing_product.html', {'form': form, 'missing_product': missing_product})

@login_required
def scan_history(request):
    """Display user's scan history with pagination"""
    from django.core.paginator import Paginator
    
    # Get user's scan history
    scan_history = ProductHistory.objects.filter(user=request.user).select_related('product').order_by('-scanned_at')
    
    # Pagination
    paginator = Paginator(scan_history, 20)  # 20 items per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics
    total_scans = scan_history.count()
    unique_products = scan_history.values('product').distinct().count()
    
    # Recent scans (last 5)
    recent_scans = scan_history[:5]
    
    context = {
        'page_obj': page_obj,
        'total_scans': total_scans,
        'unique_products': unique_products,
        'recent_scans': recent_scans,
    }
    
    return render(request, 'core/scan_history.html', context)

@login_required
def rate_product(request, history_id):
    """Allow users to rate products they've scanned"""
    if request.method == 'POST':
        history = get_object_or_404(ProductHistory, id=history_id, user=request.user)
        rating = request.POST.get('rating')
        
        if rating and rating.isdigit():
            rating = int(rating)
            if 1 <= rating <= 5:
                history.rating = rating
                history.save()
                messages.success(request, f'Thank you for rating {history.product.name}!')
            else:
                messages.error(request, 'Rating must be between 1 and 5.')
        else:
            messages.error(request, 'Invalid rating provided.')
    
    return redirect('scan_history')

@login_required
def category_products(request, category_name):
    from .models import Category
    # Try to get the category by slug
    try:
        category = Category.objects.get(slug=category_name)
        display_name = category.name
    except Category.DoesNotExist:
        messages.error(request, f"Category '{category_name}' does not exist.")
        return redirect('dashboard')

    # Get all products in this category
    products = Product.objects.filter(categories=category)
    context = {
        'category_name': display_name,
        'products': products,
    }
    return render(request, 'core/category_products.html', context)
