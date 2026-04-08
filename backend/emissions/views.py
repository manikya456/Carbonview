from rest_framework import mixins, status, viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import (
    CarbonOffset,
    Company,
    ElectricityUsage,
    EmissionSummary,
    FuelUsage,
    Location,
    Transport,
    update_emission_summary,
)
from .serializers import (
    CarbonOffsetSerializer,
    CompanySerializer,
    ElectricityUsageSerializer,
    EmissionSummarySerializer,
    FuelUsageSerializer,
    LocationSerializer,
    TransportSerializer,
)


@api_view(['GET'])
def api_root(request):
    return Response({
        'message': 'Carbon Footprint API',
        'endpoints': {
            'companies': request.build_absolute_uri('/companies/'),
            'locations': request.build_absolute_uri('/locations/'),
            'fuel': request.build_absolute_uri('/fuel/'),
            'electricity': request.build_absolute_uri('/electricity/'),
            'transport': request.build_absolute_uri('/transport/'),
            'offsets': request.build_absolute_uri('/offsets/'),
            'summary': request.build_absolute_uri('/summary/'),
        },
        'frontend': 'Run the React app with npm.cmd run dev and open http://localhost:5173',
    })


class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all()
    serializer_class = CompanySerializer


class LocationViewSet(viewsets.ModelViewSet):
    queryset = Location.objects.select_related('company')
    serializer_class = LocationSerializer


class FuelUsageViewSet(viewsets.ModelViewSet):
    queryset = FuelUsage.objects.select_related('location')
    serializer_class = FuelUsageSerializer


class ElectricityUsageViewSet(viewsets.ModelViewSet):
    queryset = ElectricityUsage.objects.select_related('location')
    serializer_class = ElectricityUsageSerializer


class TransportViewSet(viewsets.ModelViewSet):
    queryset = Transport.objects.select_related('location')
    serializer_class = TransportSerializer


class CarbonOffsetViewSet(viewsets.ModelViewSet):
    queryset = CarbonOffset.objects.select_related('location')
    serializer_class = CarbonOffsetSerializer


class EmissionSummaryViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = EmissionSummary.objects.select_related('location', 'location__company')
    serializer_class = EmissionSummarySerializer

    def list(self, request, *args, **kwargs):
        for existing_location_id in Location.objects.values_list('id', flat=True):
            update_emission_summary(existing_location_id)
        return super().list(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        location_id = request.data.get('location')

        if location_id:
            if not Location.objects.filter(id=location_id).exists():
                return Response({'location': 'Location not found.'}, status=status.HTTP_400_BAD_REQUEST)

            summary = update_emission_summary(location_id)
            serializer = self.get_serializer(summary)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        for existing_location_id in Location.objects.values_list('id', flat=True):
            update_emission_summary(existing_location_id)

        serializer = self.get_serializer(self.get_queryset(), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
