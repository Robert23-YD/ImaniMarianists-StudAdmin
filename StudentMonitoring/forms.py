from django import forms
from django.forms import inlineformset_factory
# Assuming StudentMark is a model that holds the marks
from .models import Student, Course, Subject, StudentMark 
from decimal import Decimal

# --- 1. Form for Student Data Entry (used in add_student view) ---
class StudentForm(forms.ModelForm):
    """
    Form for entering the core details of a new student. 
    Updated to use 'first_name' and 'last_name' for robust database structure 
    and consistency with the views.py success message.
    """
    class Meta:
        model = Student
        # Fields for basic student details
        fields = ['first_name', 'last_name', 'student_id', 'sex', 'course']
        labels = {
            'student_id': 'Unique Student ID/Admission No.',
            'first_name': 'First Name',
            'last_name': 'Last Name',
            'sex': 'Gender',
            'course': 'Select Course'
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'placeholder': 'e.g., Mary'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'e.g., Wambui'}),
            'student_id': forms.TextInput(attrs={'placeholder': 'e.g., MTC/001/2025'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure only existing Courses are selectable
        self.fields['course'].queryset = Course.objects.all().order_by('name')


# --- 2. Form for Course Configuration (used in configure_courses view) ---
class CourseForm(forms.ModelForm):
    """ Form for defining a Course. """
    class Meta:
        model = Course
        fields = ['name']
        labels = {
            'name': 'Course Name (e.g., Hairdressing)'
        }
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Enter the main course title'})
        }

# --- 3. Form for Subject Configuration (used within the formset) ---
class SubjectForm(forms.ModelForm):
    """ Form for defining a Subject associated with a Course. """
    class Meta:
        model = Subject
        fields = ['name']
        labels = {
            'name': 'Subject Name'
        }
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Enter subject name'})
        }

# --- 4. Form for Student Mark Entry (REQUIRED BY VIEWS.PY) ---
class StudentMarkForm(forms.ModelForm):
    """
    A single form for entering a StudentMark (used within the StudentMarkFormSet).
    The 'subject' field is hidden, as it is determined dynamically by the view.
    """
    class Meta:
        model = StudentMark
        # Fields needed for data entry: mark, and subject (hidden FK)
        fields = ['mark', 'subject']
        widgets = {
            'subject': forms.HiddenInput(), # Essential for dynamic formsets
            'mark': forms.NumberInput(attrs={
                'class': 'form-control mark-input',
                'placeholder': 'Mark (0-100)',
                'min': '0',
                'max': '100'
            })
        }
        labels = {
            'mark': 'Mark'
        }

    def clean_mark(self):
        """ Custom validation to ensure mark is within 0-100 range. """
        mark = self.cleaned_data.get('mark')
        if mark is not None:
            # Check if it's within the required range
            if not (Decimal('0') <= mark <= Decimal('100')):
                raise forms.ValidationError("Mark must be between 0 and 100.")
        return mark


# --- 5. Formset Factory for Student Marks (REQUIRED BY VIEWS.PY) ---
StudentMarkFormSet = inlineformset_factory(
    Student, 
    StudentMark, 
    form=StudentMarkForm, 
    fields=('mark', 'subject'), 
    extra=0, # Crucial: We only want forms for pre-loaded subjects, no blank extras
    can_delete=False
)

# --- 6. Formset Factory for Course Subjects (The one originally named SubjectFormSet) ---
SubjectFormSet = inlineformset_factory(
    Course, 
    Subject, 
    form=SubjectForm, 
    fields=('name',), 
    extra=1, 
    can_delete=True
)
