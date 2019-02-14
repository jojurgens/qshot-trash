from __future__ import print_function, division
import os, sys, time, imp
import datetime as dt
import csv
import math

# ------------------------------------------------------------------------------
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import _qb as qb
import qshot
from qshot import Path
import qshot.sql.helpers as sqh
from qshot.sql.session import SESSION
import qube_db as qdb
import arnold_info as arnie
from util import _magic_datehack


def timestamp_to_datetime(tm):
	if tm == 946702800:
		# Some Qube jobs have the date set to 2000-01-01. We just ignore those
		return None
	else:
		return dt.datetime.fromtimestamp(tm)

def resolve_shotname(name):
	# Cheap hack
	try:
		shotname = name.split(' ')[1].split(' ')[0]
		if shotname.startswith('q') and len(shotname)==13:
			return shotname
	except:
		pass
	return ''

def resolve_version(name):
	# Cheap hack
	try:
		return name.split(' - ')[1].split('[')[0].split('(')[0].strip()
	except:
		return ''

HOSTS = None
def get_hosts():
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
		HOSTS = get_hosts()
	rows = []
	columns = ['id',
	           'seq',
	           'shot',
	           'version',
	           'name',
	           'host',
	           'hosttype',
	           'cores',
	           'ghz',
	           'frame',
	           'status',
	           'week',
	           'comprank',
	           'comprank2',
	           'timestart',
	           'timecomplete',
	           'date',
	           'minutes',
	           'cpu_minutes'
	           ]

	for job in jobs:
		for ag in job['agenda']:
			timecomplete = timestamp_to_datetime(ag['timecomplete'])
			if timecomplete is None:
				continue
			if updated_after and timecomplete < updated_after:
				continue
			host = HOSTS.get(ag['host'].lower(), {})
			if not host:
				#if ag['status']=='complete':
				#	print (ag['host'], job['name'], ag['status'], ag['timecumulative'])
				continue
			entry = {
			    'id':             job['id'],
			    'name':           job['name'],
			    'status':         ag['status'],
			    'shot':           resolve_shotname(job['name']),
			    'version':        resolve_version(job['name']),
			    'host':           ag['host'].lower(),
			    'hosttype':       host.get('type','NOT FD'),
			    'cores':          host.get('cores', '0'),
			    'ghz':            host.get('ghz','0'),
			    'hosttype':       host.get('type','?'),
			    'hosttype':       host.get('type','?'),
			    'frame':          int(ag['name']),
			    'status':         ag['status'],
			    'comprank':       host.get('comprank'),
			    'comprank2':      host.get('comprank_rounded'),
			    'week':           timecomplete.isocalendar()[1],
			    'date':           timecomplete.strftime('%Y-%m-%d'),
			    'timecomplete':   timecomplete,
			    'timestart':      timestamp_to_datetime(ag['timestart']),
			    'cpu_minutes': round(ag['timecumulative'] / 60, 2)
			}
			#if entry['timecomplete']:
			entry['minutes'] = (entry['timecomplete'] - entry['timestart']).seconds / 60
			entry['seq'] = entry['shot'].split('_')[0]

			rows.append(entry)

	if not csvfile:
		csvfile = Path('c:/qvisten_pipeline/qshot_dump/agenda.csv').append_date(now=True)
	Path(csvfile).parent.mkdir()

	with open(csvfile, 'w') as csvfile:
		write_data = []
		writer = csv.DictWriter(csvfile, columns)
		writer.writeheader()
		for row in rows:
			write_data = dict((x,row[x]) for x in columns)
			writer.writerow(write_data)
	return rows, csvfile

if __name__=='__main__':
##	ids = [240683, 241621, 244457, 244886, 245904, 246158, 247252, 247273, 247294, 250880, 250877, 249595, 247294, 247273, 247252, 246158, 245904, 244886, 244457, 241621, 240683, 247727, 246505, 246451, 246056, 244826, 244730, 243197, 241035, 240734, 239693, 239522, 239480, 239095]
##	jobs = qb.jobinfo(id=ids, agenda=True, subjobs=False)
##	rows, csvfile = save_agenda_csv(jobs, 'c:/qvisten_pipeline/qshot_dump/agenda.csv')


	IGNORE_JOBS = [123, 666]
	if len(sys.argv)==2:
		updated_after = _magic_datehack(sys.argv[1])
	else:
		updated_after = _magic_datehack('2019-01-17')

	jobids = qdb.jobquery_wait_retry(basicFields=['id','name'],
                                     updatedAfter=updated_after)
	jobids = [job['id'] for job in jobids if job['id'] not in IGNORE_JOBS
	          and '(arnold' in job['name'] and job['name'].startswith('sabeltann q')]
	jobs = qb.jobinfo(id=jobids, agenda=True, subjobs=False)
	##jobs = qb.jobinfo(id=250823, agenda=True, subjobs=False)
	##hosts = [ag['host'] for ag in jobs[0]['agenda']]
	##frame_host = [(ag['name'], ag['host'], ag['timecumulative']) for ag in jobs[0]['agenda']]
	rows, csvfile = save_agenda_csv(jobs, 'c:/qvisten_pipeline/qshot_dump/agenda.csv', updated_after)