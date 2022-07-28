from __future__ import print_function
from __future__ import division
from qube_jobinfo3 import *
from qshot.qsix import map2

IDS = None # manual hack - eg '173958 173911'
UPDATED_AFTER = dt.datetime(2018, 1, 1, 0, 0, 0)
UPDATED_AFTER = dt.datetime(2017, 8, 27, 0, 0, 0)


def save_agenda_csv(qubejobs, filepaths, updated_after=None, ids=None):
	"""Main entry point"""
	if updated_after:
		assert isinstance(updated_after, dt.datetime), TypeError
	else:
		updated_after = UPDATED_AFTER
	ids = ids or IDS

	if not qubejobs:
		# If no Qube job dicts passed, fetch jobs with given ids, or updated since whenever
		if IDS:
			ids = sorted(set(map2(int, IDS.split(' '))))
			qubejobs = qb.jobinfo2(id=ids, agenda=True)
		else:
			qubejobs = qb.query.jobinfo(updatedAfter=updated_after, fields=['agenda'])
		jobs = get_jobs(qubejobs)



	rows = []
	columns = ['week',
	           'frame',
	           'job.id',
	           'job.type',
	           'job.name',
	           'job.status',
	           #'job',
	           #'job.projectname',
	           'job.seq',
	           'job.shot',
	           'job.frame_avg',
	           'host',
	           'host_group',
	           'status',
	           'cpu',
	           'peak',
	           'completed',
	           'date',
	           #'time',
	           'elapsed',
	           'elapsed_hrs',
	           'cpu_mins'
	            ]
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
			    'week':          job['week'],
			    'job.id':        job['id'],
			    'job.name':      job['name'],
			    'job.type':      qbresolve.get_jobtype(job['name']),
			    'job':           '%s/%i' % (job['name'].replace('kutoppen: ','')\
			                                .split('(arn')[0]\
			                                           .replace('whitewater','whwtr'), job['id']),
			    'job.status':    job['status'],
			    'job.frame_avg': int(job.get('_agenda_summary', {}).get('agenda_average_min', 0)),
			    'job.status':    job['status'],
			    'job.seq':       job['_seqname'],
			    'job.shot':      job['_shotname'],
			    #'job.user':      job['user'],
			    #'job.type':      job['_rendertype'],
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
			    'elapsed_hrs': round(wrk['summary']['timetotal_mins'] // 60, 1),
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
		Path(csvfile).parent.mkdir()
		with open(csvfile, 'w') as csvfile:
			# csvfile = r'\\qfile02\kutoppen\.config\qube_agendas\agendas.csv'
			writer = csv.DictWriter(csvfile, columns)
			writer.writeheader()
			for row in rows:
				write_data = dict((x,row[x]) for x in columns)
				writer.writerow(write_data)
	return rows

if __name__=='__main__':
	tm = time.time()
	agendas = save_agenda_csv(None, [r'C:\qvisten_pipeline\qshot-stable-3\qshot\apps\pivot\static\flexmonster\agendas.csv',
	                                 Path(r'\\qfile02\kutoppen\.config\qube_agendas\agendas.csv').append_date(now=True)])
	print('Saved %i agendas in %s sec' % (len(agendas),round(time.time()-tm, 3)))
