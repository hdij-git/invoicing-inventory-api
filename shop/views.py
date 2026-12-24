from django.shortcuts import render
from rest_framework import generics
from .models import Product,SaleInvoice,PurchaseInvoice
from .serializers import ProductSerialiser,SaleInvoiceSerializer,PurchaseInvoiceSerializer
# Create your views here.

class ProductList(generics.ListCreateAPIView):
    queryset=Product.objects.all()
    serializer_class=ProductSerialiser



class SaleInvoiceList(generics.ListCreateAPIView):
    queryset=SaleInvoice.objects.all()
    serializer_class=SaleInvoiceSerializer

    def perform_create(self, serializer):
        serializer.save(employee=self.request.user)

class PurchaseInvoiceList(generics.ListCreateAPIView):
    queryset=PurchaseInvoice.objects.all()
    serializer_class=PurchaseInvoiceSerializer

    def perform_create(self, serializer):
        serializer.save(employee=self.request.user)

