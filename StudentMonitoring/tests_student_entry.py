from django.test import TestCase, Client
from django.urls import reverse
from StudentMonitoring.models import Course, Subject, Student, StudentMark

class StudentEntryTest(TestCase):
    def setUp(self):
        self.client = Client()
        import uuid
        unique_name = f"Test Course {uuid.uuid4()}"
        self.course = Course.objects.create(name=unique_name)
        self.subject1 = Subject.objects.create(name="Subject 1", course=self.course)
        self.subject2 = Subject.objects.create(name="Subject 2", course=self.course)
        self.add_url = reverse('StudentMonitoring:add_student')

    def test_add_student_get(self):
        response = self.client.get(self.add_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'add_student.html')

    def test_add_student_post_valid(self):
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'student_id': 'ST001',
            'sex': 'M',
            'course': self.course.id,
            # Management form data
            'marks-TOTAL_FORMS': '2',
            'marks-INITIAL_FORMS': '0',
            'marks-MIN_NUM_FORMS': '0',
            'marks-MAX_NUM_FORMS': '1000',
            # Form 0
            'marks-0-subject': self.subject1.id,
            'marks-0-mark': '80',
            # Form 1
            'marks-1-subject': self.subject2.id,
            'marks-1-mark': '90',
        }
        response = self.client.post(self.add_url, data)
        
        # Check redirection to home
        self.assertRedirects(response, reverse('StudentMonitoring:home'))
        
        # Check DB
        self.assertTrue(Student.objects.filter(student_id='ST001').exists())
        student = Student.objects.get(student_id='ST001')
        self.assertEqual(student.marks.count(), 2)
        self.assertEqual(student.marks.get(subject=self.subject1).mark, 80)

    def test_add_student_post_invalid_mark(self):
        data = {
            'first_name': 'Jane',
            'last_name': 'Doe',
            'student_id': 'ST002',
            'sex': 'F',
            'course': self.course.id,
            'marks-TOTAL_FORMS': '1',
            'marks-INITIAL_FORMS': '0',
            'marks-MIN_NUM_FORMS': '0',
            'marks-MAX_NUM_FORMS': '1000',
            'marks-0-subject': self.subject1.id,
            'marks-0-mark': '101', # Invalid
        }
        response = self.client.post(self.add_url, data)
        self.assertEqual(response.status_code, 200) # Should re-render
        self.assertFalse(Student.objects.filter(student_id='ST002').exists())
