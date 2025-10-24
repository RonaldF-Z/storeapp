from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.core.paginator import Paginator
import datetime

from .models import Category,Product
from apps.cart.models import CartItem,Cart
from apps.wishlist.models import Wishlist,WishlistItems
from apps.cart import views as c
from apps.wishlist import views as w
from apps.order import views as o

# Create your views here.
def home(request):
	return redirect('signin')

def signin(request):
	if request.user.is_authenticated:
		return redirect('list_products')
	if request.method=='GET':
		return render(request,'signin.html',{
		    'form': AuthenticationForm
		})
	else:
		user = authenticate(request,username=request.POST['username'],password=request.POST['password'])
		if user is None:
			return render(request,'signin.html',{
				'form': AuthenticationForm,
				'error': 'Username or password is incorrect!'
			})
		else:
			login(request,user)
			return redirect('list_products')

def signup(request):
    if request.method=='GET':
        return render(request,'signup.html',{
            'form': UserCreationForm
        })
    else:
        if request.POST['password1']==request.POST['password2']:
            try:
                user = User.objects.create_user(username=request.POST['username'],password=request.POST['password1'])
                user.save()
                login(request,user)
                return redirect('list_products')
            except IntegrityError:
                return render(request,'signup.html',{
                    'form': UserCreationForm,
                    'error': 'Username already exists'
                })
        return render(request,'signup.html',{
            'form': UserCreationForm,
            'error': 'Passwords do not match'
        })

@login_required
def signout(request):
    logout(request)
    return redirect('home')

@login_required
def productsIsInWishAndCart(request,products):
    current_time = datetime.datetime.now()
    cart_exists = Cart.objects.filter(user=request.user).exists()
    if cart_exists:
        for product in products:
            product_instance = Product.objects.get(p_id=product.p_id)
            cart_instance = Cart.objects.get(user=request.user)
            product_in_cart_exists = CartItem.objects.filter(cart=cart_instance,product=product_instance).exists()
            product.is_in_cart=True if product_in_cart_exists else False
            wishlist_instance,_ = Wishlist.objects.get_or_create(user=request.user,defaults={'created_at':current_time,'updated_at':current_time})
            product_in_wishlist_exists = WishlistItems.objects.filter(wishlist=wishlist_instance,product=product_instance).exists()
            product.is_in_wishlist=True if product_in_wishlist_exists else False
    else:
        for product in products:
            product.is_in_cart=False

@login_required
def productIsInWishAndCart(request,product):
    current_time = datetime.datetime.now()
    product_instance = Product.objects.get(p_id=product.p_id)
    cart_instance = Cart.objects.get(user=request.user)
    product_is_cart_exists=CartItem.objects.filter(cart=cart_instance,product=product_instance).exists()
    product.is_in_cart=True if product_is_cart_exists else False
    wishlist_instance,_ = Wishlist.objects.get_or_create(user=request.user,defaults={'created_at':current_time,'updated_at':current_time})
    product_is_wishlist_exists=WishlistItems.objects.filter(wishlist=wishlist_instance,product=product_instance).exists()
    product.is_in_wishlist = True if product_is_wishlist_exists else False

@login_required
def listProducts(request):
    if request.method=='POST':
        print(request.POST)
        c.cartFunction(request)
        w.wishlistFunction(request)
        response = o.orderFunction(request)
        if response:
            return response
    #Obtención de productos y paginación
    all_categories = Category.objects.all().order_by('category_name')
    list_category = [category for category in all_categories]
    selected_cat = request.GET.get('chosen_category',None)
    searched_product = request.GET.get('searched_product',None)
    if selected_cat and searched_product:
        all_products = Product.objects.filter(category__category_name=selected_cat,product_name__icontains=searched_product,price__gt=0)
    elif selected_cat:
        all_products = Product.objects.filter(category__category_name=selected_cat,price__gt=0)
    elif searched_product:
        all_products = Product.objects.filter(product_name__icontains=searched_product,price__gt=0)
    else: all_products = Product.objects.filter(price__gt=0)
    paginator = Paginator(all_products,16)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    productsIsInWishAndCart(request,page_obj)
    products_in_cart,total_amount = c.getProductsInCart(request)
    return render(request,'list_products.html',{
        'page_obj':page_obj,
        'list_category':list_category,
        'selected_cat':selected_cat,
        'searched_product':searched_product,
        'products_in_cart':products_in_cart,
        'total_amount':total_amount
    })

@login_required
def productDetail(request,product_name):
    if request.method=='POST':
        c.cartFunction(request)
        w.wishlistFunction(request)
        response = o.orderFunction(request)
        if response:
            return response
    product_id = request.POST.get('product_id')
    products_in_cart,total_amount = c.getProductsInCart(request)
    product_instance = Product.objects.get(p_id=product_id)
    productIsInWishAndCart(request,product_instance)
    return render(request,'product_detail.html',{
        'product':product_instance,
        'products_in_cart':products_in_cart,
        'total_amount':total_amount
    })