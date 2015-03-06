# ------------------------------------------------------------------------------
# set sys.path
import os, sys, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

# ------------------------------------------------------------------------------

import csv
csv.register_dialect('trupleshit', delimiter=';')
from qshot import Path


def read_csv(path):
	f = open(path, 'rt')
	reader = csv.reader(f, dialect='trupleshit')
	rows = [row for row in reader]
	data = []
	headers = rows[0]
	for row in rows[1:]:
		if any ([x in row[3] for x in ('anim_q', 'light_q', 'comp_q')]):
			data.append(dict(zip(headers, row)))

	seqs = {}
	for row in data:
		splat = row['Aktivitet'].split(' ')[1]
		step  = splat.split('_')[0]
		seq   = splat.split('_')[1]

		full_name  = row['full_name'] = row['Bruker'].partition(' ')[2]
		username = full_name.split(' ')[0]

		seqs.setdefault(seq, {'total_hours':0})
		seqs[seq].setdefault(step, {'total_hours':0, 'days':[],
				                    'text': [], 'users':{}, 'summary':[]})
		seqs[seq][step]['users'].setdefault(username,
				                            {'days': [], 'total_hours': 0, 'text':[]})
		step_entry = seqs[seq][step]

		row['Timer'] = row['Timer'].replace(',','.')
		hours = float(row['Timer'])

		row_data = {'activity': row['Aktivitet'],
				    'user':     row['Bruker'],
				    'date':     row['Dato'],
				    'hours':    row['Timer'],
				    'text':     '{Dato} - {full_name}: {Timer} hours'.format(**row)}

		step_entry['users'][username]['days'].append(row_data)
		step_entry['days'].append(row_data)
		step_entry['text'].append(row_data['text'])
		step_entry['users'][username]['total_hours'] += hours
		#step_entry['users'][username]['text'].append(row_data['text'])
		step_entry['total_hours'] += hours

	for seq, data in seqs.items():
		for step, step_entry in data.items():
			if step == 'total_hours':
				continue
			for user,user_data in step_entry['users'].items():
				summary = {
					'user':        user,
					'actual_days': len(user_data['days']),
					'days':        round(user_data['total_hours']/7.5, 1),
					'start':       user_data['days'][0]['date'],
					'end':         user_data['days'][-1]['date']
				}
				step_entry['summary'].append(summary)
				user
			step_entry['days']    = sorted(step_entry['days'], key=lambda x: x['date'])
			step_entry['summary'] = sorted(step_entry['summary'], key=lambda x: x['start'])

	return seqs

if __name__=='__main__':
	import time
	import qshot.sql.model as m

##	not_in_tripletext = m.Task.find(m.Task.projectname=='knutsen',
##		                            m.Task.link_type=='shot',
##	                                m.Task.step.in_(['light','anim','comp']),
##	                                m.Task.status=='fin')
##	for t in not_in_tripletext:
##		t.remaining = 0.0,
##		print t, t.remaining
##
##	t.commit()

	seqs = read_csv("S:/Schedule/Timeoversikt.csv")
	changes = {}
	# Fetch shots and tasks from database.
	# To only load specific shots/seqs, add m.Shot.code=='xx' or m.Shot.seqname=='xx'
	shots = m.Shot.find(m.Shot.projectname=='knutsen',
##	                    m.Shot.code=='q023.0_s006.0',
	                    joinedload=['tasks'])
	for s in shots:
		seqhours = seqs.get(s.seqname, {})
		#if seqhours:
		tasks = dict((t.step, t) for t in s.tasks)
		for step in ('anim','light','comp'):
			step_entry = seqhours.get(step)
			task = tasks.get(step)
			if task and step_entry:
				worked = round(step_entry['total_hours']/7.5,1)
				if worked != task.worked:
					#old_value = round(task.worked, 1) if task.worked else None
					changes[task.code[:6]+'_'+task.step] = [task.worked, worked]
					task.worked = worked

				#print task, task.bid_days, task.remaining, round(task.bid_days - task.worked, 1)
				if not task.bid_days or not task.worked:
					continue
				remaining = round(task.bid_days - task.worked, 1)
				if task.remaining != remaining:
					task.remaining = remaining
				metadata = {'days': step_entry['days'], 'summary': step_entry['summary']}
				task._metadata = str(metadata)
				combined_work = []
			elif task:
				# No tripletex data exists, so just copy bid_days value to remaining,
				# since appearently no work has been done
				t = task #t, t.remaining, t.bid_days
				if t.remaining != t.bid_days and t.status not in ('fin','omt'):
					t.remaining = t.bid_days
					changes[t.code[:6]+'_'+t.step] = 'Copied bid_days to remaining'

##		else:
##			# No tripletex data exists, so just copy bid_days value to remaining,
##			# since appearently no work has been done
##			for t in s.tasks:
##				if t.remaining != t.bid_days and t.status not in ('fin','omt'):
##					t.remaining = t.bid_days
##					changes[t.code[:6]+'_'+t.step] = 'Copied bid_days to remaining'

##	m.Task.commit()
##
	date = Path(r"S:\Schedule\Timeoversikt.csv").created().datetime

	if changes:
		print 'CHANGES:'
		text = []
		for k in sorted(changes.keys()):
			print '{0:<15} {1}'.format(k, changes[k])
		#print pprint.pformat(changes)
		print '-'*50
		raw_input('\nPress Enter to submit changes to database')
	else:
		raw_input('No changes')
		sys.exit(0)
##
	activity = m.Activity(code = 'tripletex_update_task_'+date.strftime('%Y-%m-%d_%H.%M.%S'),
	                      name = 'Tripletex update task',
	                      project_id = shots[0].project_id,
	                      projectname = 'knutsen',
	                      text = ('Exported from Tripletex %s. %i changes.'
	                              % (date.strftime('%Y-%m-%d %H.%M.%S'),
	                                 len(changes))),
	                      data = {'source': "S:/Schedule/Timeoversikt.csv",
	                              'source_date': date,
	                              'changes': changes})
	activity.add_to_session()
	activity.commit()
	m.Task.commit()
	print '\nDone'
	time.sleep(1)



"""
THEIRS

import csv
from qshot import Path


csv.register_dialect('trupleshit', delimiter=';')


def read_csv(path):
    f = open(path, 'rt')
    reader = csv.reader(f, dialect='trupleshit')
    rows = [row for row in reader]
    data = []
    headers = rows[0]
    for row in rows[1:]:
        if any ([x in row[3] for x in ('anim_q', 'light_q', 'comp_q')]):
            data.append(dict(zip(headers, row)))

    seqs = {}
    for row in data:
        splat = row['Aktivitet'].split(' ')[1]
        step  = splat.split('_')[0]
        seq   = splat.split('_')[1]

        user  = row['Bruker'].split(' ')[1]
        seqs.setdefault(seq, {'total_hours':0})
        seqs[seq].setdefault(step, {'total_hours':0, 'days':[], 'text': []})
        seqs[seq][step].setdefault(user, {'days': [], 'total_hours': 0})
        row['username'] = row['Bruker'].split(' ')[1]
        row['Timer'] = row['Timer'].replace(',','.')

        entry = {'activity': row['Aktivitet'],
                 'user':     row['Bruker'],
                 'date':     row['Dato'],
                 'hours':    row['Timer'],
                 'text':     '{Dato} - {username}: {Timer} hours'.format(**row)}

        seqs[seq][step][user]['days'].append(entry)
        seqs[seq][step]['days'].append(entry)
        seqs[seq][step]['text'].append(entry['text'])
        hours = float(row['Timer'])
        seqs[seq][step][user]['total_hours'] += hours
        seqs[seq][step]['total_hours'] += hours
    return seqs

seqs = read_csv(r"C:\qvisten_pipeline\qshot-dev\qshot\apps\schedule\Timeoversikt.csv")

import qshot.sql.model as m
tasks = Task.find(m.Task.projectname=='knutsen', m.Task.step=='vfx')
for tit in tasks:
    tit.start_date = None
    tit.due_date
shots = m.Shot.find(m.Shot.projectname=='knutsen', joinedload=['tasks'])
for s in shots:
    seqhours = seqs.get(s.seqname)
    if seqhours:
        tasks = dict((t.step, t) for t in s.tasks)
        for step, step_entry in seqhours.items():
            task = tasks.get(step)
            if task:
                task.worked = round(step_entry['total_hours']/7.5,1)
                print task, task.worked

m.Task.commit()
"""