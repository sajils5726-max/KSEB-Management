from django.db import models


class District(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Area(models.Model):
    """KSEB Section / Service Area within a district."""
    district = models.ForeignKey(District, on_delete=models.CASCADE, related_name='areas')
    name = models.CharField(max_length=150)
    section_code = models.CharField(max_length=20, unique=True, help_text="e.g. KSEB-KLM-01")

    class Meta:
        ordering = ['district__name', 'name']
        unique_together = ('district', 'name')

    def __str__(self):
        return f"{self.name} ({self.district.name})"
