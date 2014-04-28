import time
import qshot.lib.helpers as h
import qshot.lib.qpath.pathstr as pathstr
import qshot.sql.model as m
from qshot.sql.session import SESSION
#import qshot.sql.find
import qshot.entities.version.version as version
import qshot.sql.helpers as sqh

FLUSH = False

def get_seqnames(projectname, title=False, status=False, caller=''):
	Q = m.Sequence
	fields = [Q.id, Q.code]
	if title:
		fields.append(Q.title)
	if status:
		fields.append(Q.status)

	return Q.find_columns(fields, [Q.projectname==projectname, Q.exclude_omit()])


def find_seqs(*args, **kwargs):
	return _find_seqshot('Shot', *args, **kwargs)

def find_shots(*args, **kwargs):
	return _find_seqshot('Shot', *args, **kwargs)

def find_seqs(*args, **kwargs):
	db_entities = find._find_seqshot('Shot', *args, **kwargs)



def get_shots_in_sequences(sequences, versions=False, tasks=False, step='', assets='NOT IMPLEMENTED'):
	# quick and ugly and hacky. used by Sequence>Rv
	seq_ids = [e['id'] for e in sequences]
	seqnames = [e['code'] for e in sequences]

	shots = qshot.reader2.find_shots(
	    project = sequences[0]['projectname'],
	    step = step,
	    seqnames = [e['code'] for e in sequences],
	    joinedload=['versions']
	)
	return shots



def _add_master_version_to_shot(shots, step, inject=False):
	tm = time.time()
	if FLUSH:
		SESSION.flush()
	ids = [s['id'] for s in shots]
	versions = m.Version.find(m.Version.shot_id.in_(ids),
	                          m.Version.step==step,
	                          m.Version.master==True)
	print 'VERSION QUERY',round(time.time()-tm, 4)
	versions = [v.extract() for v in versions]

	import qshot.entities.version.summary as summary
	versions = map(summary.get_version_summary2, versions)

	versions_by_shot_id = dict((v['shot_id'],v) for v in versions)
	versions = {}
	for s in shots:
		versions[s['id']] = versions_by_shot_id.get(s['id'])
		if inject:
			s['version_latest'] = versions[s['id']]
	if FLUSH:
		SESSION.close()

	return versions


def _fetch_linked_tasks(entity_type, entity_list):
	tm = time.time()
	if FLUSH:
		SESSION.flush()
	ids = [s['id'] for s in entity_list]

	tm = time.time()
	tasks = sqh.execute(
	    ('SELECT id, code, projectname, step, status, usernames, shot_id, '
	     'start_date, due_date, duration_str, _note_count FROM `Task` '
	     'WHERE (retired != 1 OR retired IS NULL) '
	     'AND shot_id IN (%s) ORDER BY code' % ','.join(map(str, ids))))
	print 'TASK QUERY 2',round(time.time()-tm, 4), '-', len(tasks)

	tasks_by_id = {}
	for t in tasks:
		t['entity_type'] = 'Task'
		t['hello'] = '393012'
		if t['_note_count']:
			t['note_count'] = eval(t['_note_count'])
		else:
			t['note_count'] = None

		#del(t['_note_count'])
		tasks_by_id.setdefault(t['shot_id'], [])
		tasks_by_id[t['shot_id']].append(t)

	tasks = {}
	for e in entity_list:
		tasks[e['id']] = tasks_by_id.get(e['id'], [])

	if FLUSH:
		SESSION.close()
	return tasks

def count_notes(task_ids): # not in use
	sqh.execute('''SELECT Note.id, Note.type, Note.closed
	FROM Note
	INNER JOIN x_note_task
	ON x_note_task.Note_id=Note.id
	WHERE x_note_task.Task_id IN (%s)
		AND (Note.closed = 0 OR Note.closed IS NULL)''')


def find_versions(project=None, sequences=None, linked=None, text_search='',
                  joinedload=-1, conditions=None, step=''):
	import qshot.api.version as version
	import qshot.entities.version.summary as summary

	versions = version.find(extract=True, **locals())
	tm = time.time()
	versions = version.find(extract=True, **locals())
	print 'VERSION QUERY',round(time.time()-tm, 4)

	versions = map(summary.get_version_summary2, versions)

	return versions


def find_shots(conditions=None, project=None, sequences=None, linked=None,
               text_search='', joinedload=-1, **kwargs):
	tm = time.time()
	if FLUSH:
		SESSION.flush()
	#import qshot.sql._find.find_shots as find_shots
	import qshot.api.query as api_query
	if not joinedload or joinedload==-1:
		joinedload = []

	sequences = sequences or kwargs.pop('seqnames', [])

	query2 = api_query.QuerySet('Shot',
	                            conditions = conditions,
	                            project = project,
	                            sequences = sequences,
	                            linked = linked,
	                            text_search = text_search,
	                            joinedload = joinedload)
	shots = query2.all()
	print 'reader: Shot query - %i shots in %s seconds (joinedload %s)' \
	      % (len(shots), round(time.time()-tm, 4), joinedload)
	tm = time.time()


	tm = time.time()
	entities = []
	for e in shots:
		data = e.extract()
		data.update({
		    'hello': 'edkw30wm',
		    'versions': 'deferred_load',
		    'version_latest': 'deferred_load',
		    'tasks': 'deferred_load'
		})
		data['audio_offset_frames'] = data['audio_offset'] # do we neeed this?

		if data['cut_duration'] in (None, ''):
			data['seconds'] = ''
		else:
			data['seconds'] = h.sec2str(float(data['cut_duration']) / 24, shortname=True, decimals=1)
		entities.append(data)

	if 'versions' in joinedload:
		versions = _add_master_version_to_shot(entities,
		                                       kwargs.get('step', 'anim'), inject=True)


	projectname = project
	if isinstance(project, dict):
		projectname = project['code']

	if FLUSH:
		SESSION.close()
	print '   shot query done', round(time.time()-tm, 4)
	return entities


if __name__=='__main__':
	p2_shots = find_shots(project='pelle2',
	                      sequences=[{'code': u'q001.0', 'id': 912, 'title': u'intro'}],
	                      joinedload=['versions'])
	rt_shots = find_shots(project='rulletrappen',
	                      sequences=[{'code': u'q001.0', 'id': 1653L, 'title': u'intro'}],
	                      joinedload=['versions'])
	print p2_shots[0]['audio'], p2_shots[0]['audio'].exists(), '\n', rt_shots[0]['audio'], rt_shots[0]['audio'].exists()
	p2_shots