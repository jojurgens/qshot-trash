import time
import datetime as dt

import qshot
import qshot.config as CONFIG
import qshot.api as api
import qshot.api.db as db
import qshot.sql.model as m
import qshot.config_tasks as config_tasks
import qshot.reader_new as read3

import qshot.loggers as loggers
PRTIME= loggers.print_timing

NO_VALUE = qshot.NO_VALUE
COUNT_CALLS = 0
if 1:
	def GET_FUCKSHIT(entity_type, project, filters,
	                 step = '',
	                 LOAD_ID = None,
	                 limit = None,
	                 caller = '',
	                 query_name = '',
	                 load_secret = '',
	                 reader_call_balooba  =  '',
	                 loadObject=None):
		global COUNT_CALLS
		COUNT_CALLS += 1
		if reader_call_balooba:
			reader_call_balooba = ' - '+reader_call_balooba
		if CONFIG.debug['print_query_timing']:
			print "\n%s calls to read%s" % (COUNT_CALLS,reader_call_balooba)

		caller += 'reader.GET_FUCKSHIT > '

		if entity_type == 'Config':
			return get_dbconfig(filters, loadObject)

		if filters == -1: # no_value break
			print 'Warning: load filters not set'
			# no_value break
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

		# CUT
		if entity_type == 'Cut':
			raise qshot.ArgumentError('Cut')

		# PLAYLIST
		if entity_type == 'Playlist':
			return find_playlist(filters)

		# SHOT
		if entity_type=='Shot':
			result = read3.find_shots(project = projectname,
			                          caller = caller,
			                          query_name = query_name,
			                          **filters)
		# SEQUENCE
		elif entity_type=='Sequence':
			result = api.find('Sequence', filters,
			                  projectname = projectname,
			                  query_name=query_name)
			result.execute(True, caller)

		# TAKE
		elif entity_type=='Assetfile':
			filters.pop('show_latest_version', '') # deprecated Elias hack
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
			import qshot.entities.project.find as project_find
			result = project_find.find(filters, query_name=query_name)

		# TASK
		elif entity_type=='Task':
			result = read3.find_tasks(filters, limit=limit, query_name=query_name)

		# ASSETFILE
		elif entity_type==qshot.constants.GALLERY:
			result = api.gallery.find(query_name=query_name,
			                          resolve_relation_names=True,
			                          **filters)#query_name = 'GET_FUCKSHIT Gallery',

		elif entity_type=='Qube':
			import qshot.entities.qube.page.qube_load as qube_load
			result = qube_load.load(query_name=query_name, **filters)

		elif entity_type=='Computer':
			import qshot.entities.computer.page.computer_load as computer_load
			result = computer_load.load(query_name=query_name, **filters)

		# OTHERS
		else:
			if entity_type=='Render':
				# hack - qshot/entities/render folder name doesnt match name of table
				entity_type='Renderjob'

			if filters.get('custom_search_filter'):
				qshot.RAISE_HELL('custom_search_filter')

			if not filters and not projectname:
				raise qshot.FilterError('This would have been a biiiiig query. Try some filters!')

			result = api.find(entity_type, filters,
			                  project = projectname,
			                  query_name=query_name)

		return result
##		# OTHERS
##		else:
##			if isinstance(filters, int):
##				raise TypeError('filters is int')
##			queryset = api.query.Qu erySet(entity_type,
##			                              query_name=query_name,
##			                              project = projectname,
##		                                  **filters)
##
##			records = queryset.query.all()
##			result = [e.extract() for e in records]
##
##			# temp hack here, haha
##			for i, e in enumerate(result):
##				for k, v in e.items():
##					if 'path' in k and isinstance(v,basestring) \
##					   and '\\' in v and not v.startswith('\\'):
##						e[k] = v.replace('\\','/')
##		return result

def get_dbconfig(filters, loadObject):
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

	data = db.execute(query)
	for d in data:
		d['entity_type'] = 'Config'
	if loadObject:
		loadObject.did_query_ding_dong('reader2.GET_FUCKSHIT config',
		                               query=query, data=data)
	return data


def get_seqnames(project, title=True, status=True, task_status='',
                 order_by='code', caller='', show_omit=False):
	# only used by SeqListWidget.fetchSequences()
	##query = "SELECT id, code, title, status, FROM Sequence WHERE projectname=='%s' "
	if isinstance(project, basestring):
		project = api.resolve(project)
	projectname = project['code']

	Q, T = m.Sequence, m.Task
	fields = [Q.id, Q.code]
	if title:
		fields.append(Q.title)
	if status:
		fields.append(Q.status)
	if order_by not in ('code','name','',None):
		fields.append(getattr(Q, order_by))

	if show_omit:
		seq_query = Q.find_columns(fields,
	                       [Q.projectname==projectname, Q.exclude_omit()],
	                       return_query=True)
	else:
		seq_query = Q.find_columns(fields,
	                       [Q.projectname==projectname],
	                       return_query=True)
	connection = db.ConnectionWrapper(auto_close=False)
	seqs = connection.execute(seq_query,
	                          query_name = 'q::reader.get_seqnames')

	if task_status and task_status!='all':
		task_query = T.find_columns([T.sequence_id, T.status],
		                            [T.projectname==projectname,
		                             T.step==task_status,
		                             T.sequence_id != None],
		                            return_query=True)

		tasks = connection.execute(task_query,
		                           caller = caller,
		                           query_name = 'q::reader.get_seqnames (task_query)')
		tasks = dict((t['sequence_id'],t['status']) for t in tasks)
		for q in seqs:
			q['status'] = tasks.get(q['id'])
	connection.close()

	if order_by == 'status':
		ordered = []
		for q in seqs:
			status = config_tasks.STATUSES.get(q['status'])
			ordered.append([status.weight, q])
		seqs = [x[1] for x in sorted(ordered)]
	elif order_by not in ('code','name','',None):
		seqs = sorted(seqs, key=lambda x: x[order_by])
	#   TODO: Human sort seqs by name
	#	nicesort = h.natural_sort([x['code'] for x in self.sequences])

	for q in seqs:
		q['entity_type'] = 'Sequence'
		q['project'] = project
	return seqs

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
	if not entity_list:
		return {}
	if caller not in ('_TaskMixin.fetch_tasks','PageGrid._loadTasks',
	                  'Grid._loadProgressively',
	                  'conform.load_edl._load_tasks',
	                  '_loadProgressively (instaLoadTasks)'):
		caller # breakpoint 2015-04-27

	if entity_list\
	   and (isinstance(entity_list[0], dict)\
	        or 'Entity' in unicode(entity_list[0])):
		ids = [x['id'] for x in entity_list]
	elif isinstance(entity_list[0], (int,long)):
		ids = entity_list
	else:
		raise TypeError('entity_list must be dict, EntityList, list of entities or ids')

	if not ids:
		if inject:
			for e in entity_list:
				e['tasks'] = []
		return {}

	link_id_column = '%s_id' % link_type.lower()

	if columns=='all':
		columns = '*'
	elif isinstance(columns, (list,tuple)) and columns:
		columns = ','.join(columns)
	elif not columns:
		columns = ('id, code, step, status, usernames, %s, status_changed,'
		           ' status_changed_by, _note_count, projectname,'
		           ' bid_days, days_adjust, remaining, worked') % link_id_column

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
	tasks = db.execute(query,
	                   query_name = 'q::reader._fetch_linked_tasks #348239')
	if prnt:
		print '* Linked tasks query', round(time.time()-tm, 3)


	tasks_by_entity = {}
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

		tasks_by_entity.setdefault(parent_entity['id'], [])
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

def _fetch_more_taskdata(task_id):
	# called by task_summary.task_summary() > task_tooltip
	query = ('SELECT code, _metadata, '
	         'start_date, due_date, duration_str, duration, worked, remaining '
	         'FROM `Task` WHERE id = %i ' % task_id)
	return db.execute(query)[0]


def count_notes(task_ids): # not in use
	db.execute('''
	SELECT Note.id, Note.type, Note.closed
	    FROM Note
	    INNER JOIN x_note_task
	    ON x_note_task.Note_id=Note.id
	    WHERE x_note_task.Task_id IN (%s)
	        AND (Note.closed = 0 OR Note.closed IS NULL)''')

"""
def find_versions(project=None, sequences=None, linked=None, text_search='',
                  joinedload=qshot.NO_VALUE_WHY, conditions=None,
                  step=None, layer=None, status='', uid=None, **swallow):
	import qshot.api.version as version
	import qshot.entities.version.summary as summary
	import qshot.projectpaths.version_path as vpath

	versions = version.find(extract=True, **locals())
	for v in versions:
		new_path = vpath.get_path(v, fullres=True, splitroot=False, compatibility = True)
		v['path_2'] = new_path.replace('\\','/')

##		if result2 != result:
##			rollbar = qshot.get_rollbar()
##			data = {'id': self.ID,
##				    'old_path': result,
##				    'new_path': result2}
##			#rollbar.report_message('warning: Version path mismatch',
##			#	                   'warning',
##			#	                   payload_data = data,
##			#	                   extra_data = data)
"""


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
# Related query made by `query_custom.filter_shots_by_assets()`:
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
# Similar query made by query_custom.filter_shots_by_assets():


def _shot_asset_entry(ass):
	return {
	    'entity_type': 'Asset',
	    'hello': 'e32-w3039',
	    'id': ass['Asset.id'],
	    'code': ass['Asset.code'],
	    'shortname': ass['Asset.shortname'],
	    'type': ass['Asset.type']}

def shot_fetch_assets(shots, callback):
	tm = time.time()
	if shots[0]['projectname'] in ('elias','kutoppen','knutsen'): #dbconfig
		ids = ','.join([str(x['sequence_id']) for x in shots])
		querystr =  _SEQ_ASSET_QUERY % ids
	else:
		ids = ','.join([str(x['id']) for x in shots])
		querystr =  _SHOT_ASSET_QUERY % ids

	result = db.execute(querystr)#, inject={'entitytype': 'Asset'})

	assets = {}
	if shots[0]['projectname'] in ('elias','kutoppen','knutsen'): #dbconfig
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


def asset_fetch_shotcount(projectname, assets, callback):
	ids = ','.join([str(x['id']) for x in assets])
	tm = time.time()
	if projectname in ('knutsen','elias'): # dbconfig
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
		GROUP BY x_Shot_Asset.Asset_id, Shot.id""" % ids

	query_result = db.execute(query)#, inject={'entitytype': 'Asset'})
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

	typestr = 'seq' if projectname in ('elias','knutsen','sabeltann') else 'shot'
	for id, shotcount in result['shot_count'].items():
		if result['frames'][id] > 3600:
			length = '{0:.1f} min'.format((float(result['frames'][id]) / 24) / 60)
		else:
			length = '{0:01d} sec'.format(result['frames'][id] / 24)

		result['shotcount_text'][id] = '%i %s%s\n%s' % (shotcount, typestr,
		                                                '' if shotcount==1 else 's',
		                                                length)
		result['screen_time'][id] = result['frames'][id]
		result['shotcount'][id] = shotcount
	##print './----/-/-/-/-   Asset>shotcount threaded query', round(time.time()-tm, 3)
	callback(result)
def add_master_version_to_shot(*args, **kwargs):
	return read3.add_master_version_to_shot(*args, **kwargs)

def find_versions():
	read3.READ_find_versions(*args, **kwargs)

def find_shots():
	read3.find_shots(*args, **kwargs)

def find_tasks():
	read3.find_tasks(*args, **kwargs)