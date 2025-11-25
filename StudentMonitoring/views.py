from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.db.models import Avg, Count
from django.db import transaction 
from django.forms import inlineformset_factory 
from .models import Course, Student, StudentMark, Subject 
from .forms import StudentForm, CourseForm, SubjectForm, StudentMarkForm, StudentMarkFormSet, SubjectFormSet # SubjectFormSet imported here
import json 
from django.contrib import messages 

# Define the formset for StudentMarks associated with a Student
StudentMarkFormSet = StudentMarkFormSet # Defined in forms.py

# --- VIEWS START HERE ---

def home(request):
    """
    Renders the main dashboard/home page, linking to the major application sections.
    """
    context = {
        'report_title': 'Admin Dashboard Overview'
    }
    # Renders the HTML template we created for the home page
    return render(request, 'home_page.html', context)


def student_list(request):
    """
    Displays a list of all students with options to edit or delete.
    """
    students = Student.objects.all().order_by('-enrollment_date')
    context = {
        'students': students,
        'report_title': 'Student Registry'
    }
    return render(request, 'student_list.html', context)


def delete_student(request, student_id):
    """
    Deletes a student record.
    """
    if request.method == 'POST':
        student = get_object_or_404(Student, student_id=student_id)
        name = f"{student.first_name} {student.last_name}"
        student.delete()
        messages.success(request, f'Student {name} deleted successfully.')
        return redirect('StudentMonitoring:student_list')
    return redirect('StudentMonitoring:student_list')


def add_student(request, student_id=None):
    """
    Handles displaying the student data entry form (GET) and processing
    the form submission to create new Student and StudentMark records (POST).
    If student_id is provided, it edits the existing student.
    """
    if student_id:
        student_instance = get_object_or_404(Student, student_id=student_id)
        report_title = f'Edit Student: {student_instance.first_name} {student_instance.last_name}'
        success_message = f'Student {student_instance.first_name} updated successfully!'
    else:
        student_instance = None
        report_title = 'Add New Student'
        success_message = 'Student added successfully!'

    if request.method == 'POST':
        student_form = StudentForm(request.POST, instance=student_instance)
        
        # We need to reconstruct the formset to validate it.
        # The management form data in POST will tell Django how many forms there are.
        marks_formset = StudentMarkFormSet(request.POST, instance=student_instance)
        
        if student_form.is_valid():
            try:
                with transaction.atomic():
                    # 1. Save the Student record
                    new_student = student_form.save()
                    
                    # 2. Save the Marks
                    # We need to attach the new student instance to the formset
                    marks_formset = StudentMarkFormSet(request.POST, instance=new_student)
                    
                    if marks_formset.is_valid():
                        marks_formset.save()
                        
                        count = len(marks_formset.cleaned_data)
                        messages.success(request, success_message)
                        return redirect('StudentMonitoring:student_list')
                    else:
                        # If formset is invalid, we must rollback the student creation (if new).
                        # Since transactions might not be supported (MyISAM), we manually delete if it was new.
                        if not student_id:
                            new_student.delete()
                        raise ValueError("Invalid marks data provided.")

            except ValueError as e:
                 # Formset invalid
                 messages.error(request, 'Please correct the errors in the marks section.')
            except Exception as e:
                messages.error(request, f'A critical error occurred: {e}')
                print(f"CRITICAL ERROR: {e}")
        else:
            messages.error(request, 'Please correct the errors in the student details.')
            # Re-initialize formset with POST data to show errors
            marks_formset = StudentMarkFormSet(request.POST, instance=student_instance)

    else: # GET request
        student_form = StudentForm(instance=student_instance)
        if student_instance:
            marks_formset = StudentMarkFormSet(instance=student_instance)
        else:
            marks_formset = StudentMarkFormSet(queryset=StudentMark.objects.none())

    context = {
        'student_form': student_form, 
        'marks_formset': marks_formset,
        'report_title': report_title,
        'is_edit': student_id is not None
    }
    # UPDATED: Using the new, better template
    return render(request, 'add_student.html', context)


def configure_courses(request, course_id=None):
    """
    Handles adding, editing, and deleting Courses and their associated Subjects.
    If course_id is provided, it edits an existing course; otherwise, it creates a new one.
    """
    if course_id:
        course_instance = get_object_or_404(Course, pk=course_id)
        report_title = f'Edit Course: {course_instance.name}'
    else:
        course_instance = None
        report_title = 'Add New Course and Subjects'

    if request.method == 'POST':
        course_form = CourseForm(request.POST, instance=course_instance)
        formset = SubjectFormSet(request.POST, instance=course_instance)
        
        if course_form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    # Save the main Course
                    course = course_form.save()
                    
                    # Associate the formset with the saved course instance before saving the subjects
                    formset.instance = course
                    formset.save()
                    
                    messages.success(request, f'Course "{course.name}" and associated subjects saved successfully!')
                    # Redirect to edit the saved course
                    return redirect('StudentMonitoring:configure_courses', course_id=course.pk)
            except Exception as e:
                messages.error(request, f'Database error during save: {e}')
        else:
            messages.error(request, 'Please correct the errors below.')
            
    else: # GET request
        course_form = CourseForm(instance=course_instance)
        formset = SubjectFormSet(instance=course_instance)
        
    context = {
        'course_form': course_form,
        'subject_formset': formset,
        'report_title': report_title
    }
    return render(request, 'course_config.html', context)


def get_subjects_ajax(request):
    """
    AJAX endpoint: Returns a rendered HTML fragment of the marks formset 
    populated with subjects for the given Course ID.
    """
    course_id_raw = request.GET.get('course_id')
    
    if course_id_raw:
        try:
            course_id = int(course_id_raw)
            course = Course.objects.get(pk=course_id)
            subjects = course.subjects.all()
            
            # Create initial data for the formset
            initial_data = [{'subject': s, 'subject_name': s.name} for s in subjects]
            
            # Create the formset with this initial data
            # We use extra=len(initial_data) to ensure forms are created for all subjects
            StudentMarkFormSet = inlineformset_factory(
                Student, StudentMark, form=StudentMarkForm, 
                extra=len(initial_data), can_delete=False
            )
            
            formset = StudentMarkFormSet(initial=initial_data)
            
            # Render the partial template
            return render(request, '_subject_marks_formset.html', {'formset': formset})
            
        except (ValueError, Course.DoesNotExist):
            return HttpResponse('<p class="text-red-500">Invalid Course ID.</p>', status=400)
        except Exception as e:
            print(f"Error: {e}")
            return HttpResponse('<p class="text-red-500">Server Error.</p>', status=500)

    return HttpResponse('<p class="text-gray-500">Select a course to load subjects.</p>')


def overall_course_report(request):
    """
    Generates a general class report, grouping students by course and showing
    the overall progress (average mark) for each course.
    """
    # Step 1: Annotate each course with its average student performance
    course_stats = Course.objects.annotate(
        # FIX: Changed from 'students__marks__mark' to the safer, default reverse accessor 'student_set'.
        # This links Course -> Student (via student_set) -> StudentMark (via marks) -> mark field.
        average_mark=Avg('students__marks__mark'),
        # FIX: Also using 'student_set' here for the count
        student_count=Count('students', distinct=True)
    ).order_by('-average_mark')

    # Prepare data for graphical display (e.g., a bar chart using Chart.js)
    chart_data = {
        'labels': [course.name for course in course_stats],
        'averages': [round(course.average_mark, 2) if course.average_mark else 0 for course in course_stats],
        'counts': [course.student_count for course in course_stats],
    }

    context = {
        'course_stats': course_stats,
        'chart_data_json': json.dumps(chart_data), # JSON data for the front-end chart
        'report_title': 'Overall Class Progress Grouped by Course'
    }
    
    return render(request, 'course_report_stub.html', context)


def individual_student_report(request, student_id):
    """
    Generates an individualized record, showing detailed marks and subject averages
    to monitor the student's progress.
    """
    # Look up by the unique student_id field string
    student = get_object_or_404(Student, student_id=student_id) 
    
    # Step 1: Get the student's marks and subject names
    detailed_marks = StudentMark.objects.filter(student=student).select_related('subject').order_by('subject__name')
    
    # Step 2: Calculate the Class/Subject average for comparison (helps monitor progress)
    # Get the subjects the student is taking
    student_subject_ids = detailed_marks.values_list('subject_id', flat=True)

    # Calculate the class average for those specific subjects
    subject_comparison_data = Subject.objects.filter(
        pk__in=student_subject_ids
    ).annotate(
        # FIX: Changed from 'studentmark__mark' to the safer, default reverse accessor 'studentmark_set'.
        # This links Subject -> StudentMark (via studentmark_set) -> mark field.
        class_avg=Avg('studentmark_set__mark')
    ).values('name', 'class_avg')
    
    # Combine data for graphical report
    subject_labels = []
    student_marks = []
    class_averages = []
    
    # Structure data for easy template use
    subject_data_list = []

    # Map comparison data for quick lookup
    comp_map = {item['name']: item['class_avg'] for item in subject_comparison_data}
    
    for mark in detailed_marks:
        subject_name = mark.subject.name
        mark_value = int(mark.mark) # Use int() since it's PositiveSmallIntegerField
        avg_value = comp_map.get(subject_name, 0.0)

        subject_data_list.append({
            'subject_name': subject_name,
            'student_mark': mark_value,
            'class_average': round(avg_value or 0, 2)
        })

        subject_labels.append(subject_name)
        student_marks.append(mark_value)
        class_averages.append(round(avg_value or 0, 2))


    chart_data = {
        'labels': subject_labels,
        'student_marks': student_marks,
        'class_averages': class_averages,
    }

    # Calculate the overall average for the individual student
    overall_avg_result = detailed_marks.aggregate(Avg('mark'))['mark__avg']
    overall_avg = round(overall_avg_result, 2) if overall_avg_result else 0.0


    context = {
        'student': student,
        'subject_data_list': subject_data_list, # Use this for numerical table
        'overall_avg': overall_avg,
        'chart_data_json': json.dumps(chart_data),
        'report_title': f'Individual Progress Report: {student.first_name} {student.last_name}'
    }
    
    return render(request, 'student_detail_stub.html', context)