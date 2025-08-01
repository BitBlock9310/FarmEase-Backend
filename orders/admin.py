from django.contrib import admin
from .models import Order, OrderItem, Payment, Shipping, OrderStatusHistory, Refund

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['total_price']
    fields = ['product', 'product_name', 'unit_price', 'quantity', 'total_price', 'variant_name', 'variant_value', 'is_cancelled']

class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    readonly_fields = ['created_at', 'updated_at']
    fields = ['payment_method', 'amount', 'currency', 'status', 'transaction_id']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'order_id', 'user', 'status', 'payment_status', 'total_amount', 
        'get_items_count', 'created_at'
    ]
    list_filter = [
        'status', 'payment_status', 'created_at', 'confirmed_at', 
        'shipped_at', 'delivered_at'
    ]
    search_fields = ['order_id', 'user__username', 'user__email']
    readonly_fields = [
        'order_id', 'created_at', 'updated_at', 'confirmed_at', 
        'shipped_at', 'delivered_at', 'cancelled_at'
    ]
    inlines = [OrderItemInline, PaymentInline]
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_id', 'user', 'status', 'payment_status')
        }),
        ('Pricing', {
            'fields': ('subtotal', 'tax_amount', 'shipping_amount', 'discount_amount', 'total_amount')
        }),
        ('Addresses', {
            'fields': ('shipping_address', 'billing_address')
        }),
        ('Payment', {
            'fields': ('payment_method', 'transaction_id')
        }),
        ('Notes', {
            'fields': ('customer_notes', 'admin_notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'confirmed_at', 'shipped_at', 'delivered_at', 'cancelled_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['confirm_orders', 'ship_orders', 'deliver_orders', 'cancel_orders']
    
    def confirm_orders(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(status='pending').update(
            status='confirmed', 
            confirmed_at=timezone.now()
        )
        self.message_user(request, f'{updated} orders confirmed.')
    confirm_orders.short_description = "Confirm selected orders"
    
    def ship_orders(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(status='processing').update(
            status='shipped', 
            shipped_at=timezone.now()
        )
        self.message_user(request, f'{updated} orders shipped.')
    ship_orders.short_description = "Ship selected orders"
    
    def deliver_orders(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(status='shipped').update(
            status='delivered', 
            delivered_at=timezone.now()
        )
        self.message_user(request, f'{updated} orders delivered.')
    deliver_orders.short_description = "Deliver selected orders"
    
    def cancel_orders(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(status__in=['pending', 'confirmed', 'processing']).update(
            status='cancelled', 
            cancelled_at=timezone.now()
        )
        self.message_user(request, f'{updated} orders cancelled.')
    cancel_orders.short_description = "Cancel selected orders"

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = [
        'order', 'product_name', 'quantity', 'unit_price', 'total_price', 
        'is_cancelled', 'created_at'
    ]
    list_filter = ['is_cancelled', 'created_at']
    search_fields = ['order__order_id', 'product_name', 'product__name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        'order', 'payment_method', 'amount', 'currency', 'status', 
        'transaction_id', 'created_at'
    ]
    list_filter = ['payment_method', 'status', 'currency', 'created_at']
    search_fields = ['order__order_id', 'transaction_id', 'gateway_transaction_id']
    readonly_fields = ['created_at', 'updated_at', 'completed_at', 'failed_at']
    ordering = ['-created_at']
    
    actions = ['mark_as_completed', 'mark_as_failed']
    
    def mark_as_completed(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(status='processing').update(
            status='completed', 
            completed_at=timezone.now()
        )
        self.message_user(request, f'{updated} payments marked as completed.')
    mark_as_completed.short_description = "Mark selected payments as completed"
    
    def mark_as_failed(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(status='processing').update(
            status='failed', 
            failed_at=timezone.now()
        )
        self.message_user(request, f'{updated} payments marked as failed.')
    mark_as_failed.short_description = "Mark selected payments as failed"

@admin.register(Shipping)
class ShippingAdmin(admin.ModelAdmin):
    list_display = [
        'order', 'shipping_method', 'status', 'tracking_number', 
        'carrier', 'estimated_delivery', 'created_at'
    ]
    list_filter = ['shipping_method', 'status', 'carrier', 'created_at']
    search_fields = ['order__order_id', 'tracking_number']
    readonly_fields = ['created_at', 'updated_at', 'shipped_at', 'delivered_at']
    ordering = ['-created_at']
    
    actions = ['mark_as_shipped', 'mark_as_delivered']
    
    def mark_as_shipped(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(status='confirmed').update(
            status='shipped', 
            shipped_at=timezone.now()
        )
        self.message_user(request, f'{updated} shipments marked as shipped.')
    mark_as_shipped.short_description = "Mark selected shipments as shipped"
    
    def mark_as_delivered(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(status='out_for_delivery').update(
            status='delivered', 
            delivered_at=timezone.now()
        )
        self.message_user(request, f'{updated} shipments marked as delivered.')
    mark_as_delivered.short_description = "Mark selected shipments as delivered"

@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ['order', 'status', 'created_by', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['order__order_id', 'created_by__username']
    readonly_fields = ['created_at']
    ordering = ['-created_at']

@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = [
        'order', 'payment', 'amount', 'reason', 'status', 
        'processed_by', 'created_at'
    ]
    list_filter = ['reason', 'status', 'created_at']
    search_fields = ['order__order_id', 'payment__transaction_id']
    readonly_fields = ['created_at', 'updated_at', 'processed_at']
    ordering = ['-created_at']
    
    actions = ['approve_refunds', 'reject_refunds', 'process_refunds']
    
    def approve_refunds(self, request, queryset):
        updated = queryset.filter(status='pending').update(status='approved')
        self.message_user(request, f'{updated} refunds approved.')
    approve_refunds.short_description = "Approve selected refunds"
    
    def reject_refunds(self, request, queryset):
        updated = queryset.filter(status='pending').update(status='rejected')
        self.message_user(request, f'{updated} refunds rejected.')
    reject_refunds.short_description = "Reject selected refunds"
    
    def process_refunds(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(status='approved').update(
            status='processed', 
            processed_at=timezone.now()
        )
        self.message_user(request, f'{updated} refunds processed.')
    process_refunds.short_description = "Process selected refunds"
