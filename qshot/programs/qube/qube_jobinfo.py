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
##import qb
##import datetime as dt
##jobs = qb.jobinfo(filters={'name':'[qvisten] elias: cache q067.0_anim.ma'})
##for job in jobs:
##    print job['name'],job['status'], dt.datetime.fromtimestamp(job['timesubmit'])

from qshot import Path

JOB_COLUMNS = ['name', 'seq', 'shot', 'version', 'id',
               'frames_done', 'frames_total', 'status',
               #'cumulative', 'cumulative_hrs', 'cumulative_sec',
               #'average', 'average_hrs', 'average_sec',
               'timecomplete', 'timeout', 'timestart', 'timesubmit',
               #'total', 'total_hrs', 'total_sec',
               'user', 'worker_count', 'package']

AGENDA_COLUMNS = ['count',
                  'data',
                  'host',
                  'id',
                  'name',
                  'package',
                  'pid',
                  'status',
                  'timecomplete',
                  'timecumulative']

SUBJOB_COLUMNS = ['count',
                  'data',
                  'host',
                  'id',
                  'lastupdate',
                  'name',
                  'package',
                  'pid',
                  'slots',
                  'status',
                  'timecomplete',
                  'timecumulative',
                  'timestart']

CSV_JOB_COLUMNS = [('name',   'name'),
                   ('seq',    'seq'),
                   ('shot',   'shot'),
                   ('version','version'),
                   ('id',     'id'),
                   ('user',   'user'),
                   ('week',   'week'),
                   ('frames_total','Frames')]

CSV_TIMING_COLUMNS = [('agenda_average',       'avg'),
                      ('agenda_average_min',   'avg_mins'),
                      ('subjob_cumulative',    'cpu'),
                      ('subjob_cumulative_hrs','cpu_hrs'),
                      ('timecomplete',         'completed'),
                      ('timestart',            'start'),
                      ('timetotal',            'total'),
                      ##'agenda_average_sec',
                      ##'agenda_average_hrs',
                      ##'agenda_average_str',
                      ##'agenda_average_sec',
                      ##'agenda_cumulative_min',
                      ##'agenda_cumulative_sec',
                      ##'agenda_cumulative_str',
                      #'subjob_average',
                      #'subjob_average_min',
                      ##'subjob_cumulative_sec',
                      ##'subjob_cumulative_str',
                      ##'total_hrs',
                      ##'total_sec',
                      ##'total_str',
                      ##'agenda_data_worker_average']
                      ]

CSV_AGENDA_COLUMNS = [('pid','pid'),
                      ('name','name'),
                      ('host','host'),
                      ('timecomplete','completed'),
                      ('timecumulative','cpu'),
                      #('count','count'),
                      #('status','status')
                      ]

CSV_SUBJOB_COLUMNS = [('pid','pid'),
                      ('name','name'),
                      ('host','host'),
                      ('timecomplete','completed'),
                      ('timecumulative','cpu'),
                      #('count','count'),
                      #('status','status')
                      ]


PICKLE_COMPLETE_AGENDA_DATA = False
PICKLE_COMPLETE_SUBJOB_DATA = False

CACHEDIR = r's:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_4\qube_db\cache'


"""
CPU-Minutes is a feature introduced in Qube! 6.5, which tracks a job's
"cumulative time." This is displayed in the Job Properties tab of
WranglerView and ArtistView as "CPU-Minutes", and is stored internally in
CPU-seconds.

For example, if a job instance or frame runs for 60 seconds, and has been
allocated 3 slots, the "timecumulative" value is set to 180 when the
instance or frame is complete/failed/killed. If the same job or instance is
retried and is allocated 8 slots the next time around, and runs for 30
seconds, the "cumulative time" is increased by (8 * 30) = 240 CPU-seconds,
for a new value of 180 + 240 = 420 CPU-seconds.

We feel that CPU-Minutes is a much more accurate metric for "How much of
the farm did I get?" than trying to track cores or processors.
"""

class QubeJobList(object):
	def __init__(self,
	             cachedir = CACHEDIR,
	             job_columns = None,
	             agenda_columns = None,
	             ):
		self._cachedir = cachedir
		self._job_columns = job_columns or JOB_COLUMNS
		self._agenda_columns = agenda_columns or AGENDA_COLUMNS
		self.JOBS = []
		self.JOB_SUMMARIES = []
		self.AGENDAS = {}
		self.AGENDA_SUMMARIES = {}
		self.SUBJOBS = {}
		self.AGENDA_SUMMARIES = {}

	def get_jobs(self, ids, agenda=True):
		if not agenda:
			raise NotImplementedError('getting jobs without agenda not implemented yet')
		tm = time.time()
		self._assert_list_is_empty()
		fields = ['agenda','subjobs'] if agenda else []
		for id in ids:
			job = qb.jobinfo(id=[id], fields=fields)
			self.JOBS.append(job[0])
			if fields:
				self.AGENDAS[job[0]['id']] = job[0]['agenda']
				self.SUBJOBS[job[0]['id']] = job[0]['subjobs']

		print 'Got %i jobs and %i agendas from database in %s seconds' \
		      % (len(self.JOBS), self._agenda_count(), round(time.time()-tm, 3))

	def extract_job_data(self):
		tm = time.time()
		for job in self.JOBS:
			##if 'frame' in job['name']:
			##	# single frame test
			##	continue
			jobdata = extract_job_data(job, self.AGENDAS.get(job['id']),
			                           self._job_columns)
			self.JOB_SUMMARIES.append(jobdata)
		print 'Parsed %i jobs in %s seconds' \
		      % (len(self.JOBS), round(time.time()-tm, 3))


	def extract_agenda_data(self):
		tm = time.time()
		self.AGENDA_SUMMARIES = {}
		for job in self.JOBS:
			data = extract_agenda_data(job['agenda'])
			self.AGENDA_SUMMARIES[job['id']] = data
		print 'Parsed %i agendas for %i jobs in %s seconds' \
		      % (self._agenda_count(), len(self.AGENDAS), round(time.time()-tm, 3))


	def extract_subjob_data(self):
		tm = time.time()
		self.SUBJOB_SUMMARIES = {}
		for job in self.JOBS:
			data = extract_subjob_data(job['subjobs'])
			self.SUBJOB_SUMMARIES[job['id']] = data
		print 'Parsed %i subjobs for %i jobs in %s seconds' \
		      % (self._agenda_count(), len(self.AGENDAS), round(time.time()-tm, 3))


	def save_pickle(self,
	                complete_agenda_data=PICKLE_COMPLETE_AGENDA_DATA,
	                complete_subjob_data=PICKLE_COMPLETE_SUBJOB_DATA):

		datestr = dt.datetime.now().strftime('%Y-%m-%d %H.%M')
		self._job_pickle = Path(self._cachedir, datestr+'_jobs.pcl')
		for job in self.JOBS:
			job.pop('agenda',None)
			job.pop('subjobs',None)
		self._job_pickle.write(self.JOBS, pickle=True)

		self._agenda_pickle = Path(self._cachedir, datestr+'_agenda.pcl')
		if complete_agenda_data:
			entries = dict((job['id'],job['agenda']) for job in self.JOBS)
			self._agenda_pickle.write(entries, pickle=True)
		else:
			if not self.AGENDA_SUMMARIES:
				self.extract_agenda_data()
			self._agenda_pickle.write(self.AGENDA_SUMMARIES, pickle=True)

		self._subjob_pickle = Path(self._cachedir, datestr+'_agenda.pcl')
		if complete_subjob_data:
			entries = dict((job['id'],job['subjobs']) for job in self.JOBS)
			self._subjob_pickle.write(entries)
		else:
			if not self.SUBJOB_SUMMARIES:
				self.extract_subjob_data()
			self._agenda_pickle.write(self.SUBJOB_SUMMARIES, pickle=True)


	def read_pickle(self, job_pickle, agenda_pickle=''):
		tm = time.time()
		self._assert_list_is_empty()

		self.JOBS = Path(job_pickle).read(pickle=True)
		if agenda_pickle:
			self.AGENDAS = Path(ag2enda_pickle).read(pickle=True)

		print 'Read %i jobs and %i agendas in %s seconds' \
		      % (len(self.JOBS), self._agenda_count(), round(time.time()-tm, 3))


	def save_csv(self):
		with open(self._cachedir + '/jobs.csv', 'w') as csvfile:
			fieldnames = [x[1] for x in CSV_JOB_COLUMNS] + [x[1] for x in CSV_TIMING_COLUMNS]
			writer = csv.DictWriter(csvfile, fieldnames)
			writer.writeheader()
			for job in self.JOB_SUMMARIES:
				write_data = dict((x[1],job[x[0]]) for x in CSV_JOB_COLUMNS)
				write_data.update(
				    dict((x[1],job['timing'][x[0]]) for x in CSV_TIMING_COLUMNS))
				#write_data['Started'] = write_data['timestart'].strftime('%Y-%m-%d')
				#write_data['Completed'] = write_data['timecomplete'].strftime('%Y-%m-%d')
				#ValueError: dict contains fields not in fieldnames: 'cpu_hrs', 'avg', 'completed', 'avg_mins', 'cpu', 'start', 'total'
				writer.writerow(write_data)

		for what, data, columns in (['agenda', self.AGENDA_SUMMARIES, CSV_AGENDA_COLUMNS],
		                            ['subjobs', self.SUBJOB_SUMMARIES, CSV_AGENDA_COLUMNS]):
			with open(self._cachedir + '/%s.csv' % what, 'w') as csvfile:
				writer = csv.DictWriter(csvfile,
					                    fieldnames=[x[1] for x in columns])
				writer.writeheader()

				for id in sorted(data.keys()):
					ageda_or_subjobs = data[id]
					for entry in ageda_or_subjobs:
						write_data = dict((x[1],entry[x[0]]) for x in columns)
						writer.writerow(dict((x[1],entry[x[0]]) for x in columns))


##		with open(self._cachedir + '/subjob.csv', 'w') as csvfile:
##			writer = csv.DictWriter(csvfile,
##			                        fieldnames=[x[1] for x in CSV_AGENDA_COLUMNS])
##			writer.writeheader()
##
##			for id in sorted(self.AGENDA_SUMMARIES.keys()):
##				agenda = self.AGENDA_SUMMARIES[id]
##				for work in agenda:
##					writer.writerow(dict((x[0],work[x[0]]) for x in CSV_AGENDA_COLUMNS))


	def _assert_list_is_empty(self):
		if self.JOBS or self.AGENDAS:
			raise RuntimeError(("'jobs' and/or 'agenda' have already been read. "
			                    "Please use a new QubeJohbList instance"))

	def _agenda_count(self):
		return sum([len(x) for x in self.AGENDAS.values()])


def __calculateAvgFrameDurationValue(job):
	# c:\qvisten_pipeline\python\qube_api\qb\gui\qbCache.py
	'''Calculate Average Frame Times from the Tasks or Subjobs
	Requirements: Retrieve qb.jobinfo(...,Agenda=True,Subjobs=True)
	'''
	# Use either Tasks or Subjobs if no tasks
	if job['todo'] > 0: # Use Tasks
		itemField = 'agenda'
		tallyField = 'todotally'
	else: # Use Subjobs: No agenda items, so must just have subjobs
		itemField = 'subjobs'
		tallyField = 'cpustally'

	agenda = job[itemField]
	elapsedSeconds_avg = 0
	numCompleteTasks = job[tallyField]['complete']
	if numCompleteTasks > 0:
		for a in agenda:
			if a['status'] == 'complete':
				elapsedSeconds = a['timecomplete'] - a['timestart']
				elapsedSeconds_avg += elapsedSeconds
		elapsedSeconds_avg /= numCompleteTasks
		avg = datetime.timedelta(seconds=elapsedSeconds_avg)
	else:
		avg = datetime.timedelta.min

	return avg

##def _qb_joblist_calcTimeElapsed(job, data):
##	# c:\qvisten_pipeline\python\qube_api\qb\gui\jobAgendaList.py
##	'''calculate timeelapsed from timestart and timecomplete'''
##	# NOTE: job means 'task' in this function since reusing similar code for job list.
##	# if frame currently running, then explicitly set timeCompleted based on supervisor query time
##	if job['status'] == 'running':
##		timeCompleted = qbCache.jobDetails.get(job['pid'], {})\
##		    .get('datetime_supervisorQuery', datetime.datetime.fromtimestamp(0))  # current time
##	else:
##		timeCompleted = datetime.datetime.fromtimestamp(job['timecomplete'])
##
##	# display if have a valid timecomplete value
##	# 946702800 (converted to datetime format) represents not specified (or 0).
##	# This is because of the year 2000 epoch timestamp used by qube
##	if timeCompleted > datetime.datetime.fromtimestamp(946702800):
##		timeStarted = datetime.datetime.fromtimestamp(job['timestart'])
##		if timeCompleted > timeStarted:
##			et = timeCompleted - timeStarted
##		else:
##			et = datetime.timedelta(0)
##	else:
##		et = datetime.timedelta.min
##
##	return et

# c:\qvisten_pipeline\python\qube_api\qb\gui\RELEASE.txt
# "CPU-Minutes": cumulative time - retried frames will accumulate this time,
# the run-time is multiplied by the number of allocated slots, so a job
# instance which is allocated 3 slots and runs for 60 seconds will show 180
# cpu-minutes

def calculate_durations(job):
	'''Calculates various info about time spent on job, and converts Qube timestamps
	as datetime objects. , agenda

	Returns:
##
##	:param timedelta agenda_data['average']:
##	:param timedelta cumulative:
##	  Total time taken to render job. If, for example, a job renders 10 frames on
##	  10 machines in one minute, the total cumulative time is 10 minutes.
##	:param list agenda_data['worker_average']:
##	  List of hosts/agenda_data['average'] time per host, order so fastets host comes first.
##	:param datetime timesubmit:
##	:param datetime timestart:
##	:param datetime timecomplete:
##	:param timedelta total:
##	  Time taken to render job (``timecomplete`` - ``timestart``).
##
##	Note that this function needs to fetch the agenda and subjobs data from the
##	data base (unless passed as part of ``job``), so running this on a lot of
##	jobs can be quite slow.
##
##	Adapted from ``qb.qbCache.calculateAvgFrameDurationValue``
	'''
	# todo: also look at jobagendalist.calcTimeElapsed

	# Convert qube timestamps to datetime, and calculate total CPU time
	timings = _time2datetime(job)
	#timings['total'] = timings.pop('timetotal')
	# Use either Tasks or Subjobs if no tasks
	if job['todo'] > 0:   # Use Tasks
		#itemField = 'agenda'
		tally_key = 'todotally'
	else: # Use Subjobs: No agenda items, so must just have subjobs
		itemField = 'subjobs'
		tally_key = 'cpustally'
		raise NotImplementedError('agenda/subjobs klaboohm')

##	timings['timesubmit'] = dt.datetime.fromtimestamp(job['timesubmit'])
##	timings['timestart'] = dt.datetime.fromtimestamp(job['timestart'])
##	timings['timecomplete'] = dt.datetime.fromtimestamp(job['timecomplete'])
##	timings['total'] = timings['timecomplete'] - timings['timestart']

	#agenda_data['cumulative'] = 0
	#subjob_cumulative = 0
	#shitbang = 0
	##elapsedSeconds_avg = 0
	#agenda_data['workers_cumulative'] = {}
	#subjob_data['workers_cumulative'] = {}


	agenda_data = {
	    'agendas': [x for x in job['agenda'] if x['timecumulative'] > 0],
	    'cumulative': 0,
	    'count': 0,
	    'workers_cumulative': {},
	    'worker_average': {}
	}

	##elapsedSeconds_avg = agenda_data['cumulative'] / job[tally_key]['complete']
	subjob_data = {
	    'subjobs': [x for x in job['subjobs']],
	    'cumulative': 0,
	    'count': 0,
	    'workers_cumulative': {},
	    'worker_average': {},
	}
	if job[tally_key]['complete'] > 0:
		for x in job['agenda']:
			if x['status'] != 'FUCK YOU complete':
				#print x['name'], dt.timedelta(seconds = x['timecumulative'])
				##if (x['timecomplete'] - x['timestart']) !=  x['timecumulative']:
				##	raise Exception('cockative')
				agenda_data['cumulative'] += x['timecumulative']
				x['timecumulative_min'] = x['timecumulative'] / 60
				##elapsedSeconds_avg += elapsedSeconds
				print '{name}: {host} {mins}'\
				      .format(name=x['name'], host=x['host'].rjust(15),
				              mins = int(x['timecumulative_min']))

				agenda_data['workers_cumulative'].setdefault(x['host'], [0, 0])
				#agenda_data['worker_average'].setdefault(x['host'], [0, 0])
				agenda_data['workers_cumulative'][x['host']][0] += x['timecumulative']
				agenda_data['workers_cumulative'][x['host']][1] += 1
			else:
				continue
		for x in job['subjobs']:
			subjob_data['cumulative'] += x['timecumulative']

			subjob_data['workers_cumulative'].setdefault(x['host'], [0, 0])
			#subjob_data['worker_average'].setdefault(a['host'], [0, 0])
			subjob_data['workers_cumulative'][x['host']][0] += x['timecumulative']
			subjob_data['workers_cumulative'][x['host']][1] += 1



		# ----------------------------------------------------------------------
		# WORKER AVERAGES
		for host, (seconds, agenda_count) in agenda_data['workers_cumulative'].items():
			agenda_data['worker_average'][dt.timedelta(seconds = (seconds / agenda_count))] = host

		timings['agenda_worker_average'] = []
		for t in sorted(agenda_data['worker_average'].keys()):
			timings['agenda_worker_average'].append((agenda_data['worker_average'][t], t))

		for host, (seconds, subjobs_count) in subjob_data['workers_cumulative'].items():
			subjob_data['worker_average'][dt.timedelta(seconds = (seconds / subjobs_count))] = host

		timings['subjobs_worker_average'] = []
		for t in sorted(subjob_data['worker_average'].keys()):
			timings['subjobs_worker_average'].append((subjob_data['worker_average'][t], t))
		# ----------------------------------------------------------------------

		#timings['agenda_data_cumulative'] = agenda_data['cumulative']
		#timings['subjob_cumulative'] = subjob_cumulative
		for prefix, seconds in (['agenda_cumulative', agenda_data['cumulative']],
		                        ['subjob_cumulative', subjob_data['cumulative']]):
			timings[prefix] = dt.timedelta(seconds=seconds)
			timings[prefix+'_sec'] = seconds
			timings[prefix+'_min'] = round(seconds / 60, 2)
			timings[prefix+'_hrs'] = round((seconds / 60) / 60, 2)


		agenda_data['average'] = int(agenda_data['cumulative'] / job[tally_key]['complete'])
		subjob_data['average'] = int(subjob_data['cumulative'] / job[tally_key]['complete']) # wrong to divide by complete
		#timings['agenda_data_average'] = agenda_data['average'] #dt.timedelta(seconds=agenda_data['average'])
		#timings['subjob_average'] = subjob_average #dt.timedelta(seconds=subjob_average)
		##timings['agenda_worker_average'] = agenda_data['worker_average']
		##return dt.timedelta(seconds=agenda_data['cumulative']), dt.timedelta(seconds=elapsedSeconds_avg)

		for prefix, seconds in (['agenda_average', agenda_data['average']],
		                        ['subjob_average', subjob_data['average']]):
			#			['total', timings.pop('timetotal')]):
			timings[prefix+'_sec'] = seconds
			timings[prefix+'_min'] = seconds / 60
			timings[prefix+'_hrs'] = round(seconds / 3600, 2)
			timings[prefix] = dt.timedelta(seconds=seconds)

	else:
		# eh, I dont think this works at all with incomplete jobs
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
	if timings['agenda_average'] and  timings['subjob_average'] \
	   and timings['agenda_average'].seconds - timings['subjob_average'].seconds < -1000:
		timings
	print '-'*80 # timings['agenda_average'].seconds - timings['subjob_average'].seconds < -100

##	for ag in job['agenda']:
##		print 'agenda id/timecumulative:', ag['id'], ag['timecumulative'] / 60
##		#print ag
##
##	for sub in job['subjobs']:
##		print 'subjob id/timecumulative:', sub['id'], sub['timecumulative'] / 60
##		#print sub

	for k in ['agenda_average',
	          #'agenda_average_hrs',
	          #'agenda_average_min',
	          #'agenda_average_sec',
	          'agenda_cumulative',
	          #'agenda_cumulative_hrs',
	          #'agenda_cumulative_min',
	          #'agenda_cumulative_sec',
	          'subjob_average',
	          #'subjob_average_hrs',
	          #'subjob_average_min',
	          #'subjob_average_sec',
	          'subjob_cumulative',
	          'subjob_cumulative_hrs',
	          #'subjob_cumulative_min',
	          #'subjob_cumulative_sec',
	          #'agenda_data_worker_average']
	          'timetotal',
	          ]:
		print k.ljust(25,'.')+str(timings[k])

	[locals().pop(x,None) for x in ('k', 'host', 'seconds', 'agenda_count', 'agenda',
	                                'subjobs_count', 'prefix', 't', 'tally_key')]

	return timings



def _time2datetime(job):
	'''Converts qube timestamps to datetime. Also calculates total CPU time'''
	timings = {}
	timings['timesubmit'] = dt.datetime.fromtimestamp(job['timesubmit'])
	timings['timestart'] = dt.datetime.fromtimestamp(job['timestart'])
	timings['timecomplete'] = dt.datetime.fromtimestamp(job['timecomplete'])
	if job['status'] in ('complete', 'failed', 'killed', 'badlogin'):
		timings['timetotal'] = timings['timecomplete'] - timings['timestart']
	else:
		timings['timetotal'] = dt.datetime.now() - timings['timestart']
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
		if highlights:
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


##if __name__=='__main__':
##	import pandas as pd
##	qub = pd.read_csv('extract_jobinfo.csv',
##		              index_col='name',
##		              parse_dates=['timestart','timecomplete','timesubmit'])
##	qub2 = qub[['timestart','frames_done','average','average_hrs','total']]

def extract_job_data(job, agenda=None, columns=None):
	"""

        - `account`     : Container for holding account information for Job (str)
        - `agenda`      : list of Work that specifies tasks/frames (list(Work))
        - `p_agenda`    : list of priority/poster/preview-work items (list(Work))
        - `agendastatus`: Agenda state. See below for list of states. (str)
        - `callbacks`   : list of Callbacks to be called when job completes (list(Callback))
        - `cluster`     : Cluster to run the Job on (str)
        - `cpus`        : Number of processes/workers/subjobs to use for the Job (int)
        - `cpustally`   : Tally of number of subjobs per status (dict)
        - `data`        : Encoded string representing the package. Note: Edit the package property, not this. (str, internal) available for developers who wish to use a different encoding scheme rather than the package system.
        - `dependency`  : Jobid(s) to complete before running (str, comma-separated) (listing <jobid> is shortcut for a job, full format is link-<complete,done,failed,killed>-<job,work,subjob>-<jobid>)
        - `domain`      : Windows Domain for authentication on the Worker (str)
        - `flags`       : Bitfield derived from `flagsstring` field (Internal use only)
        - `flagsstring` : Comma-separated list of Job flags (str)
        - `globalorder` : Priority number used with 'top' and 'bottom' (Internal use only)
        - `groups`      : Group of machines the Job can be dispatched to (str, comma-separated)
        - `hostorder`   : Specified order of machines to dispatch Job to
        - `hosts`       : Machines the Job can be dispatched to (str, comma-separated)
        - `id`          : Job id (int)
        - `kind`        : Extra string tag (str)
        - `label`       : Abstract tag that can be used to reference Job in Callback triggers.  Note: the combination of `pgrp` and `label` must be unique for a job.
        - `lastupdate`  : timestamp since last modification (int)
        - `localorder`  : Priority number used with 'top' and 'bottom' (Internal use only)
        - `mailaddress` : Email address to use for the email callback (str)
        - `name`        : Name of the job (str)
        - `notes`       : User-specified general notes on the job (str)
        - `omitgroups`  : Specified groups of machines to NOT be dispatched to (str, comma-separated)
        - `omithosts`   : Machines the Job can be dispatched to (str, comma-separated)
        - `package`     : Data used when Worker runs the job.  (dict(str, val))
        - `path`        : Reserved
        - `pathmap`     : Reserved
        - `pgrp`        : Job process group. (int) Useful for grouping jobs together logically.  Note: the combination of `pgrp` and `label` must be unique for a job.
        - `pid`         : Job parent id (int)
        - `priority`    : Job priority (int)  Lower number means higher priority.
        - `prototype`   : Job type name (str)
        - `queue`       : Reserved
        - `reason`      : Reason why a job is pending, specified by Supervisor (str)
        - `requirements`: Properties required to determine host eligibility (str, comma-separated)
        - `reservations`: Reserved properties used when dispatching a job (i.e. licenses, memory, etc) (str, comma separated)
        - `restrictions`: Restrict jobs to specific clusters. (str, comma separated)
        - `retrysubjob` : Number of time to attempt to retry a subjob on failure (int)
        - `retrywork`   : Number of time to attempt to retry a frame or work item on failure (int)
        - `retrywork_delay` : Number of seconds to wait before automatically retrying a frame or work item on failure (int)
        - `serverid`    : Reserved
        - `status`      : Job state. See below for list of states. (str)
        - `subjobs`     : list of Subjobs that specifies the machines to execute the work (list(Subjob))
        - `subjobstatus`: Subjob state. See below for list of states. (str)
        - `timecomplete`: timestamp for when job completed (int)
        - `timelimit`   : maximum time in seconds the job is allowed to run before it's forcefully failed (int)
        - `timeout`     : maximum time in seconds the job is allowed to run before a timeout event is generated (int)
        - `agenda_timelimit` : maximum time in seconds a frame is allowed to run before it's forcefully failed (int)
        - `agenda_timeout` : maximum time in seconds a frame is allowed to run before a frame timeout event is generated (int)
        - `timestart`   : timestamp for when job started (int)
        - `timesubmit`  : timestamp for submission time (int)
        - `todo`        : Number of frames/tasks for the job (int)
        - `todotally`   : Tally of number of frames (work) per status (dict)
        - `user`        : User submitting the job. (str) Note: Submitting as different user requires "impersonate" priviledges.
        - `waitfor`     : Jobid(s) to complete before running (int), Generates callbacks in qb.submit() [DEPRECATED: Use 'dependency']
        - `prod_show`   : holds production show name (str)
        - `prod_shot`   : holds production shot name (str)
        - `prod_seq`    : holds production seq name (str)
        - `prod_client` : holds production client name (str)
        - `prod_dept`   : holds production department name (str)
        - `prod_custom1`: holds production custom data (str)
        - `prod_custom2`: holds production custom data (str)
        - `prod_custom3`: holds production custom data (str)
        - `prod_custom4`: holds production custom data (str)
        - `prod_custom5`: holds production custom data (str)
        - `preflights`  : comma-separated list of paths to job-level preflight programs (str)
        - `postflights` : comma-separated list of paths to job-level postflight programs (str)
        - `agenda_preflights`  : comma-separated list of paths to agenda-level preflight programs (str)
        - `agenda_postflights` : comma-separated list of paths to agenda-level postflight programs (str)

    Job States:

        - *complete*    : job is complete. Success.
        - *failed*      : job has failed.
        - *killed*      : job is killed.
        - *blocked*     : job is prevented from running either explicitly or through a dependency.
        - *waiting*     : job is waiting on the worker but not taking resources.
        - *suspended*   : job processing is paused (like a unix process is suspended)
        - *pending*     : job is queued to run.
        - *running*     : job is running.
        - *unknown*     : unknown state reached.
        - *badlogin*    : pending state set when worker password is invalid.
	"""
	jobinfo = {}
	columns = columns or JOB_COLUMNS
	for k in columns:
		jobinfo[k] = job.get(k)

	agenda or job.get('agenda')
	if agenda:
		jobinfo['frames_total'] = len(agenda)
	else:
		jobinfo['frames_total'] = None
	jobinfo['frames_done'] = job['todotally']['complete']

##	timing = calculate_durations(job, agenda)
##	jobinfo['worker_count'] = len(dur.pop('agenda_data_worker_average'))
	jobinfo['timing'] = calculate_durations(job)
	jobinfo['week'] = jobinfo['timing']['timecomplete'].isocalendar()[1]
	import qconfig.naming as naming

	jobinfo['seq'], jobinfo['shot'], jobinfo['version'] = extract_seq_shot(job)
	return jobinfo

def extract_seq_shot(job):
	# regex - q034.0_s011.0
	# q[3 digits].[1 digit]._s[3 digits].[1 digit]
	# 'elias: q034.0_s011.0 - main
	# 'elias_q034.0_s011.0_kaboom
	# 'shmenck_ploink-kuk-q034.0_s011.0.kaboom
	import qconfig.naming as naming
	try:
		shotname = job['name'].split(': ')[1][:13]
		if not naming.is_shotname(shotname):
			return 'NA','NA','NA'
		seqname = shotname.split('_')[0]
		try:
			versionname = job['name'].split(' - ')[1].split('(arn')[0]
		except:
			versionname = 'NA'
		return seqname, shotname, versionname
	except:
		return 'NA','NA','NA'

def extract_agenda_data(agenda, columns=None):
	"""::

	  - `pid`         -- Parent job id (int)
	  - `subid`       -- Subjob id that received the Work (int)
	  - `host`        -- machine the Work is processing on (str)
	  - `name`        -- name of the Work.  Usually a frame number or range.  Can be a label.  (str)
	  - `status`      -- Work state. See below for list of states. (str)
	  - `address`     -- IP Address of the machine that received the Work (str)
	  - `data`        -- Encoded string representing the Work package.
						 Note: edit the package, not this. (str, internal)
	  - `package`     -- Dict passed to Worker when processing the Work.
						 Optional structure for custom jobtypes.
						 Not currently used by cmdline or cmdrange. (dict(str, val))
	  - `result`      -- Result package to be passed back to the supervisor. (dict(str,val))
	  - `count`       -- Number of attempts used to process the Work, read-only (int)
	  - `retry`       -- automatic retry limit (int)
	  - `retrydelay`  -- delay before automatic retries (int)
	  - `resultpackage`--Dict retrieved from Worker after processing Work.
						 Useful for frame filenames, etc. (dict(str, val))
	  - `lastupdate`  -- timestamp since last modification (int)
	  - `timesubmit`  -- timestamp for submission time (int)
	  - `timestart`   -- timestamp for when job started (int)
	  - `timecomplete`-- timestamp for when job completed (int)
	"""
	columns = columns or AGENDA_COLUMNS
	entries = []
	for entry in agenda:
		if entry['package']:
			entry
		data =  dict((k, entry.get(k)) for k in columns)
		data['host'] = data['host'].lower() or 'NA'
		data['timestart']      = dt.datetime.fromtimestamp(entry['timestart'])
		data['timecomplete']   = dt.datetime.fromtimestamp(entry['timecomplete'])
		data['complete-start'] = (data['timecomplete'] - data['timestart']).seconds
		entries.append(data)
	return entries


def extract_subjob_data(subjobs, columns=None):
	columns = columns or SUBJOB_COLUMNS
	entries = []
	for entry in subjobs:
		if entry['package']:
			entry
		data =  dict((k, entry.get(k)) for k in columns)
		data['host'] = data['host'].lower() or 'NA'
		data['timestart']      = dt.datetime.fromtimestamp(entry['timestart'])
		data['timecomplete']   = dt.datetime.fromtimestamp(entry['timecomplete'])
		data['complete-start'] = (data['timecomplete'] - data['timestart']).seconds
		entries.append(data)
	return entries



if __name__=='__main__':
	ids = 154273,154264,154256,154248,154238,154229,154218,154211,154208,154205,154201,154198,154186,154182,154100,154097,154094,154087,154084,154035,154032,154029,154026,154023,154020,154017,154014,154011,154008,154005,154002,153999,153996,153993,153990,153987,153984,153975,153972,153969,153966,153963,153955,153952,153949,153946,153943,153940,153937,153934,153931,153928,153925,153922,153919,153916,153908,153902,153899,153896,153890,153887,153884,153881,153878,153875,153872,153869,153866,153860,153857,153854,153848,153845,153842,153839,153836,153833,153810,153798,153795,153792,153787,153784,153781,153778,153775,153772,153769,153766,153763,153760,153757,153754,153751,153748,153745,153742,153739,153736,153733,153719,153713,153710,153707,153704,153689,153655,153624,153620,153617,153614,153591,153588,153576,153573,153570,153567,153557,153554,153551,153548,153545,153542,153539,153498,153495,153492,153474,153471,153468,153465,153356,153353,153350,153347,153330,153326,153318,153291,153280,153214,153212,153209,153206,153201,153198,153191,153188,153180,153176,153173,153167,153164,153158,153154,153151,153148,153145,153142,153139,153136,153133,153130,153124,153119,153116,153113,153110,153107,153104,153101,153098,153095,153092,153089,153086,153081,153078,153075,153072,153065,153058,153055,153052,153049,153035,153027,153020,153017,153014,153006,153003,152994,152991,152988,152977,152969,152966,152963,152960,152955,152901,152898,152895,152892,152889,152883,152880,152877,152874,152871,152868,152865,152862,152859,152856,152853,152850,152846,152843,152840,152837,152834,152831,152828,152825,152822,152819,152816,152812,152809,152806,152803,152768,152765,152762,152759,152756,152753,152750,152747,152744,152741,152738,152702,152699,152696,152693,152670,152667,152664,152661,152658,152640,152637,152634,152624,152620,152617,152614,152606,152603,152600,152597,152594,152591,152588,152585,152582,152579,152576,152569,152559,152556,152553,152550,152514,152511,152508,152505,152501,152498,152495,152492,152489,152486,152483,152480,152477,152474,152471,152468,152465,152462,152459,152456,152453,152450,152447,152444,152441,152438,152435,152432,152429,152417,152414,152411,152408,152405,152402,152399,152396,152393,152390,152387,152384,152381,152378,152375,152372,152362,152359,152356,152353,152350,152347,152344,152341,152337,152334,152331,152318,152315,152312,152309,152306,152302,152299,152296,152293,152290,152287,152284,152281,152278,152275,152272,152269,152266,152263,152260,152257,152254,152251,152248,152243,152234,152230,152223,152219,152216,152213,152209,152201,152195,152192,152189,152186,152183,152180,152177,152174,152171,152168,152154,152151,152141,152136,152135,152083,152080,152058,152055,152052,152049,152046,152043,152040,152037,152034,152031,152028,152019,152016,152013,152010,152007,152004,152001,151998,151995,151992,151989,151985,151982,151979,151976,151955,151919,151907,151904,151901,151886,151883,151880,151877,151874,151871,151868,151865,151862,151859,151856,151853,151850,151847,151844,151841,151838,151835,151832,151829,151826,151823,151820,151817,151814,151811,151808,151805,151802,151799,151794,151791,151788,151784,151779,151778,151777,151776,151775,151774,151771,151769,151766,151763,151760,151757,151754,151751,151748,151745,151742,151739,151736,151733,151730,151727,151724,151721,151718,151715,151712,151709,151706,151703,151700,151697,151694,151691,151688,151685,151682,151668,151667,151663,151651,151625,151622,151573,151566,151540,151537,151534,151511,151508,151505,151502,151376,151337,151333,151329,151326
	qubejobs = QubeJobList()
	qubejobs.get_jobs(ids)
	qubejobs.extract_agenda_data()
	qubejobs.extract_subjob_data()
	qubejobs.extract_job_data()
	qubejobs.save_pickle()
	qubejobs.save_csv()


# the stupid shit fucntion beofre removing subjobs - such godawful code
"""

def calculate_durations(job):
	'''Calculates various info about time spent on job, and converts Qube timestamps
	as datetime objects. , agenda

	Returns:
##
##	:param timedelta agenda_data['average']:
##	:param timedelta cumulative:
##	  Total time taken to render job. If, for example, a job renders 10 frames on
##	  10 machines in one minute, the total cumulative time is 10 minutes.
##	:param list agenda_data['worker_average']:
##	  List of hosts/agenda_data['average'] time per host, order so fastets host comes first.
##	:param datetime timesubmit:
##	:param datetime timestart:
##	:param datetime timecomplete:
##	:param timedelta total:
##	  Time taken to render job (``timecomplete`` - ``timestart``).
##
##	Note that this function needs to fetch the agenda and subjobs data from the
##	data base (unless passed as part of ``job``), so running this on a lot of
##	jobs can be quite slow.
##
##	Adapted from ``qb.qbCache.calculateAvgFrameDurationValue``
	'''
	# todo: also look at jobagendalist.calcTimeElapsed

	# Convert qube timestamps to datetime, and calculate total CPU time
	#timings = convert_timestamps(job)
	#timings['total'] = timings.pop('timetotal')
	# Use either Tasks or Subjobs if no tasks
	if job['todo'] > 0:   # Use Tasks
		#itemField = 'agenda'
		tally_key = 'todotally'
	else: # Use Subjobs: No agenda items, so must just have subjobs
		itemField = 'subjobs'
		tally_key = 'cpustally'
		raise NotImplementedError('agenda/subjobs klaboohm')

##	timings['timesubmit'] = dt.datetime.fromtimestamp(job['timesubmit'])
##	timings['timestart'] = dt.datetime.fromtimestamp(job['timestart'])
##	timings['timecomplete'] = dt.datetime.fromtimestamp(job['timecomplete'])
##	timings['total'] = timings['timecomplete'] - timings['timestart']

	#agenda_data['cumulative'] = 0
	#subjob_cumulative = 0
	#shitbang = 0
	##elapsedSeconds_avg = 0
	#agenda_data['workers_cumulative'] = {}
	#subjob_data['workers_cumulative'] = {}
	SUBJOBS = 'subjobs' in job

	agenda_data = {
	    'agendas': [x for x in job['agenda'] if x['timecumulative'] > 0],
	    'cumulative': 0,
	    'count': 0,
	    'workers_cumulative': {},
	    'worker_average': {}
	}

	##elapsedSeconds_avg = agenda_data['cumulative'] / job[tally_key]['complete']
	if SUBJOBS:
		subjob_data = {
		    'subjobs': [x for x in job['subjobs']],
		    'cumulative': 0,
		    'count': 0,
		    'workers_cumulative': {},
		    'worker_average': {},
		}
		for x in job['subjobs']:
			subjob_data['cumulative'] += x['timecumulative']

			subjob_data['workers_cumulative'].setdefault(x['host'], [0, 0])
			#subjob_data['worker_average'].setdefault(a['host'], [0, 0])
			subjob_data['workers_cumulative'][x['host']][0] += x['timecumulative']
			subjob_data['workers_cumulative'][x['host']][1] += 1


	if job[tally_key]['complete'] > 0:
		for x in job['agenda']:
			if x['status'] != 'FUCK YOU complete':
				#print x['name'], dt.timedelta(seconds = x['timecumulative'])
				##if (x['timecomplete'] - x['timestart']) !=  x['timecumulative']:
				##	raise Exception('cockative')
				agenda_data['cumulative'] += x['timecumulative']
				x['timecumulative_min'] = x['timecumulative'] / 60
				##elapsedSeconds_avg += elapsedSeconds
				print '{name}: {host} {mins}'\
				      .format(name=x['name'], host=x['host'].rjust(15),
				              mins = int(x['timecumulative_min']))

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

		if SUBJOBS:
			for host, (seconds, subjobs_count) in subjob_data['workers_cumulative'].items():
				subjob_data['worker_average'][dt.timedelta(seconds = (seconds / subjobs_count))] = host

			timings['subjobs_worker_average'] = []
			for t in sorted(subjob_data['worker_average'].keys()):
				timings['subjobs_worker_average'].append((subjob_data['worker_average'][t], t))
		# ----------------------------------------------------------------------

		#timings['agenda_data_cumulative'] = agenda_data['cumulative']
		#timings['subjob_cumulative'] = subjob_cumulative
		get_seqs_minutes = [['agenda_cumulative', agenda_data['cumulative']]]
		if SUBJOBS:
			get_seqs_minutes.append(['subjob_cumulative', subjob_data['cumulative']])
		for prefix, seconds in get_seqs_minutes:
			timings[prefix] = dt.timedelta(seconds=seconds)
			timings[prefix+'_sec'] = seconds
			timings[prefix+'_min'] = round(seconds / 60, 2)
			timings[prefix+'_hrs'] = round((seconds / 60) / 60, 2)


		agenda_data['average'] = int(agenda_data['cumulative'] / job[tally_key]['complete'])
		if SUBJOBS:
			subjob_data['average'] = int(subjob_data['cumulative'] / job[tally_key]['complete']) # wrong to divide by complete

		get_seqs_minutes = [['agenda_average', agenda_data['average']]]
		if SUBJOBS:
			get_seqs_minutes.append(['subjob_average', subjob_data['average']])
		for prefix, seconds in get_seqs_minutes:
			timings[prefix] = dt.timedelta(seconds=seconds)
			timings[prefix+'_sec'] = seconds
			timings[prefix+'_min'] = round(seconds / 60, 2)
			timings[prefix+'_hrs'] = round((seconds / 60) / 60, 2)

##		#timings['agenda_data_average'] = agenda_data['average'] #dt.timedelta(seconds=agenda_data['average'])
##		#timings['subjob_average'] = subjob_average #dt.timedelta(seconds=subjob_average)
##		##timings['agenda_worker_average'] = agenda_data['worker_average']
##		##return dt.timedelta(seconds=agenda_data['cumulative']), dt.timedelta(seconds=elapsedSeconds_avg)
##		for prefix, seconds in get_seqs_minutes):
##			#			['total', timings.pop('timetotal')]):
##			timings[prefix+'_sec'] = seconds
##			timings[prefix+'_min'] = seconds / 60
##			timings[prefix+'_hrs'] = round(seconds / 3600, 2)
##			timings[prefix] = dt.timedelta(seconds=seconds)

	else:
		# eh, I dont think this works at all with incomplete jobs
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

##	if timings['agenda_average'] and  timings['subjob_average'] \
##	   and timings['agenda_average'].seconds - timings['subjob_average'].seconds < -1000:
##		timings
##	print '-'*80 # timings['agenda_average'].seconds - timings['subjob_average'].seconds < -100

##	for ag in job['agenda']:
##		print 'agenda id/timecumulative:', ag['id'], ag['timecumulative'] / 60
##		#print ag
##
##	for sub in job['subjobs']:
##		print 'subjob id/timecumulative:', sub['id'], sub['timecumulative'] / 60
##		#print sub

##	for k in ['agenda_average',
##	          #'agenda_average_hrs',
##	          #'agenda_average_min',
##	          #'agenda_average_sec',
##	          'agenda_cumulative',
##	          #'agenda_cumulative_hrs',
##	          #'agenda_cumulative_min',
##	          #'agenda_cumulative_sec',
##	          'subjob_average',
##	          #'subjob_average_hrs',
##	          #'subjob_average_min',
##	          #'subjob_average_sec',
##	          'subjob_cumulative',
##	          'subjob_cumulative_hrs',
##	          #'subjob_cumulative_min',
##	          #'subjob_cumulative_sec',
##	          #'agenda_data_worker_average']
##	          'timetotal',
##	          ]:
##		print k.ljust(25,'.')+str(timings[k])
##
##	[locals().pop(x,None) for x in ('k', 'host', 'seconds', 'agenda_count', 'agenda',
##	                                'subjobs_count', 'prefix', 't', 'tally_key')]

	return timings
"""