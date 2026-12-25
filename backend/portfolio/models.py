from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils.text import slugify


class Profile(models.Model):
    name = models.CharField(max_length=120, default='Ankit Debnath')
    title = models.CharField(max_length=160, default='AI & Machine Learning Engineer')
    bio = models.TextField(default='Computer Science Engineering student specializing in Artificial Intelligence and Machine Learning.')
    email = models.EmailField(blank=True)
    profile_image = models.ImageField(
        upload_to='profile/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])],
    )
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    resume = models.FileField(upload_to='resume/', blank=True, null=True)

    def __str__(self):
        return self.name


class Project(models.Model):
    title = models.CharField(max_length=160)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    technologies = models.JSONField(default=list, blank=True)
    image = models.ImageField(upload_to='projects/', blank=True, null=True)
    github_url = models.URLField(blank=True)
    live_url = models.URLField(blank=True)
    category = models.CharField(max_length=80, blank=True)
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', '-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Skill(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    proficiency = models.CharField(max_length=50, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'name']

    def __str__(self):
        return f'{self.name} ({self.category})'


class Education(models.Model):
    institution = models.CharField(max_length=180)
    degree = models.CharField(max_length=180)
    specialization = models.CharField(max_length=180, blank=True)
    start_year = models.PositiveIntegerField()
    end_year = models.PositiveIntegerField()
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['-end_year']

    def __str__(self):
        return f'{self.degree} - {self.institution}'


class Experience(models.Model):
    EMPLOYMENT_TYPE_CHOICES = [
        ('Full-time', 'Full-time'),
        ('Part-time', 'Part-time'),
        ('Internship', 'Internship'),
        ('Freelance', 'Freelance'),
        ('Contract', 'Contract'),
        ('Other', 'Other'),
    ]

    job_title = models.CharField(max_length=180)
    company = models.CharField(max_length=180)
    employment_type = models.CharField(
        max_length=32,
        choices=EMPLOYMENT_TYPE_CHOICES,
        default='Full-time',
    )
    location = models.CharField(max_length=180, blank=True, default='')
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    is_current = models.BooleanField(default=False)
    description = models.TextField(blank=True, default='')
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', '-start_date', '-id']

    def clean(self):
        super().clean()
        errors = {}
        if self.is_current and self.end_date is not None:
            errors['end_date'] = 'End date must be empty when currently working in this role.'
        elif self.end_date is not None and self.start_date is not None and self.end_date < self.start_date:
            errors['end_date'] = 'End date cannot be earlier than start date.'
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f'{self.job_title} - {self.company}'


class Achievement(models.Model):
    title = models.CharField(max_length=180)
    organization = models.CharField(max_length=180, blank=True)
    description = models.TextField(blank=True)
    certificate_url = models.URLField(blank=True)
    date = models.DateField(blank=True, null=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return self.title

# Create your models here.
