import qshot.config as CONFIG
import qconfig.naming as qname
import datetime as dt
from qshot.lib.helpers import time_ago

def time2datetime(job):
	'''Converts qube timestamps to datetime. Also calculates total'''
	fromtimestamp = dt.datetime.fromtimestamp
	timings = {}
	def wtf(t):
		t = fromtimestamp(t).strftime("%a, %b %d %Y - %H:%M")
		t = t.replace('1982','2012').replace('1983','2013')
		return t

	timings['timesubmit']   = wtf(job['timesubmit'])
	timings['timestart']    = wtf(job['timestart'])
	timings['timecomplete'] = wtf(job['timecomplete'])

	if job['status'] in ('complete', 'failed', 'killed', 'badlogin'):
		timings['timetotal'] = \
		    fromtimestamp(job['timecomplete']) - fromtimestamp(job['timestart'])
	else:
		timings['timetotal'] = dt.datetime.now() - fromtimestamp(job['timestart'])


	timings['timesubmit_ago'] = time_ago(dt.datetime.strptime(
		    timings['timesubmit'], "%a, %b %d %Y - %H:%M"))
	timings['timestart_ago'] = time_ago(dt.datetime.strptime(
		    timings['timestart'], "%a, %b %d %Y - %H:%M"))
	timings['timecomplete_ago'] = time_ago(dt.datetime.strptime(
		    timings['timecomplete'], "%a, %b %d %Y - %H:%M"))

	job['timesubmit_str']   = '%s (%s)'%(timings['timesubmit'], timings['timesubmit_ago'])
	job['timestart_str']    = '%s (%s)'%(timings['timestart'],  timings['timestart_ago'])
	job['timecomplete_str'] = '%s (%s)'%(timings['timecomplete'],timings['timecomplete_ago'])

	return timings


def pelle_render_info(seq):
	from qshot.sql2.qube_model import Job, or_

	def _tip(key):
		return '<tr><td><b>%s:</b></td><td>%s</td></tr>' % (key, j[key])

	query = Job.query().filter(or_(Job.name.like('pelle2%'+seq+'%arn%'),
	                               Job.name.like('pelle2%'+seq+'%ass%'),
	                               Job.name.like('pelle2%'+seq+'%nuke%')))

	try:
		jobs = [j.extract() for j in query.all()]
	except Exception as err:
		print err
		# THIS NEEDS A SHITLOAD OF DEBUGGING
		# AssertionError: A conflicting state is already present in the identity map for key (<class 'qshot.sql.qube_model.Job'>, (20936L,))
		if "Can't reconnect until invalid transaction is rolled back" in err:
			Job.session.rollback()
			return pelle_render_info(seq)
		return {}

	Job.session.close()

	jobs_sorted = {}

	#if not jobs:
	#	return {}

	for j in jobs:
		shotname = j['name'].split(' ')[1]
		running = None
		if qname.is_shotname(shotname):
			jobs_sorted.setdefault(shotname, [])#{'ass':[], 'arn':[], 'nuke':[]})
			jobs_sorted[shotname].append(j)
	## jjobs = [(j['name'],j['status']) for j in jobs]

	shotdata = {}
	for shotname, jobs in jobs_sorted.items():
		info = ''
		latest_job = ''
		jobs = sorted(jobs, key=lambda x: x['id'])
		jobs.reverse()
		for i, j in enumerate(jobs):
			#if j['status'] != 'complete':
			middle = 'frame' in j['name'] and ' frame ' or ' '
			info = '%s%s%s' % (j['rendertype'], middle, j['status'])
			if info == 'arnold blocked' and len(jobs) > i+1:
				if jobs[i+1]['status'] == 'complete':
					break
			elif info.startswith('arnold'):
				break
			break

		j.update(time2datetime(j))
		if ' ' in str(j['timetotal']) and int(str(j['timetotal']).split(' ')[0]) > 14:
			j['timetotal'] = ''

		tally_order =  {
                      1:'running',
                      2:'blocked',
                      3:'complete',
                      4:'pending',
                      5:'suspended',
                      6:'failed',
                      7:'killed',
                      8:'waiting',
                      9:'unknown',
                      10:'warning',
                      11:'badlogin'
		}
		tally = dict(zip(tally_order, [int(i) for i in j['todotally'].split()]))
		work = {}
		for id, count in tally.items():
			work[tally_order[id]] = count

		def show_count(work, key):
			v = work[key]
			if v == 0:
				return '<font color=grey>%s</font>' % v
			elif key=='failed':
				return '<font color=red><b>%s</b></font>' % v
			elif key in ('killed','dying'):
				return '<font color=brown><b>%s</b></font>' % v
			elif key=='running':
				return '<font color=green><b>%s</b></font>' % v
			elif key=='complete':
				return '<font color=blue><b>%s</b></font>' % v
			return '<b>%s</b>' % v

		j['work'] = [
		    '<table>',
		    '<tr><td><b>%s:</b></td><td align=right> %s</td></tr>' % ('blocked', show_count(work, 'blocked')),
		    '<tr><td><b>%s:</b></td><td align=right> %s</td></tr>' % ('pending', show_count(work, 'pending')),
		    '<tr><td><b>%s:</b></td><td align=right> %s</td></tr>' % ('failed',  show_count(work, 'failed')),
		    '<tr><td><b>%s:</b></td><td align=right> %s</td></tr>' % ('killed',  show_count(work, 'killed')),
		    '<tr><td><b>%s:</b></td><td align=right> %s</td></tr>' % ('running', show_count(work, 'running')),
		    #'<tr><td><b>%s:</b></td><td>%s</td></tr>' % ('blocked', work, 'waiting']),
		    '<tr><td><b>%s:</b></td><td align=right> %s</td></tr>' % ('complete', show_count(work, 'complete')),
		    '</table>'
		]
		j['work'] = '\n'.join(j['work'])

		tooltip = ['<table>']
		#'<tr><td><b>%s/</b></td><td>%s/%s</td></tr>' % ('id/name', j['id'], j['name'])]

		for k in ('id', 'name', 'priority', 'groups', 'notes', 'reason'):
			tooltip.append(_tip(k))

		def _tip3(what, date, ago):
			did_what = {'complete':'completed', 'dying':'died'}
			what = did_what.get(what, what)
			return '<tr><td><b>%s:</b></td><td>%s<br>%s</td></tr>' % (what, date, ago)

		if j['status'] in ('failed', 'killed', 'complete', 'dying'):
			tooltip.append(_tip3(j['status'], j['timecomplete'], j['timecomplete_ago']))
			info += '\n'+j['timecomplete_ago']
		elif j['status']=='running':
			tooltip.append(_tip3(j['status'], j['timestart'], j['timestart_ago']))
			info += '\n'+j['timestart_ago']
		else:
			tooltip.append(_tip3(j['status'], j['timesubmit'], j['timesubmit_ago']))
			info += '\n'+j['timesubmit_ago']

		j.update({
		    'info': info,
		    'tooltip': '\n'.join(tooltip)
		})
		shotdata[shotname] = j
	return shotdata