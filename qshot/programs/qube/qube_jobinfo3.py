from __future__ import division
import time, sys, os
import datetime as dt
import csv
TM = time.time()
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------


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
		##print rtype, job['name']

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
			if host:
				entry.update({
					'hostinfo':         host,
					'state':            'running', # host is specified by running agenda, so of course it is running
					'host_comprank':    host['comprank'],
					'comprank_group':   host['comprank_group'],
					'host_gpuprank':    host['gpurank'],
					'host_owner':       host['primary_owner_name'],
					'host_description': host['qbdescription'],
					'host_ram':         host['human_readable_memory'],})
			else:
				for k in ('hostinfo','host_comprank','comprank_group',
                          'host_gpuprank','host_owner','host_description','host_ram'):
					entry[k] = ''
				entry['state'] = 'running'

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



def save_agenda_csv(jobs, filepaths, updated_after=None, ids=None):
	IDS = False
	if not jobs:
		updated_after = dt.datetime(2017, 5, 15, 0, 0, 0)
		if IDS:
			ids = '173958 173911 173618 173907 169937 169943 173041 172425 173963 169961 170177 169054 172416 169955 172422 172209 172166 172169 172378 173715 170318 169063 172437 170360 172212 172413 172152 168390 172434 173666 171389 171392 173174 169072 169964 174236 169967 172206 173966 169946 173645 173691 173886 173929 171474 169057 169976 173531 173612 173697 173883 173942 174444 173044 173653 174457 173707 172361 173594 173700 173891 174436 170288 172431 170192 169970 171969 173019 174182 168387 168437 168381 169949 172419 172440 171454 172829 173609 173704 174128 174440 173487 172868 173467 170912 172428 170926 173663 171471 172633 172871 173181 173660 173932 169060 168375 169973 174158 168372 171451 173860 169958 173217 169952 171381 172172 172218 173470 174170 174191 174088 172874 173476 173657 171378 171478 174176 174149 174152 174155 174131 174212 174233 173925 174185 174143 171481 174115 174179 174221 170579 168396 170573 174081 173022 174197 174206 173163 174200 174203 170603 168404 168401 170552 171656 171641 173269 170555 174137 170570 172227 172889 170539 170591 173083 173276 173283 173380 174489 168378 168590 169066 169819 170276 170536 170558 170576 170585 170600 170963 171564 172215 172249 172252 172823 172892 173025 173106 173308 173383 173414 173417 173553 173919 173960 174078 174084 174091 174094 174107 174126 174395 174485 168452 168466 169802 169866 170597 170618 171644 172179 172221 172224 172230 172233 172236 172239 172242 172261 172264 172267 172270 172358 172832 172835 172852 172855 172877 172883 172886 172901 172959 172983 173028 173053 173068 173072 173086 173090 173098 173102 173116 173120 173177 173229 173238 173302 173305 173311 173315 173377 173386 173389 173392 173399 173402 173405 173411 173420 173432 173440 173444 173459 173463 173483 173494 173498 173502 173506 173510 173514 173518 173522 173526 173543 173550 173571 173575 173586 173621 173625 173629 173633 173637 173641 173683 173694 173702 173720 173725 173730 173736 173741 173745 173749 173753 173757 173761 173769 173773 173777 173781 173785 173789 173793 173797 173801 173805 173809 173813 173817 173821 173825 173856 173935 173936 174097 174101 174109 174113 174209 174218 174239 174241 174250 174254 174258 174262 174289 174296 174300 174315 174329 174341 174345 174349 174353 174356 174359 174368 174374 174377 174392 174414 174428 174467 174471 174475 174479 174482 174496 168384 168407 168410 168440 168443 168460 168912 168918 168924 168933 170327 170561 170564 170567 170588 170606 170612 170642'
			ids = sorted(set(map(int, ids.split(' '))))
			jobs = qb.jobinfo(id=ids, fields=['agenda'])
		else:
			jobs = qb.query.jobinfo(updatedAfter=updated_after, fields=['agenda'])
		jobs = get_jobs(jobs)

	rows = []
	columns = ('frame job.id job.name job.status job job.projectname'
		       ' job.seq job.shot job.type job.frame_avg'
		       ' host host_group'
		       ' status cpu peak'
		       ' completed date time elapsed elapsed_hrs cpu_mins').split(' ')
	# work.name work.id
	jobs = sorted(jobs, key=lambda x: x['id'])
	for job in jobs:

		for wrk in job['agenda']:
			if 'arnold' not in job['name']:
				continue
			if not wrk['summary']['timetotal_mins']:
				continue

			prj = {'elias': 'elias',
				   'olsenbanden_2017': 'olsen',
				   'knerten4': 'k'}

			# Skip a few jobs we know have the wrong elapsed value in stupid Qube
			# Goddamn piece of shit Qube fuck you
			if (job['id'] in (171389,169060,171389,173013,173013,173028,169973) and wrk['summary']['timetotal_mins']>500):
				continue
			# correct: 169069 168466 168570 168401 168466 168570
			if not wrk['timecomplete']:
				wrk['timecomplete']
			if (wrk['timecomplete'] and wrk['timecomplete'] < updated_after)\
			   or not wrk['timecomplete'] and wrk['timestart'] < updated_after:
				wrk
				continue

			rows.append({
				'job.id':        job['id'],
				'job.name':      job['name'],
			    'job':           '%s/%i' % (job['name'].replace('elias: ','')\
			                                           .split('(arn')[0]\
			                                           .replace('whitewater','whwtr'), job['id']),
				'job.status':    job['status'],
				'job.frame_avg': int(job.get('_agenda_summary', {}).get('agenda_average_min', 0)),
				'job.status':    job['status'],
				'job.seq':       job['_seqname'],
				'job.shot':      job['_shotname'],
				#'job.user':      job['user'],
				'job.type':      job['_rendertype'],
				'job.projectname': prj.get(job['_projectname'],job['_projectname']) or 'kardemomme',

				'host':          wrk['host'] or 'nada',
				'host_rank':     wrk['hostinfo'].get('comprank', 0),
				#'host_rankgroup':   int(wrk['hostinfo'].get('comprank_group', 0)),
				#'host_memory':  wrk['hostinfo'].get('human_readable_memory'),
				#'work.name':     wrk['name'],
				#'work.id':       wrk['id'],
				'frame':        '%i:%s' % (job['id'],wrk['name']),
				'status':       wrk['status'],
				'cpu':          wrk['summary']['cpu'],
				'peak':         wrk['summary']['peak'],
				#'week':         wrk['week'],
				#'started':      wrk['timestart'],
				'completed':    wrk['timecomplete'],

				# fix timecumulative_min on incomplete agendas!
				'elapsed':   wrk['summary']['timetotal_mins'],
				'elapsed_hrs': round(wrk['summary']['timetotal_mins'] / 60, 1),
				'cpu_mins':  wrk['summary']['timecumulative_mins']
			})
			if wrk['timecomplete']:
				#rows[-1]['date'] = wrk['timecomplete'].strftime('%b %d, %a')
				rows[-1]['date'] = wrk['timecomplete'].strftime('%m-%d, %a')
				rows[-1]['time'] = wrk['timecomplete'].strftime('%d - %H:%M:%S')
			else:
				rows[-1]['date'] = None
				rows[-1]['time'] = None

			try:
				rank = int(rows[-1]['host_rank'])
			except:
				rank = 0
			if rank==144:
				rows[-1]['host_group'] = '1 - Rank 144'
			elif rank==110:
				rows[-1]['host_group'] = '2 - Rank 110'
			elif rank in (55,60,64):
				rows[-1]['host_group'] = '3 - Rank 60'
			elif rank in ('0',0) or wrk['host'].startswith('Az') or wrk['host'].startswith('batch'):
				rows[-1]['host_group'] = '4 - CLOUD'
			elif rank in (27,29,30,32,36,38,42):
				rows[-1]['host_group'] = '5 - Rank 30'
			elif rank in (1,2,13):
				rows[-1]['host_group'] = '6 - Crap'
			else:
				rows[-1]['host_group'] = '7 - Whatever'


	for csvfile in filepaths:
		with open(csvfile, 'w') as csvfile:
			writer = csv.DictWriter(csvfile, columns)
			writer.writeheader()
			for row in rows:
				write_data = dict((x,row[x]) for x in columns)
				writer.writerow(write_data)
	return rows

if __name__=='__main__':
	tm = time.time()
	agendas = save_agenda_csv(None, [r'C:\qvisten_pipeline\qshot-stable-3\qshot\apps\pivot\static\flexmonster\agendas.csv',
	                                 Path(r'\\qfile01\feature\elias\.config\qube_agendas\agendas.csv').append_date(now=True)])
	print 'Saved %i agendas in %s sec' % (len(agendas),round(time.time()-tm, 3))
