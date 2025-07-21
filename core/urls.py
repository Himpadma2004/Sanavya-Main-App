from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('', views.landing, name='landing'),
    path('register/', views.register, name='register'),
    path('profile/setup/', views.profile_setup, name='profile_setup'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('scan/', views.scan_barcode, name='scan_barcode'),
    path('scan-ingredients/', views.scan_ingredients, name='scan_ingredients'),
    path('missing-product/', views.submit_missing_product, name='submit_missing_product'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/add-product/', views.add_product, name='add_product'),
    path('admin/resolve-missing-product/<int:pk>/', views.resolve_missing_product, name='resolve_missing_product'),
    path('profile/', views.user_profile, name='user_profile'),
    path('product/<int:product_id>/', views.product_result, name='product_result'),
    path('complete-profile/', views.complete_profile, name='complete_profile'),
    path('health-form/', views.health_form, name='health_form'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('scan-history/', views.scan_history, name='scan_history'),
    path('rate-product/<int:history_id>/', views.rate_product, name='rate_product'),
    path('profile/update-image/', views.update_profile_image, name='update_profile_image'),
    path('store/category/<str:category_name>/', views.category_products, name='category_products'),
    path('logout/', LogoutView.as_view(next_page='landing'), name='logout'),
] 