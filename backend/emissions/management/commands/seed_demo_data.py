from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from emissions.models import Company, ElectricityUsage, FuelUsage, Location, Transport


class Command(BaseCommand):
    help = 'Create demo company, location, and activity records for the dashboard.'

    def handle(self, *args, **options):
        today = timezone.localdate()

        company, _ = Company.objects.get_or_create(
            name='Demo Manufacturing Ltd',
            country='Ireland',
        )
        location, _ = Location.objects.get_or_create(
            company=company,
            name='Dublin Plant',
            country='Ireland',
            city='Dublin',
        )

        FuelUsage.objects.get_or_create(
            location=location,
            fuel_type=FuelUsage.DIESEL,
            quantity=Decimal('120.00'),
            unit='litres',
            date=today,
        )
        ElectricityUsage.objects.get_or_create(
            location=location,
            units_kwh=Decimal('850.00'),
            source=ElectricityUsage.GRID,
            date=today,
        )
        Transport.objects.get_or_create(
            location=location,
            type=Transport.DELIVERY,
            mode=Transport.TRUCK,
            distance_km=Decimal('430.00'),
            date=today,
        )

        self.stdout.write(self.style.SUCCESS('Demo carbon footprint data is ready.'))
