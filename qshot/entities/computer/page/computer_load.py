# -*- coding: utf-8-*-
import time
import datetime as dt
import qshot
qshot.QGRID_ENTITY = False
#import qshot.entities.qube.page._testdata as _testdata
from qshot.api import find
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

def load(qube_only=False, query_name='', **xx):
	tm = time.time()
	hosts = qdb.execute_query('SELECT name,state,description,resources,properties,total_cpus FROM host')
	hosts = dict((x['name'].lower(),x) for x in hosts)
	print 'HOST QUERY',round(time.time()-tm, 3)

	tm = time.time()
	#if qube_only:
	#	puters = find('Computer', ['qbstate','is_not',None])
	#else:
	puters = find('Computer', query_name=query_name)
	_inject_qbhost_data(puters, hosts)
	print 'PUTER QUERY',round(time.time()-tm, 3)
	if qube_only:
		puters = [x for x in puters if x['qbstate']]

	for puter in puters:
		if puter['human_readable_memory']=='0 Bytes':
			puter['human_readable_memory'] = ''

	#puters = dict((x['code'].lower(),x) for x in puters)
	return puters

def _inject_qbhost_data(computers, hosts):
	for puter in computers:
		for k,v in puter.items():
			if v and not isinstance(v, basestring):
				puter[k] = str(v)
		qbhost = hosts.get(puter['code'].lower(),'')
		puter['qbhost'] = qbhost

		if qbhost:
			puter['qbhost'] = qbhost
			qbhost['properties_int'] = qbhost['state']
			qbhost['properties_str'] = qbhost['properties']
			qbhost['state'] = qb_hostState_str.get(qbhost['state'], '')

			if qbhost['state']=='active':
				if qbhost['total_cpus'] == 0:
					qbhost['state']='locked'
				else:
					qbhost['state']='idle'

			for k in ('state','description','resources','properties_str'):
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

		else:
			puter.update(dict((x,None) for x in ('qbstate','qbdescription','qbresources',
			                                     'qbproperties','gpurank','comprank')))


if __name__=='__main__':
	print len(load(qube_only=False))
	print len(load(qube_only=True))