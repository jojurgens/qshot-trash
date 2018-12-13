from __future__ import division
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
import qshot.sql.events
from maintenance import _project_tasks_query, PRINT

def set_task_notecount(tasks=None, prnt=True, commit=True, events=False, precommit=True):
	# when user sets note step, tasks are passed. When running maintenance,
	# fetch all tasks for active projects
	if not tasks:
		projects_query, projects, project_ids = \
			_project_tasks_query('', precommit=precommit)
		tasks = m.Task.find(m.Task.project_id.in_(project_ids),
				            joinedload=['notes'],
				            precommit=qshot._NOCOMMIT)

	tm = TM = time.time()
	changed = []
	for t in tasks:
		expect = set_notecount(t, t.notes, test=True)
		if not t.notes:
			if t._note_count is not None:
				setattr(t, '_note_count', None)
				changed.append(t)
				assert expect is True
			else:
				assert expect is False
			continue

		closed_notes = [n for n in t.notes if n.closed]
		open_notes = [n for n in t.notes if not n.closed]
		count = {
			'closed':       len(closed_notes),
			'open':         len(open_notes),
			'open_todo':    len([n for n in open_notes if n.type=='todo']),
			'open_sticky':  len([n for n in open_notes if n.type=='sticky']),
			'open_comment': len([n for n in open_notes if n.type=='comment'])}

		if t.note_count:
			if all([count[k]==t.note_count[k]\
					for k in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')]):
				assert expect is False
				continue
##		 [(count[k], t.note_count[k]) for k in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')]

		PRINT('task_set_note_count %s %s' % (t.projectname,t.code))
		#if t.note_count and count:
		PRINT('    old: %s' % [t.note_count.get(x) for x in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')])
		PRINT('    new: %s' % [count.get(x)        for x in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')])
		assert expect == count
		setattr(t, '_note_count', str(count))
##		if prnt:
##			try:
##				prinxt t, count
##			except:
##				prinxt 'UNICODE', t.id, count
		changed.append(t)

	PRINT('Updated note_count on %i tasks in %i seconds' % (len(changed), time.time()-tm))
	tm = time.time()

	if commit and changed:
		m.commit()
		PRINT('Comitted in %i seconds' % (time.time()-TM))

	qshot.sql.events.NO_EVENTS2 = False

def set_sequence_notecount():
	#projects_query, projects, project_ids = \
	#    _project_tasks_query('', precommit=False)
	shots = m.Shot.find(m.Shot.projectname=='sabeltann', joinedload=['sequence', 'notes'])
	seqs = dict((s.sequence_id, s.sequence) for s in shots)
	notes_by_seq = dict((s.sequence_id, []) for s in shots)

	for s in shots:
		if s.notes:
			notes_by_seq[s.sequence_id].extend(s.notes)

	for seq_id, notes in notes_by_seq.items():
		seq = seqs[seq_id]
		count = set_notecount(seqs[seq_id], notes)

def set_notecount(entity, notes, test=False):
	if not notes:
		if entity._note_count is not None:
			setattr(entity, '_note_count', None)
			return True
		else:
			return False

	closed_notes = [n for n in notes if n.closed]
	open_notes = [n for n in notes if not n.closed]
	count = {
        'closed':       len(closed_notes),
        'open':         len(open_notes),
        'open_todo':    len([n for n in open_notes if n.type=='todo']),
        'open_sticky':  len([n for n in open_notes if n.type=='sticky']),
        'open_comment': len([n for n in open_notes if n.type=='comment'])}

	if entity.note_count:
		if not all([count[k]==entity.note_count[k]\
	            for k in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')]):
			return False
	if test:
		return count
	else:
		setattr(entity, '_note_count', str(count))
		return True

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
	set_task_notecount()