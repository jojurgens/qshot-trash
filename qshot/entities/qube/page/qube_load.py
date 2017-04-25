import datetime as dt
#import qshot.entities.qube.page._testdata as _testdata
import qshot.programs.qube.qube_jobinfo2 as jobinfo2
import qshot.programs.qube.resolve as qresolve
#import qb
from qshot.api import find, execute
import qshot.entities.computer.page.computer_load as computer_load

def load(*args, **kwargs):
	#running = find('Renderjob', status='running')
	#running = execute("SELECT * FROM renderjob WHERE status='running'")
	reload(jobinfo2)
	running = jobinfo2.read()

##	for i, d in enumerate(running):
##		for k,v in d.items():
##			if isinstance(v, (int, long)):
##				d[k] = str(v)
##			elif isinstance(v, (float)):
##				d[k] = str(round(v, 2))
##			elif isinstance(v, (dt.datetime, dt.timedelta)):
##				d[k] = str(v).split('.')[0]
##
##		d.update({'id': str(i),
##		          ' ': '',
##		          'entity/type': '%s: %s (%s)' % (d['project'],d['shot'],d['type']),
##		          'created_at': None,
##		          'entity_type': 'Qube',
##		          'code': '%s/%s' % (d['job_name'], d['work_name'])})
##
##	puters = computer_load.load(qube_only=True)
##	puters = dict((x['code'].lower(),x) for x in puters)
##	for entry in running:
##		host = puters.get(entry['host'].lower())
##		if host:
##			if host['comprank']:
##				comprank_group = '%03d' % int(host['comprank'])
##			else:
##				comprank_group = ''
##			entry.update({
##			    'host_comprank': host['comprank'],
##			    'comprank_group': comprank_group,
##			    'host_gpuprank': host['gpurank'],
##			    'host_owner': host['primary_owner_name'],
##			    'host_description': host['qbdescription'],
##			    'host_ram': host['human_readable_memory'],})
##		else:
##			entry.update({
##			    'host_comprank':'','host_owner':'','host_gpuprank': '','host_ram': ''})
	return running