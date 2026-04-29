from django import forms
from .models import Order

class OrderForm(forms.ModelsForm):
    class Meta:
        model = Order
        fields = ['first_name','last_name', 'email', 'address', 'city', 'country', 'zip_code', 'phone_number', 'total']
        
        def clean_email(self):
            email = self.cleaned_data.get('email')
            if "@" not in email:
                raise forms.ValidationError("Enter Valid Email")
            return email



