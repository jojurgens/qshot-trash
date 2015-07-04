import datetime
import json
from django.http import HttpResponse
#from django.template import RequestContext, loader
from django.shortcuts import render
import models as m

def goddamn_json(obj):
    if isinstance(obj, datetime.datetime):
        return str(obj)

kaka = """<br><br>
<a href="http://127.0.0.1:8000/qshot1/index/big_buck_bunny">                  project/big_buck_bunny</a><br>
<a href="http://127.0.0.1:8000/qshot1/index/big_buck_bunny/seqs">             project/big_buck_bunny/seqs</a><br>
<a href="http://127.0.0.1:8000/qshot1/index/big_buck_bunny/seq/q001.0">       project/big_buck_bunny/seq/q001.0</a><br>
<a href="http://127.0.0.1:8000/qshot1/index/big_buck_bunny/seq/q001.0/shots"> project/big_buck_bunny/seq/q001.0/shots</a><br>
<a href="http://127.0.0.1:8000/qshot1/index/big_buck_bunny/shot/q001.0_s001.0"> project/big_buck_bunny/shot/q001.0_s001.0</a><br>
"""
def index(request):
    return project(request, 'knutsen')

##def get_fields(obj):
##    return [(field.name, field.value_to_string(obj)) for field in obj._meta.fields]

def get_thumbnail(entity):
    from qshot import Path
    try:
        thm = eval(entity._thumbnail)
        thm = Path(thm['thumbnail_path'] % 320)
        if not Path(thm).exists():
            thm = Path(eval(entity._thumbnail)['thumbnail_path']  % 300)
        print
        target = Path(r'C:/qvisten_pipeline/qvisling/qshot1/static/thumbnails/'
                      '%s/Project/%s' % (entity.code, thm.name))
        if not target.exists() and thm.exists():
            thm.copy(target)
        return 'thumbnails/%s/Project/%s' % (entity.code, thm.name)
    except Exception as err:
        return ''
    return ''

def projects(request):
##    projects = []
##    for prj in m.Project.objects.filter():
##        projects.append(dict((k,prj[k]) \
##                             for k in ['name', 'code', 'agency', 'client',
##                                       'project_type', 'technique', 'status', 'due']))
##    context = {
##        'entity_type': 'Project',
##        'projects': projects,
##    }
    return render(request, 'qshot1/project.html', {'entity_type': 'Project'})

def fetch_projects(request):
    projects = []
    for prj in m.Project.objects.filter():
        if prj.code in ('',None,'test','xx') or 'unittest' in prj.code:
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
    entities = json.dumps(projects, default=goddamn_json)
    return HttpResponse(entities)


def project(request, code):
    projects = m.Project.objects.filter()
    current = m.Project.objects.filter(code=code)[0]
    values = dict((k,current[k]) \
                  for k in ['name', 'code', 'agency', 'client',
                            'project_type', 'technique', 'status', 'due']),
    context = {
        'x': current,
        'thumbnail': get_thumbnail(current),
        'projects': projects,
        'values': dict((k,current[k]) \
                        for k in ['name', 'code', 'agency', 'client',
                                  'project_type', 'technique', 'status', 'due']),
    }
    return render(request, 'qshot1/index.html', context)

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