from __future__ import division
import time, sys
import datetime as dt
import csv
TM = time.time()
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
import qb.query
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

import qshot.entities.computer.page.computer_load as computer_load
HOSTS = computer_load.load(qube_only=True)
HOSTS = dict((x['code'].lower(),x) for x in HOSTS)

def get_agenda(jobid):
	jobs = qb.jobinfo(id=jobid, fields=['agenda'])
	calculate_durations(jobs[0])
	return jobs[0]['agenda']

def get_jobs(jobs=None, agenda=True, status=''):
	tm = time.time()
	fields = ['agenda'] if agenda else []

	tm = time.time()
	if not jobs:
		if status:
			jobs = qb.jobinfo(status=status, fields=fields)
		elif all([isinstance(j, (int,long)) for j in jobs]):
			jobs = qb.jobinfo(id=jobs, fields=fields)
		print 'found %i jobs in %s sec' % (len(jobs), round(time.time()-tm, 1))

	tm = time.time()
	for job in jobs:
		tm = time.time()
		convert_timestamps('job', job, in_place=True)
	#print 'convert_timestamps: %s sec' % (round(time.time()-tm, 1))

	tm = time.time()
	for job in jobs:
		tm = time.time()
		if 'agenda' in job:
			add_hostinfo(HOSTS, job['agenda'], in_place=True)
	#print 'add_hostinfo: %s sec' % (round(time.time()-tm, 1))

	tm = time.time()
	for job in jobs:
		job['_agenda_summary'] = calculate_durations(job)
		arninf.extract_arnold_info_from_agenda(job, tables=False)
		if job['timecomplete']:
			job['week'] = job['timecomplete'].isocalendar()[1]
	#print 'calculate_durations: %s sec' % (round(time.time()-tm, 1))

	tm = time.time()
	for job in jobs:
		job['_agenda_summary'] = calculate_durations(job)
		arninf.extract_arnold_info_from_agenda(job, tables=False)
		if job['timecomplete']:
			job['week'] = job['timecomplete'].isocalendar()[1]
	#print 'extract_arnold_info: %s sec' % (round(time.time()-tm, 1))

	tm = time.time()
	for job in jobs:
		for ag in job['agenda']:
			ag['host'] = ag['host'].capitalize() or ''

		#if 'arnold' in job['name']:
		#	arnie = arninf.extract_arnold_info_from_agenda(job, tables=False)
		#	job['_arnold'] = arnie
		#else:
		#	job['arnold'] = None
		projectname, shotname, step, rtype = \
			qbresolve.entities_from_jobname(job['name'], error_level='warn')

		if 'main' in job['name'] and rtype=='arnold':
			rtype = 'main'
		else:
			rtype = 'extra'
		if job['todotally']['complete']==1 \
		   and job['todotally']['pending']==0 and job['todotally']['blocked']==0:
			rtype = 'still'
		print rtype, job['name']

		job['_qshot_data'] = projectname, shotname, step, rtype
		job['_projectname'] = projectname
		job['_seqname'] = shotname.split('_')[0]
		job['_shotname'] = shotname
		job['_step'] = step
		job['_rendertype'] = rtype
	print 'piss pang: %s sec' % (round(time.time()-tm, 1))
	return jobs

#deprecated def __calculateAvgFrameDurationValue(job):
# deprecated def _qb_joblist_calcTimeElapsed(job, data):

def calculate_durations(job):
	# Use either Tasks or Subjobs if no tasks
	if job['todo'] > 0:   # Use Tasks
		#itemField = 'agenda'
		tally_key = 'todotally'
	else: # Use Subjobs: No agenda items, so must just have subjobs
		itemField = 'subjobs'
		tally_key = 'cpustally' # 'REBOOT RWS04' -
		#raise NotImplementedError('agenda/subjobs klaboohm')
		return
	for ag in job['agenda']:
		ag['job'] = job
		convert_timestamps('agenda', ag, in_place=True)

	agenda_data = {
		#'agendas': [x for x in job['agenda'] if x['timecumulative'] > 0],
		'cumulative': 0,
		'count': 0,
		'workers_cumulative': {},
		'worker_average': {}
	}

	# Currently only doing this on jobs with completed frames
	# That makes no sense - we want values on jobs that have failed and never
	# finished any frames as well
	if job[tally_key]['complete'] > 0: # any frames completed - but why the frame
		# eh? - 3992i8c
		if not ag['timecomplete'] and not ag['timestart']:
			if ag['timecumulative']:
				ag
		for ag in job['agenda']:
			if ag['status'] == 'complete':
				##if (ag['timecomplete'] - ag['timestart']) !=  ag['timecumulative']:
				##	raise Exception('wat da fook')
				agenda_data['cumulative'] += ag['timecumulative']
				ag['timecumulative_min'] = ag['timecumulative'] / 60
				##elapsedSeconds_avg += elapsedSeconds
				##print '{name}: {host} {mins}'\
				##      .format(name=ag['name'], host=ag['host'].rjust(15),
				##              mins = int(ag['timecumulative_min']))

				agenda_data['workers_cumulative'].setdefault(ag['host'], [0, 0])
				agenda_data['workers_cumulative'][ag['host']][0] += ag['timecumulative']
				agenda_data['workers_cumulative'][ag['host']][1] += 1
			else:
				ag['timecumulative_min'] = 0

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
		# but havent tested it, so have no proof for that
		# what DO i know

		# eh? - 3992i8c
		if not ag['timecomplete'] and not ag['timestart']:
			if ag['timecumulative']:
				ag
		timings = {}
		for k in ['agenda_average',
				  'agenda_average_hrs',
				  'agenda_average_min',
				  'agenda_average_sec',
				  'agenda_cumulative',
				  'agenda_cumulative_hrs',
				  'agenda_cumulative_min',
				  'agenda_cumulative_sec',
				  'agenda_worker_average']:
			timings[k] = 0
		for ag in job['agenda']:
			ag['timecumulative_min'] = 0

	return timings


def convert_timestamps(typ, entry, in_place=False):
	"""
	Converts Qube timestamps to datetime. Also calculates total CPU time.
	Why in heavens name should that be done in this function? Thats just stupid.
	"""
	if typ=='agenda':
		JOBNAME = entry['status'], entry['job']['name']# debug
	else:
		JOBNAME = entry['status'], entry['name']# debug

	timings = {}
	if in_place:
		timings = entry
	timings['timestamps'] = {}
	for k in ('timesubmit','timestart','timecomplete','lastupdate'):
		if k in entry and isinstance(entry[k],(int,long)):
			timings['timestamps'][k] = entry[k]
			if entry[k] != 946702800:
				timings[k] = dt.datetime.fromtimestamp(entry[k])
			else:
				timings[k] = None

	if entry['status'] in ('failed', 'killed', 'badlogin'):
		if timings['timecomplete']:
			timings['timetotal'] = timings['timecomplete'] - timings['timestart']
		else:
			timings['timetotal'] = 0
	elif timings['timecomplete']:
		timings['timetotal'] = timings['timecomplete'] - timings['timestart']
	elif timings['timestart'] and entry['status'] == 'running':
		timings['timetotal'] = dt.datetime.now() - timings['timestart']
	else:
		if entry['status'] not in ('pending','blocked'):
			entry
		timings['timetotal'] = 0

	# eh? - 3992i8c
##	if not entry['timecomplete'] and not entry['timestart']:
##		if entry['timecumulative']:
##			pass
##			# Maybe a Qube bug - found a frame with timecumulative but no start/end:
##			# ag  KUK timecumulative 162779 180 64.35
##			##if typ == 'agenda':
##			##	print 'ag  KUK timecumulative',entry['job']['id'], entry['id'], entry['timecumulative']/60
##			##else:
##			##	print 'job KUK timecumulative',entry['id'], entry['timecumulative']/60

	if timings['timecomplete']:
		timings['week'] = timings['timecomplete'].isocalendar()[1]
	elif entry['status'] in ('killed','failed'):
		if typ == 'agenda':
			if entry['timestart']:
				timings['week'] = timings['timestart'].isocalendar()[1]
			elif entry['job']['timestart']:
				timings['week'] = entry['job']['timestart'].isocalendar()[1]
			else:
				timings['week'] = entry['job']['timesubmit'].isocalendar()[1]
		else:
			if entry['timestart']:
				timings['week'] = entry['timestart'].isocalendar()[1]
			else:
				timings['week'] = entry['timesubmit'].isocalendar()[1]
	elif entry['status'] in ('pending','blocked','running'):
		timings['week'] = dt.datetime.now().isocalendar()[1]
	else:
		timings['week'] = -1
	return timings


def get_hosts_agendas(hostinfo=True, all_hosts=True):
	tm = time.time()
	jobs = get_jobs(status='running')
	running = get_running_agendas(jobs)

	# Get complete list of Qube hosts - combining data from Qube and a whole
	# lot of data registered about each host in Qshot through Spiceworks
	import qshot.entities.computer.page.computer_load as computer_load
	hosts = computer_load.load(qube_only=True)
	hosts = dict((x['code'].lower(),x) for x in hosts)

	# Combine job and agenda data
	result = []
	for work in running:
		job = work['job']
		if 'arnold' in job['name']:
			job # breakpoint
		tally = work['job']['todotally']
		entry = {'work':              work,
				 'host':              work['host'],
				 'job_name':          job['name'],
				 'job_id':            job['id'],
				 'job_user':          job['user'],
				 'job_priority':      job['priority'],
				 'project':           job['_projectname'],
				 'seq':               job['_seqname'],
				 'shot':              job['_shotname'],
				 'step':              job['_step'],
				 'type':              job['_rendertype'],
				 'work_name':         work['name'],
				 'work_id':           work['id'],
				 'work_timestart':    work['timestart'],
				 'work_timetotal':    work['timetotal'],
				 'job_timesubmit':    job['timestart'],
				 'job_timestart':     job['timestart'],
				 'job_timetotal':     job['timetotal'],
				 'job_tally_running': tally['running'],
				 'job_tally_completed':tally['complete'],
				 'job_tally_pending': tally['pending'],
				 'job_tally_failed':  tally['failed'],}
		result.append(entry)

	# Add host entries to all running work
	if add_hostinfo:
		add_hostinfo(hosts, result)
		for entry in result:
			host = entry['hostinfo']
			entry.update({
				'hostinfo':         host,
				'state':            'running', # host is specified by running agenda, so of course it is running
				'host_comprank':    host['comprank'],
				'comprank_group':   host['comprank_group'],
				'host_gpuprank':    host['gpurank'],
				'host_owner':       host['primary_owner_name'],
				'host_description': host['qbdescription'],
				'host_ram':         host['human_readable_memory'],})
		#else:
		#	entry.update({
		#        'state': 'pisspunk',
		#	    'host_comprank':'', 'host_owner':'','host_gpuprank': '','host_ram': ''})

	for i, x in enumerate(result):
		x.update({'id': str(i),
				  ' ': '',
				  'entity/type': '%s: %s (%s)' % (x['project'],x['shot'],x['type']),
				  'created_at': None,
				  'entity_type': 'Qube',
				  'code': '%s/%s' % (x['job_name'], x['work_name'])})

	# Add hosts that are NOT running
	#HOSTS2 = computer_load.load(qube_only=True)
	running_hosts = dict((x['host'].lower(),x) for x in result)
	for puter in hosts.values():
		if puter['code'].lower() not in running_hosts and puter['qbhost']:
			host = puter['qbhost']
			piss = {' ': '',
					'code': 'zzz-%s' % puter['code'],
					'created_at': None,
					'entity/type': '',
					'entity_type': 'Qube',
					'host': puter['code'],
					#'state': host['state'],

					'hostinfo': host,
					#'host_comprank': host.get('comprank', host.get('properties',{}).get('comprank')),
					#'comprank_group': host['comprank_group'],
					#'host_gpuprank': puter.get('comprank', host.get('properties',{}).get('comprank')),

					'host_comprank': puter['comprank'],
					#'comprank_group': puter['comprank_group'],
					'host_gpuprank': puter['gpurank'],

					'host_owner': puter['primary_owner_name'],
					'host_description': puter['qbdescription'],
					'host_ram': puter['human_readable_memory'],

					'id': '666',
					'job_id': '',
					'job_name': '',
					'job_priority': '',
					'job_tally_completed': '',
					'job_tally_failed': '',
					'job_tally_pending': '',
					'job_tally_running': '',
					'job_timestart': '',
					'job_timesubmit': '',
					'job_timetotal': '',
					'job_user': '',
					'project': '',
					'seq': '',
					'shot': '',
					'step': '',
					'type': 'NO RENDER',
					'work_id': '',
					'work_name': '',
					'work_timestart': '',
					'work_timetotal': '',}

			if host['state']=='active':
				piss['state'] = 'idle'
			else:
				piss['state'] = host['state']
			result.append(piss)

	return result

def add_hostinfo(hosts, agendas, in_place=True): # jadda jadda - this does stuff that only reader should do
	for ag in agendas:
		host = HOSTS.get(ag['host'].lower())
		if host:
			if host['comprank']:
				host['comprank_group'] = '%03d' % int(host['comprank'])
			else:
				host['comprank_group'] = ''
		else:
			host = {}
		if in_place:
			ag['hostinfo'] = host
		else:
			host
##if __name__=='__main__':
##	fuckdolly = read()
##	fuckdolly
##	print 'TOTAL FUCK', time.time()-TM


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

def filter_jobs_by_agenda(agendas):
	"""skdjskdj"""

def save_agenda_csv(jobs, csvfile):
	if not jobs:
		updatedAfter = dt.datetime(2017, 4, 24, 0, 0, 0)
		ids = '166663 169620 169813 169075 169087 171053 171287 170988 171299 171065 169629 166660 169632 170991 171317 170994 168862 169198 171062 168192 171311 170078 170069 168976 170470 168499 169177 170081 168585 169048 164442 170360 170338 170997 169765 170982 169725 169897 170116 169805 169084 169183 169909 164919 170054 170198 169979 165723 169937 170204 171059 171293 169195 169661 169940 170985 171056 171290 168868 168519 169248 169201 171302 171489 169623 171332 169768 170112 168366 170195 168921 170318 168617 169912 170344 169924 171518 170192 168363 169771 170028 169888 171320 168540 169762 168871 169906 170285 171512 169780 171305 170201 170902 168543 169158 169722 169759 171502 168620 171515 168537 168865 169774 170341 169894 169985 170072 168570 169626 168561 169617 171486 168859 168534 169891 170301 168607 168614 169777 169903 171251 171521 163813 168623 171314 170075 167274 168369 170292 171308 171507 169180 169822 169830 169078 170298 170207 162719 168904 169789 171389 170335 168567 169783 169027 169900 169927 170295 169728 168372 170288 169786 168217 170358 169943 169967 169051 168626 168555 169131 169949 171068 169946 169970 171098 169081 169952 169958 171378 168375 168549 169054 169955 171656 168611 170539 169816 169819 169849 169961 169964 170177 170276 170536 170550 168452 168874 168882 169802 169883 169973 169976 170626 170805'
		ids = sorted(set(map(int, ids.split(' '))))
		jobs = qb.jobinfo(id=ids, fields=['agenda'])
		jobs = get_jobs(jobs)

	rows = []
	columns = ('frame job.id job.name job.status'
		       ' job.seq job.shot job.user job.type job.frame_avg'
		       ' host host_rank host_rankgroup'
		       ' work.name work.id work.status work.cpu_max work.peak'
		       ' week work.start work.completed work.elapsed work.cpu_mins').split(' ')

	jobs = sorted(jobs, key=lambda x: x['id'])
	for job in jobs:

		for wrk in job['agenda']:
			if not wrk['timecomplete']:
				continue
			prj = {'elias': 'e',
				   'olsenbanden_2017': 'o',
				   'knerten4': 'k'}
			rows.append({
				'job.id':        job['id'],
				'job.name':      job['name'],
				'job.status':    job['status'],
				'job.frame_avg': job.get('_agenda_summary', {}).get('agenda_average_min'),
				'job.status':    job['status'],
				'job.seq':       job['_seqname'],
				'job.shot':      job['_shotname'],
				'job.user':      job['user'],
				'job.type':      job['_rendertype'],
				#'job.projectname': prj.get(job['_projectname'],job['_projectname']),

				'host':          wrk['host'] or 'nada',
				'host_rank':     wrk['hostinfo'].get('comprank', 0),
				'host_rankgroup':   int(wrk['hostinfo'].get('comprank_group', 0)),
				#'host_memory':  wrk['hostinfo'].get('human_readable_memory'),
				'work.name':     wrk['name'],
				'work.id':       wrk['id'],
				'frame':         '%i:%s' % (job['id'],wrk['name']),
				'work.status':   wrk['status'],
				'work.cpu_max':  wrk['summary']['cpu'],
				'work.peak':     wrk['summary']['peak'],
				'week':          wrk['week'],
				'work.start':    wrk['timestart'],
				'work.completed':wrk['timecomplete'],

				# fix timecumulative_min on incomplete agendas!
				'work.elapsed':   wrk['summary']['timetotal_mins'],
				'work.cpu_mins':  wrk['summary']['timecumulative_mins']
			})

	with open(csvfile, 'w') as csvfile:
		writer = csv.DictWriter(csvfile, columns)
		writer.writeheader()
		for row in rows:
			write_data = dict((x,row[x]) for x in columns)
			writer.writerow(write_data)

if __name__=='__main__':
	agendas = save_agenda_csv(None, r'N:\elias\.config\agendas.csv')

