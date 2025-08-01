from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='carts')
    session_key = models.CharField(max_length=40, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    # Pricing
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Coupon
    applied_coupon = models.ForeignKey('Coupon', on_delete=models.SET_NULL, null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Cart for {self.user.username} - {self.created_at}"
    
    def get_items_count(self):
        return sum(item.quantity for item in self.items.all())
    
    def get_total_items(self):
        return self.items.count()
    
    def calculate_totals(self):
        """Calculate cart totals including tax, shipping, and discounts"""
        # Calculate subtotal
        self.subtotal = sum(item.get_total_price() for item in self.items.all())
        
        # Calculate tax (example: 18% GST)
        self.tax_amount = self.subtotal * 0.18
        
        # Calculate shipping (free if subtotal > 2000)
        if self.subtotal >= 2000:
            self.shipping_amount = 0
        else:
            self.shipping_amount = 100
        
        # Calculate discount from coupon
        if self.applied_coupon and self.applied_coupon.is_valid():
            if self.applied_coupon.discount_type == 'percentage':
                self.discount_amount = self.subtotal * (self.applied_coupon.discount_value / 100)
            else:
                self.discount_amount = self.applied_coupon.discount_value
        
        # Calculate total
        self.total_amount = self.subtotal + self.tax_amount + self.shipping_amount - self.discount_amount
        self.save()

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)], default=1)
    
    # Product snapshot at time of adding to cart
    product_name = models.CharField(max_length=200)
    product_price = models.DecimalField(max_digits=10, decimal_places=2)
    product_image = models.URLField(blank=True)
    
    # Variants (if applicable)
    variant_name = models.CharField(max_length=100, blank=True)
    variant_value = models.CharField(max_length=100, blank=True)
    variant_price_adjustment = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['cart', 'product', 'variant_name', 'variant_value']
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.product_name} x {self.quantity} in {self.cart}"
    
    def get_unit_price(self):
        """Get the unit price including variant adjustments"""
        return self.product_price + self.variant_price_adjustment
    
    def get_total_price(self):
        """Get the total price for this item"""
        return self.get_unit_price() * self.quantity
    
    def is_available(self):
        """Check if the product is still available"""
        return self.product.is_in_stock() and self.quantity <= self.product.stock_quantity

class Coupon(models.Model):
    DISCOUNT_TYPE_CHOICES = [
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed Amount'),
    ]
    
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField()
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPE_CHOICES)
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Usage limits
    max_usage = models.PositiveIntegerField(default=0)  # 0 means unlimited
    current_usage = models.PositiveIntegerField(default=0)
    max_usage_per_user = models.PositiveIntegerField(default=1)
    
    # Minimum requirements
    min_order_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    min_items = models.PositiveIntegerField(default=0)
    
    # Validity
    is_active = models.BooleanField(default=True)
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()
    
    # Categories and products
    applicable_categories = models.ManyToManyField('products.Category', blank=True)
    applicable_products = models.ManyToManyField('products.Product', blank=True)
    excluded_products = models.ManyToManyField('products.Product', blank=True, related_name='excluded_from_coupons')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.code} - {self.discount_value}% off"
    
    def is_valid(self):
        """Check if coupon is valid"""
        now = timezone.now()
        return (
            self.is_active and
            now >= self.valid_from and
            now <= self.valid_until and
            (self.max_usage == 0 or self.current_usage < self.max_usage)
        )
    
    def can_be_used_by_user(self, user):
        """Check if user can use this coupon"""
        user_usage = CouponUsage.objects.filter(coupon=self, user=user).count()
        return user_usage < self.max_usage_per_user
    
    def apply_to_cart(self, cart):
        """Apply coupon to cart"""
        if not self.is_valid():
            return False, "Coupon is not valid"
        
        if not self.can_be_used_by_user(cart.user):
            return False, "Coupon usage limit reached for this user"
        
        if cart.subtotal < self.min_order_amount:
            return False, f"Minimum order amount of ₹{self.min_order_amount} required"
        
        if cart.get_items_count() < self.min_items:
            return False, f"Minimum {self.min_items} items required"
        
        # Check if cart has applicable products
        cart_products = [item.product for item in cart.items.all()]
        
        if self.applicable_products.exists():
            if not any(product in self.applicable_products.all() for product in cart_products):
                return False, "Coupon not applicable to items in cart"
        
        if self.excluded_products.exists():
            if any(product in self.excluded_products.all() for product in cart_products):
                return False, "Coupon not applicable to some items in cart"
        
        cart.applied_coupon = self
        cart.save()
        cart.calculate_totals()
        
        return True, "Coupon applied successfully"

class CouponUsage(models.Model):
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='usages')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='coupon_usages')
    order = models.ForeignKey('orders.Order', on_delete=models.CASCADE, related_name='coupon_usages')
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2)
    used_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['coupon', 'order']
        ordering = ['-used_at']
    
    def __str__(self):
        return f"{self.coupon.code} used by {self.user.username} on {self.order.order_id}"

class SavedForLater(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_items')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'product']
        ordering = ['-added_at']
    
    def __str__(self):
        return f"{self.product.name} saved by {self.user.username}"
