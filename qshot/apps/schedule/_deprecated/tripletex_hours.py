import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot import Path
import qshot.api.db as db
import qshot.sql.model as m

if __name__=='__main__':
	check_dupes = db.execute("SELECT COUNT(CODE), CODE FROM  task WHERE projectname='odd'  AND LINK_TYPE='Shot' GROUP BY CODE")
	dupes = []
	for c in check_dupes:
		if c['COUNT(CODE)'] > 1:
			dupes.append(str(c['CODE']))
	if dupes:
		print '-'*50
		print 'DUPLICATE TASKS:'
		print '\n'.join(dupes)
		raw_input('Found duplicate tasks. Please tell Jo immediately. Press Enter to continue')


# ------------------------------------------------------------------------------
# CHANGE THE FOLLOWING IF TRIPLETX CSV FORMAT CHANGES, AND HOPE FOR THE BEST
import csv
# Tell python how to interpret the csv text.
# Please read https://docs.python.org/2/library/csv.html#csv-fmt-params
csv.register_dialect('TripleShit', delimiter=';', quotechar='"')

# tripletex column names. These may change at any point without warning!
NAME = 'Aktivitet Navn'
USER = 'Ansatt'
DATE = 'Dato'
HOURS = 'Timer'
DEFAULT_STEPS = ['anim','light','comp']
#-------------------------------------------------------------------------------

SEQUENCE = ''#'q016.5'

def read_tripletex_csv(path, steps=None):
	"""
	Read a csv exported from the Tripletex time logging system, and exctract
	task, user and hours from it.

	The original data looks like this: ::


		{'Aktivitet Navn': 'anim_q001.0',
		 'Ansatt': 'Ollie Johnston',
		 'Dato': '2014-06-27',
		 'Prosjektnummer': '003',
		 'Timer': '0,75'}

	This returns a dict of entries for each sequence that contains each
	Tripletex logged day for each task, and adds up the total hours worked -
	combined and per user: ::

		'comp': {'days': [{'activity': 'comp_q002.0',
						   'date': '2014-10-13',
						   'hours': '1.00',
						   'user': 'Steven Elvesaeter'},
						  ...
				 'summary': [{'actual_days': 8,
							  'days': 3.2999999999999998,
							  'end': '2014-11-20',
							  'start': '2014-10-13',
							  'user': 'Steven'}
							  ...
				 'text': ['2014-10-13 - Steven Elvesaeter: 1.0 hours',
						  '2014-10-14 - Steven Elvesaeter: 3.5 hours',
						  ...
				 'total_hours': 25.0,
				 'users': {'Steven': {'days': [{'activity': 'comp_q002.0',
												'date': '2014-10-13',
												'hours': '1.00',
												'user': 'Steven Elvesaeter'},
											   ...
									  'total_hours': 25.0}}}, # total hours per user
		'total_hours': 25.0}}} # total hours for this seq/step

	"""
	def fuck_your_dingbat(path, steps):
		if steps is None:
			steps = DEFAULT_STEPS
		elif isinstance(steps, basestring):
			steps = steps.split(',')

		f = open(path, 'rt')
		reader = csv.reader(f, dialect='TripleShit')

		rows = [row for row in reader]
		data = []
		headers = rows[0]
		ignore_rows = []

		for row in rows[1:]:
			# only include rows where the activity name are {task_step}_{sequence}
			key = row[headers.index(NAME)].lower()
			if 'anim' in key and 'animatic' not in key:
				key
			if any([key.startswith(x+'_q') for x in steps]):
				data.append(dict(zip(headers, row)))
			else:
				ignore_rows.append(dict(zip(headers, row)))
		return data
	data = fuck_your_dingbat(path, steps)


	def riffraff_dildo(data):
		seqs = {}
		for row in data:
			# Read each Tripletex row and extract data from it.

			# Figure out the Qshot task and step from the name of the task in
			# Tripletex. For sequences, this is written as 'anim_q001', 'comp_q002' etc
			step  = row[NAME].split('_')[0].lower()
			seq   = row[NAME].split('_')[1]
			if SEQUENCE and seq != SEQUENCE:
				continue

			# Get the first name of each user
			full_name  = row['full_name'] = row[USER]
			username = full_name.split(' ')[0]

			# Each sequence has an entry that contains each Tripletex logged day for
			# each task, and adds up the total hours worked - combined and per user
			seqs.setdefault(seq, {'total_hours':0})
			seqs[seq].setdefault(step, {'total_hours':0, 'days':[],
				                        'text': [], 'users':{}, 'summary':[]})
			seqs[seq][step]['users'].setdefault(username,
				                                {'days': [], 'total_hours': 0, 'text':[]})
			step_entry = seqs[seq][step]

			row[HOURS] = row[HOURS].replace(',','.')
			hours = float(row[HOURS])

			row_data = {'activity': row[NAME],
				        'user':     row[USER],
				        'date':     row[DATE],
				        'hours':    row[HOURS],
				        'text':     ('{0} - {1}: {2} hours'\
				                     .format(row[DATE], full_name, round(hours,1)))}
			row_data['uuid'] = id(row_data)

			step_entry['users'][username]['days'].append(row_data)
			step_entry['days'].append(row_data)
			step_entry['text'].append(row_data['text'])
			step_entry['users'][username]['total_hours'] += hours
	##		step_entry['users'][username]['text'].append(row_data['text'])
			step_entry['total_hours'] += hours
		return seqs
	seqs = riffraff_dildo(data)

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


def apply_tripletex_data_to_tasks(projectname, tripletex_data, steps, csv_path=''):
	"""
	Get the Tripletex entry for each shot's sequence. Each entry shows all
	the hours worked and all the artists for each step on the sequence, and is
	formatted like this:

	  {'anim': {'days':[{'activity':'anim_q001.0', 'date':'2014-06-27', 'hours':'0.75', 'text':'2014-06-27 - Ollie Johnston:0.8 hours', 'user':'Ollie Johnston'},...],
	  'summary': [{'actual_days':2, 'days':0.4, 'start':'2014-06-27', 'end':'2014-07-07', 'user':'Olve'}],
	  'text': ['2014-06-27 - Ollie Johnston:0.8 hours', '2014-07-07 - Ollie Johnston:2.0 hours'],
	  'total_hours':2.75,
	  'users':{'Olve':{'days':[{'activity':'anim_q001.0'...,
					   'total_hours':2.75}}},
	  'total_hours':0}

	Note that we will set the *same* values for each step's task on all shots
	in the sequence - since we're trackin work on a sequence by sequence basis,
	while the actual tasks are on a shot by shot basis. We should support both
	sequence based and shot-based workflows at some point in the future
	"""
	import qshot.api as api
	assert isinstance(steps, (list,tuple)), TypeError('steps should be list')

	changes = {}
	# Fetch shots and tasks from database.
	shots = api.find('Shot', project=projectname)
	isinstance(shots, api.ShotList)
	shots.fetch_tasks()

	UPDATES = []
	for s in shots: # s = shots[0]
		seq_entry = tripletex_data.get(s.seqname, {})

		tasks = dict((t.step, t) for t in s.tasks)
		for step in steps:
			# get the Tripletex entry for this step
			step_entry = seq_entry.get(step)
			step_changes = []

			# Get the qshot task for this shot/step
			task = tasks.get(step)

			if task and step_entry:
				# The tripletex parser sums the hours on all entries per seq to
				# get the total days worked on each step
				worked = round(step_entry['total_hours']/7.5, 1)

				if worked != task.worked:
					step_changes.append('Change task.worked from %s to %s' % (task.worked, worked))
					UPDATES.append({'entity_type': 'Task',
					                'id': task.id,
					                'worked': worked})
					task.worked = worked

				# On tasks that have no worked days, we should still have bid_days
				# (initial/default number of days alotted to task).
				if not task.bid_days or not task.worked:
					continue

				# Calculate work remaining on task. This is done by taking the
				# logged days and subtracting it from the bid days. If the number
				# of days exceed the bid days, it means the task is overdue and
				# it will be marked as such in the gui
				remaining = round(task.bid_days - task.worked, 1)

				if task.remaining != remaining:
					step_changes.append('Change task.remaining from %s to %s' % (task.remaining, remaining))
					UPDATES.append({'entity_type': 'Task',
					                'id': task.id,
					                'remaining': remaining})

				metadata = {'days': step_entry['days'], 'summary': step_entry['summary']}
				task._metadata = str(metadata)

			elif task:
				# No Tripletex data exists, so just copy Task.bid_days value to
				# Task.remaining, since appearently no work has been done.
				# Do not do this if the task is final/omit - usually this happens with
				# tasks that were finished before we started logging hours on each
				# seq/step in Tripletex
				if task.remaining != task.bid_days and task.status not in ('fin','omt'):
					step_changes.append('Copy bid_days to remaining (%s)' % task.bid_days)
					UPDATES.append({'entity_type': 'Task',
					                'id': task.id,
					                'remaining': task.bid_days})

			if step_changes:
				changes[task.code[:6]+'_'+task.step] = step_changes

	date = Path(csv_path).created().datetime

	if changes:
		print 'CHANGES:'
		text = []
		for k in sorted(changes.keys()):
			print '{0:<15} {1}'.format(k, changes[k])
		print '-'*50
		raw_input('\nPress Enter to submit changes to database')
	else:
		raw_input('No changes')
		sys.exit(0)

	activity = m.Activity(code = 'tripletex_update_task_'+date.strftime('%Y-%m-%d_%H.%M.%S'),
	                      name = 'Tripletex update task',
	                      project_id = shots[0].project_id,
	                      projectname = projectname,
	                      text = ('Exported from Tripletex %s - %i changes.'
	                              % (date.strftime('%Y-%m-%d %H.%M.%S'),
	                                 len(changes))),
	                      data = {'source': "S:/Schedule/Timeoversikt.csv",
	                              'source_date': date,
	                              'changes': changes})
	activity.add_to_session()
	activity.commit()

	db.batch_update2(UPDATES)

if __name__=='__main__':
	import time

##	not_in_tripletext = m.Task.find(m.Task.projectname=='knutsen',
##		                            m.Task.link_type=='shot',
##	                                m.Task.step.in_(['light','anim','comp']),
##	                                m.Task.status=='fin')
##	for t in not_in_tripletext:
##		t.remaining = 0.0,
##		print t, t.remaining
##
##	t.commit()
	csvpath = "S:/Schedule/tripletex_odd_shots.csv"
	csvpath = r"C:\qvisten_pipeline\qshot-dev\qshot\apps\schedule\_testfiles\tripletex_odd_shots.csv"
	seqs = read_tripletex_csv(csvpath, ['anim'])
	apply_tripletex_data_to_tasks('odd', seqs, ['anim'], "S:/Schedule/tripletex_odd_shots.csv")
	print '\nDone'
	time.sleep(1)