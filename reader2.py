import time
import qshot.lib.helpers as h
import qshot.lib.qpath.pathstr as pathstr
import qshot.sql.model as m
from qshot.sql.session import SESSION
import qshot.sql.find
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

	return Q.find_fields(fields, [Q.projectname==projectname, Q.exclude_omit()])


def find_seqs(*args, **kwargs):
	return _find_seqshot('Shot', *args, **kwargs)

def find_shots(*args, **kwargs):
	return _find_seqshot('Shot', *args, **kwargs)

def find_seqs(*args, **kwargs):
	db_entities = find._find_seqshot('Shot', *args, **kwargs)



##def find_assets(projectname, joinedload=None, **filters):
##	queryset = QuerySet('Asset',
##	                    project = projectname,
##	                    joinedload = joinedload,
##	                    **filters)
##	result = queryset.extract()
##	return result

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
	versions = map(_add_version_data, versions)
#	for v in version:
	#versions = [v.extract() for v in versions]
##	if not versions:
##		for s in shots:
##			s['version_latest'] = None
##			s['versions'] = []
##	else:
	versions_by_shot_id = dict((v['shot_id'],v) for v in versions)
	versions = {}
	for s in shots:
		versions[s['id']] = versions_by_shot_id.get(s['id'])
		if inject:
			s['version_latest'] = versions[s['id']]
##		version =  versions_by_shot_id.get(s['id'])
##		if not version:
##			s['version_latest'] = None
##			s['versions'] = []
##		else:
##			version = version.extract()
##			version = _add_version_data(version)
##			s['version_latest'] = version
##			s['versions'] = []
	if FLUSH:
		SESSION.close()

	return versions


def _fetch_linked_tasks(entity_type, entity_list):
	tm = time.time()
	if FLUSH:
		SESSION.flush()
	ids = [s['id'] for s in entity_list]
##	tasks = m.Task.find_fields([T.id,T.step,T.status,T.usernames,T.shot_id, T.comment],
##	                           m.Task.shot_id.in_(ids))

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
	reload(version)
	versions = version.find(extract=True, **locals())
##	import qshot.sql._find.find_shots as find_shots
##	from qshot.lib.qpath import pathstr
##
	tm = time.time()
##	if FLUSH:
##		SESSION.flush()
##
##	sequences = sequences or kwargs.pop('seqnames', [])
##
##	query = find_shots.QuerySet('Version',
##	                            project = project,
##	                            conditions = conditions,
##	                            text_search = text_search,
##	                            joinedload = joinedload)
##	query = query.query
##
##
##	if linked:
##		# This is just way too hacky and makes quries much slower, so we'll fix it
##		# soon enough. Get ALL matching shots when filtering by shot tasks
##		# versions by that
##		shots = find_shots.QuerySet('Shot',
##		                            project=project,
##		                            sequences=sequences,
##		                            linked=linked)
##		prinxt '\nSHOT QUERY',round(time.time()-tm, 4)
##		shot_ids = [s.id for s in shots]
##
##		query = query.filter(m.Version.shot_id.in_(shot_ids))
##
##	elif sequences:
##		sequences = [q['id'] for q in sequences]
##		if len(sequences)==1:
##			query = query.filter(m.Version.sequence_id == sequences[0])
##		else:
##			query = query.filter(m.Version.sequence_id.in_(sequences))
##
##	if kwargs.get('step'):
##		# just add to query for now, gotta do proper way
##		if len(kwargs['step']) == 1:
##			query = query.filter(m.Version.step==kwargs['step'][0])
##		else:
##			query = query.filter(m.Version.step.in_(kwargs['step']))
##
##	#sqh.print_query(versions)
##	versions = [v.extract() for v in query.all()]
	print 'VERSION QUERY',round(time.time()-tm, 4)
	tm = time.time()

	for v in versions:
		_add_version_data(v)
	print '_add_version_data',round(time.time()-tm, 4),'\n'

	return versions

def _add_version_data(v):
	'''Add misc qShot specific display data. This makes no sense standalone, so
	it is not part of the api'''
	def table_row(k, v):
		return ('<tr><td><b><font color="#808080">%s:</font></b></td><td>'
		        '<font color=#C0C0C0>%s</font></td></tr>') % (k, v)

	if v['size']:
		v['size'] = pathstr.size_pretty('', v['size'])


	summary_frames = [
	            table_row('Length',     v['length']),
	            table_row('Size',       v['size']),
	            table_row('Missing',    v['missing_frameranges'] or 0),
	            #table_row('Equal Length',      ('no','yes')[v.equal_length]),
	            #table_row('Overshoot',         ('no','yes')[v.overshoot is True])
	    ]
	v['_html_summary_frames'] = '<table>%s</table>' % '\n'.join(summary_frames)

	summary_dates = [
	            table_row('Age', h.time_ago(v['newest']).replace(' ago','')),
	            table_row('Oldest', '%s' % v['oldest'].strftime('%b %d, %y')),
	            table_row('Newest', '%s' % v['newest'].strftime('%b %d, %y')),

	##	        table_row('Oldest frame', '%s (%s)'\
	##	                  % (v.oldest.strftime('%b %d, %y'), h.time_ago(v.oldest))),
	##	        table_row('Newest frame', '%s (%s)'\
	##	                  % (v.newest.strftime('%b %d, %y'), h.time_ago(v.newest))),
	            #table_row('Days',  v.days),
	            #table_row('Range', '%s days' % v['age_difference']),
	            ]
	v['_html_summary_dates'] = '<table>%s</table>' % '\n'.join(summary_dates)
	return v


def find_shots(conditions=None, project=None, sequences=None, linked=None,
               text_search='', joinedload=-1, **kwargs):
	tm = time.time()
	if FLUSH:
		SESSION.flush()
	import qshot.sql._find.find_shots as find_shots
	import qshot.api.query as api_query
	if not joinedload or joinedload==-1:
		joinedload = []
##	if joinedload is None:
##		joinedload = []
##	elif joinedload == -1:
##		joinedload = ['tasks', 'versions']
	sequences = sequences or kwargs.pop('seqnames', [])

##	query = find_shots.QuerySet('Shot',
##	                            conditions = conditions,
##	                            project = project,
##	                            sequences = sequences,
##	                            linked = linked,
##	                            text_search = text_search,
##	                            joinedload = joinedload)
##	shots = query.all()
##	print 'SHOT QUERY 1: %i shots in %s seconds (joinedload %s)' \
##	      % (len(shots), round(time.time()-tm, 4), joinedload)

	query2 = api_query.QuerySet('Shot',
	                            conditions = conditions,
	                            project = project,
	                            sequences = sequences,
	                            linked = linked,
	                            text_search = text_search,
	                            joinedload = joinedload)
	shots = query2.all()
	print 'SHOT QUERY 2: %i shots in %s seconds (joinedload %s)' \
	      % (len(shots), round(time.time()-tm, 4), joinedload)


	tm = time.time()
	entities = []
	for e in shots:
		data = e.extract()
		data.update({
		    'hello': 'edkw30wm',
		    #'audio': '',
		    #'audio_offset_frames': None,
		    'versions': 'deferred_load',
		    'version_latest': 'deferred_load',
		    'tasks': 'deferred_load'
		})
		data['audio_offset_frames'] = data['audio_offset'] # do we neeed this?

		if data['cut_duration'] in (None, ''):
			data['seconds'] = ''
		else:
			data['seconds'] = h.sec2str(float(data['cut_duration']) / 24, shortname=True, decimals=1)

##		if 'versions' in data:
##			data['version_latest'] = version.get_latest_version(kwargs['step'],
##		                                                    data['versions'])
##
##			if data['versions']:
##				for v in data['versions']:
##					PATH_HACK = ''
##					if v['path_proxy']:
##						PATH_HACK = v['path_proxy']
##					else:
##						PATH_HACK = v['path_fullres']
##					v['path_full'] = PATH_HACK
##					v['path_HACK'] = '303keos'
##					v['is_proper'] = True
##		else:
		entities.append(data)

	if 'versions' in joinedload:
		versions = _add_master_version_to_shot(entities, kwargs.get('step', 'anim'), inject=True)


	#prinxt '\n\n', ('*'*80),'\n\n'
	#prinxt 'SHOT EXTRACT',round(time.time()-tm, 4)
	projectname = project
	if isinstance(project, dict):
		projectname = project['code']

##	if projectname=='knutsen':
##		for shot in entities:
##			find_shots__get_audio(projectname, shot)
##	if projectname in ('pelle2', 'rulletrappen'):
##		tm = time.time()
##		import qshot.projectpaths.projectpaths as prp
##		projectpaths = prp.ProjectPaths(projectname, projectdir='N:/'+projectname)
##		for shot in entities:
##			find_shots__get_audio(shot, projectpaths)
##		#prinxt 'SHOT AUDIO',round(time.time()-tm, 4)

	if FLUSH:
		SESSION.close()
	return entities



##def find_shots__get_audio(projectname, shot, projectpaths=None, check_file=False, setvalue=True):
##	# pelle: audio sequence
##	#
##	audio_file = "N:/knutsen/editorial/sequences/%s/audio/%s_v001.wav" % (shot['seqname'],shot['seqname'])
##	#projectpaths.get('audio_sequence', shotname=shot['code'])
##
##	if check_file:
##		if not audio_file.exists():
##			name = audio_file.stem.splitstr('.')
##			audio_file = Path(audio_file.parent, ('_'.join(name) + audio_file.ext))
##			if not audio_file.exists():
##				audio_file = 'AUDIO NOT FOUND'
##
##	if setvalue:
##		shot['audio'] = audio_file
##		shot['audio_offset_frames'] = shot['edit_in']
##
####	if shot['version_latest']:
####		shot['version_latest']['audio'] = audio_file
####		shot['version_latest']['audio_offset_frames'] = shot['edit_in']
##
##
##	return {
##        'audio': audio_file,
##        'audio_offset_frames': shot['edit_in']
##    }

##def p2shotAUdio(projectpaths):
##	import qshot.sql.events
##	qshot.sql.events.NO_EVENTS = True
##	from qshot import Path
##	SHOTS = m.Shot.find(m.Shot.projectname=='pelle2', joinedload=['versions'])
##	for shot in SHOTS:
##		audio_file = projectpaths.get('audio_sequence', shotname=shot['code'])
##
##		if not audio_file.exists():
##			name = Path(audio_file).stem.split('.')
##			audio_file = Path(audio_file.parent, ('_'.join(name) + audio_file.ext))
##			if not audio_file.exists():
##				audio_file = 'AUDIO NOT FOUND'
##
##		#if setvalue:
##		shot.audio = audio_file
##		shot.audio_offset = shot['edit_in']
##		#prinxt shot['audio'], shot['audio_offset']
##		for v in shot.versions:
##			v.audio = audio_file
##			v.audio_offset = shot['edit_in']
##	m.Shot.commit()
##
##if __name__=='__main__':
##	import qshot.projectpaths.projectpaths as prp
##	projectpaths = prp.ProjectPaths('pelle2', projectdir='N:/pelle2')
##	p2shotAUdio(projectpaths)
##	shots = m.Shot.find(m.Shot.projectname=='rulletrappen', joinedload=['versions'])
##	for s in shots:
##		audio = r"N:/rulletrappen/editorial/sequences/q001.0/audio/%s.0_v01.wav" % s.code
##		#s.audio = audio
##		#s.audio_offset = s.edit_in
##		for v in s.versions:
##			v.audio = audio
##			v.audio_offset = s.edit_in
##	m.Shot.commit()


##if __name__=='__main__':
##	tm = time.time()
##	shots = find_shots(project='solan', sequences=['q012.0'])
##	prinxt time.time()-tm
##
##	versions = find_versions(project = 'pelle2',
##	                         step = 'comp',
##	                         seqnames = [u'q018.0'],
##	                         joinedload = ['tasks', 'versions'],
##	                         linked = {
##	                             'Task': {'operator': 'or',
##	                                      'conditions': [
##	                                          {'operator': 'and',
##	                                           'conditions': [
##	                                               ['status', 'is', [{'entity_type': 'Status', 'code': 'apr', 'id': 8}]],
##	                                               ['step', 'is', 'comp'],
##	                                               ['projectname', 'is', u'pelle2'],
##	                                               ['link_type', 'is', 'Shot']]}]}})
##	versions


##if __name__=='__main__':
##	import qshot.sql.events
##	qshot.sql.events.NO_EVENTS = True
##	from qshot import Path
##	SHOTS = m.Shot.find(m.Shot.projectname=='solan', joinedload=['versions'])
##	for s in SHOTS:
##		audio = Path(r"N:\solan\editorial\sequences\%s\audio\%s_h06_t06.wav" % (s.seqname, s.code))
##		if not audio.exists():
##			prinxt 'missing', audio
##			continue
##		#s.audio = audio
##		for v in s.versions:
##			v.audio = audio
##		m.Shot.commit()
##		prinxt s, audio

if __name__=='__main__':
	p2_shots = find_shots(project='pelle2',
	                      sequences=[{'code': u'q001.0', 'id': 912, 'title': u'intro'}],
	                      joinedload=['versions'])
	rt_shots = find_shots(project='rulletrappen',
	                      sequences=[{'code': u'q001.0', 'id': 1653L, 'title': u'intro'}],
	                      joinedload=['versions'])
	print p2_shots[0]['audio'], p2_shots[0]['audio'].exists(), '\n', rt_shots[0]['audio'], rt_shots[0]['audio'].exists()
	p2_shots