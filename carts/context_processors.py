from .models import Cart,CartItem
from .views import _cart_id
from store.views import Product
def counter(request):
    cart_count = 0
    total = 0
    cart_items = []
    if 'admin' in request.path:
        return {}
    else:
        


        try:
            if request.user.is_authenticated:
               cart_items = CartItem.objects.filter( user = request.user)
            else:
                cart = Cart.objects.get(cart_id =_cart_id(request)).first()
                cart_items = CartItem.objects.filter(cart = cart,is_active =True) if cart else[]
            for item in cart_items:
                cart_count += item.quantity
                total += item.product.price * item.quantity
        except:
            pass
    return dict(cart_count = cart_count, cart_items=cart_items, total=total)

            