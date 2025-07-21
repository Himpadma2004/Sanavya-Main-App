from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
import json
from django.utils.text import slugify

# Create your models here.

class CustomerProfile(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    DISEASE_CHOICES = [
        ('DIABETES', 'Diabetes'),
        ('BP', 'High Blood Pressure'),
        ('THYROID', 'Thyroid'),
        ('HEART', 'Heart Disease'),
        ('NONE', 'None'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    height = models.FloatField(validators=[MinValueValidator(0.5), MaxValueValidator(3.0)], help_text='Height in meters', null=True, blank=True)
    weight = models.FloatField(validators=[MinValueValidator(20), MaxValueValidator(300)], help_text='Weight in kg', null=True, blank=True)
    age = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(120)], null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True, blank=True)
    diseases = models.CharField(max_length=100, choices=DISEASE_CHOICES, default='NONE', null=True, blank=True)
    allergies = models.TextField(blank=True, help_text='List any allergies or warnings')
    activity_level = models.CharField(max_length=20, choices=[
        ('sedentary', 'Sedentary'),
        ('lightly_active', 'Lightly Active'),
        ('moderately_active', 'Moderately Active'),
        ('very_active', 'Very Active'),
        ('extremely_active', 'Extremely Active')
    ], default='moderately_active', null=True, blank=True)
    dietary_restrictions = models.JSONField(default=list, blank=True)
    health_goals = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    profile_image = models.ImageField(upload_to='profile_images/', default='profile_images/default.png', blank=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    image = models.ImageField(upload_to='category_images/', null=True, blank=True, help_text='Upload an image for this category.')

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Product(models.Model):
    PRODUCT_TYPES = [
        ('minimally_processed', 'Minimally Processed'),
        ('processed', 'Processed'),
        ('ultra_processed', 'Ultra-Processed'),
    ]
    
    RATING_CHOICES = [
        (1, 'Very Poor'),
        (2, 'Poor'),
        (3, 'Average'),
        (4, 'Good'),
        (5, 'Excellent'),
    ]
    
    VERDICT_CHOICES = [
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('average', 'Average'),
        ('poor', 'Poor'),
        ('bad', 'Bad'),
    ]
    
    # Basic Information
    name = models.CharField(max_length=200)
    barcode = models.CharField(max_length=50, unique=True, default='')
    product_image = models.ImageField(upload_to='product_images/', null=True, blank=True)

    # New fields for category and nutrition tags
    categories = models.ManyToManyField(Category, blank=True, related_name='products', help_text='Select one or more categories for this product.')
    nutrition_tags = models.JSONField(default=list, blank=True, help_text='List of nutrition tags (e.g., High Protein, Low Sugar, High Sodium, etc.)')
    
    # Product Analysis
    product_type = models.CharField(max_length=20, choices=PRODUCT_TYPES, default='processed')
    rating = models.IntegerField(choices=RATING_CHOICES, default=3)
    verdict = models.CharField(max_length=20, choices=VERDICT_CHOICES, default='average')
    nutrition_score = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)], default=50)
    
    # Summary and Description
    short_summary = models.TextField(default='')
    detailed_description = models.TextField(blank=True)
    
    # Health Warnings (stored as JSON for flexibility)
    health_warnings = models.JSONField(default=list, blank=True)
    
    # Nutritional Information (per serving)
    calories = models.FloatField(default=0)
    total_fat = models.FloatField(default=0)
    saturated_fat = models.FloatField(default=0)
    trans_fat = models.FloatField(default=0)
    cholesterol = models.FloatField(default=0)
    sodium = models.FloatField(default=0)
    total_carbohydrates = models.FloatField(default=0)
    dietary_fiber = models.FloatField(default=0)
    total_sugars = models.FloatField(default=0)
    added_sugars = models.FloatField(default=0)
    protein = models.FloatField(default=0)
    vitamin_d = models.FloatField(default=0)
    calcium = models.FloatField(default=0)
    iron = models.FloatField(default=0)
    potassium = models.FloatField(default=0)
    
    # Serving Information
    serving_size = models.CharField(max_length=100, default="1 serving")
    servings_per_container = models.FloatField(default=1)
    
    # Recommendations
    consumption_frequency = models.CharField(max_length=100, default="Moderate consumption")
    nutrition_advice = models.TextField(blank=True)
    health_tips = models.JSONField(default=list, blank=True)
    
    # Healthier Alternatives
    healthier_alternatives = models.JSONField(default=list, blank=True)
    
    # Ingredient Analysis
    ingredients = models.JSONField(default=list, blank=True)
    harmful_ingredients = models.JSONField(default=list, blank=True)
    beneficial_ingredients = models.JSONField(default=list, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.barcode})"
    
    def get_rating_display_text(self):
        return dict(self.RATING_CHOICES)[self.rating]
    
    def get_verdict_color(self):
        color_map = {
            'excellent': '#28a745',
            'good': '#20c997',
            'average': '#ffc107',
            'poor': '#fd7e14',
            'bad': '#dc3545'
        }
        return color_map.get(self.verdict, '#6c757d')
    
    def get_nutrition_score_color(self):
        if self.nutrition_score >= 80:
            return '#28a745'
        elif self.nutrition_score >= 60:
            return '#20c997'
        elif self.nutrition_score >= 40:
            return '#ffc107'
        elif self.nutrition_score >= 20:
            return '#fd7e14'
        else:
            return '#dc3545'
    
    def get_health_warnings_display(self):
        return self.health_warnings if isinstance(self.health_warnings, list) else []
    
    def get_health_tips_display(self):
        return self.health_tips if isinstance(self.health_tips, list) else []
    
    def get_healthier_alternatives_display(self):
        return self.healthier_alternatives if isinstance(self.healthier_alternatives, list) else []
    
    def get_ingredients_display(self):
        return self.ingredients if isinstance(self.ingredients, list) else []
    
    def get_harmful_ingredients_display(self):
        return self.harmful_ingredients if isinstance(self.harmful_ingredients, list) else []
    
    def get_beneficial_ingredients_display(self):
        return self.beneficial_ingredients if isinstance(self.beneficial_ingredients, list) else []

class MissingProductRequest(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('RESOLVED', 'Resolved'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    barcode_number = models.CharField(max_length=50)
    product_name = models.CharField(max_length=200)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.product_name} ({self.barcode_number})"

class UserProfile(models.Model):
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]
    ACTIVITY_CHOICES = [
        ('sedentary', 'Sedentary (little to no exercise)'),
        ('lightly-active', 'Lightly Active (light exercise 1-3 days/week)'),
        ('moderately-active', 'Moderately Active (moderate exercise 3-5 days/week)'),
        ('very-active', 'Very Active (hard exercise 6-7 days/week)'),
        ('extremely-active', 'Extremely Active (very hard exercise, physical job)'),
    ]
    DIET_CHOICES = [
        ('vegetarian', 'Vegetarian'),
        ('non-vegetarian', 'Non-Vegetarian'),
        ('vegan', 'Vegan'),
    ]
    CONDITION_CHOICES = [
        ('diabetes', 'Diabetes'),
        ('hypertension', 'Hypertension'),
        ('heart-disease', 'Heart Disease'),
        ('thyroid', 'Thyroid Disorder'),
        ('kidney-disease', 'Kidney Disease'),
        ('liver-disease', 'Liver Disease'),
        ('obesity', 'Obesity'),
        ('none', 'None of the above'),
    ]
    ALLERGY_CHOICES = [
        ('nuts', 'Nuts'),
        ('dairy', 'Dairy'),
        ('gluten', 'Gluten'),
        ('eggs', 'Eggs'),
        ('seafood', 'Seafood'),
        ('soy', 'Soy'),
        ('none', 'No known allergies'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='user_profile')
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    dob = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    phone_number = models.CharField(max_length=15, blank=True, null=True, help_text='Mobile number (optional)')
    height = models.PositiveIntegerField(help_text='Height in cm', null=True, blank=True)
    weight = models.FloatField(help_text='Weight in kg', null=True, blank=True)
    activity_level = models.CharField(max_length=20, choices=ACTIVITY_CHOICES)
    diet_type = models.CharField(max_length=20, choices=DIET_CHOICES)
    conditions = models.JSONField(default=list, blank=True)
    allergies = models.JSONField(default=list, blank=True)
    goals = models.TextField(blank=True)
    is_complete = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    profile_image = models.ImageField(upload_to='profile_images/', default='profile_images/default.png', blank=True)

    def __str__(self):
        return f"{self.user.username} Profile"

class ProductHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(null=True, blank=True)
    scanned_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} scanned {self.product.name} at {self.scanned_at}"

class HealthForm(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='health_form')
    blood_group = models.CharField(max_length=5, blank=True)
    medical_history = models.TextField(blank=True, help_text="Any past or ongoing medical conditions.")
    is_diabetic = models.BooleanField(default=False)
    has_high_blood_pressure = models.BooleanField(default=False)
    has_heart_issues = models.BooleanField(default=False)
    has_kidney_issues = models.BooleanField(default=False)
    medications = models.TextField(blank=True, help_text="List any current medications.")
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=15, blank=True)
    
    def __str__(self):
        return f"Health Form for {self.user.username}"
