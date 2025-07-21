from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import CustomerProfile, Product, MissingProductRequest, UserProfile, HealthForm
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout

CATEGORY_CHOICES = [
    ('Biscuit', 'Biscuit'),
    ('Chocolate', 'Chocolate'),
    ('Chips', 'Chips'),
    ('High Protein', 'High Protein'),
    ('Candy', 'Candy'),
    ('Beverage', 'Beverage'),
    ('Cereal', 'Cereal'),
    ('Dairy', 'Dairy'),
    ('Other', 'Other'),
]
NUTRITION_TAG_CHOICES = [
    ('High Protein', 'High Protein'),
    ('Low Protein', 'Low Protein'),
    ('High Sodium', 'High Sodium'),
    ('Low Sodium', 'Low Sodium'),
    ('High Potassium', 'High Potassium'),
    ('Low Potassium', 'Low Potassium'),
    ('High Sugar', 'High Sugar'),
    ('Low Sugar', 'Low Sugar'),
    ('High Fat', 'High Fat'),
    ('Low Fat', 'Low Fat'),
]

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    is_staff = forms.BooleanField(required=False, initial=False, widget=forms.HiddenInput())

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2', 'is_staff')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

class CustomerProfileForm(forms.ModelForm):
    class Meta:
        model = CustomerProfile
        fields = ('height', 'weight', 'age', 'gender', 'diseases', 'allergies')
        widgets = {
            'allergies': forms.Textarea(attrs={'rows': 3}),
        }

class BarcodeScanForm(forms.Form):
    barcode_image = forms.ImageField(required=False)
    barcode_number = forms.CharField(max_length=50, required=False)

    def clean(self):
        cleaned_data = super().clean()
        barcode_image = cleaned_data.get('barcode_image')
        barcode_number = cleaned_data.get('barcode_number')

        if not barcode_image and not barcode_number:
            raise forms.ValidationError("Please either upload a barcode image or enter the barcode number.")

        return cleaned_data

class MissingProductForm(forms.ModelForm):
    class Meta:
        model = MissingProductRequest
        fields = ('product_name',)
        widgets = {
            'product_name': forms.TextInput(attrs={'placeholder': 'Enter product name'}),
        }

class ProductForm(forms.ModelForm):
    barcode_numbers = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Enter barcode numbers, one per line'}),
        help_text='Enter barcode numbers, one per line'
    )

    categories = forms.MultipleChoiceField(
        choices=CATEGORY_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        help_text='Select one or more categories.'
    )
    nutrition_tags = forms.MultipleChoiceField(
        choices=NUTRITION_TAG_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        help_text='Select nutrition tags (multiple allowed).'
    )

    class Meta:
        model = Product
        fields = ('name', 'barcode_numbers', 'categories', 'nutrition_tags', 'calories', 'ingredients')
        widgets = {
            'ingredients': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_barcode_numbers(self):
        barcode_numbers = self.cleaned_data['barcode_numbers']
        # Convert the text input to a list of barcode numbers
        barcode_list = [barcode.strip() for barcode in barcode_numbers.split('\n') if barcode.strip()]
        return barcode_list

    def clean_categories(self):
        return self.cleaned_data['categories']

    def clean_nutrition_tags(self):
        return self.cleaned_data['nutrition_tags']

class CompleteProfileForm(forms.ModelForm):
    conditions = forms.MultipleChoiceField(
        choices=UserProfile.CONDITION_CHOICES + [('other', 'Other')],
        widget=forms.SelectMultiple,
        required=False
    )
    allergies = forms.MultipleChoiceField(
        choices=UserProfile.ALLERGY_CHOICES + [('other', 'Other')],
        widget=forms.SelectMultiple,
        required=False
    )
    gender = forms.ChoiceField(
        choices=UserProfile.GENDER_CHOICES,
        widget=forms.Select
    )
    diet_type = forms.ChoiceField(
        choices=UserProfile.DIET_CHOICES,
        widget=forms.Select
    )
    activity_level = forms.ChoiceField(
        choices=UserProfile.ACTIVITY_CHOICES,
        widget=forms.Select
    )
    dob = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    phone_number = forms.CharField(
        max_length=15, 
        required=False, 
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your mobile number (optional)',
            'pattern': '[0-9+\-\s()]*'
        })
    )
    profile_image = forms.ImageField(required=False, widget=forms.ClearableFileInput)
    other_conditions = forms.CharField(required=False, label='Other Health Condition(s)')
    other_allergies = forms.CharField(required=False, label='Other Allergy/Allergies')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'row g-3'
        self.helper.label_class = 'form-label'
        self.helper.field_class = 'form-control'

    def clean_conditions(self):
        conditions = self.cleaned_data.get('conditions', [])
        other = self.cleaned_data.get('other_conditions', '').strip()
        if 'other' in conditions and other:
            conditions = [c for c in conditions if c != 'other'] + [other]
        elif 'other' in conditions:
            self.add_error('other_conditions', 'Please specify your other health condition(s).')
        return conditions

    def clean_allergies(self):
        allergies = self.cleaned_data.get('allergies', [])
        other = self.cleaned_data.get('other_allergies', '').strip()
        if 'other' in allergies and other:
            allergies = [a for a in allergies if a != 'other'] + [other]
        elif 'other' in allergies:
            self.add_error('other_allergies', 'Please specify your other allergy/allergies.')
        return allergies

    class Meta:
        model = UserProfile
        fields = [
            'first_name', 'last_name', 'dob', 'gender', 'phone_number', 'height', 'weight',
            'activity_level', 'diet_type', 'conditions', 'allergies', 'goals', 'profile_image',
            'other_conditions', 'other_allergies'
        ]
        widgets = {
            'goals': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell us about your health and fitness goals (optional)'}),
        }

class HealthForm(forms.ModelForm):
    class Meta:
        model = HealthForm
        fields = [
            'blood_group', 'medical_history', 'is_diabetic', 
            'has_high_blood_pressure', 'has_heart_issues', 'has_kidney_issues',
            'medications', 'emergency_contact_name', 'emergency_contact_phone'
        ]
        widgets = {
            'medical_history': forms.Textarea(attrs={'rows': 3}),
            'medications': forms.Textarea(attrs={'rows': 3}),
        } 