from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("students", "0002_alter_enrollment_course_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="enrollment",
            name="assignment_1",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="enrollment",
            name="assignment_2",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="enrollment",
            name="assignment_3",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="enrollment",
            name="assignment_4",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="enrollment",
            name="assignment_5",
            field=models.BooleanField(default=False),
        ),
    ]
