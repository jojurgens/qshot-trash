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
		ids = '170241 171353 172152 172437 165409 172166 172209 168378 168384 170462 171529 172215 172416 170327 171341 168912 168933 169866 171338 172230 170561 172428 168552 171564 172233 172440 171454 168410 168437 170591 171350 171356 171329 171561 172651 171774 171644 171474 171335 171323 169802 172425 169973 170618 171976 172242 171347 171647 171938 172172 172179 172264 172221 168924 170576 171451 168874 169976 171344 169057 172212 168590 170177 169961 170555 170573 170585 171471 172227 172218 170276 169072 168452 169816 169819 170539 169964 171656 168549 169955 170536 168611 169054 171381 170609 168375 169728 170606 171098 171378 169081 169943 171068 169970 169946 168555 169131 168626 169958 169952 169949 172388 168217 169967 170288 168859 171389 169617 171887 169937 170982 168570 169051 170318 168372 169883 172385 153081 171320 169158 172364 171199 169979 171065 164919 168908 172033 172039 172043 172047 172051 172055 172059 172063 172067 172071 172075 172079 172083 172087 172091 172095 172099 172103 172107 172111 172115 172119 172122 172133 172141 172175 172184 172193 172354 172374 172396 172400 172459 172463 172467 172471 172475 172479 172491 172495 172503 172507 172511 172515 172519 172523 172531 172536 172538 172572 172580 172594 172598 172609 172625 172629 168522 168580 168779 168783 168787 168791 168807 168811 168815 168819 168823 168827 168831 168835 168839 168843 168847 168851 168855 169384 169388 169392 169396 169400 169404 169408 169412 169416 169420 169424 169428 169432 169436 169444 169448 169452 169456 169460 169464 169468 169472 169476 169480 169484 169488 169492 169496 169500 169504 169508 169512 169551 169555 169559 169563 169567 169571 169639 169643 169647 169651 169731 169744 169749 169861 169862 170087 170092 170128 170180 170184 170188 170279 170323 170399 170402 170405 170408 170415 170418 170421 170424 170427 170450 170466 170473 170477 170481 170485 170489 170493 170504 170509 170534 170627 170628 170811 170818 170866 170947 170951 170955 170959 171143 171147 171151 171159 171175 171179 171186 171190 171230 171235 171369 171395 171399 171407 171422 171426 171442 171493 171506 171535 171555 171571 171576 171590 171594 171598 171602 171606 171610 171614 171618 171662 171666 171670 171674 171678 171719 171792 171809 171856 171945 171949 171953 171957 171961 171965 171984 171988 171992 172000 172004 172012 172016 172021 172025 172029 172289 168882 170626 170805 169849 170550 171183 172564 172570 172583 170358 169786 170295 169027 169900 169927 169783 168567 170456 171211 170335 168658 168901 170387 162719 168904 169789 170207 169078 170298 169180 169822 169830 167274 168369 168796 168982 169123 169545 170292 171308 171507 168101 170075 170459 171202 168623 171314 171251 171521 163813 168607 168614 169777 169903 172584 170301 172348 172642 168534 169891 171499 168561 171486 171691 169626 168086 169985 170072 171752 169894 168537 168865 169774 170341 168506 168531 168620 170432 171515 168198 168543 169722 169759 171502 168483 170201 170902 169780 171305 168871 169906 170285 171512 168540 169762 169888 168363 169771 170028 170192 169924 171518 169912 171688 168617 171755 168921 168366 168511 170195 171884 170112 171685 169768 169623 171332 171489 171302 169201 169248 168519 168868 169195 169661 169940 170985 171056 171290 171059 171293 168479 170204 172639 165723 171466 168528 170054 170198 169084 169183 169909 170116 169897 169725 169765 170997 170338 164442 168585 169048 170360 169020 170081 170344 172636 169177 171447 168499 168976 170470 170069 170078 170447 171311 172189 168192 171062 169198 168862 169805 170994 170991 171317 168089 166660 169632 169629 170525 171220 171759 169024 170988 171299 171053 171287 169075 169087 169813 166663 169620 172147 172544'
		ids = sorted(set(map(int, ids.split(' '))))
		jobs = qb.jobinfo(id=ids, fields=['agenda'])
		jobs = get_jobs(jobs)

	rows = []
	columns = ('frame job.id job.name job.status shortname'
		       ' job.seq job.shot job.user job.type job.frame_avg'
		       ' host host_rank host_rankgroup'
		       ' status cpu peak'
		       ' week started completed elapsed cpu_mins').split(' ')
	# work.name work.id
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
			    'shortname':     job['name'].replace('elias: ','')\
			                                .split('(arn')[0]\
			                                .replace('whitewater','whwtr'),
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
				#'work.name':     wrk['name'],
				#'work.id':       wrk['id'],
				'frame':         '%i:%s' % (job['id'],wrk['name']),
				'status':     wrk['status'],
				'cpu':        wrk['summary']['cpu'],
				'peak':       wrk['summary']['peak'],
				'week':       wrk['week'],
				'started':    wrk['timestart'],
				'completed':  wrk['timecomplete'],

				# fix timecumulative_min on incomplete agendas!
				'elapsed':   wrk['summary']['timetotal_mins'],
				'cpu_mins':  wrk['summary']['timecumulative_mins']
			})

	with open(csvfile, 'w') as csvfile:
		writer = csv.DictWriter(csvfile, columns)
		writer.writeheader()
		for row in rows:
			write_data = dict((x,row[x]) for x in columns)
			writer.writerow(write_data)

if __name__=='__main__':
	agendas = save_agenda_csv(None, r'N:\elias\.config\agendas.csv')

