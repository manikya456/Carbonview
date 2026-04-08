from django.contrib import admin

from .models import (
    CarbonOffset,
    Company,
    ElectricityUsage,
    EmissionSummary,
    FuelUsage,
    Location,
    Transport,
)


admin.site.register(Company)
admin.site.register(Location)
admin.site.register(FuelUsage)
admin.site.register(ElectricityUsage)
admin.site.register(Transport)
admin.site.register(CarbonOffset)
admin.site.register(EmissionSummary)
