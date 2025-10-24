"""
URL configuration for restoreapp project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,re_path,include
from apps.product import views as p
from apps.wishlist import views as w
from apps.order import views as o
from apps.cart import views as c

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',p.home,name='home'),
    path('signin/',p.signin,name='signin'),
    path('signup/',p.signup,name='signup'),
    path('logout/',p.signout,name='logout'),
    path('list_products/',p.listProducts,name='list_products'),
    re_path(r'^list_products/(?P<product_name>.+)/$',p.productDetail,name='product_detail'),
    path('wishlist/',w.getProductsInWishlist,name='wishlist'),
    path('orders/',o.getOrders,name='orders'),
    path('orders/<str:o_id>',o.getOrderDetail,name='order_detail'),
    path('payment/',include('apps.payment.urls'),name='payment'),

    path('cart/update/', c.dinamicUpdateQuantity, name='dinamicUpdateQuantity'),
    path('cart/remove/', c.dinamicRemoveProductInCart, name='dinamicRemoveProductInCart'),
]
