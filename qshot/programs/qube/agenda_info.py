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
def _get_hosts():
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
		#print( host['name'], comprank, comprank2, comprank3)

	return hosts


def save_agenda_csv(jobs, csvfile='', updated_after=None):
	global HOSTS
	if not HOSTS:
		HOSTS = _get_hosts()
	rows = []
	columns = ['id',
	           'seq',
	           'shot',
	           'version',
	           'jobname',
	           'host',
	           'hosttype',
	           'cores',
	           'ghz',
	           'agenda_name',
	           'status',
	           'comprank',
	           'timestart',
	           'timecomplete',
	           'date',
	           'minutes',
	           'cpu_minutes'
	           ]

	for job in jobs:
		if 'agenda' not in job.keys():
			continue
		for ag in job['agenda']:
			timecomplete = _timestamp_to_datetime(ag['timecomplete'])
			if timecomplete is None:
				pass
			elif updated_after and timecomplete < updated_after:
				continue

			entry = {
			    'id':             job['id'],
			    'agenda_name':    ag['name'],
			    'jobname':        job['name'],
			    'status':         ag['status'],
			    'shot':           _resolve_shotname(job['name']),
			    'version':        _resolve_version(job['name']),
			    'host':           ag['host'].lower(),
			    'status':         ag['status'],
			    'timecomplete':   timecomplete or '',
			    'timestart':      _timestamp_to_datetime(ag['timestart']) or '',
			    'cpu_minutes': round(ag['timecumulative'] / 60, 2)
			}
			if ag['host']:
				host = HOSTS.get(ag['host'].lower(), {})
				entry.update({
				    'hosttype':       host.get('type','NOT FD'),
				    'cores':          host.get('cores', '0'),
				    'ghz':            host.get('ghz','0'),
				    'comprank':       host.get('comprank'),
				    'hosttype':       host.get('type','?')
				})
			else:
				entry.update({'hosttype': '', 'cores': '', 'ghz': '',
				              'hosttype': '', 'comprank': ''})

			if entry['timecomplete']:
				entry['minutes'] = (entry['timecomplete'] - entry['timestart']).seconds / 60
				entry['date'] = timecomplete.strftime('%Y-%m-%d')
			else:
				entry['minutes'] = 0
				entry['date'] = ''

			entry['seq'] = entry['shot'].split('_')[0]

			rows.append(entry)

	with open(csvfile, 'w') as csvfile:
		write_data = []
		writer = csv.DictWriter(csvfile, columns)
		writer.writeheader()
		for row in rows:
			write_data = dict((x,row[x]) for x in columns)
			writer.writerow(write_data)
	return rows, csvfile

def _magic_datehack(arg):
	if isinstance(arg, (dt.date, dt.datetime)):
		return arg
	elif (isinstance(arg, basestring) and all([x.isdigit() for x in arg])
	      or isinstance(arg, (int,long))):
		return dt.datetime.now() - dt.timedelta(minutes=int(arg))
	elif isinstance(arg, basestring):
		if ':' in arg:
			arg = dt.datetime.strptime(arg, '%Y-%m-%d %H:%M:%S')
		else:
			arg = dt.datetime.strptime(arg, '%Y-%m-%d')
		return arg
	else:
		return TypeError('_magic_datehack arg')

if __name__=='__main__':
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument("--ids", default='',
	                    help='List of Qube ids, separated by space')
	parser.add_argument("--oldest",  default='')
	parser.add_argument("--csv",  default='c:/qvisten_pipeline/qshot_dump/agenda.csv')

	ids = parser.parse_args().ids
	updated_after = parser.parse_args().oldest
	csvpath = parser.parse_args().csv

	if not ids and not updated_after:
		print("Must provide either 'ids' or 'updated_after'")
		sys.exit(1)
	elif ids and updated_after:
		print("'ids' and 'updated_after' are mutually exclusive")
		sys.exit(1)

	if updated_after:
		updated_after = _magic_datehack(updated_after)

		jobids = qb_query.jobinfo(basicFields=['id','name'],
		                          updatedAfter=updated_after)
		#jobids = [job['id'] for job in jobids if job['id'] not in IGNORE_JOBS
		#	      and '(arnold' in job['name'] and job['name'].startswith('sabeltann q')]
		jobids = [job['id'] for job in jobids]
		jobs = qb.jobinfo(id=jobids, agenda=True, subjobs=False)
	else:
		jobids = map(int, ids.split(' '))
		jobs = qb.jobinfo(id=jobids, agenda=True, subjobs=False)

	##jobs = qb.jobinfo(id=250823, agenda=True, subjobs=False)
	##hosts = [ag['host'] for ag in jobs[0]['agenda']]
	##frame_host = [(ag['name'], ag['host'], ag['timecumulative']) for ag in jobs[0]['agenda']]
	rows, csvfile = save_agenda_csv(jobs, csvpath, updated_after)
	print( "Wrote %i agendas to %s" % (len(rows), csvpath))