from django.db import models
from django.conf import settings
from django.db import transaction
from django.core.exceptions import ValidationError
# Create your models here.
class Category(models.Model):
    name=models.CharField(max_length=100)

    def __str__(self):
        return self.name



class Product(models.Model):
    name=models.CharField(max_length=100)
    category=models.ForeignKey(Category,on_delete=models.PROTECT)
    unit=models.CharField(max_length=10,choices=[("piece","Piece"),("kg","kilogram")],default="piece")
    quantity=models.DecimalField(max_digits=10, decimal_places=3 ,default=0)
    sale_price=models.DecimalField(max_digits=10,decimal_places=2)
    created_at=models.DateTimeField(auto_now_add=True)
    expiry_date=models.DateField(null=True, blank=True)

    def __str__(self):
            return f"{self.name} ({self.category.name})"

class SaleInvoice(models.Model):
     customer_name=models.CharField(max_length=50,blank=True)
     employee=models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
     date=models.DateField(auto_now_add=True)
     discount_invo = models.DecimalField(max_digits=5, decimal_places=2, default=0)

     def delete(self, *args, **kwargs):
        with transaction.atomic():

            
            for item in self.items.all():
                item.delete()
        super().delete(*args, **kwargs)

     @property
     def total(self):
          totals=self.items.all()
          totalsum=sum(item.total for item in totals)
          totalsum=totalsum-(totalsum * self.discount_invo /100)
          return totalsum

     def __str__(self):
          return f"Invoice #{self.id}"

class SaleItem(models.Model):
     invoice=models.ForeignKey(SaleInvoice,on_delete=models.CASCADE,related_name='items')
     product=models.ForeignKey(Product,on_delete=models.PROTECT)
     sale_price=models.DecimalField(max_digits=10,decimal_places=2,blank=True)
     quantity=models.DecimalField(max_digits=10, decimal_places=3 ,default=0)
     discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
     def save(self, *args, **kwargs):
             if self.sale_price is None:
                 self.sale_price = self.product.sale_price
             with transaction.atomic():
               
                if self.pk:
                    old_qty = SaleItem.objects.get(pk=self.pk).quantity
                else:
                    old_qty = 0
                
                diff=self.quantity- old_qty

                if diff > self.product.quantity:
                    raise ValidationError("The Product not enough ")
                else:
                    self.product.quantity -=diff
                    self.product.save()
                super().save(*args, **kwargs)
     def delete(self, *args, **kwargs):
     
        with transaction.atomic():

            self.product.quantity += self.quantity
            self.product.save()
            super().delete(*args, **kwargs)
                
     @property
     def total(self):
      if self.sale_price is None:
           return 0
      else:
        total=self.sale_price * self.quantity
        total=total - (total*self.discount_percent/100)
        return round(total,2)
     def __str__(self):
          return f"{self.invoice}    {self.product}   {self.total}"

      
     
class PurchaseInvoice(models.Model):

    seller_name=models.CharField(max_length=50)
    date=models.DateField(auto_now_add=True)
    employee=models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    def delete(self,*args, **kwargs):
    
        with transaction.atomic():
            for item in self.items.all():
                item.delete()
            super().delete(*args,**kwargs)

    @property
    def total(self):
         totals=self.items.all()
         totalsum=sum(item.total for item in totals)
         return totalsum

    def __str__(self):
        return f"#{self.id}  Seller : {self.seller_name}  Total : {self.total}"

     

class PurchaseItem(models.Model):
    invoice_purchase=models.ForeignKey(PurchaseInvoice,on_delete=models.CASCADE,related_name="items")
    product=models.ForeignKey(Product,on_delete=(models.PROTECT))
    production_date=models.DateField(null=True,blank=True)
    expire_date=models.DateField(null=True, blank=True)
    cost_price=models.DecimalField(max_digits=10,decimal_places=3)
    quantity=models.DecimalField(max_digits=10,decimal_places=3)


    def save(self,*args, **kwargs):

        with transaction.atomic():
            if self.pk:
                old_qty = PurchaseItem.objects.get(pk=self.pk).quantity
            else:
                old_qty = 0
            
                
            diff=self.quantity - old_qty
            new_stock=self.product.quantity + diff
            if  new_stock < 0 :
                raise ValidationError("Have Error in Stock")
            self.product.quantity=new_stock
            self.product.save()            
            super().save(*args,**kwargs)

    def delete(self,*args, **kwargs):

        with transaction.atomic():
            if self.product.quantity < self.quantity:
               raise ValidationError("This Invoice can't delete")
            self.product.quantity -= self.quantity
            self.product.save()

            super().delete(*args,**kwargs)
        
        
        
    @property
    def total(self):
        if self.cost_price is None or self.quantity is None:
            return 0
        
        return self.cost_price * self.quantity

    def __str__(self):
        return f"{self.product}  total {self.total}"



