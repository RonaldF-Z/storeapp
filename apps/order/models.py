from django.db import models
from django.contrib.auth.models import User
from apps.product.models import Product

# Create your models here.
class Order(models.Model):
	LOGISTIC_STATUS_CHOICES = [
		('Pending','Pending'),
		('In Stand','In Stand'),
		('Delivered','Delivered'),
		('Cancelled','Cancelled')]
	PAYMENT_STATUS_CHOICES = [
		('Pending','Pending'),
		('COD','COD'), #Cash on Delivery
		('Paid','Paid')]

	user = models.ForeignKey(User,on_delete=models.CASCADE)
	total_amount = models.DecimalField(max_digits=10, decimal_places=2)
	logistic_status = models.CharField(max_length=20,choices=LOGISTIC_STATUS_CHOICES,default='Pending')
	payment_status = models.CharField(max_length=20,choices=PAYMENT_STATUS_CHOICES,default='Pending')
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return f"Order {self.id} by {self.user.username}"

class OrderDetail(models.Model):
	order = models.ForeignKey(Order,on_delete=models.CASCADE)
	product = models.ForeignKey(Product,on_delete=models.CASCADE)
	quantity = models.PositiveIntegerField()
	price = models.DecimalField(max_digits=10, decimal_places=2)
	created_at = models.DateTimeField() #tomara la fecha cuando se añadio al carrito

	def __str__(self):
		return f"Order {self.order.id} by {self.order.user.username}: {self.quantity} {self.product.product_name}"
