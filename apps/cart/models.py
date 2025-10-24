from django.db import models
from django.contrib.auth.models import User
from apps.product.models import Product

# Create your models here.
class Cart(models.Model):
	user = models.ForeignKey(User,on_delete=models.CASCADE)
	total_amount = models.DecimalField(max_digits=10, decimal_places=2)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return f"Cart {self.id} by {self.user.username}"

class CartItem(models.Model):
	cart = models.ForeignKey(Cart,on_delete=models.CASCADE)
	product = models.ForeignKey(Product,on_delete=models.CASCADE)
	quantity = models.IntegerField()
	price = models.DecimalField(max_digits=10, decimal_places=2)
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return f"Cart {self.cart.id} by {self.cart.user.username}: {self.quantity} {self.product.product_name}"


