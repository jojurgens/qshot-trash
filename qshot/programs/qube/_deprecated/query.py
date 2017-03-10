import time
import datetime as dt
import apps.qube as qub

##def stringToDict(what, key):
##	entries = []
##	for host in hosts.values():
##		entries.extend([x for x in host[what].split(',') if x])
##	entries = list_cleanup(entries)
##	for host in hosts.values():
##		host[key] = {}
##		for entry in entries:
##			host[key][entry] = entry in host[what]
##		#del host[what]
##	pass
##
####def prop_to_dict(value):
####	pairs = dict([x.strip().split('=') for x in value.split(',') if x]))
####	#ddict = dict(zip(x for x in pai
##
##	from qlib.helpers import list_cleanup


import apps.qube as qub


def get_host(hostname):
	host = qub.hostinfo(filters={'name':hostname})
	if host:
		host = host[0]
		for k in ('locks','resources','properties'):
			host[k] = dict([x.strip().split('=') for x in host[k].split(',') if x])
		for k in ('flagsstring', 'jobtypes', 'groups'):
			host[k] = host[k].split(',')
	return host

def get_available_processors(hostname):
	host = get_host(hostname)
	processors = host['resources']['host.processors'].split('/')[1]
	return int(processors)

if __name__=='__main__':
	import socket
	hostname = socket.gethostname()
	print get_available_processors(hostname)

def jobinfo(fields=[],
            filters={},
            id=None,
            status=None,
            agenda=False,
            subjobs=False,
            callbacks=False,
            updatedAfter=None,
            updatedBefore=None,
            submittedAfter=None,
            submittedBefore=None,
            limit=0,
            #offset=0,
            basicFields=None,
            sortOrder='ASC', sortKey='id'):
	'''Front end to ``qb.query.jobinfo``. This offers more arguments than the API's
	``getjobinfo`` function, such as *updatedAfter/Before*, *submittedAfter/Before*,
	*limit* and *offset*.'''
	basicFields = basicFields or ["*"]
	locals_=locals().copy()
	locals_.update({'sqlserver': '', 'sqluser': 'qube_readonly'})

	import apps.qube # must import this first, to get the right dll version
	try:
		import qb.query
	except:
		sys.path.insert(0, r'S:\pipeline\qscripts\qscripts_jj2\qscripts\apps\qube\qb_api-6.1')
		import qb.query

	return qb.query.jobinfo(**locals_)
##tm = time.time()
##JOBS = jobinfo(filters={'name':['pelle2%arnold%','pelle2%ass%']})
##print round(time.time()-tm, 3)


def get_latest_job():
	return jobinfo(limit=1, sortOrder='DESC')[0]

##def get_agenda(jobid, subjobs=False):
##	'''Returns the tasks and agenda for a single Qube job'''
##	import apps.qube # must import this first, to get the right dll version
##	try:
##		import qb.query
##	except:
##		sys.path.insert(0, r'S:\pipeline\qscripts\qscripts_jj2\qscripts\apps\qube\qb_api-6.1')
##		import qb.query
##	fields = ['agenda']
##	if subjobs:
##		fields.append('subjobs')
##	jobs = apps.qube.jobinfo(fields=fields, id=jobid)
##	return jobs and jobs[0] or None



def time2datetime(job):
	'''Converts qube timestamps to datetime. Also calculates total'''
	timings = {'timestamp':{}, 'datetime':{}}

	timings['timestamp']['submit']   = job['timesubmit']
	timings['timestamp']['tart']    = job['timestart']
	timings['timestamp']['complete'] = job['timecomplete']

	timings['datetime']['submit']   = dt.datetime.fromtimestamp(job['timesubmit'])
	timings['datetime']['start']    = dt.datetime.fromtimestamp(job['timestart'])
	timings['datetime']['complete'] = dt.datetime.fromtimestamp(job['timecomplete'])

	if job['status'] in ('complete', 'failed', 'killed', 'badlogin'):
		timings['total'] = timings['datetime']['complete'] - timings['datetime']['start']
	else:
		timings['total'] = dt.datetime.now() - timings['datetime']['start']
	return timings


def calculate_durations(job):
	'''Calculates various info about time spent on job, and converts Qube timestamps
	to datetime objects.

	Returns:

	:param timedelta average:
	:param timedelta execution:
	  Total time taken to render job. If, for example, a job renders 10 frames on
	  10 machines in one minute, the total execution time is 10 minutes.
	:param list worker_average:
	  List of hosts/average time per host, order so fastets host comes first.
	:param datetime timesubmit:
	:param datetime timestart:
	:param datetime timecomplete:
	:param timedelta total:
	  Time taken to render job (``timecomplete`` - ``timestart``).

	Note that this function needs to fetch the agenda and subjobs data from the
	data base (unless passed as part of ``job``), so running this on a lot of
	jobs can be quite slow.

	Adapted from ``qb.qbCache.calculateAvgFrameDurationValue``
	'''
	# todo: also look at jobagendalist.calcTimeElapsed

##	if 'agenda' not in job:
##		job = get_agenda(job.get('id', job.get('qid')))

	timings = time2datetime(job)
	#timings['total'] = timings['timetotal']
	# Use either Tasks or Subjobs if no tasks
	if job['todo'] > 0:   # Use Tasks
		itemField = 'agenda'
		tallyField = 'todotally'
	else: # Use Subjobs: No agenda items, so must just have subjobs
		itemField = 'subjobs'
		tallyField = 'cpustally'

##	timings['timesubmit'] = dt.datetime.fromtimestamp(job['timesubmit'])
##	timings['timestart'] = dt.datetime.fromtimestamp(job['timestart'])
##	timings['timecomplete'] = dt.datetime.fromtimestamp(job['timecomplete'])
##	timings['total'] = timings['timecomplete'] - timings['timestart']

	agenda = job[itemField]
	elapsedSeconds_total = 0
	elapsedSeconds_avg = 0
	elapsed_workers = {}

	numCompleteTasks = job[tallyField]['complete']
	if numCompleteTasks > 0:
		for a in agenda:
			if a['status'] == 'complete':
				elapsedSeconds = a['timecomplete'] - a['timestart']
				elapsedSeconds_total += elapsedSeconds
				#elapsedSeconds_avg += elapsedSeconds

				elapsed_workers.setdefault(a['host'], [0, 0])
				#elapsed_workers_avg.setdefault(a['host'], [0, 0])
				elapsed_workers[a['host']][0] += elapsedSeconds
				elapsed_workers[a['host']][1] += 1

		elapsedSeconds_avg = elapsedSeconds_total / numCompleteTasks

		elapsed_workers_avg = {}
		for host, (seconds, agenda_count) in elapsed_workers.items():
			elapsed_workers_avg[dt.timedelta(seconds=(seconds / agenda_count))] = host

		timings['worker_average'] = []
		for t in sorted(elapsed_workers_avg.keys()):
			timings['worker_average'].append((elapsed_workers_avg[t], t))

		timings['execution'] = dt.timedelta(seconds=elapsedSeconds_total)
		timings['average'] = dt.timedelta(seconds=elapsedSeconds_avg)
		#timings['worker_average'] = elapsed_workers_avg
		#return dt.timedelta(seconds=elapsedSeconds_total), dt.timedelta(seconds=elapsedSeconds_avg)
	else:
		timings['execution'] = dt.timedelta.min
		timings['average'] = dt.timedelta.min
		timings['worker_average'] = None
	return timings


# import numpy

def get_memory_info(job):
##	if 'agenda' not in job:
##		job = get_agenda(job['id'])
	peaks = []
	counted = 0
	for frame in job['agenda']:
		memories = []
		if not frame['resultpackage']:
			continue
		highlights = frame['resultpackage']['highlights']
		for h in highlights:
			if 'MB ' in h:
				mb = h.split('MB ')[0].split(' ')[-1]
				memories.append(int(mb))
		if not memories:
			continue
		memories.sort()

		# framenum highest lowest average:
		peaks.append((int(frame['name']), memories[-1]))
		counted += 1
	memory_per_frame = [f[1] for f in peaks]
	memory_per_frame.sort()
	if not memory_per_frame:
		result = {
			'id': job['id'],
			'frames_total': len(job['agenda']),
			'frames_counted': counted,
			'highest': None, 'lowest': None, 'average': None, 'median': None,
			'frames': peaks
		}
	else:
		result = {
			'id': job['id'],
			'frames_total': len(job['agenda']),
			'frames_counted': counted,
			'highest': memory_per_frame[-1],
			'lowest': memory_per_frame[0],
			'average': reduce(lambda x, y: x + y, memory_per_frame) / len(memory_per_frame),
			#'median': numpy.median(memory_per_frame),
			'frames': peaks
		}
	return result

class JobName(object):
	'''Represents a Qube job'''
	def get_rendertype(job):
		'''Needs user override'''
		from fnmatch import fnmatch
		if 'playblast (mov)' in job['name']:
			if fnmatch(job['name'], '*q*.*_s*.0*'):
				return 'playblast_shot_mov'
			else:
				return 'playblast_seq_mov'
		elif 'playblast' in job['name']:
			return 'playblast'
		elif '(ass,' in job['name']:
			return 'prerender'
		elif '(arnold,' in job['name']:
			return 'render'
		elif '(nuke,' in job['name']:
			return 'comp'


	def get_projectname(job):
		'''Needs user override'''
		project = ''
		if ':' in job['name']:
			project = job['name'].split(':')[0].strip()
			if project=='p2':
				project = 'pelle2'
		return project


	def get_shotname(job):
		'''Needs user override'''
		from qconfig.naming import Name
		splat = job['name'].split(':')[1].strip()
		if Name(splat[:13]).is_shot(): # todo: resolve shotname from string
			return splat[:13]


	def get_versionname(job): # hack
		'''Needs user override'''
		import re
		name = job['name']
		project = get_projectname(job)
		rendertype = get_rendertype(job)

		if 'blast' in job['name']:
			return 'block'
		words = re.findall(r'\w+', name.replace('v',' v').replace('_',' '))
		for word in words:
			if word.startswith('v') and all([x.isdigit() for x in word[1:]]):
				return word
		# stupid pelle hack
		if '2012-' in name:
			return '2012' + name.split('2012')[1].split(' ')[0]

		return ''

def get_rendertype(job):
	'''Needs user override'''
	from fnmatch import fnmatch
	if 'playblast (mov)' in job['name']:
		if fnmatch(job['name'], '*q*.*_s*.0*'):
			return 'playblast_shot_mov'
		else:
			return 'playblast_seq_mov'
	elif 'playblast' in job['name']:
		return 'playblast'
	elif '(ass,' in job['name']:
		return 'prerender'
	elif '(arnold,' in job['name']:
		return 'render'
	elif '(nuke,' in job['name']:
		return 'comp'


def get_projectname(job):
	'''Needs user override'''
	project = ''
	if ':' in job['name']:
		project = job['name'].split(':')[0].strip()
		if project=='p2':
			project = 'pelle2'
		if project in ('sl', 'sol'):
			project = 'solan'
	return project


def get_shotname(job):
	'''Needs user override'''
	if ':' in job['name']:
		try:
			from qconfig.naming import Name
			splat = job['name'].split(':')[1].strip()
			if Name(splat[:13]).is_shot(): # todo: resolve shotname from string
				return splat[:13]
		except:
			pass
	return ''


def get_seqname(job):
	'''Needs user override'''
	shotname = get_shotname(job)
	if shotname:
		try:
			return shotname.split('_')[0]
		except:
			pass
	return ''


def get_versionname(job): # hack
	'''Needs user override'''
	import re
	name = job['name']
	project = get_projectname(job)
	rendertype = get_rendertype(job)

	if 'blast' in job['name']:
		return 'block'
	words = re.findall(r'\w+', name.replace('v',' v').replace('_',' '))
	for word in words:
		if word.startswith('v') and all([x.isdigit() for x in word[1:]]):
			return word
	# stupid pelle hack
	if '2012-' in name:
		return '2012' + name.split('2012')[1].split(' ')[0]

	return ''

### shits = sorted([j['name'] for j in self.qube_jobs])
###shats = [(n, re.findall(r'\w+', n.replace('v',' v').replace('_',' '))) for n in shits]
##for name in ('Blender Job',
##             'pipeline: sphere_render_2012 (ass, joju)',
##             'atkins: q001.0_s001.0_anim_light_v006 (arnold, steven.e)',
##             'p2: q078.2_s042.0 playblast (mov) (rvio, joju)',
##             'pelle2: q060.0_s003.0 - 2012-06-25_18.16 (arnold, raymond.k)'):
##	print get_versionname({'name': name}), '---', name
##import apps.qube as qub
##jobs = qub.jobinfo()
##names = sorted([j['name'] for j in jobs])
##wronk = []
##for n in names:
##	vname = get_versionname({'name':n})
##	if not vname:
##		wronk.append(n)
##	else:
##		print get_versionname({'name':n}), '---', n


if __name__=='__main__':

	import apps.qube as qb
	jobs = qb.jobinfo(fields=['agenda'],
	                  filters={'label': 'sdfasklfsll', 'kind':'arnold'})
	job = jobs[0]
	dur = calculate_durations(job)
	#job['agenda'] = get_agenda(job['id'])
	memo = get_memory_info(jobs[0])

	save_qube_jobs()

	job = jobinfo(limit=1)[0]
	job = calculate_durations(job)

	#jobs = qb.jobinfo(Agenda=True,Subjobs=True)
	job = get_agenda(33471)
	#qub.jobinfo(fields=['agenda', 'subjobs'], filters={'id':33471} )[0]
	time_total, time_execution, time_average = calculate_duration(job)
	sys.path.insert(0, r'S:\pipeline\qscripts\qscripts_jj2\qscripts\apps\qube\qb_api-6.1')
	import qb.query
	job2 = qb.query.jobinfo(submittedAfter=job2['timesubmit'] )
	jobs_after = qb.query.jobinfo(fields=['agenda', 'subjobs'], submittedAfter=job2[0]['timesubmit'] )

	qbCache.calculateAvgFrameDurationValue(job[0])
	import qb.gui.qbCache as qbCache
	job = qbCache.jobInfos[33471]
	app = qbCache.QbServerRequest(action="jobdetails", value=33471)
	app.MainLoop()
	#publish_renderinfo()
	#publish_renderinfo('q020.0')
	qv = QubeVersions()
	1
	job = qb.jobinfo(fields=['agenda', 'subjobs'], filters={'id':33471} )
	average = qbCache.calculateAvgFrameDurationValue(job[0])

	h.sec2str(423, pretty=False)