from django.db import models


# ==========================
# STUDENT MODEL
# ==========================

class Student(models.Model):
    registration_number = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    age = models.PositiveIntegerField()
    department = models.CharField(max_length=50)

    def save(self, *args, **kwargs):
        self.name = self.name.upper()
        self.department = self.department.upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.registration_number} - {self.name}"



# ==========================
# ENROLLMENT MODEL
# ==========================

class Enrollment(models.Model):

    COURSE_CHOICES = [

        ("Python", "Python"),

        ("Java", "Java"),

        ("HTML", "HTML"),

        ("SQL", "SQL"),

        ("Full Stack", "Full Stack"),

        ("Machine Learning", "Machine Learning"),

        ("Artificial Intelligence", "Artificial Intelligence"),

        ("Cloud Computing", "Cloud Computing"),

        ("Other", "Other"),

    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE
    )

    course = models.CharField(
        max_length=50,
        choices=COURSE_CHOICES
    )

    other_course = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    enrollment_date = models.DateField(
        auto_now_add=True
    )

    enrollment_time = models.TimeField(
        auto_now_add=True
    )

    internal_marks = models.PositiveIntegerField(
        default=0
    )

    external_marks = models.PositiveIntegerField(
        default=0
    )

    assignment_1 = models.BooleanField(
        default=False
    )

    assignment_2 = models.BooleanField(
        default=False
    )

    assignment_3 = models.BooleanField(
        default=False
    )

    assignment_4 = models.BooleanField(
        default=False
    )

    assignment_5 = models.BooleanField(
        default=False
    )

    def total_marks(self):

        return self.internal_marks + self.external_marks

    def status(self):

        if self.total_marks() >= 50:
            return "PASS"

        return "FAIL"

    def course_name(self):

        if self.course == "Other":
            return self.other_course

        return self.course

    def assignment_flags(self):

        return [
            self.assignment_1,
            self.assignment_2,
            self.assignment_3,
            self.assignment_4,
            self.assignment_5,
        ]

    def completed_assignments(self):

        return sum(self.assignment_flags())

    def __str__(self):

        return f"{self.student.name} - {self.course_name()}"

