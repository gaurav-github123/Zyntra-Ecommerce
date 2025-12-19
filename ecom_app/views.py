from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, authenticate, logout
from .models import Product,Order
from django.shortcuts import get_object_or_404
from .models import Cart,Order
import razorpay
from django.http import JsonResponse
from django.conf import settings
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

# Create your views here.

def home(request):
    pl = Product.objects.all()  # fetch all products
    context = {'pl': pl}        # pass it to the template
    return render(request, 'home.html', context)

def about(request):
    return render(request, 'about.html')

def contact(request):
    return render(request, 'contact.html')

from .forms import RegisterForm

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            return redirect('ecom_app:login')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('/')  # or another page after login
        else:
            # Remove extra spaces
            return render(request, 'login.html', {'error': 'Invalid credentials'})
    else:
        return render(request, 'login.html')

    
def logout_view(request):
    logout(request)
    return redirect('/')

def product_list(request):
    pl = Product.objects.all()
    duplicate_cat= set()
    for i in pl:
        duplicate_cat.add(i.category)
    context = {'pl': pl, 'duplicate_cat': duplicate_cat}
    return render(request, 'plist.html', context)   

def cato_wise_pro(request,id):
    pl=Product.objects.all()
    duplicate_cat= set() 
    for i in pl:
        duplicate_cat.add(i.category)
        pl = Product.objects.filter(category=id)
    context = {'pl': pl, 'duplicate_cat': duplicate_cat}
    return render(request, 'plist.html', context)

# def add_to_cart(request, id):
#     product_item = get_object_or_404(product, id=id)
    
#     # Get existing cart or initialize an empty one
#     cart = request.session.get('cart', {})
    
#     product_id = str(product_item.id)
    
#     if product_id in cart:
#         cart[product_id]['quantity'] += 1
#     else:
#         cart[product_id] = {
#             'name': product_item.name,
#             'price': str(product_item.price),
#             'quantity': 1
#         }
    
#     request.session['cart'] = cart
#     return redirect('ecom_app:plist')  # Redirect to product list

# def view_product(request, id):
#     product_item = get_object_or_404(product, id=id)
#     return render(request, 'view_product.html', {'product': product_item})

# 


   

def add_to_cart(request, pid):
    # Get the product and user from the request
    p=Product.objects.get(id=pid)
    u= request.user
    # Check if the product is already in the cart for the user
    cart_item = Cart.objects.filter(user=u, product=p).first()
    # SELECT *FROM ecom_cart WHERE product_id=pid AND user_id=u.id
    if cart_item:
        # If it exists, increment the quantity
        cart_item.quantity += 1
        cart_item.save(update_fields=['quantity'])
        # Normally, calling .save() on a model instance updates all fields that have changed.
        # However, here we specify update_fields to only update the 'quantity' field.
        # Only update the quantity field in the database nothing else.
    else:
        # If it doesn't exist, create a new cart item
        # create new object manually (like your Emp() example)
        c=Cart()
        c.product = p
        c.user = u
        c.quantity = 1
        c.save()

    return redirect('/plist')  

from django.db.models import Avg, Count

def view_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # calculate average rating and review count
    reviews = product.reviews.all()
    product.rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    product.review_count = reviews.count()
    
    return render(request, 'view_product.html', {'product': product})

def view_cart(request):
    cart = request.session.get('cart', {})
    return render(request, 'cart.html', {'cart': cart})


def cart_list(request):
    u = request.user
    cart_items = Cart.objects.filter(user=u)

    cart_with_subtotals = [
        {
            'item':item,
            'subtotal': round(item.product.price * item.quantity, 2)
        } for item in cart_items
    ]

    total_price = sum(item['subtotal'] for item in cart_with_subtotals)
    
    context = {
        'cl': cart_with_subtotals,
        'total_price': round(total_price, 2)
    }
    
    return render(request, 'clist.html', context)

# def cart_list(request):
#     user= request.user
#     cart_items = Cart.objects.filter(user=user)
#     context = {'cl': cart_items}
#     return render(request, 'clist.html', context)


def product_search(request):
    if request.method == 'POST':
        srch = request.POST.get('srch')
    if srch:
        pl = Product.objects.filter(name__icontains=srch) | Product.objects.filter(description__icontains=srch)
    else:
        pl = Product.objects.none()
    
    context = {'pl': pl}
    return render(request, 'plist.html', context)

from django.shortcuts import get_object_or_404

def delete_cart_item(request, cart_id):
    user = request.user
    # Delete the cart item from the database
    cart_item = get_object_or_404(Cart, id=cart_id, user=user)
    cart_item.delete()
    return redirect('/clist')

import logging
# Django view function to create an order
import logging
import razorpay
from django.conf import settings
from django.http import JsonResponse
from .models import Cart, Order, OrderItem

import logging
import razorpay
from django.http import JsonResponse
from django.conf import settings
from .models import Cart, Order, OrderItem

def create_order(request):
    if request.method == 'POST':
        try:
            logging.info(f"Received data: {request.body.decode('utf-8')}")

            user = request.user
            cart_items = Cart.objects.filter(user=user)

            if not cart_items.exists():
                return JsonResponse({'error': 'Your cart is empty.'}, status=400)

            # ✅ Calculate total amount safely as float
            total_amount = float(sum(float(item.product.price) * item.quantity for item in cart_items))
            if total_amount <= 0:
                return JsonResponse({'error': 'Total amount must be greater than 0.'}, status=400)

            # ✅ Convert to paise for Razorpay
            amount_in_paise = int(total_amount * 100)
            logging.info(f"Total Amount (₹): {total_amount}, Amount in Paise: {amount_in_paise}")

            # ✅ Create Razorpay order
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
            razorpay_order = client.order.create({
                'amount': amount_in_paise,
                'currency': 'INR',
                'payment_capture': '1'
            })

            # ✅ Save local Order record
            order = Order.objects.create(
                user=user,
                total_price=total_amount,
                order_id=razorpay_order['id']
            )

            # ✅ Save each cart item as OrderItem
            for cart_item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    quantity=cart_item.quantity
                )

            # ✅ Optional: Link ManyToMany if applicable
            order.cart_items.set(cart_items)

            # ✅ Clear the cart after order creation
            cart_items.delete()

            # ✅ Store Razorpay order ID in session
            request.session['razorpay_order_id'] = razorpay_order['id']

            return JsonResponse(razorpay_order)

        except Exception as e:
            logging.error(f"Error creating Razorpay order: {e}")
            return JsonResponse({'error': str(e)}, status=400)

    return JsonResponse({'error': 'Invalid request method'}, status=400)




def place_data(request):
    context = {'RAZORPAY_KEY_ID':settings.RAZORPAY_KEY_ID}
    return render(request, 'checkout.html',context)

def payment_success(request):
    user_id = request.session.get('uid')
    cart_items = Cart.objects.filter(user_id=user_id)
    cart_items.delete()
    return render(request, 'payment_success.html')

def product_detail(requset, id):
    return render(requset, 'product_detail.html')

from django.contrib.auth.decorators import login_required

@login_required
def order_history(request):
    # Get all orders for the logged-in user, newest first
    orders = Order.objects.filter(user=request.user).order_by('-id')
    return render(request, 'order_history.html', {'orders': orders})

@login_required
def order_detail(request, order_id):
    order = Order.objects.get(id=order_id, user=request.user)
    return render(request, 'order_detail.html', {'order': order})


from django.contrib.auth.models import User
from django.contrib import messages
from django.utils.crypto import get_random_string
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from .forms import PasswordResetRequestForm, SetNewPasswordForm
import uuid

reset_tokens = {}

def forget_password(request):
    if request.method == 'POST':
        form = PasswordResetRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            users = User.objects.filter(email=email)
            if users.exists():
                user = users.first()  # take the first user
                # Generate a unique token
                token = str(uuid.uuid4())
                reset_tokens[token] = user.username

                # Email content
                reset_link = request.build_absolute_uri(f'/reset_password/{token}/')
                message = f"Hi {user.username},\n\nClick the link below to reset your password:\n{reset_link}"

                send_mail(
                    subject='Password Reset Request',
                    message=message,
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[email],
                    fail_silently=False,
                )
                return render(request, 'forget_password.html', {
                    'form': form,
                    'success': 'Password reset link has been sent to your email.'
                })
            else:
                return render(request, 'forget_password.html', {
                    'form': form,
                    'error': 'Please enter a valid registered email.'
                })
    else:
        form = PasswordResetRequestForm()

    return render(request, 'forget_password.html', {'form': form})

def reset_password(request, token):
    username = reset_tokens.get(token)
    if not username:
        return render(request, 'reset_password.html', {'error': 'Invalid or expired link'})

    user = User.objects.get(username=username)

    if request.method == 'POST':
        form = SetNewPasswordForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['new_password']
            user.set_password(new_password)
            user.save()
            # Remove token after successful reset
            reset_tokens.pop(token, None)
            return redirect('ecom_app:login_view')  # Redirect to login
    else:
        form = SetNewPasswordForm(initial={'username': user.username, 'email': user.email})

    return render(request, 'reset_password.html', {'form': form})