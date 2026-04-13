import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecom.settings')
django.setup()

from ecom_app.models import Category, Product
from django.contrib.auth.models import User

# Create superuser
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin')

# Create Categories
sports = Category.objects.create(name='Sports Cars', slug='sports-cars')
jdm = Category.objects.create(name='JDM', slug='jdm')
muscle = Category.objects.create(name='Muscle Cars', slug='muscle-cars')

# Create Products
Product.objects.create(
    category=sports,
    name='Porsche 911 GT3 RS',
    slug='porsche-911-gt3-rs',
    description='A highly detailed, track-focused Porsche 911 GT3 RS finished in Lizard Green. Features opening doors, hood, and engine cover.',
    price='185.00',
    stock=5,
    scale='1:18',
    manufacturer='AUTOart',
    image_url='https://images.unsplash.com/photo-1503376713734-fe5fb4fedb32?auto=format&fit=crop&q=80&w=800'
)

Product.objects.create(
    category=jdm,
    name='Nissan Skyline GT-R R34',
    slug='nissan-skyline-gtr-r34',
    description='The legendary Godzilla. This Bayside Blue Skyline GT-R R34 features incredible engine bay details and accurate interior reproduction.',
    price='220.00',
    stock=3,
    scale='1:18',
    manufacturer='Ignition Model',
    image_url='https://images.unsplash.com/photo-1603514652439-50eb9ddfbf31?auto=format&fit=crop&q=80&w=800'
)

Product.objects.create(
    category=muscle,
    name='1969 Ford Mustang Boss 429',
    slug='1969-ford-mustang-boss',
    description='A perfect replica of the classic American muscle car, featuring the massive Boss 429 engine and detailed chassis.',
    price='145.00',
    stock=10,
    scale='1:18',
    manufacturer='Highway 61',
    image_url='https://images.unsplash.com/photo-1584345604476-8cc5e3f2a451?auto=format&fit=crop&q=80&w=800'
)

Product.objects.create(
    category=sports,
    name='Ferrari F40',
    slug='ferrari-f40',
    description='The ultimate 80s supercar. This model showcases the carbon-kevlar weave texture and the iconic twin-turbo V8.',
    price='295.00',
    stock=2,
    scale='1:18',
    manufacturer='Kyosho',
    image_url='https://images.unsplash.com/photo-1583121274602-3e2820c69888?auto=format&fit=crop&q=80&w=800'
)

print('Successfully populated database with sample data!')
