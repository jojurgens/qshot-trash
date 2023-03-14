import datetime
import json
from django.http import HttpResponse
#from django.template import RequestContext, loader
from django.shortcuts import render
from . import models as m
try:
    import qshot
except:
    import sys
    sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
    import qshot

def goddamn_json(obj):
    if isinstance(obj, datetime.datetime):
        return str(obj)

def index(request):
    projects = _get_projects()
##    project_data = []
##    for prj in projects:
##        project_data.append({
##            'code': prj.code,
##            'name': prj.name,
##            'thumbnail': _get_thumbnail(prj)
##        })
    return render(request, 'qshot1/index.html',
                  {'fitteskryt': 'qshot/project/',
                   'links': projects})


def projectlist(request):
    projects = _get_projects()
    context = {
        'entity_type': 'Project',
        'projects': projects,
    }
    return render(request, 'qshot1/projects.html', context)


def userlist(request):
    entities = m.User.objects.filter()
    context = {
        'entity_type': 'User',
        'entities': entities,
    }
    for x in entities:
        x.thumbnail = _get_thumbnail(x)
    return render(request, 'qshot1/users.html', context)


def fetch_projects(request):
    projects = _get_projects()
    entities = json.dumps(projects, default=goddamn_json)
    return HttpResponse(entities)


def project(request, code):
    entity = m.Project.objects.filter(code=code)[0]
    data = {}
    for field in entity._meta.fields:
        key = field.name

    values = dict((k,entity[k]) \
                  for k in ['name', 'code', 'agency', 'client',
                            'project_type', 'technique', 'status', 'due']),
    context = {
        'thumbnail': _get_thumbnail(entity),
        'projectname': entity.name,
        'data': [(field.name, entity[field.name])
                  for field in entity._meta.fields
                  if field.name != '_thumbnail']
    }
    return render(request, 'qshot1/project.html', context)


def _get_projects(active_only=False):
    projects = []
    from django.db.models import Q

    for prj in m.Project.objects.filter(Q(code__in=['big_buck_bunny','qshot_test_project'])
                                        | Q(status='Active')):
        if prj.code in ('',None,'test','xx','my_happy_project','z delete') \
           or 'unittest' in prj.code\
           or prj.retired:
            continue
        entry = {}
        for k in ['name', 'code', 'agency', 'client',
                  'project_type', 'technique', 'status']:
            if prj[k] is None:
                entry[k] = ''
            else:
                entry[k] = prj[k]
        entry['thumbnail'] = _get_thumbnail(prj)
        projects.append(entry)
    projects = sorted(projects, key=lambda x: x['name'].lower())
    return projects


def assets(request, projectname):
    entities = m.Asset.objects.filter(projectname=projectname, retired=0)

    list_values = []
    keys = ('code', 'type', 'tagstr')
    for e in entities:
        entry = []
        for k in keys:
            entry.append(e[k] or '')
        list_values.append(entry)

    context = {'entity_type': 'Asset',
               'entities': entities,
               'keys': keys,
               'list_values': list_values}
    return render(request, 'qshot1/entitylist.html', context)


def seqs(request, projectname):
    entities = m.Sequence.objects.filter(projectname=projectname, retired=0)

    list_values = []
    keys = ('code', 'seconds', 'shot_count')
    for e in entities:
        entry = []
        for k in keys:
            entry.append(e[k] or '')
        list_values.append(entry)

    context = {'entity_type': 'Sequence',
               'entities': entities,
               'keys': keys,
               'list_values': list_values}
    return render(request, 'qshot1/entitylist.html', context)


def seq(request, code):
    return HttpResponse("seq %s %s" % (code, kaka))


def shots(request, projectname, seqname=''):
    seqname = {
        'hakkebakke': 'q001.0',
        'knutsen': 'q002.0',
    }
    entities = m.Shot.objects.filter(projectname=projectname,
                                     retired=0,
                                     seqname=seqname.get(projectname, 'q001.0'))
    #data = extract(entities)
    context = {
        'request': str(request),
        'entities': entities
    }
    for x in entities:
        x.thumbnail = _get_thumbnail(x)
    return render(request, 'qshot1/shots.html', context)

def shot(request, code):
    return HttpResponse("shot %s" % (code, kaka))

##def get_fields(obj):
##    return [(field.name, field.value_to_string(obj)) for field in obj._meta.fields]

def _get_thumbnail(entity):
    #import wingdbstub
    from qshot import Path
    thm = ''
    if not entity._thumbnail:
        return ''
    if 1:
        thumbdata = eval(entity._thumbnail)
        thm = Path(thumbdata['thumbnail_path'])
        if '%' in thm:
            thm = Path(thumbdata['thumbnail_path'] % 320)
            if not Path(thm).exists():
                thm = Path(thumbdata['thumbnail_path']  % 300)

##        etype = entity.__class__.__name__
##        if etype=='Project':
##            projectname = entity.code
##        elif etype=='User':
##            projectname = 'xxx'
##        else:
##            projectname = entity.projectname
##        site_dir = 'C:/qvisten_pipeline/qshot-dev/web/django/qshot1/static/'
##        thumb_url = ('thumbnails/{projectname}/{enttype}/{id}/{name}'\
##                     .format(enttype = entity.__class__.__name__,
##                             projectname = projectname,
##                             id = entity.id,
##                             name = thm.name))

##        target = Path(site_dir, thumb_url)
##        if not target.exists() and thm.exists():
##            thm.copy(target)
##
##        #return '{% static "{{ thumb_url }}" }'
        thumb_url = thm.replace('S:/pipeline/','').replace('HACK SHIT', 'HACKSHIT')
        return thumb_url
##    except Exception as err:
##        return repr(err)+'/static/thumbnails/%s/Project/%s' + str(entity.code) + str(thm)
    return 'fuckno'

def extract(query, columns=None):
    #records = [x for x in query]
    data = []
    for x in query:
        data.append([(field.name, x[field.name])
                      for field in x._meta.fields
                      if field.name != '_thumbnail'])
    return data