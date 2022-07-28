from __future__ import absolute_import

from __future__ import division
from warnings import warn
import os,sys,time
import datetime as dt
from qshot import Path
import qshot.sql.helpers as sqh

from . import _qb as qb
from . import qube_db as qdb
from qshot.qsix import long
from qshot.qsix import map2

def extract_arnold_info_from_agenda(job, tables=True, in_place=True):
	"""Extracts data from a job's agenda. For example: ::

	  {'average_cpu_use': 90,
	   'average_peak': 14682,
	   'highest_cpu_use': 97,
	   'highest_peak': 15318,
	   'id': 204489,
	   'lowest_cpu_use': 83,
	   'lowest_peak': 11722,
	   'name': 'kutoppen: q030.0_s007.0 - custom_fg v001 (arnold, borja) [15.3/15.3]',
	"""
	if isinstance(job, (int,long)) or 'id' not in job:
		raise TypeError('job')
	if 'agenda' not in job:
		# cmdline jobs don't have an agenda - eg 'shutdown Google Cloud' 174499 cmdline
		# FixMe; raise here if job has correct prototype
		return {}

	agendas = []
	for work in job['agenda']:
		if work.get('timetotal'):
			timetotal_sec = work['timetotal'].seconds
		else:
			timetotal_sec = 0
		work['timetotal_sec'] = timetotal_sec

		if not work['resultpackage'] or 'highlights' not in work['resultpackage']:
			work['summary'] = {'host': work['host'].capitalize(),
			                   'peak': 0, 'cpu': 0, 'timetotal_mins': 0,
			                   'timecumulative_mins': 0,}
			continue

		highlights = work['resultpackage']['highlights']
		if highlights:
			# Extract cpu and memory peak from log highlights for a single frame.
			# Use 'Total Peak' for memory if job has finished; otherwise just
			# the highest number.
			# Note that we can only get max cpu once the frame is done
			peak, cpu = _parse_highlights(job, highlights)

			work['summary'] = {'host': work['host'].capitalize(),
			                   'peak': peak or 0,
			                   'cpu': cpu or 0}
			if work['timetotal_sec']==0:
				work['summary']['timetotal_mins'] = 0
			else:
				work['summary']['timetotal_mins'] = work['timetotal_sec'] // 60

			if work['timecumulative']==0:
				work['summary']['timecumulative_mins'] = 0
			else:
				work['summary']['timecumulative_mins'] = work['timecumulative'] // 60

			agendas.append({'host': work['host'].capitalize(),#.replace('Rb','rb'),
			                'name': work['name'],
			                'id': work['id'],
			                'peak': peak or 0,
			                'timetotal_sec': timetotal_sec,
			                'timecumulative': work['timecumulative'],
			                'cpu': cpu or 0})
		else:
			work['summary'] = {'host': work['host'].capitalize(),
			                   'peak': 0, 'cpu': 0, 'timetotal_mins': 0,
			                   'timecumulative_mins': 0,}

	peaks = sorted([x['peak'] for x in agendas if x['peak']])
	cpus  = sorted([x['cpu']  for x in agendas if x['cpu']])
	if not peaks:
		peaks = [-1]
	if not cpus:
		cpus = [-1]
	peaks = map2(int, peaks)
	cpus = map2(int, cpus)

	result = {
	    'id': job['id'],
	    'name': job['name'],
	    'job': job,
	    'agendas': agendas,
	    'highest_peak': max(peaks),
	    'lowest_peak':  min(peaks),
	    'average_peak': sum(peaks)//len(peaks),##reduce(lambda x, y: x + y, peaks) / len(peaks),
	    'highest_cpu_use': max(cpus),
	    'lowest_cpu_use':  min(cpus),
	    'average_cpu_use': sum(cpus)//len(cpus),##reduce(lambda x, y: x + y, cpus) / len(cpus)
	}
	return result


def _parse_highlights(job, highlights):
	peaks, cpu_uses, init_times = [],[], []
	for line in highlights:
		if not line:
			continue
		# I'm sure I should use a regex for this. If only I knew how
		if 'total peak' in line and not 'INFO: scanning logs' in line:
			peak = line.split('total peak')[1].strip()
			if peak:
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
			if not line:
				continue
			tokens = [x for x in line.split(' ') if x] # regex schmegex
			if (len(tokens) > 1
			    and tokens[1].endswith('MB')
			    and all([x.isdigit() for x in tokens[1][:-2]])):
				memuse.append(int(tokens[1][:-2]))
		if not memuse:
			return None, None
		peaks = [sorted(memuse)[-1]]

	if not cpu_uses:
		cpu_uses = [None]

	if len(peaks) > 1: # huh - did this ever happen?
		# yes> 138922/storeblink_look (arnold, borja),  140118, 140552, 141218, 142134, 142709 176499 176499
		warn('TOO PEAKY: %s/%s' % (job['id'],job['name']))
	if len(cpu_uses) > 2:
		warn('TOO USEY: %s/%s' % (job['id'],job['name'])) # 168930 176499 180617 181137
	return peaks[0],  cpu_uses[-1]