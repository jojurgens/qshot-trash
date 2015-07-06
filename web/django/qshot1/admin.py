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


class NoteAdmin(admin.ModelAdmin):
    list_display = ['author','link_code','subject','content',
                     'step','closed','created_at']
    list_filter = ['closed','created_at','step',]
    search_fields = ['author','link_code','subject','content',
                     'step','closed','created_at']


admin.site.register(Project, ProjectAdmin)
admin.site.register(Sequence, SequenceAdmin)
admin.site.register(Shot)
admin.site.register(Asset)
admin.site.register(Task)
admin.site.register(Note, NoteAdmin)
admin.site.register(Take)