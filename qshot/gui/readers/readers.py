from __future__ import print_function, division
from qshot.qsix import basestring, unicode, reload
import time
import datetime as dt

import qshot
from qshot import api
import qshot.api2
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.config.tasks as config_tasks
from qshot import loggers
PRTIME= loggers.print_timing

_NO_VALUE = qshot._NO_VALUE
import qshot.config.dbconfig as dconf
from qshot import loggers
LOG = loggers.getLogger(__name__)

##def _find_w_both_apis(*args, **kwargs):

if 1:
	def get_stuff(
		    entity_type,
		    project,
		    filters,
		    step = '',
		    limit = None,
		    caller = '',
		    query_name = '',
		    api2 = False
		):
		import qshot.gui.readers as rd

		caller += 'reader.get_stuff > '
		LOG.debug('%s %s' % (entity_type, filters))
		sqh.replace_sessions(caller='get_stuff') # reconnect before running main QShot gui load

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

		if isinstance(project, basestring):
			projectname = project
		elif project:
			projectname = project['code']
		else:
			projectname = ''

		# SHOT
		if entity_type=='Shot':
			try:
				result = rd.get_shots(
					project = projectname,
					caller = caller,
					query_name = query_name,
					api2 = api2 and qshot._API2_SWITCH,
					**filters
				)
			except TypeError:
				# Different on Kardemomme with slates or something?
				result = rd.get_shots(
					project = projectname,
					caller = caller,
					query_name = query_name,
					conditions=filters,
					api2 = api2 and qshot._API2_SWITCH
				)

		elif entity_type in (qshot.constants.CUTLIST_PAGETYPE,
		                     qshot.constants.PLAYLIST_PAGETYPE):
			result = rd._get_play_cut_items(entity_type=entity_type,
											conditions = filters,
											project = projectname,
											caller = caller,
											query_name = query_name)
			"""
		# SEQUENCE
		elif entity_type=='Sequence':
			if api2:
				result = api2._gui_find(
					'Sequence', filters, projectname = projectname, query_name=query_name
				)
			else:
				result = api._gui_find(
					'Sequence', filters, projectname = projectname, query_name=query_name
				)
			"""
		# TAKE
		elif entity_type=='Assetfile':
			# Gotta lazy import this cause it sets qshot._QGRID_ENTITY to False
			import qshot.gui.readers.gallery as readgall
			result = readgall.find_2018(
				entity_type='Assetfile',
				execute=True,
				relatives = ['shot', 'asset', 'sequence', 'task'],
				api2 = api2 and qshot._API2_SWITCH,
				**filters
			)

		# ASSETFILE
		elif entity_type=='Take':
			raise Exception('Take must be read elsewere')

		# VERSION
		elif entity_type=='Version':
			if 'project' not in filters:
				filters['project'] = project
			result = rd.get_versions(filters, query_name=query_name, api2=api2 and qshot._API2_SWITCH)

		elif entity_type==qshot.constants.DEADLINE_PAGETYPE:
			#filters['Props.Ex0'] = projectname
			from qshot.entities.deadjob import deadjob_queries as query
			result = query.get_jobs(filters)

		elif entity_type=='DeadTask':
			from qshot.entities.deadtask import deadtask_queries as query
			result = query.get_tasks(filters)

		# PROJECT
		elif entity_type=='Project':
			from qshot.entities.project.find import find_project
			result = find_project(
				filters, query_name=query_name, map_entity=False, api2=api2
			) # map_entity used to be true here, let's see how it goes... 2023-11

		# TASK
		elif entity_type=='Task':
			result = rd.find_tasks(
				filters, limit=limit, query_name=query_name, api2=api2
			)

		# ASSETFILE
		elif entity_type==qshot.constants.GALLERY:
			result = api.gallery.find_galleryitems(query_name=query_name,
			                                       resolve_relation_names=True,
			                                       **filters)

		elif entity_type=='Computer':
			import qshot.entities.computer.page.computer_load as computer_load
			result = computer_load.load(filters, query_name=query_name)
			"""
		elif entity_type=='Work':# and filters.get('FILEMAKER_SHITHACK'):
			from qshot.apps.qclock_old.qshot_readers import get_fmhours_normalized
			shithack = get_fmhours_normalized(filters)
			return shithack

		elif entity_type==qshot.constants.QCLOCK_DATA:
			import qshot.apps.qclock.api.merge_hours as merge
			reload(merge)
			this_week = dt.date.today().isocalendar()[1]
			#week_start = qshot.helpers.days_in_week(2022, this_week)[0]
			#week_dates = [week_start + dt.timedelta(days=d) for d in range(7)]
			return merge.get_weekview_hours({'fm': 375, 'id': 15}, this_week)

			"""
		elif entity_type=='TidsBanken':
			if filters:
				import qshot.apps.qproject.gui.pages.tidsbanken.tidsbanken_page as toot
				return toot.doDangDang(filters, api2=api2)
			else:
				return []
		elif entity_type=='TaskWork':
			from qshot.apps.qclock.api.taskworks import _fetch_qs_hours
			twhack = _fetch_qs_hours(qshot_filters=filters, raw_data=True, api2=api2)
			for row in twhack:
				# move this:
				for relation in ('Project', 'User', 'Task', 'TaskGroup'):
					row[relation.lower()] = {
						k.split('.')[1]: v
						for k, v in row.items() if k.startswith(relation.lower()+'.')
					}
					row[relation.lower()]['entity_type'] = relation
				row['entity_type'] = 'TaskWork'
				row['projectname'] = row['project.code']
				row['user']['code'] = row['user']['shortname']
			return twhack

		elif entity_type=='TaskWorkPivot':
			from qshot.apps.qclock.api.queries import fetch_taskworks_pivot
			return fetch_taskworks_pivot(filters, api2=api2)

		elif entity_type=='TaskGroup':
			from qshot.apps.qclock.api.taskgroups import get_taskgroups_with_filters
			return get_taskgroups_with_filters(filters, api2=api2)

		elif entity_type=='UserService':
			from qshot.apps.qproject.queries import get_userservices
			return get_userservices(filters)

		elif entity_type=='ProjectService':
			from qshot.apps.qproject.queries import get_projectservices
			return get_projectservices(filters)

		elif entity_type=='SoftwareAssignment':
			from qshot.apps.qproject.queries import get_software_assignments
			return get_software_assignments(filters, api2=api2)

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
				and entity_type not in ('TaskWork',)):
				args['project'] = projectname # dbconfig

			if api2:
				qshot._API2_SWITCH
##				if qshot.DEBUGMODE:
##					from copy import deepcopy
##					filters2, args2 = deepcopy(filters), deepcopy(args)
				result = result_api2 = qshot.api2._gui_find(entity_type, filters, **args)
##				if qshot.DEBUGMODE:
##					result_api1 = api._gui_find(entity_type, filters2, api2=0, **args2)
##					assert (
##						sorted([x['id'] for x in result_api2])
##						== sorted([x['id'] for x in result_api1])
##					)
			else:
				result = api._gui_find(entity_type, filters, **args)
			if entity_type=='TaskWork':
				for tw in result:
					rd._extract_taskwork_metadata(tw)

		if result and not  all(['entity_type' in x for x in result]):
			qshot.RAISE_HELL('Missing entity type')
		return result


def get_dbconfig(filters):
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


def get_seqnames(project, task_status='',
                 order_by='code', show_omit=False):
	# only used by SeqListWidget.fetchSequences()
	#sqh.replace_sessions(caller='get_seqnames') # reconnect before fetching seqnames
	if isinstance(project, basestring):
		project = api.resolve(project)
	project_id = project['id']

	Q, T = m.Sequence, m.Task
	columns = [
		Q.id, Q.code, Q.sequence_type, Q.title, Q.status, Q.seconds, Q.shot_count
	]
	if order_by not in ('code', 'name', '', None):
		columns.append(getattr(Q, order_by))

	seq_shot_query = Q.query(*columns).filter(Q.project_id==project_id)
	if not show_omit:
		seq_shot_query = seq_shot_query.filter(m.or_(Q.status!='omt', Q.status==None))

	seqs = api.execute_query(sqh.format_query(seq_shot_query),
	                         query_name = 'q::reader.get_seqnames')

	if task_status and task_status!='all':
		task_query = (
			Q.query(T.sequence_id, T.status, T.usernames)
			.filter(
				T.project_id == project_id,
				T.step == task_status,
				T.sequence_id != None
			)
			.group_by(T.id)
		)  # very slow on Julija's machine if not grouping!

		tasks = api.execute_query(sqh.format_query(task_query),
		                          query_name = 'q::reader.get_seqnames (task_query)')
		tasks = {t['sequence_id']: t['status'] for t in tasks}
		for q in seqs:
			q['seq_status'] = q['status']
			q['status'] = tasks.get(q['id'])

	if order_by == 'status':
		ordered = []
		for q in seqs:
			status = config_tasks.STATUSES.get(q['status'])
			ordered.append([status.weight, q])
		seqs = [x[1] for x in sorted(ordered, key=lambda x: x[0])]
	elif order_by not in ('code','name','',None):
		seqs = sorted(seqs, key=lambda x: x[order_by])
	#   FIXME: Human sort seqs by name
	#	nicesort = h.natural_sort([x['code'] for x in self.sequences])

	for q in seqs:
		q['entity_type'] = 'Sequence'
		if q.get('seq_status')=='omt' and q['status'] in (None, '', 'wth'):
			q['status'] = 'omt'
		elif not q['status']:
			q['status'] = 'wtg'
		#q['project'] = project
	return seqs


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

def shot_fetch_assets(shots, callback):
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


def shot_fetch_slates(shots, callback):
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
	callback(linked)
