from __future__ import print_function
from __future__ import division
from future.utils import raise_
import os, sys, time, imp
import datetime as dt
from qshot.qsix import map2

# -----------------------------------------------------------------------------
if __name__=='__main__':
	print(' '.join(sys.argv))
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------
print(__file__)
import qshot
import qshot.programs.qube._qb as qb
import qshot.programs.qube.qube_db as qdb
import qshot.programs.qube.arnold_info as arninfo
from . import extract_jobinfo

DEFAULT_MEMORY_LIMIT = 16384
if __name__=='__main__':
	print(__file__)

def set_memory_restrictions(job, print_=True):
	"""
	Sets memory restriction on Arnold jobs (the minimum amount of memory a
	host must have available in order to begin rendering a frame) to the
	max value used while rendering the job up til this point
	"""
	#jobinfo = extract_jobinfo.main(jobids, print_=False)
	info = arninfo.extract_arnold_info_from_agenda(job)
	if not info:
		return

	if info['highest_peak'] in (None, -1):
		return

	completed = info['job']['todotally']['complete']
	reservations_orig = job['reservations'].split(',')
	reservations2 = reservations_orig[:]
	new_restriction = None
	for i, entry in enumerate(reservations2):
		if entry.strip().startswith('host.memory'):
			current_restriction = int(entry.split('=')[1].strip())
			# Increase memory reservation if...
			# * current value is LOWER than actual usage
			# * or it's currently set to the auto memory value used when
			#   submitting jobs AND actual frames have completed.
			if (current_restriction < info['highest_peak']+1000
		        or (completed > 0 and current_restriction == DEFAULT_MEMORY_LIMIT)):
				new_restriction = info['highest_peak']+1000
				reservations2[i] = 'host.memory=%i' % (info['highest_peak']+1000)

	if new_restriction:
		reservations2 = ','.join(reservations2)

		print('Change job {}: {}'.format(job['id'], job['name']))
		print(('    current_restriction:{val}, highest_peak: {highest}'
	          '\n    old: {res1}\n    new: {res2}\n')
	          .format(res1 = ','.join(reservations_orig),
	                  res2 = reservations2,
	                  val = current_restriction,
	                  highest = info['highest_peak'],
	                  default = DEFAULT_MEMORY_LIMIT))
		#print('{id} - {name}\n    old: {res1}\n    new: {res2}\n'
		#       .format(res1=','.join(reservations_orig), res2=reservations2, **job))
		qb.modify({'reservations': reservations2}, job['id'])
		set_jobname(job, info, new_restriction, print_)
		return True
	else:
		return False


def set_jobname(job, info, host_memory=0, print_=True):
	"""
	Update the job's name with memory info.

	"""
	if not host_memory:
		if 'host.memory' in job['reservations']:
			host_memory = job['reservations'].split('host.memory=')[1].split(',')[0].strip()
			host_memory = round(float(host_memory) // 1000, 1)
	new_name = ''

	highest_peak = round(float(info['highest_peak']) // 1000, 1)
	memory_str = ''
	if host_memory:
		if highest_peak:
			memory_str = '[%s/%s]' % (highest_peak, host_memory)
		else:
			memory_str = '[-/%s]' % host_memory
	elif highest_peak:
		memory_str = '[%s/-]' % highest_peak
	else:
		memory_str = '[-/-]'

	new_name = job['name'].replace(' NEED MORE RAM','')\
	                              .split(') [')[0] + (') '+memory_str)\
	                              .replace(')) [',') [')
	if job['name'] != new_name:
		if print_:
			print('%s\n%s\n' % (job['name'], new_name))
		qb.modify({'name': new_name}, job['id'])

def main(jobs=None):
	if not jobs:
		jobs = qdb._qube_find(status=['running', 'pending'], agenda=True)

	for job in jobs:
		set_memory_restrictions(job)

if __name__=='__main__':
	if qshot.DEV:
		jobids = map2(int, sys.argv[1:])
		main(jobids)
	else:
		try:
			if len(sys.argv) > 1:
				jobids = map2(int, sys.argv[1:])
			else:
				jobids = []
			main(jobids)
			#print('Updated %i of %i running/pending jobs' % (len(updated), len(jobids)))
		except Exception as err:
			print(repr(err))
			from qshot.lib.error_reporting import send_error_mail
			send_error_mail('Qube batchscript fail: qube_set_memorylimit')
			raise_(type(err), err, sys.exc_info()[2])
