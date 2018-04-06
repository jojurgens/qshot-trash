from django.contrib import admin

from .models import *

class AssetInline(admin.StackedInline):
    model = Asset
    extra = 1

class SequenceInline(admin.StackedInline):
    model = Sequence
    extra = 1

class ShotInline(admin.StackedInline):
    model = Shot
    extra = 1

class TaskInline(admin.StackedInline):
    model = Task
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
    inlines = [AssetInline, SequenceInline, ShotInline, TaskInline]

class SequenceAdmin(admin.ModelAdmin):
    #fieldsets = Sequence._fieldsets
    inlines = [ShotInline]

class SequenceAdmin(admin.ModelAdmin):
    #fieldsets = Sequence._fieldsets
    inlines = [ShotInline]

class PostAdmin(admin.ModelAdmin):
    pass

admin.site.register(Project, ProjectAdmin)
admin.site.register(Asset)
admin.site.register(Sequence, SequenceAdmin)
admin.site.register(Shot)
admin.site.register(Task)
admin.site.register(Post)