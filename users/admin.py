from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, Address, UserNotification, UserActivity, SellerProfile

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'

class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_staff', 'get_phone_number', 'is_seller']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'profile__is_seller', 'date_joined']
    search_fields = ['username', 'first_name', 'last_name', 'email', 'profile__phone_number']
    
    def get_phone_number(self, obj):
        return obj.profile.phone_number if hasattr(obj, 'profile') else '-'
    get_phone_number.short_description = 'Phone Number'
    
    def is_seller(self, obj):
        return obj.profile.is_seller if hasattr(obj, 'profile') else False
    is_seller.boolean = True
    is_seller.short_description = 'Seller'

# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ['user', 'full_name', 'address_type', 'city', 'state', 'is_default', 'created_at']
    list_filter = ['address_type', 'is_default', 'created_at']
    search_fields = ['user__username', 'full_name', 'city', 'state']
    ordering = ['-created_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'address_type', 'is_default')
        }),
        ('Contact Details', {
            'fields': ('full_name', 'phone_number')
        }),
        ('Address', {
            'fields': ('address_line_1', 'address_line_2', 'city', 'state', 'postal_code', 'country')
        }),
        ('Additional Information', {
            'fields': ('landmark', 'delivery_instructions')
        }),
    )

@admin.register(UserNotification)
class UserNotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'notification_type', 'title', 'is_read', 'is_email_sent', 'is_sms_sent', 'created_at']
    list_filter = ['notification_type', 'is_read', 'is_email_sent', 'is_sms_sent', 'created_at']
    search_fields = ['user__username', 'title', 'message']
    readonly_fields = ['created_at', 'read_at']
    ordering = ['-created_at']
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        updated = queryset.update(is_read=True)
        self.message_user(request, f'{updated} notifications marked as read.')
    mark_as_read.short_description = "Mark selected notifications as read"
    
    def mark_as_unread(self, request, queryset):
        updated = queryset.update(is_read=False)
        self.message_user(request, f'{updated} notifications marked as unread.')
    mark_as_unread.short_description = "Mark selected notifications as unread"

@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ['user', 'activity_type', 'description', 'ip_address', 'created_at']
    list_filter = ['activity_type', 'created_at']
    search_fields = ['user__username', 'description']
    readonly_fields = ['created_at']
    ordering = ['-created_at']

@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):
    list_display = [
        'business_name', 'user', 'business_type', 'is_verified', 
        'total_products', 'total_sales', 'rating', 'created_at'
    ]
    list_filter = ['business_type', 'is_verified', 'created_at']
    search_fields = ['business_name', 'user__username', 'business_email']
    readonly_fields = ['total_products', 'total_sales', 'rating', 'total_reviews']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Business Information', {
            'fields': ('user', 'business_name', 'business_description', 'business_type')
        }),
        ('Registration Details', {
            'fields': ('registration_number', 'tax_id')
        }),
        ('Contact Information', {
            'fields': ('business_phone', 'business_email', 'website')
        }),
        ('Address', {
            'fields': ('business_address', 'business_city', 'business_state', 'business_postal_code', 'business_country')
        }),
        ('Verification', {
            'fields': ('is_verified', 'verification_documents', 'verification_date')
        }),
        ('Statistics', {
            'fields': ('total_products', 'total_sales', 'rating', 'total_reviews'),
            'classes': ('collapse',)
        }),
        ('Settings', {
            'fields': ('auto_accept_orders', 'notification_preferences'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['verify_sellers', 'unverify_sellers']
    
    def verify_sellers(self, request, queryset):
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} sellers verified.')
    verify_sellers.short_description = "Verify selected sellers"
    
    def unverify_sellers(self, request, queryset):
        updated = queryset.update(is_verified=False)
        self.message_user(request, f'{updated} sellers unverified.')
    unverify_sellers.short_description = "Unverify selected sellers"
