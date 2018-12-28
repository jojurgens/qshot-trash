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
import extract_jobinfo
tm = time.time()

def set_jobname(jobids=None, jobinfo=None, print_=True):
	"""
	Run ``extract_jobinfo`` (or pass it) and update the job's name with memory info.

	"""
	if (jobids and jobinfo) or (not jobids and not jobinfo):
		raise qshot.ArgumentError('Must pass either jobinfo or jobids (not both)')
	if not jobinfo:
		jobinfo = extract_jobinfo.main(jobids, print_=False)

	for info in jobinfo:
		job = info['job']
		info['updated'] = 'Updated %s:' % dt.datetime.now().strftime('%B %d, %H:%M:%S')
		try:
			current_note = job['notes'].split('\n\n')[-1]
		except:
			current_note = ''
		update = {}

		# Deprecated: Set extensive info in job's notes. This gives us way too
		# many entries in the job's log. Perhaps we couold try to insert directly
		# into the database to by pass this, but no big deal
		##if job['notes'].split('\n\n')[-1] != info['more_text'].split('\n\n')[-1]:
		##	print 'Set note', job['name']
		##	update['notes'] = '{text}\n{updated}\n\n{more_text}'.format(**info)

		# extract_jobinfo.main decides the new name, which makes no sense whatsoever
		if job['name'] != info['new_name']:
			update['name'] = info['new_name']
			if print_:
				print job['name'] ,'\n', info['new_name'],'\n'
			#print 'Set name', job['name']

		if update:
			qb.modify(update, job['id'])
			print update

if __name__=='__main__':
	jobs = [j['id'] for j in qb.jobinfo(status=['running','pending']) if 'arnold' in j['name']]
	set_jobname(jobs)
	print '%s - qube_set_jobname - %s seconds' % (dt.datetime.now(), round(time.time()-tm, 3))
