# -*- coding: utf-8-*-
import time
import datetime as dt
import qshot
import qshot.programs.qube._qb as qb
import qshot.api as api
import qshot.programs.qube.qube_db as qdb

qb_hostState_str = {
            0 : 'none',
            1 : 'active',
            2 : 'panic',
            257 : 'down',
    }

class ComputerLoader(object):
	hosts = {}
	computers = {}

def load(conditions, qube_only=False, query_name='', **xx):
	tm = time.time()
	conditions = conditions or {}
	try:
		qb.hostinfo()
		hosts = qb.hostinfo()
		hosts = dict((x['name'].lower(),x) for x in hosts)
		print 'HOST QUERY',round(time.time()-tm, 3)
	except:
		hosts = []
	if conditions.keys()=='conditions':
		conditions = conditions['conditions']
	##qube_only = conditions.pop('qube_only', None)
	puters = api._gui_find('Computer', conditions, query_name=query_name)
	##if qube_only:
	##	puters = [x for x in puters if x['code'].lower() in hosts]

	if hosts:
		_inject_qbhost_data(puters, hosts)

	for puter in puters:
		if puter['human_readable_memory']=='0 Bytes':
			puter['human_readable_memory'] = ''

	#puters = dict((x['code'].lower(),x) for x in puters)
	return puters

def _inject_qbhost_data(computers, hosts):
	for puter in computers:
		qbhost = hosts.get(puter['code'].lower(),'')
		puter['qbhost'] = qbhost
		if not qbhost:
			qbhost
		if qbhost:
			puter['qbhost'] = qbhost
			qbhost['properties_int'] = qbhost['state']
			qbhost['properties_str'] = qbhost['properties']
			qbhost['state'] = qb_hostState_str.get(qbhost['state'], '')

			# The silly `state` property on host only says 'active' - no matter
			# whether the host actually is locked, running or idle. We need to see
			# what jobs are running to know whether it is running or idle, so only
			# correct locked/active here
			if qbhost['state']=='active' and qbhost['total_cpus'] == 0:
				qbhost['state']='locked'

			for k in ('description', 'resources', 'properties_str', 'state'): # 'state',
				puter['qb'+k] = unicode(qbhost[k])

			props = {}
			for entry in qbhost['properties'].split(','):
				k,v = entry.split('=')
				#if all([x.isdigit() for x in list(v)]):
				#	props[k] = int(v)
				#else:
				props[k] = unicode(v)

			for k in ('gpurank','comprank'):
				if props.get('host.'+k) not in ('',None,'00000'):
					props[k] = '%04d' % int(props['host.'+k])
				else:
					props[k] = ''
				puter[k] = props[k]
			puter['qbproperties'] = props
			qbhost['properties'] = props

		else:#'qbstate',
			puter.update(dict((x,None) for x in ('qbdescription','qbresources',
			                                     'qbproperties','gpurank','comprank')))


if __name__=='__main__':
	from qshot.api import find
	comps = find('Computer', [['comprank_group','is_not', 0],
	                          ['manufacturer', 'is', 'Hewlett-Packard']],
	             order_by=[('comprank_group', 'ASC')])
	for c in comps:
		print c['code'], int(c['comprank_group'])
	print len(load(qube_only=False))
	print len(load(qube_only=True))