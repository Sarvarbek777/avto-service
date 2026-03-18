from django_filters import rest_framework as filters
from .models import AutoService


class AutoServiceFilter(filters.FilterSet):
    category = filters.NumberFilter(field_name="category__id")
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    address = filters.CharFilter(field_name="address", lookup_expr="icontains")

    class Meta:
        model = AutoService
        fields = ["category", "name", "address"]
