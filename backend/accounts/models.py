from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True")
        return self.create_user(email, password, **extra_fields)


class UserRole(models.TextChoices):
    STUDENT = "student", "Student"
    TEACHER = "teacher", "Teacher"
    UNIVERSITY = "university", "University"


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=150)
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.STUDENT,
        db_index=True,
    )
    phone = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.email


class EducationLevel(models.TextChoices):
    COLLEGE = "college", "College"
    UNIVERSITY = "university", "University"


class CollegeYear(models.TextChoices):
    FIRST = "1st", "1st Year"
    SECOND = "2nd", "2nd Year"


class CollegeGroup(models.TextChoices):
    PRE_MEDICAL = "pre_medical", "Pre-Medical"
    PRE_ENGINEERING = "pre_engineering", "Pre-Engineering"
    ICS = "ics", "ICS"
    ICOM = "icom", "I.Com"
    GENERAL_SCIENCE = "general_science", "General Science"
    ARTS = "arts", "Arts / Humanities"
    A_LEVEL = "a_level", "A-Level"


class StudentProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile",
    )
    education_level = models.CharField(
        max_length=20,
        choices=EducationLevel.choices,
        blank=True,
    )
    college_year = models.CharField(
        max_length=10,
        choices=CollegeYear.choices,
        blank=True,
    )
    college_group = models.CharField(
        max_length=30,
        choices=CollegeGroup.choices,
        blank=True,
    )
    # College 1st year → Matric marks (obtained / total)
    matric_obtained = models.PositiveIntegerField(null=True, blank=True)
    matric_total = models.PositiveIntegerField(null=True, blank=True)
    # College 2nd year → 1st year intermediate marks
    first_year_obtained = models.PositiveIntegerField(null=True, blank=True)
    first_year_total = models.PositiveIntegerField(null=True, blank=True)
    # University
    university_degree = models.CharField(max_length=120, blank=True)
    university_semester = models.PositiveSmallIntegerField(null=True, blank=True)
    cgpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(4)],
    )
    interests = models.TextField(blank=True)
    goal = models.TextField(blank=True, help_text="Career path / what they want to become")
    hobbies = models.TextField(blank=True)
    onboarding_complete = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "student_profiles"

    def __str__(self):
        return f"StudentProfile<{self.user.email}>"
