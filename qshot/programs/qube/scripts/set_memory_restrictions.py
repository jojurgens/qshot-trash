from __future__ import print_function
import os, sys, time, imp
import datetime as dt

# -----------------------------------------------------------------------------
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------
print(__file__)
import qshot
import qshot.programs.qube._qb as qb
import qshot.programs.qube.arnold_info as arnold_info
import extract_jobinfo
import qube_set_jobname

DEFAULT_MEMORY_LIMIT = 16384
if __name__=='__main__':
	print(__file__)

def set_memory_restrictions(jobids):
	"""
	Sets memory restriction on Arnold jobs (the minimum amount of memory a
	host must have available in order to begin rendering a frame) to the
	max value used while rendering the job up til this point
	"""
	jobinfo = extract_jobinfo.main(jobids, print_=False)
	updated = []
	for info in jobinfo:
		job = info['job']
		if info['highest_peak'] in (None, -1):
			continue
		completed = info['job']['todotally']['complete']
		reservations_orig = job['reservations'].split(',')
		reservations2 = reservations_orig[:]
		changed_memlimit = None
		for i, entry in enumerate(reservations2):
			if entry.strip().startswith('host.memory'):
				current_restriction = int(entry.split('=')[1].strip())
				# Increase memory reservation if...
				# * current value is LOWER than actual usage
				# * or it's currently set to the auto memory value used when
				#   submitting jobs AND actual frames have completed.
				if (current_restriction < info['highest_peak']+1000
				    or (completed > 0 and current_restriction == DEFAULT_MEMORY_LIMIT)):
					reservations2[i] = 'host.memory=%i' % (info['highest_peak']+1000)
					changed_memlimit = True

		if changed_memlimit:
			reservations2 = ','.join(reservations2)
			updated.append(info)

			print('Change job {}: {}'.format(job['id'], job['name']))
			print(('    current_restriction:{val}, highest_peak: {highest}'
			      '\n    old: {res1}\n    new: {res2}\n')
		          .format(res1 = ','.join(reservations_orig),
			              res2 = reservations2,
			              val = current_restriction,
			              highest = info['highest_peak'],
			              default = DEFAULT_MEMORY_LIMIT))
			#print ('{id} - {name}\n    old: {res1}\n    new: {res2}\n'
			#       .format(res1=','.join(reservations_orig), res2=reservations2, **job))
			#qb.modify({'reservations': reservations2}, job['id'])
			qube_set_jobname.set_jobname(jobinfo=[info], print_=False)

	print('Updated %i of %i running/pending jobs' % (len(updated), len(jobids)))

def main(jobids=None):
	if not jobids:
		jobs = qb.jobinfo(status=['running', 'pending'])
		jobids = [j['id'] for j in jobs if 'arnold' in j['name']]
	set_memory_restrictions(jobids)

if __name__=='__main__':
	try:
		if len(sys.argv) > 1:
			jobids = map(int, sys.argv[1:])
		else:
			jobids = []
		main(jobids)
	except Exception as err:
		print(repr(err))
		import qshot.lib.error_handling as errhandl
		errhandl.send_error_mail('Qube batchscript fail: qube_set_memorylimit')
		raise type(err), err, sys.exc_info()[2]

