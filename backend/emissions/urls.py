from django.urls import path

from .views import (
    CarbonOffsetViewSet,
    CompanyViewSet,
    ElectricityUsageViewSet,
    EmissionSummaryViewSet,
    FuelUsageViewSet,
    LocationViewSet,
    TransportViewSet,
    api_root,
)


company_list = CompanyViewSet.as_view({'get': 'list', 'post': 'create'})
location_list = LocationViewSet.as_view({'get': 'list', 'post': 'create'})
fuel_list = FuelUsageViewSet.as_view({'get': 'list', 'post': 'create'})
electricity_list = ElectricityUsageViewSet.as_view({'get': 'list', 'post': 'create'})
transport_list = TransportViewSet.as_view({'get': 'list', 'post': 'create'})
offset_list = CarbonOffsetViewSet.as_view({'get': 'list', 'post': 'create'})
summary_list = EmissionSummaryViewSet.as_view({'get': 'list', 'post': 'create'})

urlpatterns = [
    path('', api_root, name='api-root'),
    path('companies/', company_list, name='company-list'),
    path('locations/', location_list, name='location-list'),
    path('fuel/', fuel_list, name='fuel-list'),
    path('electricity/', electricity_list, name='electricity-list'),
    path('transport/', transport_list, name='transport-list'),
    path('offsets/', offset_list, name='offset-list'),
    path('summary/', summary_list, name='summary-list'),
]
