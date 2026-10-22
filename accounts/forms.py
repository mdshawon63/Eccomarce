
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Customer, Address


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
        )


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
        )
        
        help_texts = {
            'username': '',
        }


class CustomerProfileForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = (
            'phone',
            'profile_image',
        )


class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = (
            'country',
            'city',
            'postal_code',
            'address_line',
        )
