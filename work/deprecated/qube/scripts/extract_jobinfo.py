"""
Collects bunch of info. Used by qshot.programs.qube.scripts.qube_set_memorylimit

For example: ::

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
from __future__ import print_function

from __future__ import division
import os, sys, time, imp
from qshot.qsix import long
from qshot.qsix import basestring
from qshot.qsix import raw_input


if __name__=='__main__':
	print('Running query...')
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

import qshot.programs.qube._qb as qb
import qshot.programs.qube.arnold_info as arninfo
import qshot.programs.qube.qube_jobinfo3 as qube_jobinfo3
import qshot.loggers as loggers
LOG = loggers.getLogger(__name__)

def main(jobs=None, print_=False, timing=True, tables=True):
	if not isinstance(jobs, (list,tuple)):
		jobs = [jobs]
	if jobs and all([isinstance(j, (int,long,basestring)) for j in jobs]):
		jobs = qb.jobinfo(id=jobs, agenda=True)
	LOG.debug('Getting info for %i Qube jobs: %s' % (len(jobs), str([j['id'] for j in jobs[:10]])))

	result = []
	for job in jobs:
		if print_:
			print('-'*70)
		if timing:
			timing = qube_jobinfo3.calculate_durations(job) # inplace

		info = arninfo.extract_arnold_info_from_agenda(job)
		if not info:
			continue

		if tables:
			tables = make_tables(info)
		#info.pop('job')
		info.update(tables)

		if print_:
			print(job['id'], job['name'])
			##print info['new_name']
			print(info['text'])
			print(info['more_text'])
		result.append(info)
	return result

def make_tables(info):
	from qshot.lib.prettytable import PrettyTable
	table = PrettyTable(['name','host','peak','time'])

	for h in ['name','host']:
		table.align[h] = 'l'
	for h in ['peak','cpu','time']:
		table.align[h] = 'r'

	for ag in info['agendas']:
		row = [ag['name'],ag['host'],int(ag['peak']),ag['timetotal_sec']//60]
		table.add_row(row)

	result = {}
	result['agendas_table'] = table
	result['host_table'] = calculate_host_average(info['job']['agenda'])

	result['text'] = """
Highest peak: {highest_peak}
Lowest peak:  {lowest_peak}
Average peak: {average_peak}

Highest cpu use: {highest_cpu_use}
Lowest cpu use:  {lowest_cpu_use}
Average cpu use: {average_cpu_use}""".format(**info)

	result['more_text'] = '{host_table}\n\n{agendas_table}'.format(**result)
	return result

def calculate_host_average(agendas, table=True):
	from qshot.lib.prettytable import PrettyTable
	hosts = {}
	for w in agendas:
		hosts.setdefault(w['host'], [])
		#if not w['timecumulative'] and w['timecomplete']:
		#	hosts[w['host']].append(w['timecomplete']-w['timecumulative'])
		#else:
		##if w['timetotal']:
		##	hosts[w['host']].append(w['timetotal'].seconds)
		##else:
		##	hosts[w['host']].append(0)
		hosts[w['host']].append(w['timetotal_sec'])

	host_averages = []
	for host, times in hosts.items():
		avg = reduce(lambda x, y: x + y, times) // len(times)
		host_averages.append([host, avg, len(times)])

	if table:
		table = PrettyTable(['host','frames','avg'])
		table.align['host'] = 'l'
		table.align['avg'] = 'r'
		table.align['frames'] = 'r'
		for host, average, frames in sorted(host_averages):
			table.add_row([host, frames, int(average//60)])
	return table



if __name__=='__main__':
	if len(sys.argv)>1:
		job, info = main(sys.argv[1:])[0]
		sys.stdout = original_sys_stdout

		print(info['name'])
		print(info['more_text'])
		print()
		print(info['text'])
		raw_input('')
	else:
		jobids = [j['id'] for j in qb.jobinfo(status=['pending']) if 'arnold' in j['name']]
		## ' '.join(map(str, jobids))
		result = main(jobids)
		for info in result:
			print(info['more_text'])
			print(info['text'])
			print()
##	else:
##		#running_cache = qdb.execute_query("SELECT id FROM job WHERE status=336 AND name LIKE '%arnold%'")
##		#ids = [x['id'] for x in running_cache]
##		#ids = [204472]
##		#main(ids)
##		run_whole_thing(None, 60)