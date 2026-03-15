from django.db import models

from certification.models import Certification
from common.models import TimeStampedActiveModel
from course.models import Course


class CourseCertificationMapping(TimeStampedActiveModel):
    course = models.ForeignKey(Course, on_delete=models.PROTECT)
    certification = models.ForeignKey(Certification, on_delete=models.PROTECT)
    primary_mapping = models.BooleanField(default=False)

    class Meta:
        db_table = 'course_certification_mapping'
        ordering = ['id']
        constraints = [
            models.UniqueConstraint(fields=['course', 'certification'], name='uq_course_certification_mapping'),
        ]

    def __str__(self):
        return f'{self.course_id} -> {self.certification_id}'
