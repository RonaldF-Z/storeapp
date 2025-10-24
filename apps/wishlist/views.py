from django.shortcuts import render,get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Wishlist,WishlistItems
from apps.product.models import Product

from apps.product import views as p
from apps.cart import views as c
from apps.order import views as o
import datetime
# Create your views here.

@login_required
def addProductToWishlist(request,p_id):
    current_time = datetime.datetime.now()
    product_instance = Product.objects.get(p_id=p_id)
    wishlist_instance,_ = Wishlist.objects.get_or_create(user=request.user,defaults={'created_at':current_time,'updated_at':current_time})
    product_in_wishlist,_ = WishlistItems.objects.get_or_create(wishlist=wishlist_instance,product=product_instance,created_at=current_time)

@login_required
def removeProductToWishlist(request,p_id):
    product_instance = get_object_or_404(Product,p_id=p_id)
    wishlist_instance = Wishlist.objects.get(user=request.user)
    product_in_wishlist = get_object_or_404(WishlistItems,wishlist=wishlist_instance,product=product_instance)
    product_in_wishlist.delete()

@login_required
def wishlistFunction(request):
    product_id=request.POST.get('product_id')
    if request.POST.get('add_wishlist'):
        addProductToWishlist(request,product_id)
    if request.POST.get('remove_wishlist'):
        removeProductToWishlist(request,product_id)

@login_required
def getProductsInWishlist(request):
    if request.method=='POST':
        c.cartFunction(request)
        wishlistFunction(request)
        response = o.orderFunction(request)
        if response:
            return response
    current_time = datetime.datetime.now()
    wishlist_instance,_ = Wishlist.objects.get_or_create(user=request.user,defaults={'created_at':current_time,'updated_at':current_time})
    products = WishlistItems.objects.filter(wishlist=wishlist_instance).order_by('created_at')
    products_id = [products.product.p_id for products in products]
    products_in_wishlist = Product.objects.filter(p_id__in=products_id)
    p.productsIsInWishAndCart(request,products_in_wishlist)
    products_in_cart,total_amount = c.getProductsInCart(request)
    return render(request,'wishlist.html',{
        'products_in_wishlist':products_in_wishlist,
        'products_in_cart':products_in_cart,
        'total_amount':total_amount
    })