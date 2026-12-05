from django import forms
from .models import CarReview


class CarReviewForm(forms.ModelForm):
    class Meta:
        model = CarReview
        fields = ["rating", "comment"]
        widgets = {
            "rating": forms.Select(
                choices=[(i, f"{i} {'Star' if i == 1 else 'Stars'}") for i in range(1, 6)],
                attrs={"class": "form-select"},
            ),
            "comment": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "maxlength": 600,
                    "placeholder": "Share your thoughts on performance, styling, or ownership...",
                }
            ),
        }