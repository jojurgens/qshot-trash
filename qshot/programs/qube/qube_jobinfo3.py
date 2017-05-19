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



def save_agenda_csv(jobs, csvfile, updated_after=None, ids=None):
	if not jobs:
		updatedAfter = dt.datetime(2017, 4, 17, 0, 0, 0)
		#ids = '172147 172544 166663 171053 171287 170988 171299 173041 171220 171759 172425 170991 171317 169805 170994 171062 169054 172416 172189 172956 172686 171311 172422 170069 172636 172976 171447 170344 170318 170360 172413 169048 169937 164442 170338 169979 170997 172434 172364 172639 172979 173174 171466 171059 171293 170985 171056 171290 172437 171302 171489 171887 171332 172388 170112 171685 168366 171884 173044 171755 172385 171688 172651 169051 171518 172431 170192 168363 169970 171320 171512 171305 172419 171502 173032 171515 170341 172440 171893 172721 171752 169057 172428 171486 171691 172348 172642 173181 171499 172584 168372 169072 171251 171521 171942 171314 171308 171507 172410 170335 173038 170288 169943 171378 169967 169949 169946 169952 169955 169958 168387 169964 173163 171381 173217 172564 172570 172583 168381 169961 168390 168396 168375 170177 171739 169973 171656 169976 172172 172212 168401 172218 172227 172289 172829 172868 168452 169060 170618 171344 171471 172033 172039 172043 172047 172051 172055 172059 172063 172067 172071 172075 172079 172083 172087 172091 172095 172099 172103 172107 172111 172115 172119 172122 172133 172141 172152 172166 172175 172179 172184 172193 172206 172209 172215 172221 172230 172233 172242 172252 172261 172264 172354 172361 172374 172396 172400 172459 172463 172467 172471 172475 172479 172491 172495 172503 172507 172511 172515 172519 172523 172531 172536 172538 172572 172576 172580 172594 172598 172609 172625 172629 172717 172724 172728 172732 172736 172744 172752 172756 172768 172772 172776 172780 172784 172796 172805 172823 172852 172855 172858 172877 172886 172904 172908 172912 172916 172920 172924 172928 172932 172944 172948 172952 173019 173056 173061 173062 173063 173064 173065 173066 173076 173094 168378 168384 168410 168437 168443 168912 168924 168933 169866 170327 170555 170561 170573 170576 170585 170591 170597 170606 170612 170947 170951 170955 170959 171175 171179 171186 171190 171230 171235 171323 171329 171335 171338 171341 171347 171350 171353 171356 171369 171395 171399 171407 171422 171426 171442 171451 171454 171474 171493 171506 171535 171555 171564 171571 171576 171590 171594 171598 171602 171606 171610 171614 171618 171644 171647 171662 171666 171670 171674 171678 171719 171774 171792 171809 171856 171945 171949 171953 171957 171961 171965 171984 171988 171992 172000 172004 172012 172016 172021 172025 172029'
		#ids = sorted(set(map(int, ids.split(' '))))
		#jobs = qb.jobinfo(id=ids, fields=['agenda'])
		jobs = qb.query.jobinfo(updatedAfter=updated_after, fields=['agenda'])
		jobs = get_jobs(jobs)

	rows = []
	columns = ('frame job.id job.name job.status job job.projectname'
		       ' job.seq job.shot job.user job.type job.frame_avg'
		       ' host host_rank host_rankgroup'
		       ' status cpu peak avg/frame total_time'
		       ' week started completed elapsed cpu_mins').split(' ')
	# work.name work.id
	jobs = sorted(jobs, key=lambda x: x['id'])
	for job in jobs:

		for wrk in job['agenda']:
			if not wrk['timecomplete']:
				continue
			prj = {'elias': 'elias',
				   'olsenbanden_2017': 'olsen',
				   'knerten4': 'k'}
			rows.append({
				'job.id':        job['id'],
				'job.name':      job['name'],
			    'job':           job['name'].replace('elias: ','')\
			                                .split('(arn')[0]\
			                                .replace('whitewater','whwtr'),
				'job.status':    job['status'],
				'job.frame_avg': job.get('_agenda_summary', {}).get('agenda_average_min'),
				'job.status':    job['status'],
				'job.seq':       job['_seqname'],
				'job.shot':      job['_shotname'],
				'job.user':      job['user'],
				'job.type':      job['_rendertype'],
				'job.projectname': prj.get(job['_projectname'],job['_projectname']) or 'kardemomme',

				'host':          wrk['host'] or 'nada',
				'host_rank':     wrk['hostinfo'].get('comprank', 0),
				'host_rankgroup':   int(wrk['hostinfo'].get('comprank_group', 0)),
				#'host_memory':  wrk['hostinfo'].get('human_readable_memory'),
				#'work.name':     wrk['name'],
				#'work.id':       wrk['id'],
				'frame':        '%i:%s' % (job['id'],wrk['name']),
				'status':       wrk['status'],
				'cpu':          wrk['summary']['cpu'],
				'peak':         wrk['summary']['peak'],
				'week':         wrk['week'],
				'started':      wrk['timestart'],
				'completed':    wrk['timecomplete'],

				# fix timecumulative_min on incomplete agendas!
				'elapsed':   wrk['summary']['timetotal_mins'],
				'avg/frame': wrk['summary']['timetotal_mins'],
				'total_time':wrk['summary']['timetotal_mins'],
				'cpu_mins':  wrk['summary']['timecumulative_mins']
			})
			if rows[-1]['host_rank']=='0144':
				rows[-1]['host_rank'] = '2 Big Beasts (rank 144)'
			if rows[-1]['host_rank']=='0110':
				rows[-1]['host_rank'] = '3 Best Render Machines (rank 110)'
			if rows[-1]['host_rank'] in ('0055','0060','0064'):
				rows[-1]['host_rank'] = '4 Medium Render Machines (rank 60)'
			if rows[-1]['host_rank'] in ('0027','0029','0030','0032','0036','0038','0042'):
				rows[-1]['host_rank'] = '5 Low End Machines (rank 30)'
			if rows[-1]['host_rank'] in ('0001','0013'):
				rows[-1]['host_rank'] = '6 Crap Machines'
			if rows[-1]['host_rank'] in ('0',0):
				rows[-1]['host_rank'] = '1 Cloud'

	with open(csvfile, 'w') as csvfile:
		writer = csv.DictWriter(csvfile, columns)
		writer.writeheader()
		for row in rows:
			write_data = dict((x,row[x]) for x in columns)
			writer.writerow(write_data)

if __name__=='__main__':
	agendas = save_agenda_csv(None, r'N:\elias\.config\agendas.csv')

