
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

import _qb as qb
from qshot import Path
from qshot.lib.prettytable import PrettyTable
import qshot.sql.helpers as sqh
import qube_db as qdb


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
	    'job': job,
	    'agendas': agendas,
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

	from qshot.lib.prettytable import PrettyTable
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




