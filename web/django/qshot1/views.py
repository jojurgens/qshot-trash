import datetime
import json
from django.http import HttpResponse
#from django.template import RequestContext, loader
from django.shortcuts import render
import models as m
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
    # wing()
    projects = _get_projects()
    return render(request, 'qshot1/index.html',
                  {'fitteskryt': 'project/',
                   'links': [
                      {'code': 'hakkebakke',     'name': 'Hakkebakke',     'thumbnail':'hakkebakke.jpg'},
                      {'code': 'elias',          'name': 'Elias',          'thumbnail': 'elias.jpg'},
                      {'code': 'odd',            'name': 'Odd',            'thumbnail': 'odd.jpg'},
                      {'code': 'knutsen',        'name': 'Knutsen',        'thumbnail': 'bbb.jpg'},
                      {'code': 'solan',          'name': 'Solan 1',        'thumbnail': 'solan1.jpg'},
                      {'code': 'solan2',         'name': 'Solan 2',        'thumbnail': 'solan2.jpg'},
                      {'code': 'pelle2',         'name': 'Pelle 2',        'thumbnail': 'bbb.jpg'},
                      {'code': 'big_buck_bunny', 'name': 'Big Buck Bunny', 'thumbnail': 'bbb.jpg'},
    ]})

def projectlist(request):
    #import wingdbstub
    projects = _get_projects()
    context = {
        'entity_type': 'Project',
        'projects': projects,
    }
    return render(request, 'qshot1/projects.html', context)

def userlist(request):
    wing()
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
    for prj in m.Project.objects.filter(status='Active'):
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


def shots(request, projectname, seqname=''):
    wing()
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

        etype = entity.__class__.__name__
        if etype=='Project':
            projectname = entity.code
        elif etype=='User':
            projectname = 'xxx'
        else:
            projectname = entity.projectname
        site_dir = 'C:/qvisten_pipeline/qshot-dev/web/django/qshot1/static/'
        thumb_url = ('thumbnails/{projectname}/{enttype}/{id}/{name}'\
                     .format(enttype = entity.__class__.__name__,
                             projectname = projectname,
                             id = entity.id,
                             name = thm.name))

        target = Path(site_dir, thumb_url)
        if not target.exists() and thm.exists():
            thm.copy(target)

        #return '{% static "{{ thumb_url }}" }'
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


def wing():
    import os, sys
    if os.path.exists(r'C:\Program Files (x86)\Wing IDE 5.1'):
        sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.1')
    else:
        sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.0')
    import wingdbstub

    Ensure = wingdbstub.Ensure
    Ensure()