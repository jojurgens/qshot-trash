import time
import qshot.sql.model as m
import qshot.sql.events

def task_set_note_count(tasks=None, commit=True, prnt=False):
	qshot.sql.events.NO_EVENTS = True
	tasks = tasks or m.Task.find(joinedload=['notes'])
	updated_count = 0
	tm = time.time()
	for t in tasks:
		if not t.notes:
			t._note_count = None
			continue
		closed_notes = [n for n in t.notes if n.closed]
		open_notes = [n for n in t.notes if not n.closed]
		count = {
		    'closed': len(closed_notes),
		    'open': len(open_notes),
		    'open_todo': len([n for n in open_notes if n.type=='todo']),
		    'open_sticky': len([n for n in open_notes if n.type=='sticky']),
		    'open_comment': len([n for n in open_notes if n.type=='comment'])}
		t._note_count = str(count)
		try:
			print t, count
		except:
			print 'UNICODE', t.id, count
		updated_count += 1
	if prnt:
		print 'Did %i tasks in %i seconds' % (updated_count, time.time()-tm)
		tm = time.time()

	if commit:
		m.Task.commit()

		if prnt:
			print 'Comitted in %i seconds' % (time.time()-tm)

	qshot.sql.events.NO_EVENTS = False


##NOTES = m.Note.find(joinedload=['tasks','assets','shots'])
##
### Yaprak: i have added about 300 frames to the last shot of the film
##for n in NOTES:
##	if not n.tasks:
##		print 'NO TASK', n.id, n.step, n.linked_entity_type, 't:',len(n.tasks), 's:', len(n.shots), 'a:', len(n.assets)
##	if not n.shots and not n.assets:
##		print 'NO SHOT/ASSET', n.id, n.step, n.linked_entity_type, 't:',len(n.tasks), 's:', len(n.shots), 'a:', len(n.assets)
##	if not n.tasks:
##		print 'NO TASKS  ', n.id, n.step, n.linked_entity_type, 't:',len(n.tasks), 's:', len(n.shots), 'a:', len(n.assets)
##	if not n.step:
##		print 'NO STEP  ', n.id, n.step, n.linked_entity_type, 't:',len(n.tasks), 's:', len(n.shots), 'a:', len(n.assets)
##	if n.step and not n.tasks:
##		print 'NO STEP  ', n.id, n.step, n.linked_entity_type, 't:',len(n.tasks), 's:', len(n.shots), 'a:', len(n.assets)



if __name__=='__main__':
	task_set_note_count()