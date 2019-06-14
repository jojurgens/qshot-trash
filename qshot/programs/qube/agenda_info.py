"""
Extract agenda info from Qube jobs with given ids, or all jobs since given date.

Usage: ::

  python agenda_info.py -ids 261622 -csv my_jobs.csv

  python agenda_info.py -oldest 2019-02-27 -csv my_day.csv

"""

from __future__ import print_function, division
import os, sys, time, imp
import datetime as dt
import csv
import math

try:
	import qb
except ImportError:
	if '32 bit' in sys.version:
		sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
	else:
		if os.path.exists(r'C:\Program Files\pfx\qube\api\python'):
			sys.path.insert(0, r'C:\Program Files\pfx\qube\api\python')
		else:
			sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')

	import qb
	sys.path.pop(0)
	del os, sys

from qb import query as qb_query
import util as qutil


def _timestamp_to_datetime(tm):
	if tm == 946702800:
		# Some Qube jobs have the date set to 2000-01-01. We just ignore those
		# Usually this means the agenda hasnt finished yet, but I've seen this in
		# a few other places as well, I think
		return None
	else:
		return dt.datetime.fromtimestamp(tm)

def _resolve_shotname(name):
	# Cheap hack
	try:
		shotname = name.split(' ')[1].split(' ')[0]
		if shotname.startswith('q') and len(shotname)==13:
			return shotname
	except:
		pass
	return ''

def _resolve_version(name):
	# Cheap hack
	try:
		return name.split(' - ')[1].split('[')[0].split('(')[0].strip()
	except:
		return ''

HOSTS = None
def __get_hosts():
	hosts = dict((h['name'].lower(), h) for h in qb.hostinfo())
	for name, host in hosts.items():
		host['type'] = 'cloud' if host['groups']=='linux,cloud' else 'hq'
		for k in ('locks','resources','properties'):
			host[k] = dict([x.strip().split('=') for x in host[k].split(',') if x])
		for k in ('flagsstring', 'jobtypes', 'groups'):
			host[k] = host[k].split(',')

		comprank = int(host['properties']['host.comprank'])
		ghz = float(host['properties']['host.processor_speed']) / 1024
		cores = int(host['resources']['host.cores'].split('/')[1])

		if comprank==1:
			# On machines with no comprank (usually cloud machines), just set a
			# simple comprank value. This probably does not match the Swedish
			# logic used on the hq machines
			comprank = int(ghz * cores)

		host['ghz'] = ghz
		host['cores'] = cores
		# damnit,how to round up OR down?
		last = str(comprank)[-1]
		damnit = 10 if comprank < 100 else 100
		if last=='0':
			rounded = comprank
		elif last in ('1','2','3','4'):
			rounded = int(math.floor(comprank / 10) * 10)
		else:
			rounded = int(math.ceil(comprank / 10) * 10)

		host['comprank'] = comprank
		host['comprank_rounded'] = rounded

	return hosts


def save_agenda_csv(jobs, csvfile='', updated_after=None, worked_only=True):
	rows = []
	columns = ['id',
	           'host',
	           'status',
	           'started',
	           'completed',
	           'cpu_minutes'
	           ]

	for job in jobs:
		if 'agenda' not in job.keys():
			continue
		for ag in job['agenda']:
			if worked_only and ag['timestart']==ag['timecomplete']:
				continue

			timecomplete = _timestamp_to_datetime(ag['timecomplete'])
			if timecomplete is None:
				if worked_only:
					continue
			elif updated_after and timecomplete < updated_after:
				continue

			entry = {
			    'id':             job['id'],
			    'host':           ag['host'].lower(),
			    'status':         ag['status'],
			    'started':       _timestamp_to_datetime(ag['timestart']) or '',
			    'completed':      timecomplete or '',
			    'cpu_minutes': round(ag['timecumulative'] / 60, 2)
			}

			rows.append(entry)

	with open(csvfile, 'w') as csvfile:
		write_data = []
		writer = csv.DictWriter(csvfile, columns)
		writer.writeheader()
		for row in rows:
			write_data = dict((x,row[x]) for x in columns)
			writer.writerow(write_data)
	return rows, csvfile

def run(csvpath, updated_after=None, job_ids=None, days=None, chunksize=1000):
	tm = time.time()
	##if not any([job_ids, updated_after, days]):
	##	raise Exception("Must provide either 'ids' or 'updated_after'")
	##elif job_ids and updated_after:
	##	raise Exception("'ids' and 'updated_after' are mutually exclusive")
	if not job_ids:
		#jobs = qb.jobinfo(id=job_ids, agenda=True, subjobs=False)
		#else:
		if days:
			today = dt.datetime.combine(dt.date.today(), dt.datetime.min.time())
			updated_after = today - dt.timedelta(days=days)
		elif updated_after:
			import util
			updated_after = util.interpret_date_argument(updated_after)
		job_ids = qb_query.jobinfo(basicFields=['id','name'],
	                              updatedAfter=updated_after)
		job_ids = [job['id'] for job in job_ids
		           if '(arnold' in job['name']
		           and job['name'].startswith('sabeltann q')]
		##job_ids = [job['id'] for job in job_ids]
		#jobs = qb.jobinfo(id=job_ids, agenda=True, subjobs=False)

		##if updated_after:
		##	job_ids = qb_query.jobinfo(basicFields=['id','name'],
		##		                      updatedAfter=updated_after)
		##	job_ids = [job['id'] for job in job_ids
		##		       if job['id'] not in IGNORE_JOBS
		##		       and '(arnold' in job['name']]
		##	job_ids = [job['id'] for job in job_ids]
		##	#jobs = qb.jobinfo(id=job_ids, agenda=True, subjobs=False)
		###else:
		###	job_ids = map(int, job_ids.split(' '))

	#jobs = qb.jobinfo(id=job_ids, agenda=True, subjobs=False)
	jobs = [j for j in iter_jobinfo(job_ids, agenda=True)]
	#chunks = [job_ids[x:x+chunksize] for x in xrange(0, len(job_ids), chunksize)]


	rows, csvfile = save_agenda_csv(jobs, csvpath, updated_after, worked_only=True)
	print( "Wrote {} agendas in {:.2f} seconds to {}".format(len(rows), time.time()-tm, csvpath))
	return rows, csvfile

def iter_jobinfo(job_ids, agenda=None, subjobs=None, chunksize=100):
	"""Get a (possibly) huge number of jobs with multiple queries, to avoid completely hammering Qube's db to death"""
	chunks = [job_ids[x:x+chunksize] for x in xrange(0, len(job_ids), chunksize)]
	for i, chunk in enumerate(chunks):
		if len(chunks)>1:
			print('Chunk %i of %i (%i jobs total)' % (i+1, len(chunks), len(job_ids)))
		for j in qb.jobinfo(id=chunk, agenda=agenda, subjobs=subjobs):
			yield j


##if __name__=='__main__':
## map(int, ids.split(' '))
##	tm = time.time()
##	import util
##	parser_args = [
##	    ('--ids', {'default': '',
##	               'help': 'List of Qube ids, separated by space'}),
##	    ('--csv', {'default': 'c:/qvisten_pipeline/qshot_dump/renderstats/agenda.csv'})]
##	parser, updated_after = util.date_args(default_minutes=1440,
##	                                       extra_args=parser_args)
##	ids = parser.parse_args().ids
##	csvpath = parser.parse_args().csv
##
##	if not ids and not updated_after:
##		print("Must provide either 'ids' or 'updated_after'")
##		sys.exit(1)
##	elif ids and updated_after:
##		print("'ids' and 'updated_after' are mutually exclusive")
##		sys.exit(1)
##
##	##jobs = qb.jobinfo(id=250823, agenda=True, subjobs=False)
##	##hosts = [ag['host'] for ag in jobs[0]['agenda']]
##	##frame_host = [(ag['name'], ag['host'], ag['timecumulative']) for ag in jobs[0]['agenda']]
##	rows, csvfile = save_agenda_csv(csvpath, updated_after, job_ids, worked_only=True)
##	print( "Wrote {} agendas in {:.2f} seconds to {}".format(len(rows), time.time()-tm, csvpath))


if __name__=='__main__':
	#
	run('c:/qvisten_pipeline/qshot_dump/renderstats/agenda.csv', days = 30)
