from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from apps.product.models import Product

# Create your models here.
class Wishlist(models.Model):
	user = models.ForeignKey(User,on_delete=models.CASCADE)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return f"Wishlist {self.id} by {self.user.username}"

class WishlistItems(models.Model):
	wishlist = models.ForeignKey(Wishlist,on_delete=models.CASCADE)
	product = models.ForeignKey(Product,on_delete=models.CASCADE)
	created_at = models.DateTimeField(default=timezone.now)

	def __str__(self):
		return f"Wishlist {self.wishlist.id} by {self.wishlist.user.username}: {self.product.product_name}"
