# accounts/admin.py

from django.contrib import admin

from accounts.models import User, WorkerProfile, Skill


admin.site.register(User)
admin.site.register(WorkerProfile)
admin.site.register(Skill)