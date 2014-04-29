#from _sql_base import *
#from sqlalchemy import Text
#from utils import calculate_durations

import os,time
import datetime as dt
from sqlalchemy import Column, Integer, Float, Boolean, String, PickleType, DateTime, or_
from sqlalchemy.ext.declarative import declarative_base
DeclarativeBase = declarative_base()



def init(echo=True):
	from sqlalchemy import create_engine
	from sqlalchemy.orm import sessionmaker

	url = ('mysql://qube:@qubeserver:3300/qube')
	if os.getenv('USERDOMAIN')!='QVISTEN':
		url = ('mysql://root:a@localhost:3306/qube')

	engine = create_engine(url, echo=echo)

	DeclarativeBase.metadata.create_all(engine)

	session_class = sessionmaker(bind=engine)
	session = session_class()

	return session


jobstatus = {
              0 : 'none',
              5 : 'saved',
             16 : 'complete',
             21 : 'warning',
             32 : 'failed',
             48 : 'killed',
            272 : 'blocked',
            288 : 'waiting',
            293 : 'paused',
            304 : 'suspended',
            320 : 'pending',
            323 : 'waiting',
            325 : 'badlogin',
            336 : 'running',
    }

class Job(DeclarativeBase):
	''' ::

	   #- `account`     : Container for holding account information for Job (str)
	   #- `agenda`      : list of Work that specifies tasks/frames (list(Work))
	   - `agendastatus`: Agenda state. See below for list of states. (str)
	   - `callbacks`   : list of Callbacks to be called when job completes (list(Callback))
	   - `cluster`     : Cluster to run the Job on (str)
	   - `cpus`        : Number of processes/workers/subjobs to use for the Job (int)
	   #- `cpustally`   : Tally of number of subjobs per status (dict)
	   #- `data`        : Encoded string representing the package. Note: Edit
	   # 				 the package property, not this. (str, internal) available
	   # 				 for developers who wish to use a different encoding scheme
	   # 				 rather than the package system.
	   - `dependency`  : Jobid(s) to complete before running (str, comma-separated)
						 (listing <jobid> is shortcut for a job, full format is
						 link-<complete,done,failed,killed>-<job,work,subjob>-<jobid>)
	   #- `drivemap`
	   #- `domain`      : Windows Domain for authentication on the Worker (str)
	   #- `flags`       : Bitfield derived from `flagsstring` field (Internal use only)
	   #- `flagsstring` : Comma-separated list of Job flags (str)
	   #- `globalorder` : Priority number used with 'top' and 'bottom' (Internal use only)
	   - `groups`      : Group of machines the Job can be dispatched to (str, comma-separated)
	   #- `hostorder`   : Specified order of machines to dispatch Job to
	   - `hosts`       : Machines the Job can be dispatched to (str, comma-separated)
	   - `id`          : Job id (int)
	   - `kind`        : Extra string tag (str)
	   - `label`       : Abstract tag that can be used to reference Job in Callback
						 triggers.  Note: the combination of `pgrp` and `label`
						 must be unique for a job.
	   #- `lastupdate`  : timestamp since last modification (int)
	   #- `localorder`  : Priority number used with 'top' and 'bottom' (Internal use only)
	   #- `mailaddress` : Email address to use for the email callback (str)
	   - `name`        : Name of the job (str)
	   - `notes`       : User-specified general notes on the job (str)
	   - `omitgroups`  : Specified groups of machines to NOT be dispatched to (str, comma-separated)
	   - `omithosts`   : Machines the Job can be dispatched to (str, comma-separated)
	   - `package`     : Data used when Worker runs the job.  (dict(str, val))
	   #- `path`        : Reserved
	   #- `pathmap`     : Reserved
	   - `pgrp`        : Job process group. (int) Useful for grouping jobs together
						 logically.  Note: the combination of `pgrp` and `label` must be unique for a job.
	   - `pid`         : Job parent id (int)
	   - `priority`    : Job priority (int)  Lower number means higher priority.
	   - `prototype`   : Job type name (str)
	   #- `queue`       : Reserved
	   - `reason`      : Reason why a job is pending, specified by Supervisor (str)
	   - `requirements`: Properties required to determine host eligibility (str, comma-separated)
	   - `reservations`: Reserved properties used when dispatching a job (i.e.
						 licenses, memory, etc) (str, comma separated)
	   - `restrictions`: Restrict jobs to specific clusters. (str, comma separated)
	   - `retrysubjob` : Number of times to attempt to retry a subjob on failure (int)
	   - `retrywork`   : Number of times to attempt to retry a frame or work item on failure (int)
	   - `serverid`    : Reserved
	   - `status`      : Job state. See below for list of states. (str)
	   - `subjobs`     : list of Subjobs that specifies the machines to execute the work (list(Subjob))
	   - `subjobstatus`: Subjob state. See below for list of states. (str)
	   - `timecomplete`: timestamp for when job completed (int)
	   - `timelimit`   : maximum time in seconds the job is allowed to run before
						 it's forcefully failed (int)
	   - `timeout`     : maximum time in seconds the job is allowed to run before
						 a timeout event is generated (int)
	   - `agenda_timelimit` : maximum time in seconds a frame is allowed to run
						  before it's forcefully failed (int)
	   - `agenda_timeout` : maximum time in seconds a frame is allowed to run
						 before a frame timeout event is generated (int)
	   - `timestart`   : timestamp for when job started (int)
	   - `timesubmit`  : timestamp for submission time (int)
	   - `todo`        : Number of frames/tasks for the job (int)
	   - `todotally`   : Tally of number of frames (work) per status (dict)
	   - `user`        : User submitting the job. (str) Note: Submitting as
						 different user requires "impersonate" priviledges.
	'''



	__tablename__ = 'job'
	session = init()
	commit = session.commit

	@classmethod
	def query(cls, *args):
		args = args or [cls]
		return cls.session.query(*args)


	def extract(self):
		"""
		row2dict = lambda r: {c: getattr(r, c) for c in r.__table__.columns}

		def asdict(obj):
			return dict((col.name, getattr(obj, col.name))
						for col in class_mapper(obj.__class__).mapped_table.c)

		for u in session.query(User).all():
			print u.__dict__
		"""

		data = {}
		for key in self.__table__.columns.keys():
			data[key] = self.__dict__[key]

		if '(ass' in self.name:
			data['rendertype'] = 'ass'
		elif '(arnold' in self.name:
			data['rendertype'] = 'arnold'
		elif '(nuke' in self.name:
			data['rendertype'] = 'nuke'

		data['status'] = jobstatus.get(self.status)

		return data

	id = Column(Integer, primary_key=True)
	name = Column(String(255))
	notes = Column(String(255))
	user = Column(String(255))
	groups = Column(String(255))
	priority = Column(Integer)
	package = Column(PickleType)

	#account = Column(String(255))
	##agenda_timeout = Column(Integer)
	agendastatus = Column(String(255))
	cluster = Column(String(255))
	cpus = Column(Integer)
	cpustally = Column(String(128))
	##cwd = Column(String(255))
	#data = Column(String(255))
	#dependency = Column(String(255))
	#domain = Column(String(255))
	##drivemap = Column(PickleType)
	env = Column(String(2055))
	flags = Column(Integer)
	##flagsstring = Column(String(255))
	#globalorder = Column(Integer)
	#hostorder = Column(String(255))
	hosts = Column(String(255))
	kind = Column(String(255))
	label = Column(String(255))
	lastupdate = Column(Integer)
	#localorder = Column(Integer)
	#mailaddress = Column(String(255))
	omitgroups = Column(String(255))
	omithosts = Column(String(255))
	#path = Column(String(255))
	#pathmap = Column(PickleType)
	pgrp = Column(Integer)
	pid = Column(Integer)
	prototype = Column(String(255))
	#queue = Column(String(255))
	reason = Column(String(255))
	requirements = Column(String(255))
	reservations = Column(String(255))
	restrictions = Column(String(255))
	retrysubjob = Column(Integer)
	retrywork = Column(Integer)
	#serverid = Column(Integer)
	status = Column(String(255))
	subjobstatus = Column(String(255))
	timesubmit = Column(Integer)
	timecomplete = Column(Integer)
	#timelimit = Column(Integer)
	timeout = Column(Integer)
	timestart = Column(Integer)
	#time_subm,it_to_co_end = Column(String(255))
	##time_total = Column(String(255))
	##time_execution = Column(String(255))
	##time_average = Column(String(255))
	##time_worker_average = Column(PickleType)
	todo = Column(Integer)
	todotally = Column(String(255))


	def _time2datetime(self):
		'''Converts qube timestamps to datetime. Also calculates total'''
		timings = {}
		timings['timesubmit'] = dt.datetime.fromtimestamp(job['timesubmit'])
		timings['timestart'] = dt.datetime.fromtimestamp(job['timestart'])
		timings['timecomplete'] = dt.datetime.fromtimestamp(job['timecomplete'])
		if job['status'] in ('complete', 'failed', 'killed', 'badlogin'):
			timings['timetotal'] = timings['timecomplete'] - timings['timestart']
		else:
			timings['timetotal'] = dt.datetime.now() - timings['timestart']
		return timings

##def pelle_render_info(seq):
##
##	query = Job.query().filter(or_(Job.name.like('pelle2%'+seq+'%arn%'),
##	                               Job.name.like('pelle2%'+seq+'%ass%'),
##	                               Job.name.like('pelle2%'+seq+'%nuke%')))
##	jobs = [j.extract() for j in query.all()]
##	jobs_sorted = {}
##	from qconfig.naming import is_shotname
##	for j in jobs:
##		shotname = j['name'].split(' ')[1]
##		running = None
##		if is_shotname(shotname):
##			jobs_sorted.setdefault(shotname, [])#{'ass':[], 'arn':[], 'nuke':[]})
##			jobs_sorted[shotname].append(j)
##
##	shotdata = {}
##	for shotname, jobs in jobs_sorted.items():
##		info = ''
##		latest_job = ''
##		prinxt
##		jobs = sorted(jobs, key=lambda x: x['id'])
##		jobs.reverse()
##		for i, j in enumerate(jobs):
##			#if j['status'] != 'complete':
##			middle = 'frame' in j['name'] and ' frame ' or ' '
##			info = '%s%s%s' % (j['rendertype'], middle, j['status'])
##			if info == 'arnold blocked':
##				if jobs[i+1]['status'] == 'complete':
##					break
##			elif info.startswith('arnold'):
##				break
##			break
##
##		shotdata[shotname] = info
##	return shotdata



if __name__=='__main__':
	tm = time.time()
	jobs = pelle_render_info('q049.0')
	1
	#jobs_all = [j.extract() for j in Job.query().filter().all()]
	#prinxt shot, j['id'], j['rendertype'], j['status']
	#prinxt time.time()-tm