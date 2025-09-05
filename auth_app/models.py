from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
    Group,
)
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator

# User = get_user_model()

phone_regex = RegexValidator(
    regex=r"^\+91\d{10}$",
    message="Phone number must start with +91 and contain exactly 10 digits after that.",
)


class CustomUser(AbstractUser):
    phone = models.CharField(
        max_length=13, validators=[phone_regex], unique=True, blank=True, null=True
    )

    ROLE_CHOICES = (("admin", "Admin"), ("user", "User"))

    role = models.CharField(max_length=15, choices=ROLE_CHOICES, default="user")

    def __str__(self):
        return self.email or self.username

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)  # Save user first

        # Ensure group exists
        group, created = Group.objects.get_or_create(name=self.role)

        # Assign user to group (and remove from others)
        self.groups.clear()
        self.groups.add(group)


class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True  # No DB table for this model


class Tag(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


# Using multi-table inheritance
# class Profile(User):
#     # user = models.OneToOneField(User, on_delete=models.CASCADE)
#     bio = models.TextField(blank=True)
#     birth_date = models.DateField(null=True, blank=True)

#     def __str__(self):
#         return self.username


# Using Abstract Base Classes
class Task(BaseModel):
    BOOLEAN_CHOICES = (
        (True, "True"),
        (False, "False"),
    )

    title = models.CharField(max_length=100)
    description = models.TextField()
    completed = models.BooleanField(choices=BOOLEAN_CHOICES, default=False)
    image = models.ImageField(upload_to="task_images/", null=True, blank=True)
    author = models.ForeignKey(
        "auth_app.CustomUser", on_delete=models.CASCADE, related_name="tasks"
    )
    tags = models.ManyToManyField(Tag, related_name="tasks")

    def __str__(self):
        return self.title


class CompletedTaskManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(completed=True)


class PendingTaskManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(completed=False)


class UsersWithPhoneManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(phone__isnull=False).exclude(phone="")


class CustomUserWithPhone(CustomUser):
    objects = UsersWithPhoneManager()

    class Meta:
        proxy = True
        verbose_name = "User with Phone"
        verbose_name_plural = "Users with Phone"


class CompletedTask(Task):
    objects = CompletedTaskManager()

    class Meta:
        proxy = True
        verbose_name = "Completed Task"
        verbose_name_plural = "Completed Tasks"


class PendingTask(Task):
    objects = PendingTaskManager()

    class Meta:
        proxy = True
        verbose_name = "Pending Task"
        verbose_name_plural = "Pending Tasks"
