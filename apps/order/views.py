from django.shortcuts import render,get_list_or_404,redirect
from django.contrib.auth.decorators import login_required

from .models import Order,OrderDetail
from apps.product.models import Product
from apps.cart.models import Cart

from apps.cart import views as c

import datetime
from django.urls import reverse #necesario para pagos

# Create your views here.
@login_required
def make_order(request,products_in_cart,total_amount):
	current_time = datetime.datetime.now()
	order_instance = Order.objects.create(user=request.user,total_amount=total_amount,created_at=current_time,
		updated_at=current_time)
	for product in products_in_cart:
		product_instance = Product.objects.get(p_id=product.product.p_id)
		OrderDetail.objects.create(order=order_instance,product=product_instance,quantity=product.quantity,price=product.product.price*product.quantity,created_at=current_time)
	cart_instance = Cart.objects.get(user=request.user)
	cart_instance.delete()
	request.session['order_id']=order_instance.id ##
	return redirect(reverse('payment:process')) ##

@login_required
def orderFunction(request):
	if request.POST.get('make_order'):
			products_in_cart,total_amount = c.getProductsInCart(request)
			if products_in_cart:
				return make_order(request,products_in_cart,total_amount)
	if request.POST.get('Cancelled'):
		order_instance = Order.objects.get(user=request.user,id=request.POST.get('order_id'))
		order_instance.logistic_status = request.POST.get('Cancelled')
		order_instance.save()

@login_required
def getOrders(request):
	if request.method=='POST':
		response = orderFunction(request)
		if response:
			return response
		c.cartFunction(request)
	orders= Order.objects.filter(user=request.user).order_by('-updated_at')
	products_in_cart,total_amount=c.getProductsInCart(request)
	return render(request,'orders.html',{
		'orders':orders,
		'products_in_cart':products_in_cart,
		'total_amount':total_amount})

@login_required
def getOrderDetail(request,o_id):
	if request.method=='POST':
		response = orderFunction(request)
		if response:
			return response
		c.cartFunction(request)
	order_instance = Order.objects.get(user=request.user,id=o_id)
	products_in_order = OrderDetail.objects.filter(order=order_instance)
	products_in_cart,total_amount=c.getProductsInCart(request)
	return render(request,'order_detail.html',{
		'order_instance':order_instance,
		'products_in_order':products_in_order,
		'products_in_cart':products_in_cart,
		'total_amount':total_amount})