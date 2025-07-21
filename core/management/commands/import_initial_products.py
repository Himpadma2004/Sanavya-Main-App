import random
from django.core.management.base import BaseCommand
from core.models import Product

CATEGORIES = [
    'Biscuit', 'Chocolate', 'Chips', 'High Protein', 'Candy', 'Beverage', 'Cereal', 'Dairy', 'Other'
]
NUTRITION_TAGS = [
    'High Protein', 'Low Protein', 'High Sodium', 'Low Sodium', 'High Potassium', 'Low Potassium',
    'High Sugar', 'Low Sugar', 'High Fat', 'Low Fat'
]

def random_categories():
    return random.sample(CATEGORIES, k=random.randint(1, 2))

def random_nutrition_tags():
    return random.sample(NUTRITION_TAGS, k=random.randint(1, 3))

PRODUCTS = [
    # 1. Oreo Biscuits
    {
        'name': 'Oreo Biscuits',
        'barcode': '7622202225512',
        'rating': 2,
        'verdict': 'bad',
        'product_type': 'ultra_processed',
        'short_summary': 'Oreo biscuits are ultra-processed with high sugar content and minimal nutritional value. They contain artificial ingredients and provide mostly empty calories.',
        'health_warnings': [
            'High in added sugars - May contribute to insulin resistance',
            'Contains artificial colors and flavors',
            'Low nutritional value',
        ],
        'calories': 160,
        'total_fat': 7,
        'saturated_fat': 2.5,
        'total_sugars': 14,
        'protein': 1,
        'nutrition_score': 35,
        'detailed_description': 'Oreo biscuits are ultra-processed with high sugar content and minimal nutritional value. They contain artificial ingredients and provide mostly empty calories. Recommendation: Consider as an occasional treat rather than a regular snack.',
        'healthier_alternatives': [
            'Whole Grain Crackers',
            'Dark Chocolate',
        ],
        'nutrition_advice': 'Consider as an occasional treat rather than a regular snack.',
        'consumption_frequency': 'This product should be consumed rarely or in small portions due to its poor nutritional profile.',
        'health_tips': [
            'Read labels carefully and look for products with fewer ingredients',
            'Choose products with lower sodium, sugar, and saturated fat content',
            'Select minimally processed foods over ultra-processed options',
            'Look for foods with higher fiber and protein content',
        ],
    },
    # 2. Maggi Instant Noodles
    {
        'name': 'Maggi Instant Noodles',
        'barcode': '8901058905090',
        'rating': 2,
        'verdict': 'bad',
        'product_type': 'ultra_processed',
        'short_summary': 'High in refined flour (maida), sodium, and preservatives. Provides empty calories with little fiber or micronutrients.',
        'health_warnings': [
            'High sodium - May increase blood pressure',
            'Made with refined flour (low in fiber)',
            'Contains additives and preservatives',
        ],
        'calories': 205,
        'total_fat': 8,
        'saturated_fat': 3.5,
        'total_carbohydrates': 27,
        'protein': 4,
        'sodium': 875,
        'nutrition_score': 40,
        'detailed_description': 'Frequent consumption is not recommended due to poor nutritional profile.',
        'healthier_alternatives': [
            'Whole Wheat Pasta',
            'Millet-based Instant Noodles (available now in market)',
        ],
        'nutrition_advice': 'Add veggies/protein to make it slightly better if consuming.',
        'consumption_frequency': 'Rarely; not suitable for daily meals.',
        'health_tips': [
            'Prefer whole grain alternatives and lower-sodium options.',
        ],
    },
    # 3. Tropicana Orange Juice
    {
        'name': 'Tropicana Orange Juice',
        'barcode': '8902080002085',
        'rating': 3,
        'verdict': 'average',
        'product_type': 'processed',
        'short_summary': 'Contains real fruit juice but also has added sugar and lacks the fiber of whole fruit.',
        'health_warnings': [
            'High in natural and added sugars',
            'Lacks fiber compared to whole fruits',
            'Potential blood sugar spikes',
        ],
        'calories': 110,
        'total_sugars': 22,
        'dietary_fiber': 0,
        'nutrition_score': 55,
        'detailed_description': 'Good for vitamin C but high sugar content; choose 100% juice (no added sugar) if possible.',
        'healthier_alternatives': [
            'Freshly squeezed juice without added sugar',
            'Eating whole oranges',
        ],
        'nutrition_advice': 'Prefer fresh fruits over packaged juice.',
        'consumption_frequency': 'Occasional consumption is fine.',
        'health_tips': [
            'Check for "No Added Sugar" labels.',
        ],
    },
    # 4. Amul Butter
    {
        'name': 'Amul Butter',
        'barcode': '8901262010085',
        'rating': 3,
        'verdict': 'average',
        'product_type': 'processed',
        'short_summary': 'Made from milk fat, high in saturated fat.',
        'health_warnings': [
            'High in saturated fat',
            'May contribute to cholesterol increase if consumed excessively',
        ],
        'calories': 720,
        'total_fat': 80,
        'saturated_fat': 50,
        'cholesterol': 210,
        'nutrition_score': 60,
        'detailed_description': 'Natural but calorie-dense; moderation is key.',
        'healthier_alternatives': [
            'Nut-based spreads (Almond butter)',
            'Olive oil-based spreads',
        ],
        'nutrition_advice': 'Small quantities are fine.',
        'consumption_frequency': 'Use sparingly, especially if you have heart health concerns.',
        'health_tips': [
            'Look for lower-fat or clarified options like ghee.',
        ],
    },
    # 5. Quaker Oats
    {
        'name': 'Quaker Oats',
        'barcode': '8901491103800',
        'rating': 5,
        'verdict': 'excellent',
        'product_type': 'minimally_processed',
        'short_summary': 'High in fiber, vitamins, and minerals with no added sugars.',
        'health_warnings': [
            'No major warnings unless flavored (then check for added sugars).',
        ],
        'calories': 117,
        'dietary_fiber': 3,
        'protein': 4,
        'total_sugars': 0,
        'nutrition_score': 90,
        'detailed_description': 'Great for heart health, digestion, and sustained energy.',
        'healthier_alternatives': [
            'Steel-cut oats (even less processed)',
            'Overnight oats with fruits',
        ],
        'nutrition_advice': 'Ideal for daily breakfast.',
        'consumption_frequency': 'Can be consumed daily.',
        'health_tips': [
            'Prefer plain oats and add natural toppings (fruit, nuts).',
        ],
    },
    # 6. Bournvita (Health Drink)
    {
        'name': 'Bournvita (Health Drink)',
        'barcode': '7622202309830',
        'rating': 2.5,
        'verdict': 'average',
        'product_type': 'processed',
        'short_summary': 'Provides added vitamins and minerals, but contains a high amount of added sugars.',
        'health_warnings': [
            'High sugar content',
            'Can cause blood sugar spikes if consumed excessively',
        ],
        'calories': 78,
        'total_sugars': 7.5,
        'protein': 0.9,
        'calcium': 145,
        'nutrition_score': 50,
        'detailed_description': 'Good for added nutrients but the high sugar dilutes the benefits.',
        'healthier_alternatives': [
            'Unsweetened cocoa powder with added nuts/seeds',
            'Homemade malted drinks',
        ],
        'nutrition_advice': 'Use minimal quantity.',
        'consumption_frequency': 'Occasionally, not daily.',
        'health_tips': [
            'Mix with plain milk and no additional sugar.',
        ],
    },
    # 7. Britannia Cheese Slice
    {
        'name': 'Britannia Cheese Slice',
        'barcode': '8901063410190',
        'rating': 3.5,
        'verdict': 'good',
        'product_type': 'processed',
        'short_summary': 'Good protein source but high sodium and saturated fat.',
        'health_warnings': [
            'High in sodium',
            'Moderately high saturated fats',
        ],
        'calories': 62,
        'protein': 4,
        'sodium': 200,
        'total_fat': 5,
        'nutrition_score': 65,
        'detailed_description': 'Useful for protein intake, but moderation needed.',
        'healthier_alternatives': [
            'Fresh paneer (lower sodium)',
            'Cottage cheese',
        ],
        'nutrition_advice': 'Pair with vegetables.',
        'consumption_frequency': '3-4 slices per week max.',
        'health_tips': [
            'Opt for low-fat cheese when available.',
        ],
    },
    # 8. Lay’s Classic Salted Chips
    {
        'name': 'Lay’s Classic Salted Chips',
        'barcode': '8901491001786',
        'rating': 1.5,
        'verdict': 'bad',
        'product_type': 'ultra_processed',
        'short_summary': 'Deep-fried, very high sodium and fat, no fiber.',
        'health_warnings': [
            'Excessive sodium intake',
            'High fat, low nutrition',
        ],
        'calories': 150,
        'total_fat': 10,
        'sodium': 170,
        'dietary_fiber': 1,
        'nutrition_score': 30,
        'detailed_description': 'Empty calories.',
        'healthier_alternatives': [
            'Baked veggie chips',
            'Roasted foxnuts (makhana)',
        ],
        'nutrition_advice': 'Avoid regular consumption.',
        'consumption_frequency': 'Only as an occasional snack.',
        'health_tips': [
            'Always prefer baked snacks over fried.',
        ],
    },
    # 9. Mother Dairy Full Cream Milk
    {
        'name': 'Mother Dairy Full Cream Milk',
        'barcode': '8901648920236',
        'rating': 4,
        'verdict': 'good',
        'product_type': 'minimally_processed',
        'short_summary': 'Full of natural fats and calcium, but calorie-dense.',
        'health_warnings': [
            'Calorie-dense; could lead to weight gain if overconsumed.',
        ],
        'calories': 150,
        'total_fat': 8,
        'protein': 6,
        'calcium': 250,
        'nutrition_score': 80,
        'detailed_description': 'High in protein and calcium.',
        'healthier_alternatives': [
            'Low-fat milk (toned milk)',
            'Almond milk (unsweetened)',
        ],
        'nutrition_advice': 'Portion control is important.',
        'consumption_frequency': 'Daily allowed, but check total calorie intake.',
        'health_tips': [
            'Suitable for growing children and active adults.',
        ],
    },
    # 10. Dabur Honey
    {
        'name': 'Dabur Honey',
        'barcode': '8901207026553',
        'rating': 4,
        'verdict': 'good',
        'product_type': 'natural',
        'short_summary': 'Provides antioxidants and has medicinal properties.',
        'health_warnings': [
            'Risk of adulteration (choose trusted brands).',
            'High in natural sugars.',
        ],
        'calories': 64,
        'total_sugars': 17,
        'protein': 0,
        'nutrition_score': 85,
        'detailed_description': 'Good alternative to processed sugar.',
        'healthier_alternatives': [
            'Raw organic honey',
            'Date syrup',
        ],
        'nutrition_advice': 'Use in moderation.',
        'consumption_frequency': 'Can be used daily in small amounts.',
        'health_tips': [
            'Use raw, unheated to preserve nutrients.',
        ],
    },
    # 11. Sunfeast Dark Fantasy Choco Fills
    {
        'name': 'Sunfeast Dark Fantasy Choco Fills',
        'barcode': '8901725015879',
        'rating': 2,
        'verdict': 'bad',
        'product_type': 'ultra_processed',
        'short_summary': 'Extremely high in sugar and saturated fats.',
        'health_warnings': [
            'High sugar and saturated fats',
            'Artificial flavors',
        ],
        'calories': 150,
        'total_fat': 7,
        'total_sugars': 12,
        'nutrition_score': 35,
        'detailed_description': 'Very unhealthy if consumed regularly.',
        'healthier_alternatives': [
            'Homemade dark chocolate oats cookies',
        ],
        'nutrition_advice': 'Treat as dessert only.',
        'consumption_frequency': 'Very rare consumption.',
        'health_tips': [
            'Prefer homemade baked goods with low sugar.',
        ],
    },
    # 12. Haldiram’s Aloo Bhujia
    {
        'name': 'Haldiram’s Aloo Bhujia',
        'barcode': '8904004400755',
        'rating': 2,
        'verdict': 'bad',
        'product_type': 'ultra_processed',
        'short_summary': 'Deep-fried, heavy salt and fat content.',
        'health_warnings': [
            'Extremely high sodium',
            'Deep-fried in palm oil',
        ],
        'calories': 210,
        'total_fat': 15,
        'sodium': 250,
        'nutrition_score': 30,
        'detailed_description': 'Not a healthy snack choice.',
        'healthier_alternatives': [
            'Roasted chana',
            'Baked namkeen options',
        ],
        'nutrition_advice': 'Limit intake strictly.',
        'consumption_frequency': 'Only at festivals or rare occasions.',
        'health_tips': [
            'Always look for baked or roasted snacks instead.',
        ],
    },
    # 13. Saffola Masala Oats
    {
        'name': 'Saffola Masala Oats',
        'barcode': '8901088139120',
        'rating': 4,
        'verdict': 'good',
        'product_type': 'processed',
        'short_summary': 'Flavored oats, decent fiber, but flavored varieties may have higher sodium.',
        'health_warnings': [
            'Watch sodium levels',
        ],
        'calories': 128,
        'dietary_fiber': 2.5,
        'sodium': 200,
        'nutrition_score': 75,
        'detailed_description': 'Great compared to fried snacks.',
        'healthier_alternatives': [
            'Plain oats with homemade masala',
        ],
        'nutrition_advice': 'Fine for quick, healthy meals.',
        'consumption_frequency': 'Can be consumed 3-4 times a week.',
        'health_tips': [
            'Prefer plain oats and add your spices for control over salt.',
        ],
    },
    # 14. Real Mixed Fruit Juice
    {
        'name': 'Real Mixed Fruit Juice',
        'barcode': '8901888005410',
        'rating': 3,
        'verdict': 'average',
        'product_type': 'processed',
        'short_summary': 'Some added sugar and preservatives.',
        'health_warnings': [
            'High natural and added sugar',
            'No fiber',
        ],
        'calories': 95,
        'total_sugars': 18,
        'nutrition_score': 55,
        'detailed_description': 'Good for occasional use, not daily.',
        'healthier_alternatives': [
            'Freshly blended fruit smoothies',
        ],
        'nutrition_advice': 'Always dilute if consuming regularly.',
        'consumption_frequency': 'Occasionally, not daily.',
        'health_tips': [
            'Eat whole fruits instead.',
        ],
    },
    # 15. Nestlé Milkmaid
    {
        'name': 'Nestlé Milkmaid',
        'barcode': '8901058903959',
        'rating': 2.5,
        'verdict': 'bad',
        'product_type': 'processed',
        'short_summary': 'Extremely high in sugar; used mostly in desserts.',
        'health_warnings': [
            'High sugar and calorie content',
        ],
        'calories': 62,
        'total_sugars': 11,
        'nutrition_score': 45,
        'detailed_description': 'Should be consumed only occasionally.',
        'healthier_alternatives': [
            'Fresh milk and jaggery-based sweets',
        ],
        'nutrition_advice': 'Keep for occasional desserts only.',
        'consumption_frequency': 'Very rare.',
        'health_tips': [
            'Portion control is critical.',
        ],
    },
    # 16. Too Yumm! Baked Multigrain Chips
    {
        'name': 'Too Yumm! Baked Multigrain Chips',
        'barcode': '8906090572187',
        'rating': 4,
        'verdict': 'good',
        'product_type': 'processed',
        'short_summary': 'Lower fat, decent fiber, multigrain-based.',
        'health_warnings': [
            'Still contains some sodium and flavor enhancers.',
        ],
        'calories': 120,
        'total_fat': 4,
        'dietary_fiber': 2,
        'sodium': 160,
        'nutrition_score': 75,
        'detailed_description': 'Much better than fried namkeen.',
        'healthier_alternatives': [
            'Roasted chana',
            'Homemade murmura (puffed rice) mix',
        ],
        'nutrition_advice': 'Good for munching with tea.',
        'consumption_frequency': '2-3 times a week is acceptable.',
        'health_tips': [
            'Always choose baked over fried namkeen.',
        ],
    },
]

class Command(BaseCommand):
    help = 'Import initial set of products with random categories and nutrition tags.'

    def handle(self, *args, **options):
        created = 0
        for prod in PRODUCTS:
            product, was_created = Product.objects.get_or_create(
                barcode=prod['barcode'],
                defaults={
                    'name': prod['name'],
                    'rating': prod.get('rating', 3),
                    'verdict': prod.get('verdict', 'average'),
                    'product_type': prod.get('product_type', 'processed'),
                    'short_summary': prod.get('short_summary', ''),
                    'detailed_description': prod.get('detailed_description', ''),
                    'health_warnings': prod.get('health_warnings', []),
                    'calories': prod.get('calories', 0),
                    'total_fat': prod.get('total_fat', 0),
                    'saturated_fat': prod.get('saturated_fat', 0),
                    'trans_fat': prod.get('trans_fat', 0),
                    'cholesterol': prod.get('cholesterol', 0),
                    'sodium': prod.get('sodium', 0),
                    'total_carbohydrates': prod.get('total_carbohydrates', 0),
                    'dietary_fiber': prod.get('dietary_fiber', 0),
                    'total_sugars': prod.get('total_sugars', 0),
                    'added_sugars': prod.get('added_sugars', 0),
                    'protein': prod.get('protein', 0),
                    'nutrition_score': prod.get('nutrition_score', 50),
                    'healthier_alternatives': prod.get('healthier_alternatives', []),
                    'nutrition_advice': prod.get('nutrition_advice', ''),
                    'consumption_frequency': prod.get('consumption_frequency', ''),
                    'health_tips': prod.get('health_tips', []),
                    'categories': random_categories(),
                    'nutrition_tags': random_nutrition_tags(),
                }
            )
            if was_created:
                created += 1
                self.stdout.write(self.style.SUCCESS(f"Created: {product.name} ({product.barcode})"))
            else:
                self.stdout.write(self.style.WARNING(f"Skipped (already exists): {product.name} ({product.barcode})"))
        self.stdout.write(self.style.SUCCESS(f"Imported {created} products.")) 