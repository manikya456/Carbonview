from django.db import models
from django.db.models import Sum
from django.utils import timezone


EMISSION_FACTORS = {
    'diesel': 2.68,
    'petrol': 2.31,
    'lpg': 1.51,
    'electricity_ireland': 0.35,
    'truck': 0.12,
    'flight': 0.18,
    'ship': 0.04,
}


class Company(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=120)
    country = models.CharField(max_length=80)

    class Meta:
        db_table = 'company'
        managed = False
        ordering = ['name']
        verbose_name_plural = 'companies'

    def __str__(self):
        return self.name


class Location(models.Model):
    id = models.AutoField(primary_key=True)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='locations')
    name = models.CharField(max_length=120)
    country = models.CharField(max_length=80)
    city = models.CharField(max_length=80)

    class Meta:
        db_table = 'location'
        managed = False
        ordering = ['company__name', 'name']

    def __str__(self):
        return f'{self.name} - {self.city}'


class SummaryTrackedModel(models.Model):
    location = models.ForeignKey(Location, on_delete=models.CASCADE)

    class Meta:
        abstract = True

    def _previous_location_id(self):
        if not self.pk:
            return None
        return self.__class__.objects.filter(pk=self.pk).values_list('location_id', flat=True).first()

    def save(self, *args, **kwargs):
        previous_location_id = self._previous_location_id()
        super().save(*args, **kwargs)
        update_emission_summary(self.location_id)
        if previous_location_id and previous_location_id != self.location_id:
            update_emission_summary(previous_location_id)

    def delete(self, *args, **kwargs):
        location_id = self.location_id
        result = super().delete(*args, **kwargs)
        update_emission_summary(location_id)
        return result


class FuelUsage(SummaryTrackedModel):
    id = models.AutoField(primary_key=True)
    DIESEL = 'diesel'
    PETROL = 'petrol'
    LPG = 'lpg'

    FUEL_TYPE_CHOICES = [
        (DIESEL, 'Diesel'),
        (PETROL, 'Petrol'),
        (LPG, 'LPG'),
    ]

    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='fuel_usages')
    fuel_type = models.CharField(max_length=20, choices=FUEL_TYPE_CHOICES)
    quantity = models.FloatField()
    unit = models.CharField(max_length=30, default='litres')
    emission = models.FloatField(editable=False)
    date = models.DateField(default=timezone.localdate)

    class Meta:
        db_table = 'fuel_usage'
        managed = False
        ordering = ['-date', '-id']

    def save(self, *args, **kwargs):
        self.emission = self.quantity * EMISSION_FACTORS[self.fuel_type]
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.fuel_type} - {self.quantity} {self.unit}'


class ElectricityUsage(SummaryTrackedModel):
    id = models.AutoField(primary_key=True)
    GRID = 'grid'
    RENEWABLE = 'renewable'

    SOURCE_CHOICES = [
        (GRID, 'Grid'),
        (RENEWABLE, 'Renewable'),
    ]

    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='electricity_usages')
    units_kwh = models.FloatField()
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    emission = models.FloatField(editable=False)
    date = models.DateField(default=timezone.localdate)

    class Meta:
        db_table = 'electricity_usage'
        managed = False
        ordering = ['-date', '-id']

    def save(self, *args, **kwargs):
        factor = 0 if self.source == self.RENEWABLE else EMISSION_FACTORS['electricity_ireland']
        self.emission = self.units_kwh * factor
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.source} - {self.units_kwh} kWh'


class Transport(SummaryTrackedModel):
    id = models.AutoField(primary_key=True)
    RAW_MATERIAL = 'raw_material'
    DELIVERY = 'delivery'
    TRAVEL = 'travel'

    TRUCK = 'truck'
    AIR = 'air'
    FLIGHT = 'flight'
    SHIP = 'ship'

    TYPE_CHOICES = [
        (RAW_MATERIAL, 'Raw material'),
        (DELIVERY, 'Delivery'),
        (TRAVEL, 'Travel'),
    ]

    MODE_CHOICES = [
        (TRUCK, 'Truck'),
        (AIR, 'Air'),
        (FLIGHT, 'Flight'),
        (SHIP, 'Ship'),
    ]

    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='transports')
    type = models.CharField(max_length=30, choices=TYPE_CHOICES)
    mode = models.CharField(max_length=20, choices=MODE_CHOICES)
    distance_km = models.FloatField()
    emission = models.FloatField(editable=False)
    date = models.DateField(default=timezone.localdate)

    class Meta:
        db_table = 'transport'
        managed = False
        ordering = ['-date', '-id']

    def save(self, *args, **kwargs):
        factor_key = 'flight' if self.mode in [self.AIR, self.FLIGHT] else self.mode
        self.emission = self.distance_km * EMISSION_FACTORS[factor_key]
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.type} by {self.mode} - {self.distance_km} km'


class CarbonOffset(SummaryTrackedModel):
    id = models.AutoField(primary_key=True)
    FOREST = 'forest'
    SOLAR = 'solar'
    CREDITS = 'credits'

    SOURCE_CHOICES = [
        (FOREST, 'Forest'),
        (SOLAR, 'Solar'),
        (CREDITS, 'Credits'),
    ]

    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='carbon_offsets')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    credits = models.FloatField()
    equivalent_co2 = models.FloatField(blank=True)
    date = models.DateField(default=timezone.localdate)

    class Meta:
        db_table = 'carbon_offset'
        managed = False
        ordering = ['-date', '-id']

    def save(self, *args, **kwargs):
        self.equivalent_co2 = self.equivalent_co2 or self.credits
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.source} - {self.equivalent_co2} CO2e'


class EmissionSummary(models.Model):
    id = models.AutoField(primary_key=True)
    CARBON_NEUTRAL = 'Carbon Neutral'
    NOT_NEUTRAL = 'Not Neutral'

    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='emission_summaries')
    total_scope1 = models.FloatField(default=0)
    total_scope2 = models.FloatField(default=0)
    total_scope3 = models.FloatField(default=0)
    total_emissions = models.FloatField(default=0)
    total_offsets = models.FloatField(default=0)
    net_emissions = models.FloatField(default=0)
    status = models.CharField(max_length=30, default=NOT_NEUTRAL)

    class Meta:
        db_table = 'emission_summary'
        managed = False
        ordering = ['location__company__name', 'location__name']
        verbose_name_plural = 'emission summaries'

    def __str__(self):
        return f'{self.location} - {self.net_emissions} CO2e'


def sum_field(model, location_id, field_name):
    return model.objects.filter(location_id=location_id).aggregate(total=Sum(field_name))['total'] or 0


def update_emission_summary(location_id):
    if not location_id:
        return None

    scope1 = sum_field(FuelUsage, location_id, 'emission')
    scope2 = sum_field(ElectricityUsage, location_id, 'emission')
    scope3 = sum_field(Transport, location_id, 'emission')
    offsets = sum_field(CarbonOffset, location_id, 'equivalent_co2')

    total = scope1 + scope2 + scope3
    net = total - offsets
    status = EmissionSummary.CARBON_NEUTRAL if net <= 0 else EmissionSummary.NOT_NEUTRAL

    summary = EmissionSummary.objects.filter(location_id=location_id).first()
    if not summary:
        summary = EmissionSummary(location_id=location_id)
    summary.total_scope1 = scope1
    summary.total_scope2 = scope2
    summary.total_scope3 = scope3
    summary.total_emissions = total
    summary.total_offsets = offsets
    summary.net_emissions = net
    summary.status = status
    if summary.pk:
        summary.save(update_fields=[
            'total_scope1',
            'total_scope2',
            'total_scope3',
            'total_emissions',
            'total_offsets',
            'net_emissions',
            'status',
        ])
    else:
        summary.save()
    return summary
