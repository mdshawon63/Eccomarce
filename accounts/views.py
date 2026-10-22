
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import (
    UserRegistrationForm,
    UserProfileForm,
    CustomerProfileForm,
    AddressForm,
)
from .models import Customer


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('accounts:login')
    else:
        form = UserRegistrationForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form},
    )


@login_required
def profile(request):
    customer, _ = Customer.objects.get_or_create(
        user=request.user,
        defaults={'phone': ''},
    )

    address = customer.address.first()

    if request.method == 'POST':
        user_form = UserProfileForm(
            request.POST,
            instance=request.user,
        )
        customer_form = CustomerProfileForm(
            request.POST,
            request.FILES,
            instance=customer,
        )
        address_form = AddressForm(
            request.POST,
            instance=address,
        )

        if (
            user_form.is_valid()
            and customer_form.is_valid()
            and address_form.is_valid()
        ):
            user_form.save()
            customer_form.save()

            if any(address_form.cleaned_data.values()):
                saved_address = address_form.save()
                customer.address.add(saved_address)

            return redirect('accounts:profile')

    else:
        user_form = UserProfileForm(instance=request.user)
        customer_form = CustomerProfileForm(instance=customer)
        address_form = AddressForm(instance=address)

    return render(
        request,
        'accounts/profile.html',
        {
            'user_form': user_form,
            'customer_form': customer_form,
            'address_form': address_form,
        },
    )
