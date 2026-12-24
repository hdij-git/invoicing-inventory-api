from rest_framework import serializers
from .models import Product,Category,SaleInvoice,SaleItem,PurchaseInvoice,PurchaseItem
from django.db import transaction
from django.core.exceptions import ValidationError as DjangoValidationError

class ProductSerialiser(serializers.ModelSerializer):

    class Meta:
        model=Product
        fields=["id","name", "category", "unit", "sale_price", "quantity"]
        read_only_fields = ["quantity"]

class SaleItemSerializer(serializers.ModelSerializer):
    total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = SaleItem
        fields = ["product","sale_price","quantity","discount_percent","total"]
        read_only_fields = ["sale_price"]

class SaleInvoiceSerializer(serializers.ModelSerializer):
    items = SaleItemSerializer(many=True)
    total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = SaleInvoice
        fields = ["id","customer_name","employee","discount_invo","total","date","items"]
        read_only_fields = ["employee"]

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        try:
            with transaction.atomic():
                invoice =SaleInvoice.objects.create(**validated_data)
                for item in items_data:
                    SaleItem.objects.create(invoice=invoice, **item)
        except DjangoValidationError as e:
            raise serializers.ValidationError({"detail": e.messages})
        return invoice


class PurchaseItemsSerializer(serializers.ModelSerializer):
    total=serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    class Meta:
            model = PurchaseItem
            fields = ["product","production_date","expire_date","cost_price","quantity","total"]
            read_only_fields = [""]

class PurchaseInvoiceSerializer(serializers.ModelSerializer):
    items=PurchaseItemsSerializer(many=True)
    total=serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model=PurchaseInvoice
        fields = ["id","seller_name","employee","date","total","items"]
        read_only_fields = ["employee"]

    def create(self, validated_data):
            items_data = validated_data.pop('items')
            try:
                with transaction.atomic():
                    invoice =PurchaseInvoice.objects.create(**validated_data)
                    for item in items_data:
                        PurchaseItem.objects.create(invoice_purchase=invoice, **item)
            except DjangoValidationError as e:
                raise serializers.ValidationError({"detail": e.messages})
            return invoice