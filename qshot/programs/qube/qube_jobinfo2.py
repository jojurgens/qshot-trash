from __future__ import division
import os, time, sys, imp
import datetime as dt
import csv
import datetime as dt
TM = time.time()
# ------------------------------------------------------------------------------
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


##def get_jobs(jobs=None, agenda=True, status=''):
##	tm = time.time()
##	fields = ['agenda'] if agenda else []
##
##	tm = time.time()
##	if not jobs:
##		if status:
##			jobs = qb.jobinfo(status=status, fields=fields)
##		elif all([isinstance(j, (int,long)) for j in jobs]):
##			jobs = qb.jobinfo(id=jobs, fields=fields)
##		print 'found %i jobs in %s sec' % (len(jobs), round(time.time()-tm, 1))
##
##	tm = time.time()
##	for job in jobs:
##		tm = time.time()
##		convert_timestamps(job, in_place=True)
##	print 'convert_timestamps: %s sec' % (round(time.time()-tm, 1))
##
##	tm = time.time()
##	for job in jobs:
##		tm = time.time()
##		if 'agenda' in job:
##			add_hostinfo(job['agenda'], in_place=True)
##	print 'add_hostinfo: %s sec' % (round(time.time()-tm, 1))
##
##	tm = time.time()
##	for job in jobs:
##		job['_agenda_summary'] = calculate_durations(job)
##		arninf.extract_arnold_info_from_agenda(job, tables=False)
##		if job['timecomplete']:
##			job['week'] = job['timecomplete'].isocalendar()[1]
##	print 'calculate_durations: %s sec' % (round(time.time()-tm, 1))
##
##	tm = time.time()
##	for job in jobs:
##		job['_agenda_summary'] = calculate_durations(job)
##		arninf.extract_arnold_info_from_agenda(job, tables=False)
##		if job['timecomplete']:
##			job['week'] = job['timecomplete'].isocalendar()[1]
##	print 'extract_arnold_info: %s sec' % (round(time.time()-tm, 1))
##
##	tm = time.time()
##	for job in jobs:
##		for ag in job['agenda']:
##			ag['host'] = ag['host'].capitalize() or ''
##
##		#if 'arnold' in job['name']:
##		#	arnie = arninf.extract_arnold_info_from_agenda(job, tables=False)
##		#	job['_arnold'] = arnie
##		#else:
##		#	job['arnold'] = None
##
##		projectname, shotname, step, rtype = \
##		    qbresolve.entities_from_jobname(job['name'], error_level='warn')
##		job['_qshot_data'] = projectname, shotname, step, rtype
##		job['_projectname'] = projectname
##		job['_seqname'] = shotname.split('_')[0]
##		job['_shotname'] = shotname
##		job['_step'] = step
##		job['_rendertype'] = rtype
##	print 'piss pang: %s sec' % (round(time.time()-tm, 1))
##	return jobs
##
##def get_running_agendas(jobs=None):
##	tm = time.time()
##	if not jobs:
##		jobs = get_jobs(status='running')
##	agendas = []
##	for job in jobs:
##		for ag in job['agenda']:
##			if ag['status'] == 'running':
##				agendas.append(ag)
##	print 'get_running_agendas: %i agendas in %s sec' % (len(agendas), round(time.time()-tm, 1))
##	return agendas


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
		raise NotImplementedError('agenda/subjobs klaboohm')
		return
	for ag in job['agenda']:
		ag['job'] = job
		convert_timestamps(ag, in_place=True)

	agenda_data = {
	    #'agendas': [x for x in job['agenda'] if x['timecumulative'] > 0],
	    'cumulative': 0,
	    'count': 0,
	    'workers_cumulative': {},
	    'worker_average': {}
	}

	if job[tally_key]['complete'] > 0:
		for ag in job['agenda']:
			if ag['status'] != 'complete':
				#print ag['name'], dt.timedelta(seconds = ag['timecumulative'])
				##if (ag['timecomplete'] - ag['timestart']) !=  ag['timecumulative']:
				##	raise Exception('wat da fook')
				agenda_data['cumulative'] += ag['timecumulative']
				ag['timecumulative_min'] = ag['timecumulative'] / 60
				##elapsedSeconds_avg += elapsedSeconds
				##print '{name}: {host} {mins}'\
				##      .format(name=ag['name'], host=ag['host'].rjust(15),
				##              mins = int(ag['timecumulative_min']))

				agenda_data['workers_cumulative'].setdefault(ag['host'], [0, 0])
				#agenda_data['worker_average'].setdefault(ag['host'], [0, 0])
				agenda_data['workers_cumulative'][ag['host']][0] += ag['timecumulative']
				agenda_data['workers_cumulative'][ag['host']][1] += 1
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
				  'agenda_worker_average']:
			timings[k] = 0
		for wrk in job['agenda']:
			wrk['timecumulative_min'] = 0

	return timings



def convert_timestamps(job, in_place=False):
	"""
	Converts Qube timestamps to datetime. Also calculates total CPU time.
	Why in heavens name should that be done in this function? Thats just stupid.
	"""
	#print 'convert_timestamps', job['id'], job['name']
	JOBNAME = job['status'], job['name']# debug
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

	if job['status'] in ('failed', 'killed', 'badlogin'):
		if timings['timecomplete']:
			timings['timetotal'] = timings['timecomplete'] - timings['timestart']
		else:
			timings['timetotal'] = 0
	elif timings['timecomplete']:
		timings['timetotal'] = timings['timecomplete'] - timings['timestart']
	elif timings['timestart'] and job['status'] == 'running':
		timings['timetotal'] = dt.datetime.now() - timings['timestart']
	else:
		if job['status'] not in ('pending','blocked'):
			job
		timings['timetotal'] = 0
	return timings


##def read(hostinfo=True):
##	tm = time.time()
##	jobs = get_jobs(status='running')
##	running = get_running_agendas(jobs)
##	print 'Git crap in', time.time()-tm
##
##	result = []
##	for work in running:
##		job = work['job']
##		if 'arnold' in job['name']:
##			job # breakpoint
##		tally = work['job']['todotally']
##		entry = {'host':              work['host'],
##		         'job_name':          job['name'],
##		         'job_id':            job['id'],
##		         'job_user':          job['user'],
##		         'job_priority':      job['priority'],
##		         'project':           job['_projectname'],
##		         'seq':               job['_seqname'],
##		         'shot':              job['_shotname'],
##		         'step':              job['_step'],
##		         'type':              job['_rendertype'],
##		         'work_name':         work['name'],
##		         'work_id':           work['id'],
##		         'work_timestart':    work['timestart'],
##		         'work_timetotal':    work['timetotal'],
##		         'job_timesubmit':    job['timestart'],
##		         'job_timestart':     job['timestart'],
##		         'job_timetotal':     job['timetotal'],
##		         'job_tally_running': tally['running'],
##		         'job_tally_completed':tally['complete'],
##		         'job_tally_pending': tally['pending'],
##		         'job_tally_failed':  tally['failed'],}
##		result.append(entry)
##
##	if hostinfo:
##		add_hostinfo(result)
##		for entry in result:
##			host = entry['hostinfo']
##			if host:
##				entry.update({
##					'hostinfo': host,
##					'host_comprank': host['comprank'],
##					'comprank_group': host['comprank_group'],
##					'host_gpuprank': host['gpurank'],
##					'host_owner': host['primary_owner_name'],
##					'host_description': host['qbdescription'],
##					'host_ram': host['human_readable_memory'],})
##	for entry in result:
##		if 'hostinfo' not in entry:
##			entry.update({'host_comprank':'','host_owner':'',
##			              'host_gpuprank': '','host_ram': ''})
##
##	for i, d in enumerate(result):
##		for k,v in d.items():
##			if isinstance(v, (int, long)):
##				d[k] = str(v)
##			elif isinstance(v, (float)):
##				d[k] = str(round(v, 2))
##			elif isinstance(v, (dt.datetime, dt.timedelta)):
##				d[k] = str(v).split('.')[0]
##
##		d.update({'id': str(i),
##			      ' ': '',
##			      'entity/type': '%s: %s (%s)' % (d['project'],d['shot'],d['type']),
##			      'created_at': None,
##			      'entity_type': 'Qube',
##			      'code': '%s/%s' % (d['job_name'], d['work_name'])})
##
##	return result
##
##
##def add_hostinfo(agendas, in_place=True): # jadda jadda - this does stuff that only reader should do
##	import qshot.entities.computer.page.computer_load as computer_load
##	puters = computer_load.load(qube_only=True)
##	puters = dict((x['code'].lower(),x) for x in puters)
##	for ag in agendas:
##		host = puters.get(ag['host'].lower())
##		if host:
##			if host['comprank']:
##				host['comprank_group'] = '%03d' % int(host['comprank'])
##			else:
##				host['comprank_group'] = ''
##		if in_place:
##			ag['hostinfo'] = host
####if __name__=='__main__':
####	fuckdolly = read()
####	fuckdolly
####	print 'TOTAL FUCK', time.time()-TM
##
##
##def get_running_agendas(jobs=None):
##	tm = time.time()
##	if not jobs:
##		jobs = get_jobs(status='running')
##	agendas = []
##	for job in jobs:
##		for ag in job['agenda']:
##			if ag['status'] == 'running':
##				agendas.append(ag)
##	print 'get_running_agendas: %i agendas in %s sec' % (len(agendas), round(time.time()-tm, 1))
##	return agendas
##
##
##def save_agenda_csv(jobs, csvfile):
##	if not jobs:
##		updatedAfter = dt.datetime(2017, 4, 24, 0, 0, 0)
##		ids = '165047 166297 165023 166498 165029 164473 165020 164244 165035 165825 165629'# 165948 166702 165032 164498 164427 164442 164934 164262 164445 164388 163603 165038 164482 164476 164424 164479 163825 166042 164202 164492 163531 162109 164188 162788 164501 164205 164990 166313 163722 162030 163846 164208 166679 165951 165651 162934 166005 164436 162811 164987 165551 164604 164265 164993 165041 165014 165442 164890 163171 164224 166292 166289 163333 164151 163828 166438 165632 164999 164253 162063 164134 161997 166033 166001 164947 164131 164513 164238 165735 165011 163037 162083 162027 164216 164804 162377 164228 162791 162001 163837 163151 166269 164328 164486 162996 163634 164212 164247 163142 162604 162716 164941 162707 163330 166051 166054 162057 164380 162033 163116 166495 164250 163822 163624 162695 163301 165463 162916 166441 166066 164944 162713 166069 164232 163819 163804 163107 166435 163145 164376 165026 166318 165397 164893 163831 163761 164332 162453 163579 166581 166533 163139 165719 166589 164235 164368 166537 163307 163510 165017 162922 162728 164220 163180 166501 165639 162725 164304 163834 164300 164141 162459 164781 164316 163504 164660 165296 162686 162538 164489 166444 162051 166240 164996 166237 163816 164336 165143 162817 164517 164510 165163 162446 166517 166569 163807 163162 166258 166525 164408 166426 162144 163022 163810 162919 164348 163663 162683 162704 163104 164433 162607 164324 164430 163507 164344 166509 166012 163304 162504 161561 162039 165479 165471 166447 165674 164527 162698 164938 165147 166429 165167 162719 163773 164765 166098 166521 164762 166585 165312 162021 164352 162510 163336 165445 164276 166513 164768 162999 166577 164340 164194 166505 166432 166649 166573 165909 164654 162507 164439 163101 162532 163113 164272 162086 165560 162077 163682 166597 164288 165300 162432 162731 166541 165996 162814 164268 166545 162529 163298 165005 163953 163159 164292 163685 166949 165151 163672 163174 163843 162925 164259 164160 165203 163183 163669 164284 166549 165801 165187 164154 163523 165191 164928 163125 165475 165008 164504 163168 164280 164320 162080 165455 165554 165914 163675 166529 164495 156957 162689 164364 164256 166557 163165 162601 162928 164312 164002 165199 165308 164507 163095 165279 163119 163944 163110 164006 165183 166565 164396 163028 163884 166450 165438 162722 166831 162734 163589 165715 164018 164412 164191 164296 162541 166553 163156 166855 165467 166683 164400 166453 166106 164420 165423 163950 165247 163956 164384 163098 165433 162526 163031 166952 162383 165353 165271 166126 165195 166815 163025 164360 162443 166138 166561 164372 165044 164308 164925 163932 164404 162449 163034 163893 163968 166671 163739 165283 163923 163938 165977 163292 163905 165175 164091 165304 163122 165179 163896 165745 163911 161226 162749 166939 162465 163929 164356 162017 163899 165644 162422 163452 163926 166871 166839 162845 163917 166122 163461 165365 163908 163902 166956 166118 163962 165945 165155 163914 163455 163283 166102 164922 163971 166895 166593 162785 165139 163840 163935 163876 166799 162983 163458 163864 163679 164197 163177 165267 165316 164416 163890 163872 165373 165362 163986 162782 163789 165159 165705 162779 163947 166641 163289 162710 163286 166645 162989 166803 163920 162974 163860 163688 166863 165243 166811 163767 165275 166883 163941 163449 163974 166903 166110 165969 163464 166795 162619 166927 162610 166673 162425 166960 166879 165171 163666 163959 163994 163998 165990 166633 165793 162931 165368 163990 165789 164014 165741 163977 166946 166130 165749 166931 162913 165785 163770 165701 166899 166907 166919 164392 162652 165757 162613 163040 165737 166915 163856 162407 162631 165761 166791 163538 162462 165259 165781 162746 164095 165797 164089 166887 165765 166835 165769 164148 165773 166911 166819 163980 162649 165459 165777 166859 162634 164010 164118 166891 163965 162664 166847 163880 162616 166843 163540 166142 165062 165753 166867 165287 165239 166923 166827 166807 166823 163868 166851 165263 162661 166637 166787 162655 166134 166875 161944 166094 164919 162986 163295 166935 162743 164114 164110 166114 162625 162637 162643 162640 162980 164170 162869 166964 162977 163776 162622 162628 162658 162740 165981 152892 163136 163148 163019 146411 152957 162940 162943 163653 164931 165053 165065 165388'.split(' ')
##		ids = ids.split(' ')
##		jobs = qb.jobinfo(id=ids, fields=['agenda'])
##		jobs = get_jobs(jobs)
##	rows = []
##	columns = ('job.id job.name job.frame_avg job.status job.seq job.shot job.user'
##               ' host host_rank host_rankgroup host_memory'
##	           ' work_name work_id work_status cpu_max peak'
##               ' timestart timecomplete timetotal').split(' ')
##	for job in jobs:
##		for ag in job['agenda']:
##			if not ag['timecomplete']:
##				continue
##			rows.append({
##		        'job.id':      job['id'],
##		        'job.name':    job['name'],
##		        'job.status':  job['status'],
##		        'job.frame_avg': job.get('_agenda_summary', {}).get('agenda_average_min'),
##			    'job.status':  job['status'],
##		        'job.seq':     job['_seqname'],
##		        'job.shot':    job['_shotname'],
##		        'job.user':    job['user'],
##		        'host':        ag['host'],
##		        'host_rank':   ag['hostinfo']['comprank'],
##		        'host_rankgroup':ag['hostinfo']['comprank_group'],
##		        'host_memory': ag['hostinfo']['human_readable_memory'],
##		        'work_name':   ag['name'],
##		        'work_id':     ag['id'],
##		        'work_status':      ag['status'],
##		        'cpu_max':     ag['_arnold_cpu_max'],
##		        'peak':        ag['_arnold_peak'],
##		        'timestart':   ag['timestart'],
##		        'timecomplete':ag['timecomplete'],
##			    # fix timecumulative_min on incoplete agendas!
##		        'timetotal':   ag.get('timecumulative_min', 0)})
##			rows
##
##	with open(csvfile, 'w') as csvfile:
##		writer = csv.DictWriter(csvfile, columns)
##		writer.writeheader()
##		for row in rows:
##			write_data = dict((x,row[x]) for x in columns)
##			writer.writerow(write_data)
##
##if __name__=='__main__':
##	agendas = save_agenda_csv(None, r'N:\elias\.config\agendas.csv')


