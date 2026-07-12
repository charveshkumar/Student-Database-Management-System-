import csv

from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Q
from django.urls import reverse

from .models import Student, Enrollment
from .forms import StudentForm, EnrollmentForm


def get_course_filter_options():
    options = [{"value": "all", "label": "All"}]

    for value, label in Enrollment.COURSE_CHOICES:
        option_value = "others" if value == "Other" else value.lower()
        option_label = "Others" if value == "Other" else label
        options.append(
            {
                "value": option_value,
                "label": option_label,
            }
        )

    return options


# ==================================
# Dashboard
# ==================================

def dashboard(request):

    student_count = Student.objects.count()
    enrollments = Enrollment.objects.all()

    course_names = {
        enrollment.course_name() for enrollment in enrollments
    }

    context = {
        "student_count": student_count,
        "course_count": len(course_names),
    }

    return render(
        request,
        "students/dashboard.html",
        context,
    )


# ==================================
# Student List
# ==================================

def student_list(request):
    search_query = request.GET.get("q", "").strip()
    students = Student.objects.order_by("registration_number")

    if search_query:
        students = students.filter(
            Q(registration_number__icontains=search_query)
            | Q(name__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(department__icontains=search_query)
        )

    return render(
        request,
        "students/student/student_list.html",
        {
            "students": students,
            "search_query": search_query,
        },
    )


# ==================================
# Add Student
# ==================================

def student_create(request):

    if request.method == "POST":

        form = StudentForm(request.POST)

        if form.is_valid():

            form.save()

            return redirect("student_list")

    else:

        form = StudentForm()

    return render(
        request,
        "students/student/student_form.html",
        {
            "form": form,
            "page_heading": "Add Student",
            "page_description": "Enter the student's information below.",
            "submit_label": "Save Student",
        },
    )


def student_detail(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    enrollments = Enrollment.objects.filter(student=student).order_by(
        "course",
        "enrollment_date",
        "enrollment_time",
    )

    return render(
        request,
        "students/student/student_detail.html",
        {
            "student": student,
            "enrollments": enrollments,
        },
    )


def student_update(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)

        if form.is_valid():
            form.save()
            return redirect("student_list")
    else:
        form = StudentForm(instance=student)

    return render(
        request,
        "students/student/student_form.html",
        {
            "form": form,
            "page_heading": "Edit Student",
            "page_description": "Update the student's information below.",
            "submit_label": "Save Changes",
        },
    )


def student_delete(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    if request.method == "POST":
        student.delete()
        return redirect("student_list")

    return render(
        request,
        "students/student/student_delete.html",
        {
            "student": student,
        },
    )
    
# ==================================
# Enrollment List
# ==================================


def enrollment_list(request):

    students = Student.objects.all().order_by("registration_number")

    return render(
        request,
        "students/enrollment/enrollment_list.html",
        {
            "students": students,
        },
    )

# ==================================
# Enroll Student
# ==================================

def enrollment_create(request, student_id):

    student = get_object_or_404(Student, id=student_id)

    if request.method == "POST":

        form = EnrollmentForm(request.POST)

        if form.is_valid():

            enrollment = form.save(commit=False)
            enrollment.student = student
            enrollment.save()

            return redirect("enrollment_list")

    else:

        form = EnrollmentForm(initial={"student": student})

    return render(
        request,
        "students/enrollment/enrollment_form.html",
        {
            "form": form,
            "student": student,
            "form_title": "Student Enrollment",
            "form_description": "Assign a new course and enter marks for this student.",
            "submit_label": "Enroll Student",
            "back_url": "enrollment_list",
        },
    )


def course_list(request):
    filter_option = request.GET.get("filter", "all").strip().lower()
    search_query = request.GET.get("q", "").strip()

    students = (
        Student.objects.filter(enrollment__isnull=False)
        .prefetch_related("enrollment_set")
        .order_by("registration_number")
        .distinct()
    )

    if filter_option != "all":
        if filter_option == "others":
            students = students.filter(enrollment__course="Other")
        else:
            students = students.filter(enrollment__course__iexact=filter_option)

    if search_query:
        students = students.filter(
            Q(name__icontains=search_query)
            | Q(registration_number__icontains=search_query)
            | Q(enrollment__course__icontains=search_query)
            | Q(enrollment__other_course__icontains=search_query)
        ).distinct()

    student_rows = []

    for student in students:
        enrollments = sorted(
            student.enrollment_set.all(),
            key=lambda enrollment: (
                enrollment.enrollment_date,
                enrollment.enrollment_time,
                enrollment.id,
            ),
        )
        student_rows.append(
            {
                "student": student,
                "courses": [enrollment.course_name() for enrollment in enrollments],
                "course_count": len(enrollments),
            }
        )

    return render(
        request,
        "students/course/course_list.html",
        {
            "student_rows": student_rows,
            "filter_option": filter_option,
            "search_query": search_query,
            "course_filter_options": get_course_filter_options(),
        },
    )


def course_detail(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    enrollments = Enrollment.objects.filter(student=student).order_by(
        "-enrollment_date", "-enrollment_time", "-id"
    )

    return render(
        request,
        "students/course/course_detail.html",
        {
            "student": student,
            "enrollments": enrollments,
        },
    )


def enrollment_update(request, enrollment_id):
    enrollment = get_object_or_404(
        Enrollment.objects.select_related("student"),
        id=enrollment_id,
    )

    if request.method == "POST":
        form = EnrollmentForm(request.POST, instance=enrollment)

        if form.is_valid():
            form.save()
            return redirect("course_detail", student_id=enrollment.student_id)
    else:
        form = EnrollmentForm(instance=enrollment)

    return render(
        request,
        "students/enrollment/enrollment_form.html",
        {
            "form": form,
            "student": enrollment.student,
            "form_title": "Edit Enrollment",
            "form_description": "Update the enrolled course and marks for this student.",
            "submit_label": "Save Changes",
            "back_url": "course_detail",
            "back_url_kwargs": {"student_id": enrollment.student_id},
        },
    )


def enrollment_delete(request, enrollment_id):
    enrollment = get_object_or_404(
        Enrollment.objects.select_related("student"),
        id=enrollment_id,
    )

    if request.method == "POST":
        student_id = enrollment.student_id
        enrollment.delete()
        return redirect("course_detail", student_id=student_id)

    return render(
        request,
        "students/enrollment/enrollment_delete.html",
        {
            "enrollment": enrollment,
        },
    )


def assignment_list(request):
    filter_option = request.GET.get("filter", "all").strip().lower()
    search_query = request.GET.get("q", "").strip()

    enrollments = Enrollment.objects.select_related("student").order_by(
        "student__registration_number",
        "course",
    )

    if filter_option != "all":
        if filter_option == "others":
            enrollments = enrollments.filter(course="Other")
        else:
            enrollments = enrollments.filter(course__iexact=filter_option)

    if search_query:
        enrollments = enrollments.filter(
            Q(student__registration_number__icontains=search_query)
            | Q(student__name__icontains=search_query)
            | Q(course__icontains=search_query)
            | Q(other_course__icontains=search_query)
        )

    assignment_rows = []

    for enrollment in enrollments:
        assignment_rows.append(
            {
                "enrollment": enrollment,
                "student": enrollment.student,
                "course": enrollment.course_name(),
                "assignment_flags": [
                    {"name": "assignment_1", "checked": enrollment.assignment_1, "label": "Assignment 1"},
                    {"name": "assignment_2", "checked": enrollment.assignment_2, "label": "Assignment 2"},
                    {"name": "assignment_3", "checked": enrollment.assignment_3, "label": "Assignment 3"},
                    {"name": "assignment_4", "checked": enrollment.assignment_4, "label": "Assignment 4"},
                    {"name": "assignment_5", "checked": enrollment.assignment_5, "label": "Assignment 5"},
                ],
            }
        )

    return render(
        request,
        "students/assignment/assignment_list.html",
        {
            "assignment_rows": assignment_rows,
            "filter_option": filter_option,
            "search_query": search_query,
            "course_filter_options": get_course_filter_options(),
        },
    )


def assignment_update(request, enrollment_id):
    enrollment = get_object_or_404(
        Enrollment.objects.select_related("student"),
        id=enrollment_id,
    )

    if request.method == "POST":
        for index in range(1, 6):
            setattr(
                enrollment,
                f"assignment_{index}",
                request.POST.get(f"assignment_{index}") == "on",
            )

        enrollment.save(
            update_fields=[
                "assignment_1",
                "assignment_2",
                "assignment_3",
                "assignment_4",
                "assignment_5",
            ]
        )

    query = request.GET.urlencode()

    if query:
        return redirect(f"{reverse('assignment_list')}?{query}")

    return redirect("assignment_list")


def report_list(request):
    summary = {}

    for enrollment in Enrollment.objects.select_related("student").all():
        course_name = enrollment.course_name()
        if course_name not in summary:
            summary[course_name] = {
                "total": 0,
                "high90": 0,
                "high80": 0,
                "passed": 0,
                "failed": 0,
            }

        row = summary[course_name]
        row["total"] += 1
        total_marks = enrollment.total_marks()

        if total_marks >= 90:
            row["high90"] += 1
        if total_marks >= 80:
            row["high80"] += 1
        if total_marks >= 50:
            row["passed"] += 1
        else:
            row["failed"] += 1

    course_reports = []
    for course_name in sorted(summary):
        row = summary[course_name]
        pass_percent = round(row["passed"] / row["total"] * 100, 1) if row["total"] else 0
        fail_percent = round(row["failed"] / row["total"] * 100, 1) if row["total"] else 0

        course_reports.append(
            {
                "course": course_name,
                "total": row["total"],
                "high90": row["high90"],
                "high80": row["high80"],
                "pass_percent": pass_percent,
                "fail_percent": fail_percent,
            }
        )

    return render(
        request,
        "students/report/report_list.html",
        {
            "course_reports": course_reports,
        },
    )


def settings(request):
    return render(
        request,
        "students/settings/settings.html",
        {},
    )


def export_students_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="student_data.csv"'

    writer = csv.writer(response)
    writer.writerow(
        [
            "Registration Number",
            "Student Name",
            "Email",
            "Department",
            "Age",
            "Courses Enrolled",
            "Internal Marks",
            "External Marks",
            "Total Marks",
            "Completed Assignments",
        ]
    )

    students = Student.objects.prefetch_related("enrollment_set").order_by("registration_number")

    for student in students:
        enrollments = student.enrollment_set.all()

        if not enrollments:
            writer.writerow(
                [
                    student.registration_number,
                    student.name,
                    student.email,
                    student.department,
                    student.age,
                    "",
                    "",
                    "",
                    "",
                    "",
                ]
            )
            continue

        for enrollment in enrollments:
            writer.writerow(
                [
                    student.registration_number,
                    student.name,
                    student.email,
                    student.department,
                    student.age,
                    enrollment.course_name(),
                    enrollment.internal_marks,
                    enrollment.external_marks,
                    enrollment.total_marks(),
                    enrollment.completed_assignments(),
                ]
            )

    return response


def logout_view(request):
    return redirect("dashboard")
