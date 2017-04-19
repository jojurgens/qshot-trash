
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



def extract_arnold_info(job):
	agendas = []
	for work in job['agenda']:
		peaks = []
		cpu_max = []
		if not work['resultpackage']:
			continue
		highlights = work['resultpackage']['highlights']
		if highlights:
			peak, cpu = _parse_highlights(job, highlights)
			agendas.append({'host': work['host'].capitalize().replace('Rb','rb'),
			                'name': work['name'],
			                'id': work['id'],
			                'peak': peak,
			                'timecumulative': work['timecumulative'],
			                'cpu': cpu})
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
        'average_peak': reduce(lambda x, y: x + y, peaks) / len(peaks),

        'highest_cpu_use': max(cpus),
        'lowest_cpu_use':  min(cpus),
        'average_cpu_use': reduce(lambda x, y: x + y, cpus) / len(cpus),
        #'median': numpy.median(memory_per_frame),
        #'frames': peaks
    }
	table = PrettyTable(['name','host','peak','cpu','time'])

	for h in ['name','host']:
		table.align[h] = 'l'
	for h in ['peak','cpu','time']:
		table.align[h] = 'r'

	_calculate_host_average(agendas)

	for w in agendas:
		row = [w['name'],w['host'],int(w['peak']),int(w['cpu']),w['timecumulative']/60]
		table.add_row(row)
	text = """
Highest peak: {highest_peak}
Lowest peak:  {highest_peak}
Average peak: {average_peak}

Highest cpu use: {highest_cpu_use}
Lowest cpu use:  {lowest_cpu_use}
Average cpu use: {average_cpu_use}

Agendas:
[TABLE]
--------------------------------------------------------------------------------
""".replace('[TABLE]',str(table)).format(**result)
	print text

	return result


def _parse_highlights(job, highlights):
	peaks, cpu_uses = [],[]
	for line in highlights:
		# I'm sure i should use a regex for this. But I'm just
		# too stupid to know how to use regex.
		if 'total peak' in line and not 'INFO: scanning logs' in line:
			peak = line.split('total peak')[1].strip()
			peaks.append(float(peak))

		if '% machine utilization)' in line:
			use = line.split('(')[-1].strip().split('%')[0]
			use = float(use)
			if use>1:
				cpu_uses.append(float(use))

	if not peaks:
		peaks = [None]
	if not cpu_uses:
		cpu_uses = [None]

	if len(peaks) > 1:
		print 'TOO PEASKY: %s/%s' % (job['id'],job['name'])
	if len(cpu_uses) > 2:
		print 'TOO USEY: %s/%s' % (job['id'],job['name'])
	return peaks[0], cpu_uses[-1]

def _calculate_host_average(agendas, table=True):
	hosts = {}
	for w in agendas:
		hosts.setdefault(w['host'], [])
		hosts[w['host']].append(w['timecumulative'])

	host_averages = []
	for host, times in hosts.items():
		avg = reduce(lambda x, y: x + y, times) / len(times)
		host_averages.append([host, avg, len(times)])

	if table:
		table = PrettyTable(['host','count','avg'])
		table.align['host'] = 'l'
		table.align['avg'] = 'r'
		table.align['count'] = 'r'
		for host, average, count in sorted(host_averages):
			table.add_row([host, count, int(average/60)])




ids = map(int, '165433 165423 165397 164999 164996 164993 164990 164987'.split(' '))
jobs = qb.jobinfo(id=ids, fields=['agenda'])

for j in jobs:
	info = extract_arnold_info(j)
