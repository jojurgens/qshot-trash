import os, sys, time, imp
import datetime as dt

# ------------------------------------------------------------------------------
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot
import qshot.programs.qube._qb as qb
import qshot.programs.qube.arnold_info as arnold_info
import extract_jobinfo
import qube_set_jobname
# 208195
if os.path.exists(r'c:\qvisten_pipeline\_CRON_SETTINGS.py'):
	sys.path.append(r'c:\qvisten_pipeline')
	from _CRON_SETTINGS import SET_MEMORY_LIMIT
else:
	SET_MEMORY_LIMIT = True

def set_memory_limit(jobids):
	if not SET_MEMORY_LIMIT:
		print "Setting memory limit is disabled"
		return

	jobinfo = extract_jobinfo.main(jobids, print_=False)
	updated = []
	for info in jobinfo:
		job = info['job']
		if not info['highest_peak'] or info['highest_peak']==-1:
			continue
		reservations = job['reservations'].split(',')
		reservations2 = reservations[:]
		changed_memlimit = None
		for i, entry in enumerate(reservations):
			if entry.strip().startswith('host.memory'):
				current_value = int(entry.split('=')[1].strip())
				if current_value != info['highest_peak']+1000:
					reservations2[i] = 'host.memory=%i' % (info['highest_peak']+1000)
					changed_memlimit = True
		if changed_memlimit:
			reservations2 = ','.join(reservations2)
			updated.append(job['id'])

			print ('{id} - {name}\n    old: {res1}\n    new: {res2}\n'
			       .format(res1=','.join(reservations), res2=reservations2, **job))
			qb.modify({'reservations':reservations2}, job['id'])
	qube_set_jobname.set_jobname(updated)
	print 'Updated %i of %i running/pending jobs' % (len(updated), len(jobids))

def main():
	jobs = qb.jobinfo(status=['running','pending'])
	jobids = [j['id'] for j in jobs if 'arnold' in j['name']]
	set_memory_limit(jobids)
	return jobs

if __name__=='__main__':
	main()
