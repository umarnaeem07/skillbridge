# jobs/admin.py

from django.contrib import admin

from jobs.models import Job, Application


admin.site.register(Job)
admin.site.register(Application)