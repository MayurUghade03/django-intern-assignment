from django.db import models

from common.models import TimeStampedActiveModel


class Certification(TimeStampedActiveModel):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'certification'
        ordering = ['id']

    def __str__(self):
        return f'{self.name} ({self.code})'
