from django.db import models as m
"""
(self, verbose_name=None, name=None, primary_key=False,
            max_length=None, unique=False, blank=False, null=False,
            db_index=False, rel=None, default=NOT_PROVIDED, editable=True,
            serialize=True, unique_for_date=None, unique_for_month=None,
            unique_for_year=None, choices=None, help_text='', db_column=None,
            db_tablespace=None, auto_created=False, validators=[],
            error_messages=None):
"""

class _BaseClass(object):

    def __str__(self):
        return self.code

    def __getitem__(self, key):
        return self.__dict__[key]

class Project(m.Model, _BaseClass):
    _list_display  = ['name', 'code', 'agency', 'client', 'project_type',
                     'technique', 'status', 'due']
    _fieldsets = [
        ('Main',               {'fields': ['name', 'code',
                                           'client', 'project_type', 'technique',
                                           'status', 'due', 'agency', 'pitch', 'description', ]}),
        ('Paths',              {'fields': [('path_root', 'path_root_exists'),
                                           'path_movie', 'path_online', 'path_offline'
                                           ],}),
        ('Tech Specs', {'fields': ['resolution', 'fps'], 'classes': ['collapse']}),
        ('Auditing', {'fields': ['created_at'], 'classes': ['collapse']}),
    ]

    code             = m.CharField(max_length=200, help_text="The project's internal name. This must be unique and can not be changed once the project is created")
    name             = m.CharField(max_length=200, help_text="The project's display name. This can contain any spaces and all characters")
    client           = m.CharField(max_length=256, blank=True)    # uc
    project_type     = m.CharField(max_length=32,  blank=True)     # make lc
    technique        = m.CharField(max_length=32,  blank=True)     # make lc
    status           = m.CharField(max_length=32,  blank=True)     # make lc
    due              = m.DateField(blank=True)
    description      = m.CharField(max_length=2000, blank=True)   #uc
    agency           = m.CharField(max_length=256,  blank=True)    # uc
    pitch            = m.BooleanField(blank=True)

    path_root        = m.CharField(max_length=256, blank=True) #uc
    path_movie       = m.CharField(max_length=256, blank=True) #uc
    path_online      = m.CharField(max_length=256, blank=True) #uc
    path_offline     = m.CharField(max_length=256, blank=True) #uc
    path_root_exists = m.BooleanField(blank=True)

    size             = m.IntegerField(blank=True)
    file_count       = m.IntegerField(blank=True)

    resolution       = m.CharField(max_length=32, blank=True)      #lc
    fps              = m.IntegerField(blank=True)
    shortname        = m.CharField(max_length=256, blank=True)     #lc

    retired        = m.IntegerField(default=0)
    created_at     = m.DateTimeField('date created, man', blank=True)
    _thumbnail = m.CharField(max_length=2000, blank=True)

    class Meta:
        db_table = "project"


class Sequence(m.Model, _BaseClass):
    _fieldsets = [[None, {'fields': ['project', 'code', 'title', 'description',
                                    'status', 'location', 'time_of_day', 'shot_count',
                                    'length', 'seconds', 'path_root', 'projectname']}]]
    project     = m.ForeignKey(Project)
    code        = m.CharField(max_length=200)

    title       = m.CharField(max_length=256, blank=True)
    description = m.CharField(max_length=4000, blank=True)
    status      = m.CharField(max_length=16, blank=True)

    location    = m.CharField(max_length=64, blank=True)
    time_of_day = m.CharField(max_length=256, blank=True)

    shot_count  = m.IntegerField(default=0)
    #length      = m.IntegerField(default=0)
    seconds     = m.IntegerField(default=0)
    path_root   = m.CharField(max_length=256, blank=True) # defer
    projectname = m.CharField(max_length=64, blank=True)

    retired  = m.IntegerField(default=0)
    _thumbnail = m.CharField(max_length=2000, blank=True)

    def __str__(self):
        return self.code

    class Meta:
        db_table = "sequence"


class Shot(m.Model, _BaseClass):
    project = m.ForeignKey(Project)
    sequence = m.ForeignKey(Sequence, blank=True)
    code = m.CharField(max_length=200)
    seqname = m.CharField(max_length=64, blank=True)
    projectname = m.CharField(max_length=64, blank=True)

    retired  = m.IntegerField(default=0)
    _thumbnail = m.CharField(max_length=2000, blank=True)

    def __str__(self):
        return self.code

    class Meta:
        db_table = "shot"


class Asset(m.Model, _BaseClass):
    project = m.ForeignKey(Project)
    code = m.CharField(max_length=200)
    type = m.CharField(max_length=200)
    tagstr = m.CharField(max_length=2000)
    projectname = m.CharField(max_length=64, blank=True)

    retired  = m.IntegerField(default=0)
    _thumbnail = m.CharField(max_length=2000, blank=True)

    def __str__(self):
        return self.code

    class Meta:
        db_table = "asset"