from django.contrib import admin

from .models import Address, Customer


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('address_line', 'city', 'country', 'postal_code')
    search_fields = ('address_line', 'city', 'country', 'postal_code')


@admin.register(Customer)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone')
    search_fields = ('user__username', 'user__email', 'phone')

