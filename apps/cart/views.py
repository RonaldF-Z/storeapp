from django.shortcuts import render,get_object_or_404
from django.contrib.auth.decorators import login_required
from apps.product.models import Product

from apps.wishlist import views as w
from .models import Cart,CartItem

from decimal import Decimal
import datetime
# Create your views here.
@login_required
def getProductsInCart(request):
    current_time = datetime.datetime.now()
    cart_instance, _ = Cart.objects.get_or_create(user=request.user,defaults={
        'total_amount':0,
        'created_at':current_time,
        'updated_at':current_time})
    products_in_cart = CartItem.objects.filter(cart=cart_instance).order_by('created_at')
    total_amount=sum([product.product.price*product.quantity for product in products_in_cart])
    return products_in_cart,total_amount

@login_required
def addProductInCart(request,p_id):
    current_time = datetime.datetime.now()
    product_instance = Product.objects.get(p_id=p_id)
    cart_instance, created = Cart.objects.get_or_create(user=request.user,defaults={
        'total_amount':0,
        'created_at':current_time,
        'updated_at':current_time})
    product_in_cart_instance,created = CartItem.objects.get_or_create(cart=cart_instance,product=product_instance,
        defaults={'quantity':1,'price':product_instance.price,'created_at':current_time})

@login_required
def updateQuantityInCart(request,p_id):
    cart_instance = Cart.objects.get(user=request.user)
    product_instance = Product.objects.get(p_id=p_id)
    product_in_cart_instance = CartItem.objects.get(cart=cart_instance,product=product_instance)
    product_in_cart_instance.quantity = request.POST.get('product_quantity',1)
    product_in_cart_instance.price = product_instance.price*Decimal(product_in_cart_instance.quantity)
    product_in_cart_instance.save()

from django.http import JsonResponse

@login_required
def dinamicUpdateQuantity(request):
    cambios=False
    for key, value in request.POST.items():
        if key.startswith('cantidad_'):
            product_id = key.split('_')[1]
            nueva_cantidad = int(value)
            cart_instance = Cart.objects.get(user=request.user)
            product_instance = Product.objects.get(p_id=product_id)
            updated = CartItem.objects.filter(cart=cart_instance,product=product_instance).update(quantity=nueva_cantidad)
            if updated:
                cambios=True
    return JsonResponse({"status": "ok" if cambios else "no_changes"})

@login_required
def removeProductInCart(request,p_id):
    cart_instance = Cart.objects.get(user=request.user)
    product_instance = Product.objects.get(p_id=p_id)
    product_in_cart_instance = get_object_or_404(CartItem,cart=cart_instance,product=product_instance)
    product_in_cart_instance.delete()

@login_required
def dinamicRemoveProductInCart(request):
    product_id = request.POST.get('product_id')
    cart_instance = Cart.objects.get(user=request.user)
    product_instance = Product.objects.get(p_id=product_id)
    cartitem_instance=CartItem.objects.filter(cart=cart_instance,product=product_instance)
    print(f'removed to cart by ajax {request.user.username}-{cartitem_instance}')
    cartitem_instance.delete()
    return JsonResponse({"status": "ok", "removed_id": product_id})
    
@login_required
def cartFunction(request):
    product_id=request.POST.get('product_id')
    if request.POST.get('add_cart'):
        addProductInCart(request,product_id)
    if request.POST.get('product_quantity'):
        #updateQuantityInCart(request,product_id)
        dinamicUpdateQuantity(request)
    if request.POST.get('remove_cart'):
        print("POST recibido en listProducts:", request.POST)
        #removeProductInCart(request,product_id)
        dinamicRemoveProductInCart(request)
    
