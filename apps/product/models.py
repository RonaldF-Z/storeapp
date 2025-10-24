from django.db import models
# Create your models here.

class Category(models.Model):
	category_name = models.CharField(max_length=100)

	def __str__(self):
		return self.category_name

class Product(models.Model):
	p_id = models.CharField(max_length=100,primary_key=True) 
	product_name = models.TextField()
	category  = models.ForeignKey(Category,on_delete=models.CASCADE)
	price = models.DecimalField(max_digits=10,decimal_places=2)
	image_url = models.CharField(max_length=255)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return f"{self.product_name}: s/{self.price}"
