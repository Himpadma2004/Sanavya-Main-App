from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from core.models import Product
import json
import csv
import re
from decimal import Decimal


class Command(BaseCommand):
    help = 'Import products from various data formats'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            help='Path to the data file (CSV, JSON, or TXT)',
        )
        parser.add_argument(
            '--format',
            type=str,
            choices=['csv', 'json', 'structured_text'],
            default='structured_text',
            help='Format of the input data',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be imported without actually importing',
        )

    def handle(self, *args, **options):
        if options['file']:
            self.import_from_file(options['file'], options['format'], options['dry_run'])
        else:
            # Import sample data directly
            self.import_sample_data(options['dry_run'])

    def import_sample_data(self, dry_run=False):
        """Import the sample Amul Butter data provided by the user"""
        sample_products = [
            {
                'name': 'Amul Butter',
                'barcode': '8901262010085',
                'rating': 3,
                'verdict': 'average',
                'nutrition_score': 60,
                'product_type': 'processed',
                'short_summary': 'Processed but natural butter made from milk fat, high in saturated fat.',
                'detailed_description': 'Amul Butter is a dairy product made from milk fat. While it is natural, it is high in saturated fat and should be consumed in moderation.',
                'health_warnings': [
                    'High in saturated fat',
                    'May contribute to cholesterol increase if consumed excessively'
                ],
                'calories': 720,
                'total_fat': 80,
                'saturated_fat': 50,
                'cholesterol': 210,
                'serving_size': '100g',
                'healthier_alternatives': [
                    'Nut-based spreads (Almond butter)',
                    'Olive oil-based spreads'
                ],
                'nutrition_advice': 'Small quantities are fine.',
                'consumption_frequency': 'Use sparingly, especially if you have heart health concerns.',
                'health_tips': [
                    'Look for lower-fat or clarified options like ghee',
                    'Use in small quantities for flavoring',
                    'Consider plant-based alternatives for daily use'
                ],
                'ingredients': ['Milk fat', 'Salt'],
                'harmful_ingredients': ['High saturated fat content'],
                'beneficial_ingredients': ['Natural milk fat', 'Vitamin A', 'Vitamin D']
            }
        ]
        
        self.import_products_data(sample_products, dry_run)

    def import_from_file(self, file_path, format_type, dry_run=False):
        """Import products from a file"""
        try:
            if format_type == 'csv':
                products = self.parse_csv(file_path)
            elif format_type == 'json':
                products = self.parse_json(file_path)
            elif format_type == 'structured_text':
                products = self.parse_structured_text(file_path)
            else:
                self.stdout.write(
                    self.style.ERROR(f'Unsupported format: {format_type}')
                )
                return

            self.import_products_data(products, dry_run)

        except FileNotFoundError:
            self.stdout.write(
                self.style.ERROR(f'File not found: {file_path}')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error importing from file: {str(e)}')
            )

    def parse_csv(self, file_path):
        """Parse CSV file with product data"""
        products = []
        with open(file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                product = self.convert_csv_row_to_product(row)
                if product:
                    products.append(product)
        return products

    def parse_json(self, file_path):
        """Parse JSON file with product data"""
        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)

    def parse_structured_text(self, file_path):
        """Parse structured text file with product data"""
        products = []
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
            # Split by product sections (you can customize this based on your format)
            product_sections = content.split('\n\n')
            for section in product_sections:
                if section.strip():
                    product = self.parse_product_section(section)
                    if product:
                        products.append(product)
        return products

    def parse_product_section(self, section):
        """Parse a single product section from structured text"""
        lines = section.strip().split('\n')
        product = {}
        
        # Extract product name and barcode
        if lines:
            first_line = lines[0]
            barcode_match = re.search(r'Barcode:\s*(\d+)', first_line)
            if barcode_match:
                product['barcode'] = barcode_match.group(1)
                product['name'] = first_line.split('(Barcode:')[0].strip()
        
        # Parse the rest of the section
        current_section = None
        for line in lines[1:]:
            line = line.strip()
            if not line:
                continue
                
            if line.startswith('(a.)'):
                current_section = 'rating'
            elif line.startswith('(b.)'):
                current_section = 'health_warnings'
            elif line.startswith('(c.)'):
                current_section = 'nutrition'
            elif line.startswith('(d.)'):
                current_section = 'overall'
            elif line.startswith('(e.)'):
                current_section = 'alternatives'
            elif line.startswith('(f.)'):
                current_section = 'recommendations'
            else:
                self.process_section_line(line, current_section, product)
        
        return product if product.get('name') and product.get('barcode') else None

    def process_section_line(self, line, section, product):
        """Process a line based on the current section"""
        if section == 'rating':
            if '3/5' in line:
                product['rating'] = 3
            elif '4/5' in line:
                product['rating'] = 4
            elif '5/5' in line:
                product['rating'] = 5
            elif '2/5' in line:
                product['rating'] = 2
            elif '1/5' in line:
                product['rating'] = 1
                
            if 'Moderate' in line:
                product['verdict'] = 'average'
            elif 'Good' in line:
                product['verdict'] = 'good'
            elif 'Excellent' in line:
                product['verdict'] = 'excellent'
            elif 'Poor' in line:
                product['verdict'] = 'poor'
            elif 'Bad' in line:
                product['verdict'] = 'bad'
                
        elif section == 'health_warnings':
            if line.startswith('•'):
                warning = line.replace('•', '').strip()
                if 'health_warnings' not in product:
                    product['health_warnings'] = []
                product['health_warnings'].append(warning)
                
        elif section == 'nutrition':
            if 'Calories:' in line:
                calories_match = re.search(r'(\d+)\s*kcal', line)
                if calories_match:
                    product['calories'] = float(calories_match.group(1))
            elif 'Total Fat:' in line:
                fat_match = re.search(r'(\d+)g', line)
                if fat_match:
                    product['total_fat'] = float(fat_match.group(1))
            elif 'Saturated Fat:' in line:
                sat_fat_match = re.search(r'(\d+)g', line)
                if sat_fat_match:
                    product['saturated_fat'] = float(sat_fat_match.group(1))
            elif 'Cholesterol:' in line:
                chol_match = re.search(r'(\d+)mg', line)
                if chol_match:
                    product['cholesterol'] = float(chol_match.group(1))
                    
        elif section == 'overall':
            if '60%' in line:
                product['nutrition_score'] = 60
            elif '80%' in line:
                product['nutrition_score'] = 80
            elif '40%' in line:
                product['nutrition_score'] = 40
            elif '20%' in line:
                product['nutrition_score'] = 20
                
        elif section == 'alternatives':
            if line.startswith('•'):
                alternative = line.replace('•', '').strip()
                if 'healthier_alternatives' not in product:
                    product['healthier_alternatives'] = []
                product['healthier_alternatives'].append(alternative)
                
        elif section == 'recommendations':
            if 'Nutrition Advice:' in line:
                advice = line.split('Nutrition Advice:')[1].strip()
                product['nutrition_advice'] = advice
            elif 'Consumption Frequency:' in line:
                frequency = line.split('Consumption Frequency:')[1].strip()
                product['consumption_frequency'] = frequency
            elif 'Tips for Healthier Choices:' in line:
                tips = line.split('Tips for Healthier Choices:')[1].strip()
                if 'health_tips' not in product:
                    product['health_tips'] = []
                product['health_tips'].append(tips)

    def convert_csv_row_to_product(self, row):
        """Convert a CSV row to a product dictionary"""
        try:
            product = {
                'name': row.get('name', ''),
                'barcode': row.get('barcode', ''),
                'rating': int(row.get('rating', 3)),
                'verdict': row.get('verdict', 'average'),
                'nutrition_score': int(row.get('nutrition_score', 50)),
                'product_type': row.get('product_type', 'processed'),
                'short_summary': row.get('short_summary', ''),
                'detailed_description': row.get('detailed_description', ''),
                'calories': float(row.get('calories', 0)),
                'total_fat': float(row.get('total_fat', 0)),
                'saturated_fat': float(row.get('saturated_fat', 0)),
                'cholesterol': float(row.get('cholesterol', 0)),
                'serving_size': row.get('serving_size', '100g'),
                'nutrition_advice': row.get('nutrition_advice', ''),
                'consumption_frequency': row.get('consumption_frequency', 'Moderate consumption'),
            }
            
            # Handle JSON fields
            for field in ['health_warnings', 'healthier_alternatives', 'health_tips', 
                         'ingredients', 'harmful_ingredients', 'beneficial_ingredients']:
                if row.get(field):
                    try:
                        product[field] = json.loads(row[field])
                    except json.JSONDecodeError:
                        # If not valid JSON, treat as comma-separated string
                        product[field] = [item.strip() for item in row[field].split(',') if item.strip()]
                else:
                    product[field] = []
            
            return product
        except (ValueError, KeyError) as e:
            self.stdout.write(
                self.style.WARNING(f'Error converting CSV row: {str(e)}')
            )
            return None

    def import_products_data(self, products_data, dry_run=False):
        """Import products data into the database"""
        if dry_run:
            self.stdout.write(
                self.style.SUCCESS(f'DRY RUN: Would import {len(products_data)} products')
            )
            for product_data in products_data:
                self.stdout.write(f'  - {product_data.get("name", "Unknown")} ({product_data.get("barcode", "No barcode")})')
            return

        created_count = 0
        updated_count = 0
        error_count = 0

        for product_data in products_data:
            try:
                barcode = product_data.get('barcode')
                if not barcode:
                    self.stdout.write(
                        self.style.WARNING(f'Skipping product without barcode: {product_data.get("name", "Unknown")}')
                    )
                    error_count += 1
                    continue

                # Check if product already exists
                product, created = Product.objects.get_or_create(
                    barcode=barcode,
                    defaults=product_data
                )

                if created:
                    created_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(f'Created: {product.name} ({barcode})')
                    )
                else:
                    # Update existing product
                    for key, value in product_data.items():
                        if key != 'barcode':  # Don't update the barcode
                            setattr(product, key, value)
                    product.save()
                    updated_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(f'Updated: {product.name} ({barcode})')
                    )

            except Exception as e:
                error_count += 1
                self.stdout.write(
                    self.style.ERROR(f'Error importing {product_data.get("name", "Unknown")}: {str(e)}')
                )

        # Summary
        self.stdout.write('\n' + '='*50)
        self.stdout.write(
            self.style.SUCCESS(f'Import Summary:')
        )
        self.stdout.write(f'  Created: {created_count}')
        self.stdout.write(f'  Updated: {updated_count}')
        self.stdout.write(f'  Errors: {error_count}')
        self.stdout.write(f'  Total: {len(products_data)}')
        self.stdout.write('='*50) 