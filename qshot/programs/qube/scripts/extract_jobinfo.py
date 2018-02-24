"""
Collects bunch of info. For example: ::

   204507 kutoppen: q030.0_s009.0 - custom_fg v001 (arnold, borja) [15.3/16.3]
   kutoppen: q030.0_s009.0 - custom_fg v001 (arnold, borja) [15.3/16.3]

   Highest peak: 15327
   Lowest peak:  7706
   Average peak: 14124

   Highest cpu use: 96
   Lowest cpu use:  29
   Average cpu use: 87
   +------------+--------+-----+
   | host       | frames | avg |
   +------------+--------+-----+
   | RB11       |      5 |  70 |
   | RB14       |      7 |  47 |
   | RB19       |      9 |  40 |
   | RB23       |      9 |  67 |
   | RB25       |      1 |  42 |
   | RWS06      |      2 | 732 |
   +------------+--------+-----+

   +------+------------+-------+-----+------+
   | name | host       |  peak | cpu | time |
   +------+------------+-------+-----+------+
   | 2801 | Rb23       | 15230 |  91 |  280 |
   | 2802 | Stasjon46  | 14270 |  92 |  244 |
   | 2803 | Stasjon92  | 15232 |  90 |  128 |
   | 2804 | Stasjon92  | 15244 |  89 |   21 |
   | 2805 | Rws06      | 15234 |  90 | 1439 |
   +------+------------+-------+-----+------+
"""

import os, sys, time, imp


if __name__=='__main__':
	print 'Running query...'
	class SwallowStdOut:
		def write(self, string):
			string #breakpoint
		def close(self):
			pass
		def flush(self):
			pass
	original_sys_stdout = sys.stdout
	sys.stdout = SwallowStdOut()

x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------
from qshot.programs.qube.arnold_info import *
import qshot.programs.qube.qube_jobinfo2 as qube_jobinfo2
import qshot.programs.qube.qube_jobinfo3 as qube_jobinfo3

def main(jobs=None, print_=True, timing=True):
	if not isinstance(jobs, (list,tuple)):
		jobs = [jobs]
	if jobs and all([isinstance(j, (int,long,basestring)) for j in jobs]):
		jobs = qb.jobinfo2(id=jobs, agenda=True)

	result = []
	for job in jobs:
		if print_:
			print '-'*70
		if timing:
			# jobinfo2 is just so deprecated
			timing = qube_jobinfo2.calculate_durations(job) # inplace
			timing3 = qube_jobinfo3.calculate_durations(job) # inplace
			assert timing == timing3

		info = extract_arnold_info_from_agenda(job)
		if not info:
			continue
		new_name = ''
		host_memory = 0
		if 'host.memory' in job['reservations']:
			host_memory = job['reservations'].split('host.memory=')[1].split(',')[0].strip()
			host_memory = round(float(host_memory) / 1000, 1)

		highest_peak = round(float(info['highest_peak']) / 1000, 1)
		memory_str = ''
		if host_memory:
			if highest_peak:
				#new_name = '%s [%s/%s]' % (job['name'], highest_peak, host_memory)
				memory_str = '[%s/%s]' % (highest_peak, host_memory)
				if highest_peak > host_memory:
					memory_str += ' NEED MORE RAM'
			else:
				memory_str = '[-/%s]' % host_memory
		elif highest_peak:
			memory_str = '[%s/-]' % highest_peak
		else:
			memory_str = '[-/-]'
		info['memory_str'] = memory_str
		info['new_name'] = job['name'].split(') [')[0] + (') '+memory_str)
		info['new_name'] = info['new_name'].replace(')) [',') [')
		if print_:
			print job['id'], job['name']
			print info['new_name']
			print info['text']
			print info['more_text']
		result.append((job, info))
	return result


if __name__=='__main__':
	if len(sys.argv)>1:
		job, info = main(sys.argv[1:])[0]
		sys.stdout = original_sys_stdout

		print info['text']
		print info['more_text']
		print
		print info['text']
		raw_input('')
##	else:
##		#running_cache = qdb.execute_query("SELECT id FROM job WHERE status=336 AND name LIKE '%arnold%'")
##		#ids = [x['id'] for x in running_cache]
##		#ids = [204472]
##		#main(ids)
##		run_whole_thing(None, 60)