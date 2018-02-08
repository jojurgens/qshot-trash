
import os,sys,time
import datetime
# ------------------------------------------------------------------------------
# set sys.path
if __name__=='__main__':
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------
import qshot.programs.qube.qube_db as qdb
import qb
from qshot.lib.prettytable import PrettyTable
import qshot.sql.helpers as sqh
from qshot import Path
QUBE_JOBFOLDER = r'\\qlib\Felles\IT\qman\logs\job\%s000\%s'

def extract_arnold_info_from_agenda(job, tables=True, in_place=True):
	"""Extracts data from a job's agenda. For example: ::

	  {'agendas_table': <qshot.lib.prettytable.PrettyTable object at 0x0545B290>,
	   'average_cpu_use': 90,
	   'average_peak': 14682,
	   'highest_cpu_use': 97,
	   'highest_peak': 15318,
	   'host_table': <qshot.lib.prettytable.PrettyTable object at 0x05664390>,
	   'id': 204489,
	   'lowest_cpu_use': 83,
	   'lowest_peak': 11722,
	   'more_text': '+------------+--------+-----+\n| host       | frames | avg |\n+---------- ...',
	   'name': 'kutoppen: q030.0_s007.0 - custom_fg v001 (arnold, borja) [15.3/15.3]',
	   'text': '\nHighest peak: 15318\nLowest peak:  11722\nAverage peak: 14682\n\nHighest cpu use: 97\nLowest cpu use:  83\nAverage cpu use: 90'}
	"""
	try:
		job['agenda']
	except:
		# cmdline jobs don't have an agenda - eg 'shutdown Google Cloud' 174499 cmdline
		return {}
	agendas = []
	for work in job['agenda']:
		if work['timetotal']:
			titstotal = work['timetotal'].seconds
		else:
			titstotal = 0
		work['titstotal'] = titstotal


		if not work['resultpackage'] or 'highlights' not in work['resultpackage']:
			work['summary'] = {'host': work['host'].capitalize(),
			                   'peak': 0, 'cpu': 0, 'timetotal_mins': 0,
			                   'timecumulative_mins': 0,}
			continue

		highlights = work['resultpackage']['highlights']
		if highlights:
			# Extract cpu and memory peak from log highlights for a single frame. Use 'Total Peak'
			# for memory if job has finished; otherwise just the highest number.
			# Note that we can only get max cpu once the frame is done
			peak, cpu = _parse_highlights(job, highlights)

			work['summary'] = {'host': work['host'].capitalize(),
			                   'peak': peak or 0,
			                   'cpu': cpu or 0}
			if work['timetotal']==0:
				work['summary']['timetotal_mins'] = 0
			else:
				work['summary']['timetotal_mins'] = work['timetotal'].seconds / 60

			if work['timecumulative']==0:
				work['summary']['timecumulative_mins'] = 0
			else:
				work['summary']['timecumulative_mins'] = work['timecumulative'] / 60

			agendas.append({'host': work['host'].capitalize(),#.replace('Rb','rb'),
			                'name': work['name'],
			                'id': work['id'],
			                'peak': peak or 0,
			                'titstotal': titstotal,
			                'timecumulative': work['timecumulative'],
			                'cpu': cpu or 0})
		else:
			work['summary'] = {'host': work['host'].capitalize(),
			                   'peak': 0, 'cpu': 0, 'timetotal_mins': 0,
			                   'timecumulative_mins': 0,}

			#if peak:
			#	peak.append(1)

			##for h in highlights:
			##	if 'MB ' in h:
			##		mb = h.split('MB ')[0].split(' ')[-1]
			##		memories.append(int(mb))
	#if not memories:
	#	# If this job is still running, try looking for % done messages
	#	# Maybe also if it's killed or failed
	#	# If it has completed, an no 'peak' highlight exists, assume that highlights are incomplete
	#	continue
	#memories.sort()
	peaks = sorted([x['peak'] for x in agendas if x['peak']])
	cpus  = sorted([x['cpu']  for x in agendas if x['cpu']])
	if not peaks:
		peaks = [-1]
	if not cpus:
		cpus = [-1]
	peaks = map(int, peaks)
	cpus = map(int, cpus)

	result = {
	    'id': job['id'],
	    'name': job['name'],
	    #'frames_total': len(job['agenda']),
	    #'frames_counted': counted,
	    'highest_peak': max(peaks),
	    'lowest_peak':  min(peaks),
	    'average_peak': sum(peaks)/len(peaks),#reduce(lambda x, y: x + y, peaks) / len(peaks),

	    'highest_cpu_use': max(cpus),
	    'lowest_cpu_use':  min(cpus),
	    'average_cpu_use': sum(cpus)/len(cpus),#reduce(lambda x, y: x + y, cpus) / len(cpus),
	    #'median': numpy.median(memory_per_frame),
	    #'frames': peaks
	}
	table = PrettyTable(['name','host','peak','cpu','time'])

	for h in ['name','host']:
		table.align[h] = 'l'
	for h in ['peak','cpu','time']:
		table.align[h] = 'r'

	for w in agendas:
		row = [w['name'],w['host'],int(w['peak']),int(w['cpu']),w['titstotal']/60]
		table.add_row(row)

	result['agendas_table'] = table
	result['host_table'] = calculate_host_average(job['agenda'])

	result['text'] = """
Highest peak: {highest_peak}
Lowest peak:  {lowest_peak}
Average peak: {average_peak}

Highest cpu use: {highest_cpu_use}
Lowest cpu use:  {lowest_cpu_use}
Average cpu use: {average_cpu_use}""".format(**result)

	if tables:
		result['more_text'] = '{host_table}\n\n{agendas_table}'.format(**result)

	return result


def _parse_highlights(job, highlights):
	peaks, cpu_uses = [],[]
	for line in highlights:
		# I'm sure i should use a regex for this. If only I knew how
		if 'total peak' in line and not 'INFO: scanning logs' in line:
			peak = line.split('total peak')[1].strip()
			peaks.append(float(peak))

		if '% machine utilization)' in line:
			use = line.split('(')[-1].strip().split('%')[0]
			use = float(use)
			if use>1:
				cpu_uses.append(float(use))

	if not peaks:
		# Extract highest number from general print statements
		# eg '00:14:35 15212MB | 75% done - 1680 rays/pixel'
		memuse = []
		for line in highlights:
			tokens = [x for x in line.split(' ') if x] # regex schmegex
			if (len(tokens) > 1
			    and tokens[1].endswith('MB')
			    and all([x.isdigit() for x in tokens[1][:-2]])):
				memuse.append(int(tokens[1][:-2]))
		peaks = [sorted(memuse)[-1]]

	if not cpu_uses:
		cpu_uses = [None]

	if len(peaks) > 1: # huh - did this ever happen?
		raise RuntimeError('TOO PEAKY: %s/%s' % (job['id'],job['name']))
	if len(cpu_uses) > 2:
		raise RuntimeError('TOO USEY: %s/%s' % (job['id'],job['name']))
	return peaks[0], cpu_uses[-1]


def calculate_host_average(agendas, table=True):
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
		hosts[w['host']].append(w['titstotal'])

	host_averages = []
	for host, times in hosts.items():
		avg = reduce(lambda x, y: x + y, times) / len(times)
		host_averages.append([host, avg, len(times)])

	if table:
		table = PrettyTable(['host','frames','avg'])
		table.align['host'] = 'l'
		table.align['avg'] = 'r'
		table.align['frames'] = 'r'
		for host, average, frames in sorted(host_averages):
			table.add_row([host, frames, int(average/60)])
	return table


def extract_from_arnold_logs(cached_jobs=None, ids=None, start_at=None, force_ids=False):
	"""
	Extract the *machine utilization* and *total peak* entries from Arnold logs.
	This is insanely slow and should not be useed except on job that are missing
	proper Job Highlights. """
	if cached_jobs:
		jobs = cached_jobs
	else:
		if force_ids:
			querystr = ("SELECT id, name, dirty, status, peak FROM renderjob"
			            " WHERE id IN (%s)") % ','.join(map(str, force_ids))
		else:
			querystr = ("SELECT id, name, dirty, status, peak FROM renderjob"
			            " WHERE name LIKE '%arnold%' "
			            " AND dirty=1 AND id>90000")
			# 3.0 beta 30: AND arnold_log=0
			if ids:
				querystr += " AND id IN (%s)" % ','.join(map(str, ids))

		jobs = sqh.execute(querystr)

	#print 'extract_from_arnold_logs - Found %i dirty jobs' % len(jobs)
	#for j in jobs:
	#	print 'arnold: status:{status}, peak:{peak}, job:{id}/{name}'.format(**j)

	for i, job in enumerate(jobs):
		tm = time.time()
		id = job['id'] = job.pop('id')

		jobfolder = Path(QUBE_JOBFOLDER % (str(job['id'])[:3], job['id']))
		if jobfolder.exists():
			logs = Path(jobfolder).files('*.out')
			if not logs:
				statement = ("UPDATE renderjob SET peak=-3, cpu_use=-3, arnold_log=-3, dirty=0"
				             " WHERE id={id} ").format(**job)
				sqh.execute(statement)
			peaks = []
			cpu_use = []

			for log in logs:
				_arnold_log_read(log, peaks, cpu_use)

			if not peaks and not cpu_use:
				if job['status'] in ('killed','failed'):
					job['peak'] = -2
					job['peaks_all'] = []
					job['cpu_use'] = -2
					job['cpu_use_all'] = []
				else:
					job
					continue

			if peaks:
				job['peak'] = int(max(peaks))
				job['peaks_all'] = peaks

			if cpu_use:
				job['cpu_use'] = int(max(cpu_use))
				job['cpu_use_all'] = cpu_use

			Path(jobfolder, 'qshot.pcl').write(job, pickle=True)
			statement = ("UPDATE renderjob SET peak={peak}, cpu_use={cpu_use}, arnold_log=1, dirty=0 WHERE id={id}".format(**job))
			print '\n%i of %i - %s sec' % (i+1, len(jobs), round(time.time()-tm, 3))
			print '   status:{status}, peak:{peak}, name:{name}'.format(**job)
			print '  ',jobfolder
			print '  ',statement
			sqh.execute(statement)

		elif job['dirty']:
			statement = "UPDATE renderjob SET dirty=0, arnold_log=-2 WHERE id={id}".format(**job)
			sqh.execute(statement)
		else:
			continue

	#print 'extract_from_arnold_logs - Updated %i jobs' % len(jobs)


def _arnold_log_read(log, peaks, cpu_use):
	for line in log.lines():
		# I'm sure i should use a regex for this. But I'm just
		# too stupid to know how to use regex.
		if 'total peak' in line and not 'INFO: scanning logs' in line:
			peak = line.split('total peak')[1].strip()
			peaks.append(int(float(peak)))
		if '% machine utilization)' in line:
			use = line.split('(')[-1].strip().split('%')[0]
			use = float(use)
			if use>1:
				cpu_use.append(float(use))


def main(jobs=None, print_=True, timing=True):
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

	def _getjobs(jobs): # Get jobs with Qube api
		if not isinstance(jobs, (list,tuple)):
			jobs = [jobs]
		if jobs and all([isinstance(j, (int,long,basestring))] for j in jobs):
			jobs = qb.jobinfo(id=jobs, fields=['agenda'])
		# this fails july 2017
		##elif not jobs:
		##	jobs = qdb.execute_query("SELECT id FROM job WHERE status=336 AND name LIKE '%arnold%' AND id=166589")
		##	jobs = qb.jobinfo(id=[x['id'] for x in running_cache], fields=['agenda'])
		return jobs

	import qshot.programs.qube.qube_jobinfo2 as qube_jobinfo2
	import qshot.programs.qube.qube_jobinfo3 as qube_jobinfo3
	jobs = _getjobs(jobs) # Get jobs with Qube api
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
		main(sys.argv[1:])
		raw_input('')
	else:
		running_cache = qdb.execute_query("SELECT id FROM job WHERE status=336 AND name LIKE '%arnold%'")
		ids = [x['id'] for x in running_cache]
		ids = [204472]
		main(ids)