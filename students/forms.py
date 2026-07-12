from django import forms
from .models import Student, Enrollment


class StudentForm(forms.ModelForm):

    class Meta:
        model = Student
        fields = "__all__"

        widgets = {
            "registration_number": forms.TextInput(attrs={"class": "form-control"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "department": forms.TextInput(attrs={"class": "form-control"}),
            "age": forms.NumberInput(attrs={"class": "form-control"}),
        }

class EnrollmentForm(forms.ModelForm):

    def clean(self):
        cleaned_data = super().clean()
        course = cleaned_data.get("course")
        other_course = (cleaned_data.get("other_course") or "").strip()
        internal_marks = cleaned_data.get("internal_marks")
        external_marks = cleaned_data.get("external_marks")

        if course == "Other" and not other_course:
            self.add_error("other_course", "Enter the course name for Other.")

        if course != "Other":
            cleaned_data["other_course"] = ""

        for field_name, marks in (
            ("internal_marks", internal_marks),
            ("external_marks", external_marks),
        ):
            if marks is not None and marks > 50:
                self.add_error(field_name, "Marks cannot be more than 50.")

        return cleaned_data

    class Meta:
        model = Enrollment
        fields = ["course", "other_course", "internal_marks", "external_marks"]

        widgets = {
            "student": forms.Select(attrs={"class": "form-select"}),
            "course": forms.Select(attrs={"class": "form-select"}),
            "other_course": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter Course Name"
                }
            ),
            "internal_marks": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 0,
                    "max": 50,
                    "placeholder": "Enter internal marks",
                }
            ),
            "external_marks": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 0,
                    "max": 50,
                    "placeholder": "Enter external marks",
                }
            ),
        }

        labels = {
            "internal_marks": "Internal Marks /50",
            "external_marks": "External Marks /50",
        }
