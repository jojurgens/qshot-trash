from __future__ import division
from __future__ import print_function
import os, sys, time
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.sql.events
from .maintenance import PRINT

def PRINT(x, prnt=True):
	print(x)
	sys.stdout.flush()

def set_task_notecount(tasks=None, project_id=None, prnt=True, commit=True, events=False, precommit=True):
	# when user sets note step, tasks are passed. When running maintenance,
	# fetch all tasks for active projects
	if not tasks:
		tasks = m.Task.find(m.Task.project_id==project_id,
				            joinedload=['notes'],
				            precommit=precommit)

	tm = TM = time.time()
	changed = []
	for t in tasks:
		result = set_notecount(t, t.notes, events)
		if result:
			changed.append(t)

	PRINT('Updated note_count on %i tasks in %i seconds'
	      % (len(changed), time.time()-tm), prnt)
	tm = time.time()

	if commit and changed:
		m.commit()
		PRINT('Comitted in %i seconds' % (time.time()-TM), prnt)

def set_sequence_notecount(project_id, commit=True):
	#projects_query, projects, project_ids = \
	#    _project_tasks_query('', precommit=False)
	shots = m.Shot.find(m.Shot.project_id==project_id,
						joinedload=['sequence', 'notes'])
	seqs = dict((s.sequence_id, s.sequence) for s in shots)
	notes_by_seq = dict((s.sequence_id, []) for s in shots)

	for s in shots:
		if s.notes:
			notes_by_seq[s.sequence_id].extend(s.notes)

	changes = []
	for seq_id, notes in notes_by_seq.items():
		if seq_id is None:
			continue
		seq = seqs[seq_id]
		result = set_notecount(seqs[seq_id], notes)
		if result:
			changes.append(seq_id)

	if commit:
		print('Commit note_count changes on %i sequences' % len(changes))
		m.Sequence.commit()

def set_notecount(entity, notes, events=None):
	if events is False:
		events2 = qshot.sql.events.NO_EVENTS2 = False
		qshot.sql.events.NO_EVENTS2 = False
	else:
		events2 = None

	if not notes:
		if entity._note_count is not None:
			entity._note_count = None
			result = True
		else:
			result = False
	else:
		closed_notes = [n for n in notes if n.closed]
		open_notes = [n for n in notes if not n.closed]
		count = {
			'closed':       len(closed_notes),
			'open':         len(open_notes),
			'open_todo':    len([n for n in open_notes if n.type=='todo']),
			'open_sticky':  len([n for n in open_notes if n.type=='sticky']),
			'open_comment': len([n for n in open_notes if n.type=='comment'])}

		#if entity.note_count:
		#	if not all([count[k]==entity.note_count[k]\
		#            for k in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')]):
		#		return False
		if count == entity.note_count:
			result = False
		else:
			entity._note_count = count
			result = True

		if events2:
			qshot.sql.events.NO_EVENTS2 = True

		return result


##		 [(count[k], t.note_count[k]) for k in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')]

##PRINT('set_task_notecount %s %s' % (t.projectname,t.code))
###if t.note_count and count:
##PRINT('    old: %s' % [t.note_count.get(x) for x in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')])
##PRINT('    new: %s' % [count.get(x)        for x in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')])
##		##if prnt:
##		##	try:
##		##		prinxt t, count
##		##	except:
##		##		prinxt 'UNICODE', t.id, count

if __name__=='__main__':
	set_sequence_notecount(project_id=1008)