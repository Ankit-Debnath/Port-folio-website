from django import forms
from django.contrib import admin
from .models import Achievement, Education, Experience, Profile, Project, Skill
from .validators import validate_uploaded_image, validate_uploaded_pdf


class ProfileAdminForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = '__all__'

    def clean_profile_image(self):
        return validate_uploaded_image(self.cleaned_data.get('profile_image'), label='Profile picture')

    def clean_resume(self):
        return validate_uploaded_pdf(self.cleaned_data.get('resume'), label='Resume PDF')


class ProjectAdminForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = '__all__'

    def clean_image(self):
        return validate_uploaded_image(self.cleaned_data.get('image'), label='Project image')


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    form = ProfileAdminForm


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    form = ProjectAdminForm


admin.site.register(Skill)
admin.site.register(Education)
admin.site.register(Experience)
admin.site.register(Achievement)
