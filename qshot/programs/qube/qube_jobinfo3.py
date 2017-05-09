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
	# That makes no sense - we want values on jobs that have failed and never finsihed any frames as well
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


def save_agenda_csv(jobs, csvfile):
	if not jobs:
		updatedAfter = dt.datetime(2017, 4, 24, 0, 0, 0)
		ids = '165203 165373 165409 165455 165459 165463 165467 165471 165475 165479 165644 165715 165719 165737 165741 165745 165749 165753 165757 165761 165765 165769 165773 165777 165781 165785 165789 165793 165797 165990 166001 166005 166033 166094 166098 166102 166106 166110 166114 166118 166122 166126 166130 166134 166138 166142 166501 166505 166509 166513 166517 166521 166525 166529 166533 166537 166541 166545 166549 166553 166557 166561 166565 166569 166573 166577 166581 166585 166589 166593 166597 166633 166641 166645 166649 166673 166679 166702 166787 166791 166795 166799 166803 166807 166811 166815 166819 166823 166827 166831 166835 166839 166843 166847 166851 166855 166859 166863 166867 166871 166875 166879 166883 166887 166891 166895 166899 166903 166907 166911 166915 166919 166923 166927 166931 166935 166939 166956 166960 166990 167091 167095 167099 167103 167165 167169 167173 167177 167181 167185 167189 167193 167197 167201 167254 167363 167367 167371 167375 167379 167383 167387 167391 167395 167399 167403 167407 167411 167415 167419 167423 167427 167432 167436 167440 167444 167448 167452 167465 167469 167516 167520 167717 167721 167725 167729 167733 167737 167741 167745 167749 167753 167757 167761 167765 167769 167773 167777 167781 167785 167789 167793 167797 167801 167805 167809 167813 167817 167821 167825 167829 167833 167837 167841 167845 167849 167853 167857 167861 167865 167869 167941 167945 167949 167953 167957 167961 167965 168069 168220 168224 168228 168232 168236 168240 168244 168248 168252 168255 168360 168378 168384 168410 168502 168522 168552 168580 168636 168677 168680 168683 168686 168690 168716 168720 168724 168728 168779 168783 168787 168791 168807 168811 168815 168819 168823 168827 168831 168835 168839 168843 168847 168851 168855 168924 169384 169388 169392 169396 169400 169404 169408 169412 169416 169420 169424 169428 169432 169436 169444 169448 169452 169456 169460 169464 169468 169472 169476 169480 169484 169488 169492 169496 169500 169504 169508 169512 169551 169555 169559 169563 169567 169571 169639 169643 169647 169651 169731 169744 169749 169861 169862 169943 169952 169955 169958 169961 169964 169976 170087 170092 170128 170180 170184 170188 170279 170323 170327 170344 170399 170402 170405 170408 170415 170418 170421 170424 170427 170450 170466 170473 170477 170481 170485 170489 170493 170504 170509 170534 170561 170576 170627 170628 170811 170818 170866 171143 171147 171151 171159 171186 166746 166779 168452 168741 168874 168882 169802 169883 169946 169949 169970 169973 170626 170805 166042 166770 168045 168590 169816 169819 169849 169967 170177 170276 170536 170550 171183 168611 170539 166453 168375 168549 166773 169081 170112 170288 166761 166450 168372 168555 169131 165041 165397 168626 165560 170358 168217 169786 165038 168366 168036 169937 165551 169728 169805 170295 165423 165032 167474 166755 167471 169027 169900 169927 169783 165065 168567 165701 168209 168655 170456 171211 166749 168021 166495 165438 165909 168214 168658 168901 170387 164925 166671 168904 169789 169979 162719 167477 170207 164947 169078 170298 169180 169822 169830 170192 170318 165026 166447 166740 166752 167274 167489 168369 168796 168982 169123 169545 170292 168101 170075 170459 171202 165951 168623 168024 171251 163813 168277 168607 168614 169777 169903 170301 166758 167507 168534 169891 165017 165705 166292 166767 167136 168027 168039 168859 168561 168574 169617 167276 169626 171199 166743 168570 168042 168086 169985 170072 166731 169894 167501 170360 165062 166313 168537 168865 169774 165029 165056 165362 168506 168531 168620 170432 165074 165365 168198 168543 169158 169722 169759 164990 167486 168312 168483 170201 170902 166444 166737 168315 169780 164804 164928 165427 166318 168871 169906 170285 165020 168274 168540 169762 165047 166776 166782 167492 169888 170069 165068 165388 165433 165914 168363 169771 170028 165442 164934 164996 168495 169924 164993 168492 169912 167504 168617 164944 166289 164890 168921 163628 165035 165945 168511 170195 166952 167498 165023 165629 165651 165679 167139 167157 169768 165053 166498 169623 165632 166441 166734 165008 166764 167308 169201 165368 169248 165044 168519 167483 168868 165554 166429 169195 169661 169940 166432 166725 167467 164893 164922 164987 168479 170204 165077 165723 165011 166949 167495 165014 165050 168528 165083 164919 167154 170054 170198 169084 169183 169909 164938 166297 170116 169897 169725 167480 169765 165381 165005 165080 168585 168263 168268 168456 168664 169020 170081 165674 165735 165801 164931 166237 166240 169177 164999 168499 167458 165353 168976 170470 170078 168051 170447 168908 168192 168260 168705 166258 166435 166728 169198 166269 168862 164941 168089 169087 168211 168696 168699 166660 169632 165445 171220 169629 170525 162779 168271 168691 169024 163619 166438 171053 166426 168033 165996 169075 169813 165626 166663 169620 165639'
		ids = sorted(map(int, ids.split(' ')))

		# ids = [162779] ag  KUK timecumulative
		jobs = qb.jobinfo(id=ids, fields=['agenda'])
		jobs = get_jobs(jobs)
	rows = []
	columns = ('frame job.id job.name job.frame_avg job.status job.seq job.shot job.user'
               ' host host_rank host_rankgroup'
	           ' work_name work_id work_status cpu_max peak'
               ' week timestart timecomplete timetotal').split(' ')
	columns = ('frame job.name job.seq job.shot job.projectname job.user job.type'
               ' host host_rank peak timecomplete timetotal').split(' ')
	jobs = sorted(jobs, key=lambda x: x['id'])
	for job in jobs:
		for ag in job['agenda']:
			if not ag['timecomplete']:
				continue
			prj = {'elias': 'e',
			       'olsenbanden_2017': 'o',
			       'knerten4': 'k'}
			rows.append({
		        #'job.id':      job['id'],
		        'job.name':    job['name'],
		        'job.status':  job['status'],
		        #'job.frame_avg': job.get('_agenda_summary', {}).get('agenda_average_min'),
			    #'job.status':  job['status'],
		        'job.seq':     job['_seqname'],
		        'job.shot':    job['_shotname'],
		        'job.user':    job['user'],
			    'job.type':    job['_rendertype'],
			    'job.projectname': prj.get(job['_projectname'],job['_projectname']),

		        'host':        ag['host'],
		        'host_rank':   ag['hostinfo'].get('comprank'),
		        #'host_rank':ag['hostinfo'].get('comprank_group'),
		        #'host_memory': ag['hostinfo'].get('human_readable_memory'),
		        #'work_name':   ag['name'],
		        #'work_id':     ag['id'],
		        'frame':       '%i%i' % (job['id'],ag['id']),
		        #'work_status': ag['status'],
		        #'cpu_max':     ag.get('_arnold_cpu_max', 0),
		        #'peak':        int(ag.get('_arnold_peak', 0)),
		        'week':        ag['week'],
		        #'timestart':   ag['timestart'],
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

