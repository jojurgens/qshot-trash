import os, sys, time, imp
import datetime as dt

import qube_set_jobname
import qshot.programs.qube.arnold_info as arnold_info
import qb
import qshot

sys.path.append(r'\\qfile01\pipeline\pipeline\qscripts\studio\studio_1.0\studio')
import render_settings as rset

def set_memory_limit(jobids):
	if not rset.set_memorylimit:
		print "Setting memory limit is disabled"
		return

	jobinfo = arnold_info.main(jobids, print_=False)
	updated = []
	for job, info in jobinfo:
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
	qube_set_jobname.set_memory_limit(updated)
	print 'Updated %i of %i running/pending jobs' % (len(updated), len(jobids))

if __name__=='__main__':
	jobids = [j['id'] for j in qb.jobinfo(status=['running','pending']) if 'arnold' in j['name']]
	set_memory_limit(jobids)
	#print '%s - qube_set_jobname - %s seconds' % (dt.datetime.now(), round(time.time()-tm, 3))
