from django.contrib import admin
from .models import Category,Product,SaleInvoice,SaleItem,PurchaseInvoice,PurchaseItem

# Register your models here.

admin.site.register(Category)

class ProductAdmin(admin.ModelAdmin):
    list_display=("name", "category", "unit", "sale_price", "quantity")
    readonly_fields=("quantity",)
admin.site.register(Product,ProductAdmin)

class SaleItemInline(admin.TabularInline):
    model=SaleItem
    extra=1
    readonly_fields = ("total",)

class SaleInvoiceAdmino(admin.ModelAdmin):
    list_display=("id","customer_name","date","total")
    inlines=[SaleItemInline]

admin.site.register(SaleInvoice,SaleInvoiceAdmino)


class PurchaseItemInline(admin.TabularInline):
    model=PurchaseItem
    extra=1
    readonly_fields=("total",)

class PurchaseInvoiceAdmin(admin.ModelAdmin):
    list_display=("id","seller_name","date","total")
    inlines=[PurchaseItemInline]

admin.site.register(PurchaseInvoice,PurchaseInvoiceAdmin)