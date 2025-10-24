from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from decimal import Decimal
import stripe
from django.conf import settings
from django.urls import reverse
from django.contrib import messages
from apps.order.models import Order,OrderDetail
# Create your views here.
stripe.api_key=settings.STRIPE_SECRET_KEY
stripe.api_version=settings.STRIPE_API_VERSION

@login_required
def payment_process(request):
    order_id = request.session.get('order_id')
    if not request.session.get('order_id'):
        request.session['order_id']=request.POST['order_id']
        order_id = request.POST['order_id']
    order = get_object_or_404(Order,id=order_id)
    order_items = OrderDetail.objects.filter(order=order)
    if request.method == 'POST':
        success_url = request.build_absolute_uri(reverse('payment:completed'))
        cancel_url = request.build_absolute_uri(reverse('payment:canceled'))
        session_data = {
            'mode':'payment',
            'client_reference_id': order.id,
            'success_url': success_url,
            'cancel_url': cancel_url,
            'line_items': []
        }
        for item in order_items:
            session_data['line_items'].append({
                'price_data':{
                    'unit_amount': int(item.product.price*Decimal('100')),
                    'currency':'usd',
                    'product_data': {
                        'name': item.product.product_name
                    }
                },
                'quantity':item.quantity
            })
        session = stripe.checkout.Session.create(**session_data)
        return redirect(session.url,code=303)
    else:
        return render(request,'process.html',locals())
    
@login_required
def payment_completed(request):
    order_id = request.POST.get('order_id') if not request.session.get('order_id') else request.session.get('order_id')
    order_instance = get_object_or_404(Order,id=order_id)
    order_instance.payment_status='Paid'
    order_instance.save()
    if request.session['order_id']:
        del request.session['order_id']
    messages.success(request,'Your Payment was successful')
    return render(request,'completed.html')

@login_required
def payment_canceled(request):
    order_id = request.POST.get('order_id') if not request.session.get('order_id') else request.session.get('order_id')
    if request.session['order_id']:
        del request.session['order_id']
    messages.error(request,'Your Payment has not been processed')
    return render(request,'canceled.html')