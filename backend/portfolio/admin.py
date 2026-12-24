from django.contrib import admin
from .models import Achievement, Education, Experience, Profile, Project, Skill

admin.site.register(Profile)
admin.site.register(Project)
admin.site.register(Skill)
admin.site.register(Education)
admin.site.register(Experience)
admin.site.register(Achievement)
