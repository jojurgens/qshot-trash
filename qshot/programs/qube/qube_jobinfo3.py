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
	# That makes no sense - we want values on jobs that have failed and never finsihed any frames as well
	if job[tally_key]['complete'] > 0: # any frames completed - but why the fuck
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


def save_agenda_csv(jobs, csvfile):
	if not jobs:
		updatedAfter = dt.datetime(2017, 4, 24, 0, 0, 0)
		ids = '163283 163286 163289 163292 163295 163298 163301 163304 163307 163330 163333 163336 163449 163452 163455 163458 163461 163464 163504 163507 163510 163523 163531 163538 163540 163579 163589 163603 163624 163634 163653 163663 163666 163669 163672 163675 163679 163682 163685 163688 163722 163739 163761 163767 163770 163773 163776 163789 163804 163807 163810 163816 163819 163822 163825 163828 163831 163834 163837 163840 163843 163846 163856 163860 163864 163868 163872 163876 163880 163884 163890 163893 163896 163899 163902 163905 163908 163911 163914 163917 163920 163923 163926 163929 163932 163935 163938 163941 163944 163947 163950 163953 163956 163959 163962 163965 163968 163971 163974 163977 163980 163986 163990 163994 163998 164002 164006 164010 164014 164018 164089 164091 164095 164110 164114 164118 164131 164134 164141 164148 164151 164154 164160 164170 164188 164191 164194 164197 164202 164205 164208 164212 164216 164220 164224 164228 164232 164235 164238 164244 164247 164250 164253 164256 164259 164262 164265 164268 164272 164276 164280 164284 164288 164292 164296 164300 164304 164308 164312 164316 164320 164324 164328 164332 164336 164340 164344 164348 164352 164356 164360 164364 164368 164372 164376 164380 164384 164388 164392 164396 164400 164404 164408 164412 164416 164420 164424 164427 164430 164433 164436 164439 164442 164445 164473 164476 164479 164482 164486 164489 164492 164495 164498 164501 164504 164507 164510 164513 164517 164527 164604 164654 164660 164762 164765 164768 164781 164804 164890 164893 164919 164922 164925 164928 164931 164934 164938 164941 164944 164947 164987 164990 164993 164996 164999 165005 165008 165011 165014 165017 165020 165023 165026 165029 165032 165035 165038 165041 165044 165047 165053 165056 165062 165065 165139 165143 165147 165151 165155 165159 165163 165167 165171 165175 165179 165183 165187 165191 165195 165199 165203 165239 165243 165247 165259 165263 165267 165271 165275 165279 165283 165287 165296 165300 165304 165308 165312 165316 165353 165362 165365 165368 165373 165388 165397 165423 165433 165438 165442 165445 165455 165459 165463 165467 165471 165475 165479 165551 165554 165560 165629 165632 165639 165644 165651 165674 165701 165705 165715 165719 165735 165737 165741 165745 165749 165753 165757 165761 165765 165769 165773 165777 165781 165785 165789 165793 165797 165801 165825 165909 165914 165945 165948 165951 165969 165977 165981 165990 165996 166001 166005 166012 166033 166042 166051 166054 166066 166069 166094 166098 166102 166106 166110 166114 166118 166122 166126 166130 166134 166138 166142 166237 166240 166258 166269 166289 166292 166297 166313 166318 166426 166429 166432 166435 166438 166441 166444 166447 166450 166453 166495 166498 166501 166505 166509 166513 166517 166521 166525 166529 166533 166537 166541 166545 166549 166553 166557 166561 166565 166569 166573 166577 166581 166585 166589 166593 166597 166633 166637 166641 166645 166649 166671 166673 166679 166683 166702 166725 166728 166787 166791 166795 166799 166803 166807 166811 166815 166819 166823 166827 166831 166835 166839 166843 166847 166851 166855 166859 166863 166867 166871 166875 166879 166883 166887 166891 166895 166899 166903 166907 166911 166915 166919 166923 166927 166931 166935 166939 166946 166949 166952 166956 166960 166964'
		ids = '165050 165068 165080 166728 166731 166734 166749 166767 167136 167154 167157 156957 165388 164931 165056 165053 165427 165065 165071 166746 165639 167057 165626 166725 167091 167095 167099 167103 167139'
		ids = ids.split(' ')
		# ids = [162779] ag  KUK timecumulative
		jobs = qb.jobinfo(id=ids, fields=['agenda'])
		jobs = get_jobs(jobs)
	rows = []
	columns = ('fuck job.id job.name job.frame_avg job.status job.seq job.shot job.user'
               ' host host_rank host_rankgroup'
	           ' work_name work_id work_status cpu_max peak'
               ' week timestart timecomplete timetotal').split(' ')
	for job in jobs:
		for ag in job['agenda']:
			if not ag['timecomplete']:
				continue
			rows.append({
		        'job.id':      job['id'],
		        'job.name':    job['name'],
		        'job.status':  job['status'],
		        'job.frame_avg': job.get('_agenda_summary', {}).get('agenda_average_min'),
			    'job.status':  job['status'],
		        'job.seq':     job['_seqname'],
		        'job.shot':    job['_shotname'],
		        'job.user':    job['user'],
		        'host':        ag['host'],
		        'host_rank':   ag['hostinfo'].get('comprank'),
		        'host_rankgroup':ag['hostinfo'].get('comprank_group'),
		        #'host_memory': ag['hostinfo'].get('human_readable_memory'),
		        'work_name':   ag['name'],
		        'work_id':     ag['id'],
		        'fuck':        '%i-%i' % (job['id'],ag['id']),
		        'work_status': ag['status'],
		        'cpu_max':     ag['_arnold_cpu_max'],
		        'peak':        ag['_arnold_peak'],
		        'week':        ag['week'],
		        'timestart':   ag['timestart'],
		        'timecomplete':ag['timecomplete'] or 0,
			    # fix timecumulative_min on incoplete agendas!
		        'timetotal':   ag.get('timecumulative_min', 0)})

	with open(csvfile, 'w') as csvfile:
		writer = csv.DictWriter(csvfile, columns)
		writer.writeheader()
		for row in rows:
			write_data = dict((x,row[x]) for x in columns)
			writer.writerow(write_data)

if __name__=='__main__':
	agendas = save_agenda_csv(None, r'N:\elias\.config\agendas.csv')

