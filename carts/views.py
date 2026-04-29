from django.shortcuts import render, redirect
from store.models import Product
from .models import Cart, CartItem


def _cart_id(request):
    cart = request.session.session_key
    if not cart:
        request.session.create()
        cart = request.session.session_key
    return cart


def add_cart(request, product_id):
    product = Product.objects.get(id=product_id)

    if request.user.is_authenticated:
        cart_items, created = CartItem.objects.get_or_create(
            product=product,
            user=request.user,
            defaults={'quantity': 1}
            
        )
    else:
        cart, _ = Cart.objects.get_or_create(
            cart_id=_cart_id(request)
        )
        cart_items, created = CartItem.objects.get_or_create(
            product=product,
            cart=cart,
            defaults={'quantity': 1}
            
        )                                                        

    if not created:
        cart_items.quantity += 1
   

    cart_items.save()
    return redirect('cart')


def remove_cart(request, product_id):
    product = Product.objects.get(id=product_id)

    try:
        if request.user.is_authenticated:   # ✅ FIX
            cart_items= CartItem.objects.get(product=product, user=request.user)
        else:
            cart = Cart.objects.get(cart_id=_cart_id(request))
            cart_items = CartItem.objects.get(product=product, cart=cart)

        if cart_items.quantity > 1:
            cart_items.quantity -= 1
            cart_items.save()
        else:
            cart_items.delete()

    except:
        pass

    return redirect('cart')


def remove_cart_item(request, product_id):
    product = Product.objects.get(id=product_id)

    try:
        if request.user.is_authenticated:
            cart_item = CartItem.objects.get(product=product, user=request.user)
        else:
            cart = Cart.objects.get(cart_id=_cart_id(request))
            cart_item = CartItem.objects.get(product=product, cart=cart)

        cart_item.delete()

    except:
        pass

    return redirect('cart')


def cart(request):
    cart_items = []
    total = 0
    quantity = 0

    try:
        if request.user.is_authenticated:
            cart_items = CartItem.objects.filter(user=request.user, is_active=True)
        else:
            cart = Cart.objects.filter(cart_id=_cart_id(request)).first()
            if cart:
                cart_items = CartItem.objects.filter(cart=cart, is_active=True)

        for item in cart_items:
            total += item.product.price * item.quantity
            quantity += item.quantity

    except Exception as e:
        print(e)
        cart_items = []
        total = 0
        quantity = 0
    print('CART_ITEMS', cart_items)

    context = {
        'cart_items': cart_items,   # ✅ FIX name
        'quantity': quantity,
        'total': total
    }

    return render(request, 'store/cart.html', context)