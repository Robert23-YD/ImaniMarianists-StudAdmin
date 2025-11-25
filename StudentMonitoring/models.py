from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator 
from django.utils import timezone 

class Course(models.Model):
    """Represents a primary course, e.g., 'Hairdressing'."""
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class Subject(models.Model):
    """Represents a subject associated with a course, e.g., 'Theory' for 'Hairdressing'."""
    course = models.ForeignKey(Course, related_name='subjects', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ('course', 'name')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.course.name})"

class Student(models.Model):
    """Represents an individual student."""
    SEX_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    student_id = models.CharField(max_length=20, unique=True, help_text="Unique enrollment ID.")
    first_name = models.CharField(max_length=100)
    # UPDATED: Added blank=True and default='' for a safer migration path when adding the field.
    last_name = models.CharField(max_length=100, blank=True, default='')
    course = models.ForeignKey(Course, related_name='students', on_delete=models.PROTECT)
    sex = models.CharField(max_length=1, choices=SEX_CHOICES)
    
    # This field is fine as it allows nulls for existing records
    enrollment_date = models.DateTimeField(auto_now_add=True, null=True)

    def get_sex_display(self):
        # Helper method for displaying sex in templates (used in student_detail_stub.html)
        return dict(self.SEX_CHOICES).get(self.sex, 'N/A')

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.student_id})"

class StudentMark(models.Model):
    """Represents a CAT mark for a specific student in a specific subject."""
    student = models.ForeignKey(Student, related_name='marks', on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT)
    # Marks are typically percentages (0-100). Added validators for explicit enforcement.
    mark = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    ) 

    class Meta:
        unique_together = ('student', 'subject')
        ordering = ['subject__name']

    def __str__(self):
        return f"{self.student.last_name} - {self.subject.name}: {self.mark}%"
