from django.shortcuts import render, redirect
from carts.models import Cart, CartItem
from carts.views import _cart_id
from .models import Order,OrderItem
import datetime
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.http import HttpResponse
from .models import Order, OrderItem



def checkout(request):
    try:
        if request.user.is_authenticated:
            cart_items = CartItem.objects.filter(user=request.user, is_active=True)
        else:
            cart = Cart.objects.filter(cart_id=_cart_id(request)).first()
            cart_items = CartItem.objects.filter(cart=cart, is_active=True) if cart else []

        total = 0
        quantity = 0

        for item in cart_items:
            total += item.product.price * item.quantity
            quantity += item.quantity

    except:
        cart_items = []
        total = 0
        quantity = 0

    return render(request, 'store/checkout.html', {
        'cart_items': cart_items,
        'total': total,
        'quantity': quantity
    })


def place_order(request):
    if request.method == "POST":

        if request.user.is_authenticated:
            cart_items = CartItem.objects.filter(user=request.user)
        else:
            cart = Cart.objects.filter(cart_id=_cart_id(request)).first()
            cart_items = CartItem.objects.filter(cart=cart) if cart else []

        total = 0

        for item in cart_items:
            total += item.product.price * item.quantity

        order = Order.objects.create(
        user=request.user if request.user.is_authenticated else None,
        first_name=request.POST.get('first_name'),
        last_name=request.POST.get('last_name'),
        email=request.POST.get('email'),
        address=request.POST.get('address'),
        city=request.POST.get('city'),
        country=request.POST.get('country'),
        zip_code=request.POST.get('zip_code'),
        order_total=total,
        )
                # OPTIONAL: cart clear
        
    # Generate Order number
   
    order.order_number = str(datetime.datetime.now().strftime('%Y%m%d%H%M%S')) + str(order.id)
    order.save()
    for item in cart_items:
        OrderItem.objects.create(
            order = order,
            product = item.product,
            quantity = item.quantity,
            product_price = item.product.price,
            user = request.user if request.user.is_authenticated else None



        )
    cart_items.delete()
    return redirect('order_success',order_id=order.id)

    
def order_success(request,order_id):
    order = Order.objects.get(id=order_id)
    order_items= OrderItem.objects.filter(order = order)
    return render(request,'store/success.html',{'order':order, 'order_items':order_items})





def generate_invoice(request, order_id):
    order = Order.objects.get(id=order_id)
    order_items = OrderItem.objects.filter(order=order)

    template = get_template('store/invoice.html')
    html = template.render({
        'order': order,
        'order_items': order_items
    })

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{order.order_number}.pdf"'

    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse('Error generating PDF')

    return response

        