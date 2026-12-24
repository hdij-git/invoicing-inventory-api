from django.urls import path
from .views import ProductList,SaleInvoiceList,PurchaseInvoiceList

urlpatterns = [
    path('products/',ProductList.as_view()),
    path('sales/',SaleInvoiceList.as_view()),
    path('purchase/',PurchaseInvoiceList.as_view()),
]
