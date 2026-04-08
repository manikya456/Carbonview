from rest_framework import serializers

from .models import (
    CarbonOffset,
    Company,
    ElectricityUsage,
    EmissionSummary,
    FuelUsage,
    Location,
    Transport,
)


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ['id', 'name', 'country']


class LocationSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='company.name', read_only=True)

    class Meta:
        model = Location
        fields = ['id', 'company', 'company_name', 'name', 'country', 'city']


class FuelUsageSerializer(serializers.ModelSerializer):
    location_name = serializers.CharField(source='location.name', read_only=True)

    class Meta:
        model = FuelUsage
        fields = ['id', 'location', 'location_name', 'fuel_type', 'quantity', 'unit', 'emission', 'date']
        read_only_fields = ['emission']


class ElectricityUsageSerializer(serializers.ModelSerializer):
    location_name = serializers.CharField(source='location.name', read_only=True)

    class Meta:
        model = ElectricityUsage
        fields = ['id', 'location', 'location_name', 'units_kwh', 'source', 'emission', 'date']
        read_only_fields = ['emission']


class TransportSerializer(serializers.ModelSerializer):
    location_name = serializers.CharField(source='location.name', read_only=True)

    class Meta:
        model = Transport
        fields = ['id', 'location', 'location_name', 'type', 'mode', 'distance_km', 'emission', 'date']
        read_only_fields = ['emission']


class CarbonOffsetSerializer(serializers.ModelSerializer):
    location_name = serializers.CharField(source='location.name', read_only=True)

    class Meta:
        model = CarbonOffset
        fields = ['id', 'location', 'location_name', 'source', 'credits', 'equivalent_co2', 'date']
        read_only_fields = ['equivalent_co2']


class EmissionSummarySerializer(serializers.ModelSerializer):
    location_name = serializers.CharField(source='location.name', read_only=True)
    company_name = serializers.CharField(source='location.company.name', read_only=True)
    city = serializers.CharField(source='location.city', read_only=True)

    class Meta:
        model = EmissionSummary
        fields = [
            'id',
            'location',
            'location_name',
            'company_name',
            'city',
            'total_scope1',
            'total_scope2',
            'total_scope3',
            'total_emissions',
            'total_offsets',
            'net_emissions',
            'status',
        ]
        read_only_fields = [
            'total_scope1',
            'total_scope2',
            'total_scope3',
            'total_emissions',
            'total_offsets',
            'net_emissions',
            'status',
        ]
