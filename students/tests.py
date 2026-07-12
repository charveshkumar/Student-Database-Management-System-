from django.test import TestCase
from django.urls import reverse

from .forms import EnrollmentForm
from .models import Enrollment, Student


class CourseInterfaceTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            registration_number="REG001",
            name="Alice",
            email="alice@example.com",
            age=20,
            department="CSE",
        )
        self.other_student = Student.objects.create(
            registration_number="REG002",
            name="Bob",
            email="bob@example.com",
            age=22,
            department="ECE",
        )

        Enrollment.objects.create(
            student=self.student,
            course="Python",
            internal_marks=24,
            external_marks=25,
        )
        Enrollment.objects.create(
            student=self.student,
            course="SQL",
            internal_marks=20,
            external_marks=22,
        )
        Enrollment.objects.create(
            student=self.other_student,
            course="Other",
            other_course="DevOps",
            internal_marks=18,
            external_marks=20,
        )
        self.python_enrollment = Enrollment.objects.get(student=self.student, course="Python")
        self.other_enrollment = Enrollment.objects.get(student=self.other_student, course="Other")

    def test_course_list_filters_students_by_selected_course(self):
        response = self.client.get(reverse("course_list"), {"filter": "python"})

        self.assertEqual(response.status_code, 200)
        student_rows = response.context["student_rows"]
        self.assertEqual(len(student_rows), 1)
        self.assertEqual(student_rows[0]["student"].registration_number, "REG001")
        self.assertIn("SQL", student_rows[0]["courses"])
        self.assertIn(
            {"value": "machine learning", "label": "Machine Learning"},
            response.context["course_filter_options"],
        )

    def test_course_list_search_matches_custom_other_course(self):
        response = self.client.get(reverse("course_list"), {"q": "DevOps"})

        self.assertEqual(response.status_code, 200)
        student_rows = response.context["student_rows"]
        self.assertEqual(len(student_rows), 1)
        self.assertEqual(student_rows[0]["student"].registration_number, "REG002")

    def test_enrollment_update_redirects_to_student_course_detail(self):
        response = self.client.post(
            reverse("enrollment_update", args=[self.python_enrollment.id]),
            {
                "course": "Python",
                "other_course": "",
                "internal_marks": 30,
                "external_marks": 19,
            },
        )

        self.assertRedirects(
            response,
            reverse("course_detail", args=[self.student.id]),
        )

        self.python_enrollment.refresh_from_db()
        self.assertEqual(self.python_enrollment.internal_marks, 30)
        self.assertEqual(self.python_enrollment.external_marks, 19)

    def test_assignment_list_filters_by_course(self):
        response = self.client.get(reverse("assignment_list"), {"filter": "python"})

        self.assertEqual(response.status_code, 200)
        assignment_rows = response.context["assignment_rows"]
        self.assertEqual(len(assignment_rows), 1)
        self.assertEqual(assignment_rows[0]["course"], "Python")

    def test_assignment_update_saves_five_assignment_ticks(self):
        response = self.client.post(
            reverse("assignment_update", args=[self.python_enrollment.id]),
            {
                "assignment_1": "on",
                "assignment_3": "on",
                "assignment_5": "on",
            },
        )

        self.assertRedirects(response, reverse("assignment_list"))

        self.python_enrollment.refresh_from_db()
        self.assertTrue(self.python_enrollment.assignment_1)
        self.assertFalse(self.python_enrollment.assignment_2)
        self.assertTrue(self.python_enrollment.assignment_3)
        self.assertFalse(self.python_enrollment.assignment_4)
        self.assertTrue(self.python_enrollment.assignment_5)

    def test_export_students_csv_contains_student_and_course_data(self):
        self.python_enrollment.assignment_1 = True
        self.python_enrollment.assignment_2 = True
        self.python_enrollment.save()

        response = self.client.get(reverse("export_students_csv"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv")
        content = response.content.decode("utf-8")
        self.assertIn("Registration Number,Student Name,Email,Department,Age,Courses Enrolled", content)
        self.assertIn("REG001,ALICE,alice@example.com,CSE,20,Python,24,25,49,2", content)
        self.assertIn("REG002,BOB,bob@example.com,ECE,22,DevOps,18,20,38,0", content)

    def test_report_list_returns_sorted_course_summaries(self):
        response = self.client.get(reverse("report_list"))

        self.assertEqual(response.status_code, 200)
        course_reports = response.context["course_reports"]
        self.assertEqual([report["course"] for report in course_reports], sorted(report["course"] for report in course_reports))

    def test_student_list_search_filters_results(self):
        response = self.client.get(reverse("student_list"), {"q": "REG002"})

        self.assertEqual(response.status_code, 200)
        students = list(response.context["students"])
        self.assertEqual(len(students), 1)
        self.assertEqual(students[0].registration_number, "REG002")

    def test_student_delete_removes_student(self):
        response = self.client.post(reverse("student_delete", args=[self.other_student.id]))

        self.assertRedirects(response, reverse("student_list"))
        self.assertFalse(Student.objects.filter(id=self.other_student.id).exists())


class EnrollmentFormTests(TestCase):
    def test_other_course_is_required_for_other_selection(self):
        form = EnrollmentForm(
            data={
                "course": "Other",
                "other_course": "",
                "internal_marks": 25,
                "external_marks": 20,
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("other_course", form.errors)

    def test_marks_must_not_exceed_fifty(self):
        form = EnrollmentForm(
            data={
                "course": "Python",
                "other_course": "",
                "internal_marks": 51,
                "external_marks": 20,
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("internal_marks", form.errors)
