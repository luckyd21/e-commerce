from os.path import exists

from django.db.models import Model
from django.shortcuts import render,redirect
from .forms import RegistrationForm
from .models import Account
from carts.models import Cart,CartItem
from django.contrib import messages,auth
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from carts.views import _cart_id



def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            first_name = form.cleaned_data['first_name']
            last_name = form.cleaned_data['last_name']
            phone_number = form.cleaned_data['phone_number']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            username = email.split('@')[0]
            user = Account.objects.create_user(first_name = first_name, last_name = last_name,email=email,username=username)
            user.phone_number = phone_number
            user.set_password(password)
            user.save()
            messages.success(request,'Registration Successful')
            return redirect('register')
    else:
        form = RegistrationForm()
    context = {'form':form}
    return render(request,'accounts/register.html',context)
def login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = auth.authenticate(email=email, password=password)

        if user is not None:
            try:
                cart = Cart.objects.get(cart_id=_cart_id(request))
                cart_items = CartItem.objects.filter(cart=cart)

                for item in cart_items:
                    user_item, created = CartItem.objects.get_or_create(
                        product=item.product,
                        user=user
                    )

                    if not created:
                        user_item.quantity += item.quantity

                    user_item.save()

                cart_items.delete()

            except:
                pass

            auth.login(request, user)
            messages.success(request, 'Login successful')
            return redirect('home')

        else:
            messages.error(request, 'Invalid credentials')
            return redirect('login')

    return render(request, 'accounts/login.html')
@login_required(login_url='login')
def logout(request):
    auth_logout(request)
    messages.success(request,'logout successful')
    return redirect('login')
