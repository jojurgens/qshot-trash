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

DEFAULT_MEMORY_LIMIT = 16384

def set_memory_limit(jobids):
	"""
	Sets memory restriction on Arnold jobs to max value used while rendering
	job up til this point
	"""
	jobinfo = extract_jobinfo.main(jobids, print_=False)
	updated = []
	for info in jobinfo:
		job = info['job']
		if not info['highest_peak'] or info['highest_peak']==-1:
			continue
		reservations_orig = job['reservations'].split(',')
		reservations2 = reservations_orig[:]
		changed_memlimit = None
		for i, entry in enumerate(reservations2):
			if entry.strip().startswith('host.memory'):
				current_value = int(entry.split('=')[1].strip())
				# Increase memory reservation if current value is LOWER than
				# actual usage, or it's currently set to the auto memory value
				# used when submitting jobs.
				if (current_value < info['highest_peak']+1000
				    or current_value == DEFAULT_MEMORY_LIMIT):
					reservations2[i] = 'host.memory=%i' % (info['highest_peak']+1000)
					changed_memlimit = True
		if changed_memlimit:
			reservations2 = ','.join(reservations2)
			updated.append(job['id'])

			print ('{id} - {name}\n    old: {res1}\n    new: {res2}\n'
			       .format(res1=','.join(reservations_orig), res2=reservations2, **job))
			qb.modify({'reservations':reservations2}, job['id'])
	qube_set_jobname.set_jobname(updated)
	print 'Updated %i of %i running/pending jobs' % (len(updated), len(jobids))

def main(jobids=None):
	if not jobids:
		jobs = qb.jobinfo(status=['running', 'pending'])
		jobids = [j['id'] for j in jobs if 'arnold' in j['name']]
	set_memory_limit(jobids)

if __name__=='__main__':
	while 1:
		main()
		time.sleep(10)
