from django.db import migrations

def add_default_categories(apps, schema_editor):
    Category = apps.get_model('core', 'Category')
    defaults = [
        'Biscuit', 'Chocolate', 'Chips', 'High Protein', 'Candy', 'Beverage', 'Cereal', 'Dairy', 'Other'
    ]
    for name in defaults:
        Category.objects.get_or_create(name=name)

class Migration(migrations.Migration):
    dependencies = [
        ('core', '0009_category_image'),
    ]
    operations = [
        migrations.RunPython(add_default_categories),
    ] 