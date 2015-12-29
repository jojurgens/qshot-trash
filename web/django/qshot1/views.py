import datetime
import json
from django.http import HttpResponse
#from django.template import RequestContext, loader
from django.shortcuts import render
import models as m

def goddamn_json(obj):
    if isinstance(obj, datetime.datetime):
        return str(obj)

def index(request):
    return render(request, 'qshot1/index.html', {'links': [
        {'url': 'http://127.0.0.1:8000/qshot/projects',        'name': 'Project List', },
        {'url': 'http://127.0.0.1:8000/qshot/project/pelle2',  'name': 'Hakkebakke', },
        {'url': 'http://127.0.0.1:8000/qshot/project/knutsen', 'name': 'Knutsen',    },
        {'url': 'http://127.0.0.1:8000/qshot/project/solan',   'name': 'Solan',      },
        {'url': 'http://127.0.0.1:8000/qshot/project/solan2',  'name': 'Solan 2',    },
        {'url': 'http://127.0.0.1:8000/qshot/project/pelle2',  'name': 'Pelle 2',    },
        {'url': 'http://127.0.0.1:8000/qshot/project/big_buck_bunny', 'name': 'Big Buck Bunny'}
    ]})

def projectlist(request):
    #import wingdbstub
    projects = _get_projects()
    context = {
        'entity_type': 'Project',
        'projects': projects,
    }
    return render(request, 'qshot1/projects.html', context)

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

def _get_projects():
    projects = []
    for prj in m.Project.objects.filter():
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

def shots(request, code):
    return HttpResponse("seq %s / shots %s" % (code, kaka))

def shot(request, code):
    return HttpResponse("shot %s" % (code, kaka))

##def get_fields(obj):
##    return [(field.name, field.value_to_string(obj)) for field in obj._meta.fields]

def _get_thumbnail(entity):
    import wingdbstub
    from qshot import Path
    thm = ''
    if 1:
        thumbdata = eval(entity._thumbnail)
        thm = Path(thumbdata['thumbnail_path'])
        if '%' in thm:
            thm = Path(thumbdata['thumbnail_path'] % 320)
            if not Path(thm).exists():
                thm = Path(thumbdata['thumbnail_path']  % 300)

        target = Path(r'C:/qvisten_pipeline/qshot-dev/web/django2/qshot1/static/thumbnails/'
                      '%s/Project/%s' % (entity.code, thm.name))

        if not target.exists() and thm.exists():
            thm.copy(target)

        return '/static/thumbnails/%s/Project/%s' % (entity.code, thm.name)
##    except Exception as err:
##        return repr(err)+'/static/thumbnails/%s/Project/%s' + str(entity.code) + str(thm)
    return 'fuckno'