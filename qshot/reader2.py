"""
Manages communication between the qShot gui and the api.
All requests should go through here
"""

import time
import qshot
import qshot.config as CONFIG
import qshot.api.query as api_query
import qshot.api.find as api_find
import qshot.api.project as api_project
import qshot.lib.helpers as h
import qshot.lib.qpath.pathstr as pathstr
import qshot.sql.model as m
from qshot.sql.session import SESSION
import qshot.config_tasks as cnft
import qshot.sql.helpers as sqh
import qshot.reader_new as read3

NO_VALUE = qshot.NO_VALUE
COUNT_CALLS = 0
if 1:
	def GET_FUCKSHIT(entity_type, project, filters,
	                 joinedload=None,
	                 step='',
	                 LOAD_ID=None,
	                 limit=CONFIG.TASK_TOTAL,
	                 caller=''):
		global COUNT_CALLS
		COUNT_CALLS += 1
		print "\n%s  GET_FUCKSHIT" % COUNT_CALLS
		caller += 'reader.GET_FUCKSHIT > '

		if filters == -1: # no_value break
			print 'Warning: load filters not set'
			'no_value break'
			filters = {}
		elif filters == NO_VALUE:
			print 'Warning: load filters not set'
			filters = {}
		filters = filters or {}

		if project == 'Qvisten': # hack
			project = 'All'

		if isinstance(project, basestring):
			projectname = project
		else:
			projectname = project['code']

		# SHOT
		if entity_type=='Shot':
			result = read3.find_shots(project = projectname,
			                               joinedload = joinedload,
			                               step = step,
			                               called_from = caller,
			                               #LOAD_ID = LOAD_ID,
			                               **filters)
		# SEQUENCE
		elif entity_type=='Sequence':
##			X_queryset = api_query.QuerySet(entity_type,
##			            project = projectname, joinedload = joinedload, **filters)
##
##			X_records = X_queryset.query.all()
##			X_result = [e.extract() for e in X_records]

			result = api_find.fancyfind('Sequence', projectname=projectname)
			result._SHITFUCK_ITER_HACK = True
			result.execute(True, caller)
			_fetch_linked_tasks('Sequence', result, inject=True)

##			assert len(X_records) == result.length()

		# TAKE
		elif entity_type=='Take':
			raise Exception('NEW STYLE FUCKMONKEY')

		# VERSION
		elif entity_type=='Version':
			result = read3.find_versions(project=projectname, **filters)

		# PROJECT
		elif entity_type=='Project':
			import qshot.entities.project.find as f
			result = f.find(filters)

		# TASK
		elif entity_type=='Task':
			result = find_tasks_new(filters, limit)

		# ASSETFILE
		elif entity_type=='Assetfile':
			import qshot.api.gallery as api_gallery
			result_api = api_gallery.find_______REFACTOR_FUCKBANANA(**filters)
			return result_api

		# OTHERS
		else:
			if isinstance(filters, int):
				print 'WARNING: filters is int'
				filters = {}
			if entity_type=='Scene':
				joinedload = ['tasks']
			queryset = api_query.QuerySet(entity_type,
		                                  project = projectname,
		                                  joinedload = joinedload,
		                                  **filters)

			records = queryset.query.all()
			result = [e.extract() for e in records]

			# temp hack here, haha
			for i, e in enumerate(result):
				for k, v in e.items():
					if 'path' in k and isinstance(v,basestring) \
					   and '\\' in v and not v.startswith('\\'):
						e[k] = v.replace('\\','/')
		return result


"""
def get_seqnames_OLD(projectname, title=False, status=False, caller=''):
	# onl used by EntityPage.get_sequences()
	Q = m.Sequence
	fields = [Q.id, Q.code]
	if title:
		fields.append(Q.title)
	if status:
		fields.append(Q.status)
	if projectname=='solan2':
		fields.append(Q.old_name)
	return Q.find_columns(fields, [Q.projectname==projectname, Q.exclude_omit()])
"""

def get_seqnames(projectname, title=True, status=True, task_status='',
                 order_by='code', caller=''):
	# onl used by EntityPage.get_sequences()
	Q, T = m.Sequence, m.Task
	fields = [Q.id, Q.code]
	if title:
		fields.append(Q.title)
	if status:
		fields.append(Q.status)
	if projectname=='solan2':
		fields.append(Q.old_name)

	seqs = Q.find_columns(fields, [Q.projectname==projectname, Q.exclude_omit()])
	if task_status and task_status!='all':
		tasks = T.find_columns([T.sequence_id, T.status],
		                       [T.projectname==projectname,
		                        T.step==task_status,
		                        T.sequence_id != None])
		tasks = dict((t['sequence_id'],t['status']) for t in tasks)
		for q in seqs:
			q['status'] = tasks.get(q['id'])

	if order_by == 'status':
		ordered = []
		for q in seqs:
			status = cnft.STATUSES.get(q['status'])
			ordered.append([status.weight, q])
		seqs = [x[1] for x in sorted(ordered)]
	for q in seqs:
		q['entity_type'] = 'Sequence'
	return seqs
	q1
"""

if __name__=='__main__':
	get_seqnames('solan2', task_status='shoot')

### DONT THINK ANY OF THIS IS USED NOW:
##'''
### this was in dev
##"""
##def get_shots_in_sequences(sequences, versions=False, tasks=False, step='', assets='NOT IMPLEMENTED'):
##	# Only used by Sequence>Rv
##	# quick and ugly and hacky.
##	shots = find_shots(
##	              project = sequences[0]['projectname'],
##	              step = step,
##	              seqnames = [e['code'] for e in sequences],
##	              joinedload=['versions'])
##	return shots
##"""
### copied over from stable
##def get_shots_in_sequences(sequences, versions=False, tasks=False, step='', assets='NOT IMPLEMENTED'):
##	# Only used by Sequence>Rv, knutsen\export_sequence_quicktimes.py
##	# quick and ugly and hacky AND FUCKING BROKEN
##
##	sequences = sequences or []
##	fancyfilters = ['seqname','is',[q['code'] for q in sequences]]
##
##	shots = read3.find_shots(
##	              fancyfilters =fancyfilters,
##	              project = sequences[0]['projectname'],
##	              step = step,
##	              #seqnames = [e['code'] for e in sequences],
##	              joinedload=['versions'])
##	return shots
##
##
##def get_shots_in_sequences_NOT_SO_BROKEN(sequences):
##	# Only used by Sequence>Rv, knutsen\export_sequence_quicktimes.py
##	# quick and ugly and hacky AND FUCKING BROKEN
##
##	sequences = sequences or []
##	fancyfilters = ['seqname','is',[q['code'] for q in sequences]]
##
##	shots = read3.find_shots(
##	              fancyfilters =fancyfilters,
##	              project = sequences[0]['projectname'],
##	              step = step,
##	              #seqnames = [e['code'] for e in sequences],
##	              joinedload=['versions'])
##	return shots
##'''
##
def _fetch_linked_tasks(entity_type, entity_list, inject=False):
	# used by EntityGrid._load_progressively()
	if not entity_list:
		return []

	if isinstance(entity_list, list):
		ids = [s['id'] for s in entity_list] # iter query
	else:
		ids = [s['id'] for s in entity_list.raw] # iter query

	if not ids:
		if inject:
			for e in entity_list:
				e['tasks'] = []
		return []

	link_id_column = '%s_id' % entity_type.lower()

##	# /*updated_by_str, updated_at */
##	query = ('SELECT id, projectname, step, status, usernames, {link_id_column}, _metadata, '
##	         'start_date, due_date, duration_str, duration, bid_days, _note_count, worked, remaining '
##	         'FROM `Task` '
##	         'WHERE retired = 0 '
##	         'AND {link_id_column} IN ({ids}) ORDER BY code').format(
##	                                            link_id_column = link_id_column,
##	                                            ids = ','.join(map(str, ids)))
##	tm = time.time()
##	tasks1 = sqh.execute(query)
##	print 'TASK QUERY:', round(time.time()-tm, 3),

	query = ('SELECT id, step, status, usernames, {link_id_column}, remaining, '
	         '_note_count, bid_days, projectname '
	         'FROM `Task` '
	         'WHERE retired = 0 '
	         'AND {link_id_column} IN ({ids}) ORDER BY code').format(
	                                            link_id_column = link_id_column,
	                                            ids = ','.join(map(str, ids)))
	tm = time.time()
	tasks = api_find.execute_query(query,
	                               called_from='reader._fetch_linked_tasks #348239')
##	print round(time.time()-tm, 3)

	tasks_by_id = {}
	for t in tasks:
		t['entity_type'] = 'Task'
		t['hello'] = '393012'
		if t['_note_count']:
			t['note_count'] = eval(t['_note_count'])
		else:
			t['note_count'] = None

		tasks_by_id.setdefault(t[link_id_column], [])
		tasks_by_id[t[link_id_column]].append(t)

	tasks = {}
	for e in entity_list:
		tasks[e['id']] = tasks_by_id.get(e['id'], [])
		if inject:
			e['tasks'] = tasks_by_id.get(e['id'], [])

	return tasks

def _fetch_more_taskdata(task_id):
	query = ('SELECT code, _metadata, '
	         'start_date, due_date, duration_str, duration, worked, remaining '
	         'FROM `Task` WHERE id = %i ' % task_id)
	return sqh.execute(query)[0]




def count_notes(task_ids): # not in use
	sqh.execute('''
	SELECT Note.id, Note.type, Note.closed
	    FROM Note
	    INNER JOIN x_note_task
	    ON x_note_task.Note_id=Note.id
	    WHERE x_note_task.Task_id IN (%s)
	        AND (Note.closed = 0 OR Note.closed IS NULL)''')


##def find_versions(project=None, sequences=None, linked=None, text_search='',
##                  joinedload=qshot.NO_VALUE_WHY, conditions=None, step='', uid=None):
##	return read3.find_versions(**locals())


def find_takes(fancyfilters=None,
               text_search='', joinedload=-1):
	import qshot.scratch as scratch
	return scratch.find_takes(fancyfilters, joinedload)


def find_tasks_new(filters, limit=CONFIG.TASK_TOTAL):
	return read3.find_tasks(filters, limit=limit)


from UserList import UserList
class QueryResult(UserList):
	def __init__(self, result):

		defaults = {'api_version': 1,
		            'args': None,
		            'count': None,
		            'data': None,
		            'datatype': 'dict',
		            'limit': 0,
		            'load_id': None,
		            'offset': 0,
		            'query': None,
		            'records': None,
		            'start_date': None,
		            'end_date': None,
		            'statement': '',
		            'time': None,
		            'total_count': None}
		for k,v in defaults.items():
			if k not in result:
				result[k] = v
		if not result['count'] and result['data']:
			result['count'] = len(result['data'])
			if not result['total_count']:
				result['total_count'] = result['count']

		self.__dict__ = result