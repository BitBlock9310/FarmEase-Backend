from django.contrib import admin
from .models import Cart, CartItem, Coupon, CouponUsage, SavedForLater

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ['product_name', 'product_price', 'get_total_price']
    fields = ['product', 'product_name', 'product_price', 'quantity', 'variant_name', 'variant_value', 'variant_price_adjustment']

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'is_active', 'subtotal', 'tax_amount', 'shipping_amount', 
        'discount_amount', 'total_amount', 'get_items_count', 'created_at'
    ]
    list_filter = ['is_active', 'created_at', 'updated_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [CartItemInline]
    
    fieldsets = (
        ('Cart Information', {
            'fields': ('user', 'session_key', 'is_active')
        }),
        ('Pricing', {
            'fields': ('subtotal', 'tax_amount', 'shipping_amount', 'discount_amount', 'total_amount')
        }),
        ('Coupon', {
            'fields': ('applied_coupon',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['calculate_totals', 'deactivate_carts', 'activate_carts']
    
    def calculate_totals(self, request, queryset):
        for cart in queryset:
            cart.calculate_totals()
        self.message_user(request, f'Recalculated totals for {queryset.count()} carts.')
    calculate_totals.short_description = "Recalculate totals for selected carts"
    
    def deactivate_carts(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} carts deactivated.')
    deactivate_carts.short_description = "Deactivate selected carts"
    
    def activate_carts(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} carts activated.')
    activate_carts.short_description = "Activate selected carts"

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = [
        'cart', 'product_name', 'quantity', 'get_unit_price', 'get_total_price', 
        'is_available', 'created_at'
    ]
    list_filter = ['created_at', 'updated_at']
    search_fields = ['cart__user__username', 'product_name', 'product__name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    def get_unit_price(self, obj):
        return obj.get_unit_price()
    get_unit_price.short_description = 'Unit Price'
    
    def get_total_price(self, obj):
        return obj.get_total_price()
    get_total_price.short_description = 'Total Price'
    
    def is_available(self, obj):
        return obj.is_available()
    is_available.boolean = True
    is_available.short_description = 'Available'

@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = [
        'code', 'description', 'discount_type', 'discount_value', 
        'is_active', 'is_valid', 'current_usage', 'max_usage', 'valid_from', 'valid_until'
    ]
    list_filter = [
        'discount_type', 'is_active', 'valid_from', 'valid_until', 'created_at'
    ]
    search_fields = ['code', 'description']
    readonly_fields = ['current_usage', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('code', 'description', 'discount_type', 'discount_value')
        }),
        ('Usage Limits', {
            'fields': ('max_usage', 'current_usage', 'max_usage_per_user')
        }),
        ('Minimum Requirements', {
            'fields': ('min_order_amount', 'min_items')
        }),
        ('Validity', {
            'fields': ('is_active', 'valid_from', 'valid_until')
        }),
        ('Applicability', {
            'fields': ('applicable_categories', 'applicable_products', 'excluded_products'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_coupons', 'deactivate_coupons', 'reset_usage']
    
    def activate_coupons(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} coupons activated.')
    activate_coupons.short_description = "Activate selected coupons"
    
    def deactivate_coupons(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} coupons deactivated.')
    deactivate_coupons.short_description = "Deactivate selected coupons"
    
    def reset_usage(self, request, queryset):
        updated = queryset.update(current_usage=0)
        self.message_user(request, f'{updated} coupons usage reset.')
    reset_usage.short_description = "Reset usage for selected coupons"
    
    def is_valid(self, obj):
        return obj.is_valid()
    is_valid.boolean = True
    is_valid.short_description = 'Valid'

@admin.register(CouponUsage)
class CouponUsageAdmin(admin.ModelAdmin):
    list_display = [
        'coupon', 'user', 'order', 'discount_amount', 'used_at'
    ]
    list_filter = ['used_at']
    search_fields = ['coupon__code', 'user__username', 'order__order_id']
    readonly_fields = ['used_at']
    ordering = ['-used_at']

@admin.register(SavedForLater)
class SavedForLaterAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'quantity', 'added_at']
    list_filter = ['added_at']
    search_fields = ['user__username', 'product__name']
    readonly_fields = ['added_at']
    ordering = ['-added_at']
