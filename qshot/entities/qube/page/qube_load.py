import datetime as dt
import qshot
import qshot.programs.qube.qube_jobinfo3 as jobinfo3
import qshot.programs.qube.resolve as qresolve
from qshot.api import find, execute
import qshot.entities.computer.page.computer_load as computer_load

def load(**filters):
	#running = find('Renderjob', status='running')
	#running = execute("SELECT * FROM renderjob WHERE status='running'")
	if qshot.LOCATION not in ('oslo','grini'):
		return []
	reload(jobinfo3)
	running = jobinfo3.get_hosts_agendas()

	filteredjobs = []
	for entry in running:

		if 'state' not in entry:
			#if 'qbstate' not in entry:
			print asdasdasd ,entry['ho2stinfo']['name'],'-',entry['job_name']
			if entry['job_name']:
				entry
			#filteredjobs.append(entry)
			entry['entity_type'] = 'Job'
			continue
		if filters.get('down') is False and entry['state']=='down':
			print 'SKIP',entry['job_name'],entry['state']
			continue
		if filters.get('idle') is False and entry['state']=='idle':
			continue
		if filters.get('running') is False and entry['state']=='running':
			print 'SKIP',entry['job_name'],entry['state']
			continue
		if filters.get('locked') is False and entry['state']=='locked':
			print 'SKIP',entry['job_name'],entry['state']
			continue

		filteredjobs.append(entry)
		entry['entity_type'] = 'Job'

		# Convert all shit to string for now, to avoid qgrid errors
		for i, d in enumerate(entry):
			for k,v in d.items():
				if isinstance(v, (int, long)):
					d[k] = str(v)
				elif isinstance(v, (float)):
					d[k] = str(round(v, 2))
				elif isinstance(v, (dt.datetime, dt.timedelta)):
					d[k] = str(v).split('.')[0]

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
	return filteredjobs