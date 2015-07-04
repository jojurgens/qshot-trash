from django.contrib import admin

from .models import *

class SequenceInline(admin.StackedInline):
    model = Sequence
    extra = 1

class ShotInline(admin.StackedInline):
    model = Shot
    extra = 1



class ProjectAdmin(admin.ModelAdmin):
    list_display = Project._list_display
    fieldsets = Project._fieldsets
    list_filter = ['project_type']
    search_fields = ['name']
##    fieldsets = [
##        (None,               {'fields': ['code']}),
##        ('Date information', {'fields': ['created_date'], 'classes': ['collapse']}),
##    ]
    inlines = [SequenceInline, ShotInline]

class SequenceAdmin(admin.ModelAdmin):
    #fieldsets = Sequence._fieldsets
    inlines = [ShotInline]

admin.site.register(Project, ProjectAdmin)
admin.site.register(Sequence, SequenceAdmin)
admin.site.register(Shot)