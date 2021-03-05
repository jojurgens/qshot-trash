from __future__ import print_function
import sys, time

# ------------------------------------------------------------------------------
if __name__=='__main__':
	import os,sys,imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

def sync_spiceworks():
	print('sync_spiceworks')
	import qshot.programs.spiceworks.spiceworks_read as spice_read
	import qshot.programs.spiceworks.spiceworks_to_qshot as spiceworks_to_qshot
	spice_read.main()
	spiceworks_to_qshot.main()

def sync_qube(dry_run=False):
	print('sync_qube')
	try:
		import qb
	except ImportError:
		sys.path.append(r'C:\Program Files\pfx\qube\api\python')
		import qb
	from qshot import api
	computers = api._fnd('Computer')
	#computers = dict((x.code.lower(), x) for x in computers)
	hosts = qb.hostinfo()
	hosts = dict((x['name'].lower(), x) for x in hosts)

	def set_qube_attr(puter, attr, value):
		old_value =  getattr(puter, attr)
		if old_value != value:
			print("%s.%s: %s > %s" % (puter.code, attr, old_value, value))
			if not dry_run:
				puter.setattr(attr, value)

	for puter in computers:
		qbhost = hosts.get(puter['code'].lower(),'')

		if qbhost:
			groups = [x.strip() for x in sorted(qbhost['groups'].split(',')) if x.strip()]
			set_qube_attr(puter, 'qube_groups', '#'.join(groups))
			set_qube_attr(puter, 'tagstr', '#'.join(groups))
			set_qube_attr(puter, 'qube_description', qbhost['description'])

			props = {}
			for entry in qbhost['properties'].split(','):
				k, v = entry.split('=')
				k = k.split('.')[-1]
				if v:
					if all([x.isdigit() for x in list(v)]):
						props[k] = int(v)
					else:
						props[k] = unicode(v)
			#set_qube_attr(puter, 'comprank', props.get('comprank'))
			set_qube_attr(puter, 'linux', props.get('os')=='linux')
		else:
			set_qube_attr(puter, 'qube_groups', '')
			set_qube_attr(puter, 'tagstr', '')
			set_qube_attr(puter, 'qube_description', '')
			set_qube_attr(puter, 'linux', 0)
			#set_qube_attr(puter, 'comprank', '')
	if not dry_run:
		puter.commit()

if __name__=='__main__':
	if len(sys.argv)>1 and sys.argv[1]=='qube':
		sync_qube()
	else:
		sync_spiceworks()
	print('\nDone. This window will self destruct in 5 seconds.\n')
	time.sleep(0.3)
	for i in range(1, 6):
		print(i)
		time.sleep(1)
