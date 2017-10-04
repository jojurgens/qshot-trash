from __future__ import division
import time, sys
import datetime as dt
import csv
import datetime as dt
"""
frame_pid = 151013
frame_id = 1
jobs = qb.jobinfo(id=frame_pid, fields=['agenda'])
agenda = [x for x in jobs[0]['agenda'] if x['id']==frame_id][0]
started, completed = agenda['timestart'], agenda['timecomplete']
if started != 0:
	started = dt.datetime.fromtimestamp(started)
if completed != 0:
	completed = dt.datetime.fromtimestamp(completed)
print jobs[0]['name'], agenda['host'], str(started), str(completed)
"""

try:
	import qb
except:
	sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
	import qb
import qshot.programs.qube.arnold_info as arninf
import qshot.programs.qube.resolve as qbresolve
##import qb
##import datetime as dt
##jobs = qb.jobinfo(filters={'name':'[qvisten] elias: cache q067.0_anim.ma'})
##for job in jobs:
##    print job['name'],job['status'], dt.datetime.fromtimestamp(job['timesubmit'])

from qshot import Path, sdict

SUBJOBS = False
AGENDA = True
PICKLE_COMPLETE_AGENDA_DATA = False
PICKLE_COMPLETE_SUBJOB_DATA = False

CACHEDIR = r's:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_4\qube_db\cache'


def get_jobs(jobs=None, agenda=True, status=''):
	tm = time.time()
	fields = ['agenda'] if agenda else []

	tm = time.time()
	if status:
		jobs = qb.jobinfo(status=status, fields=fields)
	elif all([isinstance(j, (int,long)) for j in jobs]):
		jobs = qb.jobinfo(id=jobs, fields=fields)
	print 'found %i jobs in %s sec' % (len(jobs), round(time.time()-tm, 1))

	tm = time.time()
	for job in jobs:
		tm = time.time()
		convert_timestamps(job, in_place=True)
	print 'convert_timestamps: %s sec' % (round(time.time()-tm, 1))

	tm = time.time()
	for job in jobs:
		job['_agenda_summary'] = calculate_durations(job)
		if job['timecomplete']:
			job['week'] = job['timecomplete'].isocalendar()[1]
	print 'calculate_durations: %s sec' % (round(time.time()-tm, 1))

	tm = time.time()
	for job in jobs:
		for ag in job['agenda']:
			ag['host'] = ag['host'].capitalize() or ''

		#if 'arnold' in job['name']:
		#	arnie = arninf.extract_arnold_info_from_agenda(job, tables=False)
		#	job['_arnold'] = arnie
		#else:
		#	job['arnold'] = None

		projectname, shotname, step, rtype = qbresolve.entities_from_jobname(job['name'])
		job['_qshot_data'] = projectname, shotname, step, rtype
		job['_projectname'] = projectname
		job['_seqname'] = shotname.split('_')[0]
		job['_shotname'] = shotname.split('_')[0]
		job['_step'] = step
		job['_rendertype'] = rtype
	print 'piss pang: %s sec' % (round(time.time()-tm, 1))
	return jobs

def get_running_agendas(jobs=None):
	tm = time.time()
	if not jobs:
		jobs = get_jobs(status='running')
	agendas = []
	for job in jobs:
		for ag in job['agenda']:
			if ag['status'] == 'running':
				agendas.append(ag)
	print 'get_running_agendas: %i agendas in %s sec' % (len(agendas), round(time.time()-tm, 1))
	return agendas


#deprecated def __calculateAvgFrameDurationValue(job):
# deprecated def _qb_joblist_calcTimeElapsed(job, data):

def calculate_durations(job):
	# Use either Tasks or Subjobs if no tasks
	if job['todo'] > 0:   # Use Tasks
		#itemField = 'agenda'
		tally_key = 'todotally'
	else: # Use Subjobs: No agenda items, so must just have subjobs
		itemField = 'subjobs'
		tally_key = 'cpustally'
		raise NotImplementedError('agenda/subjobs klaboohm')

	for ag in job['agenda']:
		ag['job'] = job
		convert_timestamps(ag, in_place=True)

	agenda_data = {
	    'agendas': [x for x in job['agenda'] if x['timecumulative'] > 0],
	    'cumulative': 0,
	    'count': 0,
	    'workers_cumulative': {},
	    'worker_average': {}
	}

	if job[tally_key]['complete'] > 0:
		for x in job['agenda']:
			if x['status'] != 'complete':
				#print x['name'], dt.timedelta(seconds = x['timecumulative'])
				##if (x['timecomplete'] - x['timestart']) !=  x['timecumulative']:
				##	raise Exception('cockative')
				agenda_data['cumulative'] += x['timecumulative']
				x['timecumulative_min'] = x['timecumulative'] / 60
				##elapsedSeconds_avg += elapsedSeconds
				##print '{name}: {host} {mins}'\
				##      .format(name=x['name'], host=x['host'].rjust(15),
				##              mins = int(x['timecumulative_min']))

				agenda_data['workers_cumulative'].setdefault(x['host'], [0, 0])
				#agenda_data['worker_average'].setdefault(x['host'], [0, 0])
				agenda_data['workers_cumulative'][x['host']][0] += x['timecumulative']
				agenda_data['workers_cumulative'][x['host']][1] += 1
			else:
				continue


		# ----------------------------------------------------------------------
		# WORKER AVERAGES
		for host, (seconds, agenda_count) in agenda_data['workers_cumulative'].items():
			agenda_data['worker_average'][dt.timedelta(seconds = (seconds / agenda_count))] = host

		timings = {}
		timings['agenda_worker_average'] = []
		for t in sorted(agenda_data['worker_average'].keys()):
			timings['agenda_worker_average'].append((agenda_data['worker_average'][t], t))

		# ----------------------------------------------------------------------

		#timings['agenda_data_cumulative'] = agenda_data['cumulative']
		#timings['subjob_cumulative'] = subjob_cumulative
		for prefix, seconds in [['agenda_cumulative', agenda_data['cumulative']]]:
			timings[prefix] = dt.timedelta(seconds=seconds)
			timings[prefix+'_sec'] = seconds
			timings[prefix+'_min'] = round(seconds / 60, 2)
			timings[prefix+'_hrs'] = round((seconds / 60) / 60, 2)


		agenda_data['average'] = int(agenda_data['cumulative'] / job[tally_key]['complete'])

		for prefix, seconds in [['agenda_average', agenda_data['average']]]:
			timings[prefix] = dt.timedelta(seconds=seconds)
			timings[prefix+'_sec'] = seconds
			timings[prefix+'_min'] = round(seconds / 60, 2)
			timings[prefix+'_hrs'] = round((seconds / 60) / 60, 2)

	else:
		# eh, I dont think this works at all with incomplete jobs
		timings = {}
		for k in ['agenda_average',
		          'agenda_average_hrs',
		          'agenda_average_min',
		          'agenda_average_sec',
		          'agenda_cumulative',
		          'agenda_cumulative_hrs',
		          'agenda_cumulative_min',
		          'agenda_cumulative_sec',
		          'agenda_worker_average',

		          'subjob_average',
		          'subjob_average_hrs',
		          'subjob_average_min',
		          'subjob_average_sec',
		          'subjob_cumulative',
		          'subjob_cumulative_hrs',
		          'subjob_cumulative_min',
		          'subjob_cumulative_sec',
		          'subjob_data_worker_average',
		          ]:
			timings[k] = 0

	return timings



def convert_timestamps(job, in_place=False):
	'''Converts Qube timestamps to datetime. Also calculates total CPU time'''
	#print 'convert_timestamps', job['id'], job['name']
	timings = {}
	if in_place:
		timings = job
	timings['timestamps'] = {}
	for k in ('timesubmit','timestart','timecomplete','lastupdate'):
		if k in job and isinstance(job[k],(int,long)):
			timings['timestamps'][k] = job[k]
			if job[k] != 946702800:
				timings[k] = dt.datetime.fromtimestamp(job[k])
			else:
				timings[k] = None

	if job['status'] in ('complete', 'failed', 'killed', 'badlogin'):
		timings['timetotal'] = timings['timecomplete'] - timings['timestart']
	elif timings['timestart']:
		timings['timetotal'] = dt.datetime.now() - timings['timestart']
	else:
		timings['timetotal'] = 0
	return timings


def read():
	jobs = get_jobs(status='running')
	running = get_running_agendas(jobs)
	print 'Git crap in', time.time()-tm

	result = []
	for work in running:
		job = work['job']
		tally = work['job']['todotally']
		entry = {'host':         work['host'],
		         'job_name':     job['name'],
		         'job_id':       job['id'],
		         'job_user':     job['id'],
		         'job_priority': job['id'],
		         'project':   job['_project'],
		         'seq':       job['_seqname'],
		         'shot':      job['_shotname'],
		         'step':      job['_step'],
		         'type':      job['_rendertype'],
		         'work_name': work['name'],
		         'work_id':   work['id'],
		         'work_timestart':      work['timestart'],
		         'work_timetotal':      work['timetotal'],
		         'job_timesubmit':      job['timestart'],
		         'job_timestart':       job['timestart'],
		         'job_timetotal':       job['timetotal'],
		         'job_tally_running':   tally['running'],
		         'job_tally_completed': tally['complete'],
		         'job_tally_pending':   tally['pending'],
		         'job_tally_failed':    tally['failed'],}
		result.append(entry)


if __name__=='__main__':
	tm = time.time()





