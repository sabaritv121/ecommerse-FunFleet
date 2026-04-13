import razorpay
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm

from ecom import settings
from .models import Category, Product, Order, OrderItem, UserProfile, OTPToken
from .forms import ProductForm
from .cart import Cart
import random

def home(request):
    featured_products = Product.objects.filter(is_active=True)[:4]
    return render(request, 'ecom_app/home.html', {'featured_products': featured_products})

def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(is_active=True)
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    return render(request, 'ecom_app/product_list.html', {
        'category': category,
        'categories': categories,
        'products': products
    })

def product_detail(request, id, slug):
    product = get_object_or_404(Product, id=id, slug=slug, is_active=True)
    return render(request, 'ecom_app/product_detail.html', {'product': product})

@require_POST
@csrf_exempt
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except ValueError:
        quantity = 1
    if quantity > 0:
        cart.add(product=product, quantity=quantity)
    return redirect('cart_detail')

@require_POST
@csrf_exempt
def cart_update(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except ValueError:
        quantity = 1
    if quantity > 0:
        cart.add(product=product, quantity=quantity, override_quantity=True)
    else:
        cart.remove(product)
    return redirect(request.META.get('HTTP_REFERER', 'cart_detail'))
@csrf_exempt
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect(request.META.get('HTTP_REFERER', 'cart_detail'))
@csrf_exempt
def cart_detail(request):
    cart = Cart(request)

    return render(request, 'ecom_app/cart.html', {'cart': cart})
# @csrf_exempt
# def checkout(request):
#     cart = Cart(request)
#     if request.method == 'POST':
#         first_name = request.POST.get('first_name', '')
#         last_name = request.POST.get('last_name', '')
#         email = request.POST.get('email', '')
#         phone = request.POST.get('phone', '')
#
#         user = None
#         if phone:
#             from .models import UserProfile
#             from django.contrib.auth.models import User
#
#             profile = UserProfile.objects.filter(phone_number=phone).first()
#             if profile:
#                 user = profile.user
#             else:
#                 user = User.objects.create(username=phone, first_name=first_name, last_name=last_name, email=email)
#                 UserProfile.objects.create(user=user, phone_number=phone)
#
#         order = Order.objects.create(
#             user=user,
#             first_name=first_name,
#             last_name=last_name,
#             email=email,
#             phone=phone,
#             address=request.POST.get('address', ''),
#             city=request.POST.get('city', ''),
#         )
#         for item in cart:
#
#             OrderItem.objects.create(
#                 order=order,
#                 product=item['product'],
#                 price=item['price'],
#                 quantity=item['quantity']
#
#             )
#
#
#         cart.clear()
#         return render(request, 'ecom_app/order_created.html', {'order': order})
#     return render(request, 'ecom_app/checkout.html', {'cart': cart})

from django.db import transaction
from django.shortcuts import render
from .models import Order, OrderItem, UserProfile, Product
from django.contrib.auth.models import User
from .cart import Cart  # Assuming your Cart class is here

# Initialize Razorpay Client
client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

@csrf_exempt
def checkout(request):
    cart = Cart(request)
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email', '')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        city = request.POST.get('city', '')
        total_amount = int(cart.get_total_price() * 100)  # Amount in Paise
        try:
            with transaction.atomic():
                # 1. User/Profile Logic (Your existing logic)
                profile = UserProfile.objects.filter(phone_number=phone).first()
                print(profile)
                user = profile.user if profile else None  # Simplified for brevity
                print(user)
        # try:
        #     # Atomic ensures if ANY part fails, the whole order is rolled back
        #     with transaction.atomic():
        #         # 1. User/Profile Logic
        #         user = None
        #         if phone:
        #             profile = UserProfile.objects.filter(phone_number=phone).first()
        #             if profile:
        #                 user = profile.user
        #             else:
        #                 # Simple user creation (Note: usually needs a password or random string)
        #                 user = User.objects.create(
        #                     username=phone,
        #                     first_name=first_name,
        #                     last_name=last_name,
        #                     email=email
        #                 )
        #                 UserProfile.objects.create(user=user, phone_number=phone)
                print("atomic")
                # 2. Create the Order
                order = Order.objects.create(
                    user=user,
                    first_name=first_name,
                    last_name=last_name,
                    email=email,
                    phone=phone,
                    address=address,
                    city=city,
                    total_amount=cart.get_total_price(),
                    status='Pending'  # Add a status field to your Order model
                )
                print("ok")
                # 3. Create Razorpay Order
                razorpay_order = client.order.create({
                    "amount": total_amount,
                    "currency": "INR",
                    "payment_capture": "1"
                })

                # Save Razorpay Order ID to our local Order
                order.razorpay_order_id = razorpay_order['id']
                order.save()

                # 4. Create OrderItems (Don't reduce stock yet!)
                for item in cart:
                    OrderItem.objects.create(
                        order=order,
                        product=item['product'],
                        price=item['price'],
                        quantity=item['quantity']
                    )

                # Instead of redirecting to success, send data to the payment page
            context = {
                'order': order,
                'razorpay_order_id': razorpay_order['id'],
                'razorpay_merchant_key': settings.RAZORPAY_KEY_ID,
                'razorpay_amount': total_amount,
                'currency': "INR",
                'callback_url': f"https://unflamboyant-semicellulous-terrell.ngrok-free.dev/payment-callback",  # ngrok friendly
            }
            return render(request, 'ecom_app/payment_page.html', context)

        except Exception as e:
            print("error",e)
            return render(request, 'ecom_app/checkout.html', {'cart': cart, 'error': str(e)})

    return render(request, 'ecom_app/checkout.html', {'cart': cart})

    #             # 3. Process Cart Items and Reduce Stock
    #             for item in cart:
    #                 # select_for_update() locks the row so two people can't buy the same item at once
    #                 product = Product.objects.select_for_update().get(id=item['product'].id)
    #                 quantity = int(item['quantity'])
    #
    #                 # Check if enough stock is available
    #                 if product.stock < quantity:
    #                     # If not enough stock, we raise an error to trigger the rollback
    #                     raise ValueError(f"Sorry, {product.name} is out of stock.")
    #
    #                 # Create OrderItem
    #                 OrderItem.objects.create(
    #                     order=order,
    #                     product=product,
    #                     price=item['price'],
    #                     quantity=quantity
    #                 )
    #
    #                 # Update Product Stock
    #                 product.stock -= quantity
    #
    #                 # Optional: Deactivate if sold out
    #                 if product.stock <= 0:
    #                     product.is_active = False
    #
    #                 product.save()
    #
    #             # 4. Clear the cart only after everything succeeds
    #             cart.clear()
    #
    #         return render(request, 'ecom_app/order_created.html', {'order': order})
    #
    #     except ValueError as e:
    #         # Handle out-of-stock errors specifically
    #         return render(request, 'ecom_app/checkout.html', {
    #             'cart': cart,
    #             'error': str(e)
    #         })
    #     except Exception as e:
    #         # Handle general database/server errors
    #         return render(request, 'ecom_app/checkout.html', {
    #             'cart': cart,
    #             'error': "An error occurred while processing your order. Please try again."
    #         })
    #
    # return render(request, 'ecom_app/checkout.html', {'cart': cart})
    #

@csrf_exempt
def login_request_otp(request):
    if request.method == 'POST':
        phone = request.POST.get('phone')
        profile = UserProfile.objects.filter(phone_number=phone).first()
        
        if profile:
            user = profile.user
        else:
            from django.contrib.auth.models import User
            # Create a new user if phone number doesn't exist
            user = User.objects.create(username=phone)
            UserProfile.objects.create(user=user, phone_number=phone)
            
        # Generate 6-digit OTP
        otp_code = str(random.randint(100000, 999999))
        
        # Save to database
        OTPToken.objects.filter(user=user).delete() # Delete old OTPs
        OTPToken.objects.create(user=user, otp=otp_code)
        
        # Simulate sending OTP (print to console)
        print(f"\\n{'='*40}\\nOTP for {phone}: {otp_code}\\n{'='*40}\\n")
        
        request.session['login_phone'] = phone
        return redirect('verify_otp')
        
    return render(request, 'ecom_app/login.html')
@csrf_exempt
def verify_otp(request):
    phone = request.session.get('login_phone')
    if not phone:
        return redirect('login_request_otp')
        
    if request.method == 'POST':
        otp_entered = request.POST.get('otp')
        profile = UserProfile.objects.filter(phone_number=phone).first()
        
        if profile:
            token = OTPToken.objects.filter(user=profile.user).order_by('-created_at').first()
            if token and token.otp == otp_entered:
                login(request, profile.user)
                token.delete() # OTP used
                if 'login_phone' in request.session:
                    del request.session['login_phone']
                return redirect('home')
            else:
                return render(request, 'ecom_app/verify_otp.html', {'error': 'Invalid OTP.'})
    
    return render(request, 'ecom_app/verify_otp.html', {'phone': phone})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required(login_url='login_request_otp')
def purchase_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created')
    return render(request, 'ecom_app/purchase_history.html', {'orders': orders})

# Admin specific views
@csrf_exempt
def admin_login_view(request):
    if request.user.is_authenticated and request.user.is_superuser:
        return redirect('admin_dashboard')
        
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None and user.is_superuser:
                login(request, user)
                return redirect('admin_dashboard')
            else:
                form.add_error(None, 'Invalid superuser credentials')
    else:
        form = AuthenticationForm()
    return render(request, 'ecom_app/admin_login.html', {'form': form})


import razorpay
from django.conf import settings
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from .models import Order, Product
from .cart import Cart  # Assuming your cart class is here


@csrf_exempt
def payment_callback(request):
    if request.method == "POST":
        # 1. Collect data sent by Razorpay
        payment_id = request.POST.get('razorpay_payment_id', '')
        razorpay_order_id = request.POST.get('razorpay_order_id', '')
        signature = request.POST.get('razorpay_signature', '')

        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

        try:
            # 2. Verify the Signature
            # This ensures the request actually came from Razorpay
            client.utility.verify_payment_signature({
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            })

            # 3. Use transaction.atomic to ensure DB integrity
            with transaction.atomic():
                # Fetch the order using the razorpay_order_id we saved earlier
                order = get_object_or_404(Order, razorpay_order_id=razorpay_order_id)

                # Check if order is already paid (prevents double processing)
                if not order.paid:
                    # 4. Reduce Stock for each item in the order
                    for item in order.items.all():  # Adjust 'items' to your related_name
                        product = Product.objects.select_for_update().get(id=item.product.id)

                        if product.stock < item.quantity:
                            # This will trigger the 'except' block and rollback DB changes
                            raise ValueError(f"Insufficient stock for {product.name}")

                        product.stock -= item.quantity
                        if product.stock <= 0:
                            product.is_active = False
                        product.save()

                    # 5. Mark Order as Paid
                    order.paid = True
                    order.status = 'Paid'
                    order.razorpay_payment_id = payment_id
                    order.razorpay_signature = signature
                    order.save()

                    # 6. Clear the Session Cart
                    cart = Cart(request)
                    cart.clear()

            return render(request, 'ecom_app/payment_success.html', {'order': order})

        except razorpay.errors.SignatureVerificationError:
            # Payment was tampered with or failed verification
            return render(request, 'ecom_app/payment_failed.html', {'error': 'Invalid Signature'})

        except ValueError as e:
            # Stock ran out between order creation and payment
            return render(request, 'ecom_app/payment_failed.html', {'error': str(e)})

        except Exception as e:
            # General errors
            return render(request, 'ecom_app/payment_failed.html', {'error': 'An unexpected error occurred.'})

    return render(request, 'ecom_app/payment_failed.html', {'error': 'Invalid Request Method'})