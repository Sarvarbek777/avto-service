from django import forms
from .models import AutoService
from .widgets import LeafletMapsWidget


class AutoServiceForm(forms.ModelForm):
    class Meta:
        model = AutoService
        fields = "__all__"
        widgets = {
            "location": LeafletMapsWidget(
                attrs={
                    "map_width": 800,
                    "map_height": 500,
                }
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure the widget is properly set
        self.fields["location"].widget = LeafletMapsWidget(
            attrs={
                "map_width": 800,
                "map_height": 500,
            }
        )
