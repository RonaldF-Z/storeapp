from django.urls import path
from apps.payment import views as p

app_name = 'payment'
urlpatterns = [
    path('process/',p.payment_process,name='process'),
    path('completed/',p.payment_completed,name='completed'),
    path('canceled/',p.payment_canceled,name='canceled'),
]