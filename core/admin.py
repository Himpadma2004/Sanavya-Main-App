from django.contrib import admin
from django import forms
from django.utils.html import format_html
from .models import CustomerProfile, UserProfile, Product, MissingProductRequest, ProductHistory
from .models import Category

class CategoryAdminForm(forms.ModelForm):
    products = forms.ModelMultipleChoiceField(
        queryset=Product.objects.all(),
        required=False,
        widget=admin.widgets.FilteredSelectMultiple('Products', is_stacked=False),
        help_text='Select products to assign to this category.'
    )

    class Meta:
        model = Category
        fields = ['name', 'slug', 'image', 'products']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['products'].initial = self.instance.products.all()

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
            self.save_m2m()
        return instance

    def save_m2m(self):
        # Set the products for this category
        self.instance.products.set(self.cleaned_data['products'])
        # Also ensure each product has this category in its categories field
        for product in self.cleaned_data['products']:
            if self.instance not in product.categories.all():
                product.categories.add(self.instance)
        # Remove this category from products that were unselected
        for product in Product.objects.exclude(pk__in=[p.pk for p in self.cleaned_data['products']]):
            if self.instance in product.categories.all():
                product.categories.remove(self.instance)
        super().save_m2m()

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    form = CategoryAdminForm
    list_display = ['name', 'slug', 'category_image_thumb']
    search_fields = ['name', 'slug']
    filter_horizontal = []
    fields = ['name', 'slug', 'image', 'products']

    def category_image_thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:40px; border-radius:6px;" />', obj.image.url)
        return "-"
    category_image_thumb.short_description = 'Image'

class ProductAdminForm(forms.ModelForm):
    categories = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(),
        widget=admin.widgets.FilteredSelectMultiple('Categories', is_stacked=False),
        required=False,
        help_text='Select one or more categories for this product.'
    )
    class Meta:
        model = Product
        fields = '__all__'
        widgets = {
            'health_warnings': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter warnings as JSON array, e.g., ["High in sugar", "Contains artificial colors"]'}),
            'health_tips': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter tips as JSON array, e.g., ["Read labels carefully", "Choose lower sugar options"]'}),
            'healthier_alternatives': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter alternatives as JSON array, e.g., ["Whole grain crackers", "Dark chocolate"]'}),
            'ingredients': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter ingredients as JSON array, e.g., ["Flour", "Sugar", "Salt"]'}),
            'harmful_ingredients': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter harmful ingredients as JSON array, e.g., ["High fructose corn syrup", "Artificial colors"]'}),
            'beneficial_ingredients': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter beneficial ingredients as JSON array, e.g., ["Fiber", "Protein", "Vitamins"]'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['categories'].initial = self.instance.categories.all()
    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
            self.save_m2m()
        return instance
    def save_m2m(self):
        self.instance.categories.set(self.cleaned_data['categories'])
        super().save_m2m()

# Custom admin action to assign selected products to a category
def assign_category(modeladmin, request, queryset):
    from django.shortcuts import render, redirect
    from django import forms
    class AssignCategoryForm(forms.Form):
        category = forms.ModelChoiceField(queryset=Category.objects.all(), required=True)
    if 'apply' in request.POST:
        form = AssignCategoryForm(request.POST)
        if form.is_valid():
            category = form.cleaned_data['category']
            for product in queryset:
                product.categories.add(category)
            modeladmin.message_user(request, f"Assigned {queryset.count()} products to category '{category.name}'.")
            return
    else:
        form = AssignCategoryForm()
    return render(request, 'admin/assign_category.html', context={'products': queryset, 'form': form})
assign_category.short_description = 'Assign selected products to a category'

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductAdminForm
    list_display = ['name', 'barcode', 'product_type', 'rating', 'verdict', 'nutrition_score', 'get_verdict_color_display', 'created_at']
    list_filter = ['product_type', 'rating', 'verdict', 'created_at']
    search_fields = ['name', 'barcode', 'short_summary']
    readonly_fields = ['created_at', 'updated_at']
    actions = [assign_category]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'barcode', 'product_image')
        }),
        ('Product Analysis', {
            'fields': ('product_type', 'rating', 'verdict', 'nutrition_score')
        }),
        ('Description', {
            'fields': ('short_summary', 'detailed_description')
        }),
        ('Health Warnings', {
            'fields': ('health_warnings',),
            'description': 'Enter health warnings as a JSON array. Example: ["High in sugar", "Contains artificial colors"]'
        }),
        ('Nutritional Information (Per Serving)', {
            'fields': (
                'serving_size', 'servings_per_container',
                'calories', 'total_fat', 'saturated_fat', 'trans_fat', 'cholesterol',
                'sodium', 'total_carbohydrates', 'dietary_fiber', 'total_sugars', 'added_sugars',
                'protein', 'vitamin_d', 'calcium', 'iron', 'potassium'
            )
        }),
        ('Recommendations', {
            'fields': ('consumption_frequency', 'nutrition_advice', 'health_tips')
        }),
        ('Healthier Alternatives', {
            'fields': ('healthier_alternatives',),
            'description': 'Enter alternatives as a JSON array. Example: ["Whole grain crackers", "Dark chocolate"]'
        }),
        ('Ingredient Analysis', {
            'fields': ('ingredients', 'harmful_ingredients', 'beneficial_ingredients'),
            'description': 'Enter ingredients as JSON arrays. Example: ["Flour", "Sugar", "Salt"]'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_verdict_color_display(self, obj):
        color = obj.get_verdict_color()
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_verdict_display()
        )
    get_verdict_color_display.short_description = 'Verdict'
    
    def save_model(self, request, obj, form, change):
        # Convert string JSON to list if needed
        json_fields = ['health_warnings', 'health_tips', 'healthier_alternatives', 
                      'ingredients', 'harmful_ingredients', 'beneficial_ingredients']
        
        for field in json_fields:
            value = getattr(obj, field)
            if isinstance(value, str) and value.strip():
                import json
                try:
                    setattr(obj, field, json.loads(value))
                except json.JSONDecodeError:
                    pass
        
        super().save_model(request, obj, form, change)

@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'age', 'weight', 'height', 'activity_level', 'created_at']
    list_filter = ['activity_level', 'created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'dob', 'weight', 'height', 'activity_level', 'created_at']
    list_filter = ['activity_level', 'created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(MissingProductRequest)
class MissingProductRequestAdmin(admin.ModelAdmin):
    list_display = ['product_name', 'barcode_number', 'user', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['product_name', 'barcode_number', 'user__username']
    readonly_fields = ['created_at']

@admin.register(ProductHistory)
class ProductHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'rating', 'scanned_at', 'get_product_verdict']
    list_filter = ['scanned_at', 'rating', 'product__verdict', 'product__product_type']
    search_fields = ['user__username', 'user__email', 'product__name', 'product__barcode']
    readonly_fields = ['scanned_at']
    date_hierarchy = 'scanned_at'
    ordering = ['-scanned_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Product Information', {
            'fields': ('product',)
        }),
        ('User Rating', {
            'fields': ('rating',),
            'description': 'User rating for this product (1-5 stars)'
        }),
        ('Scan Information', {
            'fields': ('scanned_at',),
            'classes': ('collapse',)
        }),
    )
    
    def get_product_verdict(self, obj):
        if obj.product:
            color = obj.product.get_verdict_color()
            return format_html(
                '<span style="color: {}; font-weight: bold;">{}</span>',
                color,
                obj.product.get_verdict_display()
            )
        return '-'
    get_product_verdict.short_description = 'Product Verdict'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'product')
