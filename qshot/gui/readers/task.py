"""

			sort_column = dconf.playback_by_date__order_by.getconf(entities[0]['projectname'])
			exclude_steps = dconf.playback_by_date__exclude_steps.getconf(entities[0]['projectname'])
			shot_versions = sorted(shot_versions, key=lambda v: v['newest'])

			# Exclude a few steps we don't want to show by default when
			# showing by date (vfx, assetsim, etc)
			shot_versions = [v for v in shot_versions_all
		                     if v['step'] not in exclude_steps]
			if not shot_versions:
				# Oh darn, we have nothing to show. Very well, show the
				# ignored suckers after all then
				shot_versions = shot_versions_all



			sort_column = dconf.playback_by_date__order_by.getconf(entities[0]['projectname'])
			exclude_steps = dconf.playback_by_date__exclude_steps.getconf(entities[0]['projectname'])
				shot_versions = sorted(shot_versions, key=lambda v: v['newest'])

				# Exclude a few steps we don't want to show by default when
				# showing by date (vfx, assetsim, etc)
				shot_versions = [v for v in shot_versions_all
				                 if v['step'] not in exclude_steps]
				if not shot_versions:
					# Oh darn, we have nothing to show. Very well, show the
					# ignored suckers after all then
					shot_versions = shot_versions_all


		if data['projectname'] not in ('kongsberg_uae','elias'):# dbconfig
			# Show the thumbnails embedded in Shot record, not the thumbnail for
			# whichever version is loaded subsequently
			pass
		else:
		 .>>

		if dconf.shotlist_load__defer_thumbnails.getbool(data['projectname']):
			# Show the thumbnails embedded in Shot record, not the thumbnail for
			# whichever version is loaded subsequently
			pass
		else:
			data['thumbnail'] = 'deferred'
			try:
				if sequences:
"""
from __future__ import print_function, division
import time
import datetime as dt

import qshot
from qshot import api, constants as c
import qshot.config as CONFIG
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.config.tasks as config_tasks
import qshot.reader_new as read3
from qshot import loggers
PRTIME= loggers.print_timing

_NO_VALUE = qshot._NO_VALUE
import qshot.config.dbconfig as dconf
if 1:
	def __GET_FUCKSHIT(entity_type, project, filters,
	                 step = '',
	                 limit = None,
	                 caller = '',
	                 query_name = ''):
		caller += 'reader.GET_FUCKSHIT > '
		if not qshot.DEBUGMODE:
			sqh.replace_sessions(caller='GET_FUCKSHIT', print_=False, _log_warning=False) # reconnect before running main QShot gui load

		if entity_type == 'Config':
			return get_dbconfig(filters)

		if filters == -1: # no_value break
			print('Warning: load filters not set')
			# no_value break
			filters = {}
		elif filters == _NO_VALUE:
			print('Warning: load filters not set')
			filters = {}
		filters = filters or {}

		##if project == 'Qvisten': # hack
		##	project = 'All'

		if isinstance(project, basestring):
			projectname = project
		else:
			projectname = project['code']

		# SHOT
		if entity_type=='Shot':
			try:
				result = read3.find_shots(project = projectname,
										  caller = caller,
										  query_name = query_name,
										  **filters)
			except TypeError:
				# Slate shot tab fail
				result = read3.find_shots(project = projectname,
										  caller = caller,
										  query_name = query_name,
										  conditions=filters)


		elif entity_type in (qshot.constants.CUTLIST_PAGETYPE,
		                     qshot.constants.PLAYLIST_PAGETYPE):
			result = read3._find_play_cut_items(entity_type=entity_type,
			                                    conditions = filters,
			                                    project = projectname,
			                                    caller = caller,
			                                    query_name = query_name)
		# SEQUENCE
		elif entity_type=='Sequence':
			result = api._gui_find('Sequence', filters,
			                       projectname = projectname,
			                       query_name=query_name)
			result.execute(True, caller)

		# TAKE
		elif entity_type=='Assetfile':
			import qshot.reader4 as read4 # FUCK! Gotta lazy import this cause it sets qshot._QGRID_ENTITY to False
			result = read4.find_gallery(project = projectname,
			                            caller = caller,
			                            query_name = query_name,
			                            **filters)

		# ASSETFILE
		elif entity_type=='Take':
			raise Exception('NEW STYLE FUCKMONKEY')

		# VERSION
		elif entity_type=='Version':
			# 2015-12-28 - pray that we dont need projectname, cause Task page
			# doesn't have it - project=projectname,
			if 'project' not in filters:
				filters['project'] = project
			result = read3.READ_find_versions(filters, query_name=query_name)

		# PROJECT
		elif entity_type=='Project':
			from qshot.entities.project.find import find_project
			result = find_project(filters, query_name=query_name, map_entity=True)

##		# TASK
##		elif entity_type=='Task':
##			result = read3.find_tasks(filters, limit=limit, query_name=query_name)

		# ASSETFILE
		elif entity_type==qshot.constants.GALLERY:
			result = api.gallery.find_galleryitems(query_name=query_name,
			                                       resolve_relation_names=True,
			                                       **filters)#query_name = 'GET_FUCKSHIT Gallery',

		elif entity_type=='Computer':
			import qshot.entities.computer.page.computer_load as computer_load
			result = computer_load.load(filters, query_name=query_name)

		elif entity_type=='Work':# and filters.get('FILEMAKER_SHITHACK'):
			shithack = get_fmhours_normalized(filters)
			return shithack

		# OTHERS
		else:
			if entity_type=='Render':
				# hack - qshot/entities/render folder name doesnt match name of table
				entity_type='Renderjob'

			if filters.get('custom_search_filter'):
				qshot.RAISE_HELL('custom_search_filter')

			if not filters and not projectname:
				raise qshot.exc.FilterError('This would have been a biiiiig query. Try some filters!')

			args = {'query_name': query_name}
			from qshot.sql.schema import SCHEMA
			if ('projectname' in SCHEMA[entity_type]
				and entity_type not in ('TaskWork', 'Qa_activities', 'Qa_hours')):
				args['project'] = projectname # dbconfig

			result = api._gui_find(entity_type, filters, **args)

		return result

def __get_fmhours_normalized(filters):
	for clause in filters.get('conditions', {}).get('conditions', []):
		filtrs = clause['conditions']
		for shitfuck in filtrs:
			if isinstance(shitfuck, (tuple, list)):
				if shitfuck[0]=='fm_activity_label':
					shitfuck[0] = 'activity_label'
				elif shitfuck[0]=='fm_project_name':
					shitfuck[0] = 'project_name'
				elif shitfuck[0]=='fm_username':
					# Whatever.. deal with this later, man
					stupidquery = ("SELECT fm FROM User"
						           " WHERE fm_nickname IN ('%s')"
						           % "', '".join([x for x in shitfuck[2]]))
					fm_id_hack = api.execute_query(stupidquery)
					if fm_id_hack:
						shitfuck[0] = 'sheet_employee_id'
						shitfuck[2] = [x['fm'] for x in fm_id_hack]

	import qshot.apps.fmsync.filemaker as fm
	args = {
	    'filters': filters.get('conditions'),
	    'use_test_db': filters.get('use_test_db', False),
	    'filter_days': filters.get('filter_days')
	}
	hours = fm.normalize_hours(**args)
	for hr in hours:
		hr['id'] = hr['fm'] + (hr['day'] / 100)
		#hr['id'] = (hr['fm'] * 100000) + hr['day']
	return hours


def __get_dbconfig(filters):
	query = 'SELECT * FROM Config WHERE retired=0'
	predicates = []
	if filters and filters.get('text'):
		if filters['column']:
			predicates.append("%s LIKE '%%%s%%'" % (filters['column'], filters['text']))
		else:
			for k in ('projectname','category','code','description','value'):
				predicates.append("%s LIKE '%%%s%%'" % (k, filters['text']))
			#query += ' OR '.join(predicates)
	if predicates:
		query += ' AND ' +  ' OR '.join(predicates)

	data = api.execute_query(query)
	for d in data:
		d['entity_type'] = 'Config'
	return data

def __get_seqnames(project, task_status='',
                 order_by='code', show_omit=False):
	# only used by SeqListWidget.fetchSequences()
	#sqh.replace_sessions(caller='get_seqnames') # reconnect before fetching seqnames
	if isinstance(project, basestring):
		project = api.resolve(project)
	project_id = project['id']

	Q, T = m.Sequence, m.Task
	columns = [Q.id, Q.code, Q.sequence_type, Q.title, Q.status]
	if order_by not in ('code', 'name', '', None):
		columns.append(getattr(Q, order_by))

	seq_shot_query = Q.query(*columns).filter(Q.project_id==project_id)
	if not show_omit:
		seq_shot_query = seq_shot_query.filter(m.or_(Q.status!='omt', Q.status==None))

	seqs = api.execute_query(sqh.format_query(seq_shot_query),
	                         query_name = 'q::reader.get_seqnames')

	if task_status and task_status!='all':
		task_query = (Q.query(T.sequence_id, T.status)
		               .filter(T.project_id==project_id,
		                       T.step==task_status,
		                       T.sequence_id!=None)
		               .group_by(T.id)) # fuck slow on Julija's machine if not grouping!

		tasks = api.execute_query(sqh.format_query(task_query),
		                          query_name = 'q::reader.get_seqnames (task_query)')
		tasks = dict((t['sequence_id'],t['status']) for t in tasks)
		for q in seqs:
			q['status'] = tasks.get(q['id'])

	if order_by == 'status':
		ordered = []
		for q in seqs:
			status = config_tasks.STATUSES.get(q['status'])
			ordered.append([status.weight, q])
		seqs = [x[1] for x in sorted(ordered)]
	elif order_by not in ('code','name','',None):
		seqs = sorted(seqs, key=lambda x: x[order_by])
	#   FIXME: Human sort seqs by name
	#	nicesort = h.natural_sort([x['code'] for x in self.sequences])

	for q in seqs:
		q['entity_type'] = 'Sequence'
		if not q['status']:
			q['status'] = 'wtg'
		#q['project'] = project
	return seqs


def __x__________________________________________________________________(x): x


def find_tasks(filters, limit=None, query_name=''):
	"""Used by task page"""
	if isinstance(filters, list):
		filters = {'conditions': {'conditions': filters, 'operator': 'all'}}
	else:
		filters = {'conditions': filters['conditions'],
			       'dates':       filters.get('dates'),
			       'text_search': filters.get('text_search')}

	tasks = api._gui_find('Task',
	                      caller='reader.find_tasks',
	                      query_name=query_name,
	                      **filters)
	if CONFIG.TASK_LIMIT_BANG:
		if limit and taskquery.count > limit:
			taskquery.count.limit(limit)
			taskquery.count._queryset.query.count()
	tm = time.time()

	if tasks:
		tasks_by_linktype = {}
		for t in tasks:
			ltyp = t['link_type']
			tasks_by_linktype.setdefault(ltyp, [])
			tasks_by_linktype[ltyp].append(t)

		for ltyp, tasks_of_type in tasks_by_linktype.items():
			if ltyp in ('stupid_tasknote_hack', 'Shot'):
				taskworks = {}
			else:
				taskworks = _get_taskworks(ltyp, tasks_of_type)

			for t in tasks_of_type:
				taskworks_for_this_task = taskworks.get(t['id'], [])
				merged = _merge_qore_triptex_hours(t, taskworks_for_this_task)
				t.update(merged)

	return tasks

# unittest 78393
# Called by _TaskMixin.fetch_tasks
def _fetch_linked_tasks(link_type,
                        entity_list,
                        step = None,
                        status = None,
                        user = None,
                        inject = False,
                        columns = None,
                        caller = '',
                        prnt = False,
                        _return_locals = False):
	# used by EntityGrid._load_progressively()
	tm = time.time()

	# caller is expecting list of tasks to inject on each selected entity, so we need to make sure that it returns something for every entity - even if nothing found
	tasks_by_entity = dict((x['id'], []) for x in entity_list)
	empty_return = {'tasks_by_entity': tasks_by_entity}

	if not entity_list:
		return empty_return
	if caller not in ('_TaskMixin.fetch_tasks','PageGrid._loadTasks',
	                  'Gid._loadProgressively',
	                  'conform.load_edl._load_tasks',
	                  '_loadProgressively (instaLoadTasks)'):
		caller # breakpoint 2015-04-27

	if entity_list\
	   and (isinstance(entity_list[0], dict)\
	        or 'Entity' in unicode(entity_list[0])):
		ids = [int(x['id']) for x in entity_list]
	elif isinstance(entity_list[0], (int, long)):
		ids = map(int, entity_list)
	else:
		raise TypeError('entity_list must be dict, EntityList, list of entities or ids')

	if inject:
		for e in entity_list:
			e['tasks'] = []
	if not ids:
		return empty_return
	del empty_return

	link_id_column = '%s_id' % link_type.lower()

	if columns=='all':
		columns = '*'
	elif isinstance(columns, (list,tuple)) and columns:
		columns = ','.join(columns)
	elif not columns:
		columns = ('id, code, step, status, usernames, %s, status_changed,'
		           ' status_changed_by, _note_count, projectname,'
		           ' bid_days, days_adjust, %s, %s'
		           % (link_id_columnm, c.TASK_OLDWORKED, c.TASK_OLDREMAIN))
		if link_type=='Shot':
			columns += ', sequence_id'

	if step is not None:
		if isinstance(step, (list,tuple)):
			step = 'AND step in (%s)' % ("'" + "', '".join(step) + "'")
		else:
			step = "AND step = '%s'" % step
	else:
		step = ''

	if status is not None:
		if isinstance(status, (list,tuple)):
			status = 'AND status in (%s)' % ("'" + "', '".join(status) + "'")
		else:
			status = "AND status = '%s'" % status
	else:
		status = ''

	query = ('SELECT {columns} '
	         '\n FROM `Task`'
	         '\n WHERE retired = 0'
	         '\n {step}'
	         '\n {status}'
	         '\n AND {link_id_column} IN ({ids}) ORDER BY code').format(
	             columns = columns,
	             step = step,
	             status = status,
	             link_id_column = link_id_column,
	             ids = ','.join(map(str, ids)))
	query = query.replace('\n \n','\n')
	tm = time.time()
	tasks = api.execute_query(query, query_name = 'q::reader._fetch_linked_tasks #348239')
	if prnt:
		print('* Linked tasks query', round(time.time()-tm, 3))
	#if not tasks:
	#	for e in entity_list:
	#		e['']
    #
		if tasks:
			taskworks, shots_seqs = _get_taskworks(link_type, tasks)

	entity_list = dict((x['id'],x) for x in entity_list)
	for t in tasks:
		parent_entity = entity_list[t[link_id_column]]
		if '_note_count' in t:
			note_count = (eval(t['_note_count'])
			              if t['_note_count'] else None)
		else:
			note_count = None

		t.update({
		    'entity_type': 'Task',
		    'hello':       '393012',
		    'note_count':   note_count,
		    'projectname':  parent_entity['projectname'],
		    'project':      parent_entity['project'],
		    'link_type':    link_type,
		    'entity':       parent_entity,
		    #'link_id':      parent_entity['id'],
		    link_type.lower()+'name': parent_entity['code'], # shotname, seqname, assetname etc
		    #'------891st34---'+link_type.lower(): parent_entity # shot, sequence, asset, etc
		})
		if taskworks:
			if t['link_type'] in ('Asset', 'Sequence'):
				task_timelogs = taskworks.get(t['id'], [])
			else:
				# The timelogs are linked to sequence tasks, while here we're dealing
				# with tasks linked to shots. We need to find all corresponding shot
				# tasks for shots in each sequence
				sequence_id = shots_seqs[t['shot_id']] # dict saved above of shots/seqs
				key = (sequence_id, t['step'])
				task_timelogs = taskworks.get(key, [])

			# Evil Tripletex/Qore hack
			merge_hours = _merge_qore_triptex_hours_on_linked_tasks(t, task_timelogs)
			t.update(merge_hours)
		else:
			# 2020-02
			# This is an older task with Tripletex days only
			# Add columns excpected by TaskSummary delegate
			whored, remaining = t['worked'] or 0, t['remaining'] or 0
			ugly_merge_placeholder = {
			    'timelogs':     [],
			    'worked1_hours':      whored * 7.5,
			    'worked2_hours':      whored * 7.5,
			    'worked1_days':       whored,
			    'worked2_days':       whored,
			    'worked_total_hours': whored * 7.5,
			    'worked_total_days':  whored,
			    'remain_total_hours': remaining * 7.5,
			    'remain_total_days':  remaining
			}
			t.update(ugly_merge_placeholder)

		#tasks_by_entity.setdefault(parent_entity['id'], [])
		tasks_by_entity[parent_entity['id']].append(t)

		if inject:
			parent_entity['tasks'] = tasks_by_entity.get(parent_entity['id'], [])

	for id in entity_list.keys():
		if id not in tasks_by_entity:
			tasks_by_entity[id] = []

	result = {'data':     tasks,
	          'tasks_by_entity': tasks_by_entity,
	          'columns':  columns,
	          'querystr': query,
	          'timing':   time.time()-tm,
	          'date':     dt.datetime.now(),
	          'count':    len(tasks),
	          'hello':    '093kspuja'

		}
	return result


def _get_taskworks(link_type, tasks):
	if not tasks:
		return {}, None
	if link_type in ('Sequence', 'Asset'):
		taskwork_query = ('SELECT id, hours, comment, username, date, task_id'
		                  ' FROM TaskWork WHERE task_id IN (%s)'
		                  % ', '.join([ str(t['id']) for t in tasks]))
		taskworklist = api.execute_query(taskwork_query, query_name='q::reader._fetch_linked_tasks #32627')
		taskworks = {}
		for tw in taskworklist:
			taskworks.setdefault(tw['task_id'], [])
			taskworks[tw['task_id']].append(tw)

		return taskworks
	else:
		shots_seqs, taskworks = _get_seqshot_taskworks(tasks)
		return (taskworks, shots_seqs)

def _get_seqshot_taskworks(tasks):
	# taskworks are linked to seqs, so we need an extra query here, damnit
	steps = list(set(t['step'] for t in tasks))
	shot_ids = list(set(t['shot_id'] for t in tasks))

	# I'm too busy and lazy to do this with a join query at the moment
	# so first get the seqs that these shots
	seq_shot_query = ('SELECT sequence_id, id FROM Shot WHERE id IN (%s)'
					  % ', '.join(map(str, shot_ids)))
	seqs_shots = api.execute_query(seq_shot_query)
	seq_ids = list(set([str(s['sequence_id']) for s in seqs_shots]))
	shots_seqs = {s['id']: s['sequence_id'] for s in seqs_shots}

	# Then get the seq tasks, since timelogs are connected to the seq tasks,
	# not the shot tasks that we are dealing with here
	#taskwork_query = ("SELECT id, hours, comment, username, date, task_id"
	#				  " FROM TaskWork WHERE sequence_id IN (%s) AND step IN ('%s')"
	#				  %  (", ".join(seq_ids), "', '".join(steps)))
	seqtask_query = ("SELECT id FROM task"
					 " WHERE sequence_id IN (%s) AND step IN ('%s')"
					  %  (", ".join(seq_ids), "', '".join(steps)))
	seqtasks = api.execute_query(seqtask_query,
								 query_name = 'q::reader._fetch_linked_tasks #32628')
	if not seqtasks:
		return [], {}

	taskwork_query = ("SELECT tw.id, tw.hours, tw.comment, tw.username, tw.date,"
					  " tw.task_id, tw.groupname, tw.step, tw.code, t.sequence_id"
					  " FROM TaskWork AS tw, Task AS t"
					  " WHERE tw.task_id=t.id AND task_id IN (%s)"
					  %  ', '.join([str(t['id']) for t in seqtasks]))
	seq_timelogs = api.execute_query(taskwork_query,
									 query_name = 'q::reader._fetch_linked_tasks #32627')

	taskworks = {}
	for tl in seq_timelogs:
		key = (tl['sequence_id'], tl['step'])
		taskworks.setdefault(key, [])
		taskworks[key].append(tl)
	return shots_seqs, taskworks




def _merge_qore_triptex_hours_on_linked_tasks(t, task_timelogs):
	"""
	This code is a bucket of evil, due to the change from Tripletex to Qore
	for logging hours in 2021. We need to display data from Tripletex on
	older projects, from Triplete AND Qore on Kardemommeby, and then from
	Qore only on newer projects.
	"""
	worked1 = (t['worked'] or 0) * 7.5
	if 1:#task_timelogs:
		worked2 = sum([(tw['hours'] or 0) for tw in task_timelogs])
		remain2_days = (t['bid_days'] or 0) + (t['days_adjust'] or 0) - ((worked1 + worked2) / 7.5)
		values = {
			'timelogs':     task_timelogs,
			'worked1_hours': worked1,
			'worked2_hours': worked2,
			'worked1_days': worked1 / 7.5,
			'worked2_days': worked2 / 7.5,
			'worked_total_hours': worked1 + worked2,
			'worked_total_days': (worked1 + worked2) / 7.5,
			'remain_total_hours': remain2_days * 7.5,
			'remain_total_days': remain2_days}
	##else:
	##	worked2 = worked1
	##	remain2_days = (t['remaining'] or 0)# / 7.5
	##	values = {
	##		'timelogs':     task_timelogs,
	##		'worked1_hours': worked1,
	##		'worked2_hours': worked2,
	##		'worked1_days': worked1 / 7.5,
	##		'worked2_days': worked2 / 7.5,
	##		'worked_total_hours': worked1 + worked2,
	##		'worked_total_days': (worked1 + worked2) / 7.5,
	##		'remain_total_hours': remain2_days * 7.5,
	##		'remain_total_days': remain2_days}
	return values
_merge_taskwork_data = _merge_qore_triptex_hours_on_linked_tasks

HRS_PER_DAY = 7.5
def _merge_qore_triptex_hours(t, task_timelogs):
	total_bid = t['bid_days'] or 0 + (t['days_adjust'] or 0)

	# old tripletex `worked` is given in days FOR FUCKS SAKE
	worked1_days = (t[c.TASK_OLDWORKED] or 0)
	worked1_hours = worked1_days * HRS_PER_DAY # we need hours here for debug
	remain1_days = total_bid - worked1_days # Just kill me now
	remain1_hours = remain1_days / HRS_PER_DAY # Alas, this fucktard column is in days as well

	if task_timelogs:
		# While with the funcky new Arntzen system, we have hours - since we
		# track hours, not days in Qore. Just too bad that idiot Jurgens
		# decided to track work by days back on Knutsen 1
		worked2_hours = sum([tw['hours'] or 0 for tw in task_timelogs ])
		remain2_hours = (total_bid * HRS_PER_DAY) - worked2_hours
	else:
		worked2_hours = remain2_hours = 0

	worked2_days = worked2_hours / HRS_PER_DAY
	remain2_days = remain2_hours / HRS_PER_DAY

	worked_total_days = worked1_days + worked2_days
	remain_total_days = total_bid - worked_total_days

	loc = locals().copy()
	values = {k: loc[k] for k in loc
	          if k.startswith('worked') or k.startswith('remain')}
	if t['link_type']!='Asset':
		for k in values:
			values[k] = 0
	values['timelogs'] = task_timelogs
	return values

def _fetch_more_taskdata(task_id):
	# called by task_summary.task_summary() > task_tooltip
	query = ('SELECT code, _metadata FROM `Task` WHERE id = %i ' % task_id)
	return api.execute_query(query)[0]

def _extract_taskwork_metadata(row, inject=True):
	import json
	data = {'asset_id': None, 'asset_type': None, 'task_status': None}
	if row['_metadata']:
		metadata = json.loads(row['_metadata'])
		for k in data.keys():
			data[k] = metadata.pop(k, None)
		if inject:
			row['metadata'] = metadata
			row.update(data)
	return data

def __x___________________________________________________________________(x): x


def __count_notes(task_ids): # not in use
	api.execute_query('''
	SELECT Note.id, Note.type, Note.closed
	    FROM Note
	    INNER JOIN x_note_task
	    ON x_note_task.Note_id=Note.id
	    WHERE x_note_task.Task_id IN (%s)
	        AND (Note.closed = 0 OR Note.closed IS NULL)''')


_SEQ_ASSET_QUERY = """
SELECT Asset_1.id AS "Asset.id",
       Asset_1.code AS "Asset.code",
       Asset_1.shortname AS "Asset.shortname",
       Asset_1.type AS "Asset.type",
       Sequence.id AS "Sequence.id"
FROM Sequence
LEFT OUTER JOIN (`x_sequence_asset` AS x_Seq_Asset_1
                 INNER JOIN Asset AS Asset_1 ON Asset_1.id = x_Seq_Asset_1.Asset_id)
	            ON Sequence.id = x_Seq_Asset_1.Sequence_id
WHERE Sequence.retired = 0
  AND Asset_1.retired = 0
  AND Sequence.id IN  (%s)
ORDER BY Asset_1.type, Asset_1.code"""

# Similar query made by `query_custom.filter_shots_by_assets()`:
##	SELECT Sequence.id, Sequence.code FROM Sequence
##	    INNER JOIN x_Sequence_Asset AS x_Sequence_Asset_1 ON Sequence.id = x_Sequence_Asset_1.Sequence_id
##	    INNER JOIN Asset ON Asset.id = x_Sequence_Asset_1.Asset_id
##	 WHERE Sequence.retired = 0
##	    AND Sequence.project_id=999
##	    AND `Asset`.id = 7496
##	 GROUP BY Sequence.id ORDER BY Sequence.code


_SHOT_ASSET_QUERY = """
SELECT Asset_1.id AS "Asset.id",
       Asset_1.code AS "Asset.code",
       Asset_1.shortname AS "Asset.shortname",
       Asset_1.type AS "Asset.type",
       Shot.id AS "Shot.id"
FROM Shot
LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
                 INNER JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id)
	        ON Shot.id = x_Shot_Asset_1.Shot_id
WHERE Shot.retired = 0
  AND Asset_1.retired = 0
  AND Shot.id IN (%s)
  ORDER BY Asset_1.type, Asset_1.code"""


def _shot_asset_entry(ass):
	return {
	    'entity_type': 'Asset',
	    'hello': 'e32-w3039',
	    'id': ass['Asset.id'],
	    'code': ass['Asset.code'],
	    'shortname': ass['Asset.shortname'],
	    'type': ass['Asset.type']}

def __shot_fetch_assets(shots, callback):
	track_by_seq = dconf.track_shot_asset_by_seq.getbool(shots[0]['projectname'])
	tm = time.time()
	if track_by_seq:
		ids = ','.join([unicode(x['sequence_id']) for x in shots])
		querystr =  _SEQ_ASSET_QUERY % ids
	else:
		ids = ','.join([unicode(x['id']) for x in shots])
		querystr =  _SHOT_ASSET_QUERY % ids

	result = api.execute_query(querystr)#, inject={'entitytype': 'Asset'})

	assets = {}
	if track_by_seq:
		assets_by_seq_id = {}
		for ass in result:
			assets_by_seq_id.setdefault(ass['Sequence.id'], [])
			assets_by_seq_id[ass['Sequence.id']].append(ass)

		for s in shots:
			if s['sequence_id'] in assets_by_seq_id:
				assets.setdefault(s['id'], [])
				for ass in assets_by_seq_id[s['sequence_id']]:
					assets[s['id']].append(_shot_asset_entry(ass))
	else:
		for x in result:
			assets.setdefault(x['Shot.id'], [])
			assets[x['Shot.id']].append({
				               'entity_type': 'Asset',
				               'hello': 'w30ejke309',
				               'id': x['Asset.id'],
				               'code': x['Asset.code'],
				               'shortname': x['Asset.shortname'],
				               'type': x['Asset.type']})
	#print './----/-/-/-/-   Shot>Asset threaded query', round(time.time()-tm, 3)
	callback(assets)


def __shot_fetch_slates(shots, callback):
	track_by_seq = dconf.track_shot_asset_by_seq.getbool(shots[0]['projectname'])
	tm = time.time()
	ids = ','.join([unicode(x['id']) for x in shots])
	querystr =  """
SELECT Shot.id AS "Shot.id",
	Slate_1.id AS "id",
	Slate_1.code AS "code",
	Slate_1.takenames AS "takenames",
	Slate_1.shotnames AS "shotnames",
	Slate_1.status AS "status",
	Slate_1.moco AS "moco",
	Slate_1.shoot_start AS "shoot_start",
	Slate_1.shoot_end AS "shoot_end",
	Slate_1.lighting_camera AS "dop",
	Slate_1.lens AS "lens"
FROM Shot
LEFT OUTER JOIN (x_Slate_Shot AS x_Slate_Shot
                 INNER JOIN Slate AS Slate_1 ON Slate_1.id = x_Slate_Shot.Slate_id)
	        ON Shot.id = x_Slate_Shot.Shot_id
WHERE Shot.retired = 0
  AND Slate_1.retired = 0
  AND Shot.id IN (%s)""" % ids

	result = api.execute_query(querystr)

	linked = {}
	for x in result:
		linked.setdefault(x['Shot.id'], [])
		linked[x.pop('Shot.id')].append(x)
	##print './----/-/-/-/-   Shot>Slate threaded query', round(time.time()-tm, 3)
	callback(linked)

def __asset_fetch_shotcount(projectname, assets, callback):
	ids = ','.join([unicode(x['id']) for x in assets])
	tm = time.time()
	if dconf.track_shot_asset_by_seq.getbool(projectname):
		query = """
		SELECT x_Sequence_Asset.Asset_id, COUNT(Sequence.id) AS shot_count,
		       Sequence.code AS seqname, Sequence.cut_duration
		 FROM Sequence, x_Sequence_Asset
		WHERE x_Sequence_Asset.Asset_id IN (%s)
		   AND Sequence.id = x_Sequence_Asset.Sequence_id
		   GROUP BY x_Sequence_Asset.Asset_id, Sequence.code""" % ids
	else:
		query = """
		SELECT x_Shot_Asset.Asset_id,
		       Shot.seqname AS seqname, Shot.cut_duration
		  FROM Shot, x_Shot_Asset
		  WHERE x_Shot_Asset.Asset_id IN (%s)
		       AND Shot.id = x_Shot_Asset.Shot_id
		       AND Shot.status != 'omt'
		       GROUP BY x_Shot_Asset.Asset_id, Shot.id""" % ids

	query_result = api.execute_query(query)#, inject={'entitytype': 'Asset'})
	#shotcounts = dict((x['Asset_id'],0) for x in query_result)
	#result = dict((ass['id'],{'shot_count':0}) for ass in assets)
	result = {'shot_count': dict((ass['id'],0) for ass in assets),
	          'frames':     dict((ass['id'],0) for ass in assets),
	          'shotcount_text': {}, 'screen_time': {}, 'shotcount': {}}

	for row in query_result:
		id = row['Asset_id']
		result['shot_count'][id] += 1
		result['shot_count'][id] += 1
		#print result['frames'][id], '+', row['cut_duration'],'=',result['frames'][id] + row['cut_duration']
		result['frames'][id]     += row['cut_duration']

		if projectname not in ('knutsen','elias'):
			result.setdefault(row['seqname'], {})
			result[row['seqname']].setdefault(id, 0)
			result[row['seqname']][id] += 1

	typestr = 'seq' if projectname in ('elias','knutsen') else 'shot'
	for id, shotcount in result['shot_count'].items():
		fps = assets[0]['project']['fps'] or qshot.constants.FPS_DEFAULT
		if result['frames'][id] > 3600:
			length = '{0:.1f} min'.format((result['frames'][id] / fps) / 60)
		else:
			length = '{0:01d} sec'.format(result['frames'][id] // fps)

		result['shotcount_text'][id] = '%i %s%s\n%s' % (shotcount, typestr,
		                                                '' if shotcount==1 else 's',
		                                                length)
		result['screen_time'][id] = result['frames'][id]
		result['shotcount'][id] = shotcount
	##print './----/-/-/-/-   Asset>shotcount threaded query', round(time.time()-tm, 3)
	callback(result)