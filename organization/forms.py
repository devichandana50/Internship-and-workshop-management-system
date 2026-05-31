from django import forms
from .models import Internship
from .models import Workshop

class InternshipForm(forms.ModelForm):
    class Meta:
        model = Internship
        fields = [
            'title', 'description', 'start_date', 'duration', 'location',
            'stipend', 'skills', 'deadline', 'image', 'keywords', 'is_free', 'amount'
        ]

    def clean(self):
        cleaned_data = super().clean()
        is_free = cleaned_data.get('is_free')
        amount = cleaned_data.get('amount')
        start_date = cleaned_data.get('start_date')
        deadline = cleaned_data.get('deadline')

        # Validation for paid internships
        if not is_free and (amount is None or amount <= 0):
            raise forms.ValidationError({
                'amount': "Amount must be specified and greater than zero for paid internships."
            })

        # Validation for start_date > deadline
        if deadline and start_date and start_date <= deadline:
            raise forms.ValidationError({
                'start_date': "Internship start date must be after the application deadline."
            })

        return cleaned_data

class WorkshopForm(forms.ModelForm):
    class Meta:
        model = Workshop
        fields = [
            'title', 'description', 'date', 'duration', 'location',
            'fees', 'capacity', 'keywords'
        ]

        def clean_fees(self):
            fees = self.cleaned_data.get('fees')

        # If fees is "N/A", make it None
            if fees == "N/A":
                return None

        # Ensure the fees are a number
            if fees is not None and fees < 0:
                raise forms.ValidationError("Fees must be zero (free) or greater for paid workshops.")
        
            return fees
