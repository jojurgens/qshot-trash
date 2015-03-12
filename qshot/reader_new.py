"""
Manages communication between the qShot gui and the api.
All requests should go through here
"""

"""
SELECT Shot.id AS shot_id,
       COUNT(Asset_1.id) AS asset_count,
       Asset_1.id AS Asset_1_id,
       Asset_1.code AS Asset_1_code
FROM Shot
LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
                 JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id) ON Shot.id = x_Shot_Asset_1.Shot_id
WHERE Shot.retired != 1
  AND Shot.id IN (22003, 22002)
  AND Asset_1.type = 'char'
GROUP BY Shot.id
"""

# ------------------------------------------------------------------------------
# set sys.path
import imp,os,sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import time
import qshot
import qshot.api.find as api_find
import qshot.lib.helpers as h
import qshot.lib.qpath.pathstr as pathstr
import qshot.sql.model as m
from qshot.sql.session import SESSION
import qshot.entities.version.version as version
import qshot.config as CONFIG
from qshot.api.project import ProjectCache
import qshot.sql.helpers as sqh
NO_VALUE = qshot.NO_VALUE
FLUSH = False


def add_master_version_to_shot(entities, step,
                               inject=False, inject_thumbnail=None,
                               all_columns = False,
                               caller = ''):
	"""Called by find_shots"""
	# careful with argument order; ShotQueryResult.fetch_master_versions is different
	if 'ShotQueryResult.fetch_master_versions' not in caller:
		caller # breakpoints
	if inject_thumbnail is None:
		inject_thumbnail = inject
	if not entities:
		return []
	caller += 'reader_new.add_master_version_to_shot >'


	if isinstance(step, basestring) and '{' in step:
		raise qshot.ArgumentError('This is NOT supposed to happen any longer, you shit')

	if isinstance(step, dict):
		# oh what the fuck fuck
		# todo: solve this!
		if 'code' in step:
			step = step['code']
		else:
			print 'qshot.reader - step what the fuck 2', step
			return {}

	PRINT = False
	tm = time.time()
	
	ids = [s['id'] for s in entities]

	fancyfind_args = {'shot_id': ids}
	if entities[0]['projectname'] != 'kongsberg_uae': # qvisten hack
		fancyfind_args['master'] = True

	if step not in ('date','status','step'):# huh?
		fancyfind_args['step'] = step

	#__speedtest_debug_version_query(fancyfind_args)

	if all_columns:
		column_names = None
	else:
		column_names = ['Version.id',
		                'Version.shot_id',
		                'Version.code',
		                'Version.step',
		                'Version.status',
		                'Version.newest',
		                'Version.oldest',
		                'Version._thumbnail',
		                'Version.missing_frameranges',
		                'Version.size',
		                'Version.length',
# these are needed by tooltip and Rv playback; will be fetched when needed by
# version.summary.get_tooltip() and whatever plaything
##	                    'Version._filetypes',
##	                    'Version.path_root',
##	                    'Version.path_base',
##	                    'Version.audio',
##	                    'Version.audio_offset',
##		                'Version.source_in',
##		                'Version.source_out',
##		                'Version.rotate'
	                ]
	result = api_find.fancyfind('Version',
	                            column_names = column_names,
	                            **fancyfind_args)
	versions = result.execute(True, caller)

	if CONFIG.FANCY_EXECUTE_LINKED_VERSIONS_COMPARE_WITH_OLD:
		_assert_add_master_version(ids, entities, step, versions)

	# ho ho hum; make sure we only got ONE version per entity - if not, that should be fixed in Qshot gui
	more_than_one_version_for_shot = {}
	for v in versions:
		more_than_one_version_for_shot.setdefault(v['shot_id'], [])
		more_than_one_version_for_shot[v['shot_id']].append(v)
	for v in more_than_one_version_for_shot.values():
		if len(v)>1:
			print 'tsioasduifuigsdf' # breakpoint 2015-03-12

	# figure out which version is the latest if step==date/step
	if step in ('date','step'):#'status',
		versions_by_shot = dict((v['shot_id'], []) for v in versions)
		for v in versions:
			versions_by_shot[v['shot_id']].append(v)
		if step == 'date':
			versions = []

			for shot_versions in versions_by_shot.values():
				shot_versions = sorted(shot_versions, key=lambda v: v['newest'])
				if shot_versions:
					versions.append(shot_versions[-1])

		elif step == 'step':
			versions = []
			from qshot.config_tasks import STEPS3
			for shot_versions in versions_by_shot.values():
				by_step = []
				for v in shot_versions:
					# no step, or steps we dont really want. Put them at end of list, so they're
					# only played if nothing else exists
					if v['step'] in (None,'', 'vfx'):
						by_step.append((-1, v['step'], v['newest'], v))
					else:
						if not STEPS3['Shot'].get(v['step']):
							by_step.append((666, v['step'], v['newest'], v))
						else:
							step = STEPS3['Shot'][v['step']]
						by_step.append((step.weight, v['step'], v['newest'], v))
				try:
					# this was in 2.3; probably not needed
					versions.append(sorted(by_step)[-1][-1])
				except:
					print 'ERROR *(#*#*(EJHNDHEDHG'

	# ho ho hum; make sure we only got ONE version per entity


	if not CONFIG.FANCY_EXECUTE_LINKED_VERSIONS:
		versions = [v.extract(extract_thumbnails=False) for v in versions]

	import qshot.entities.version.summary as summary
	versions = map(summary.get_version_summary2, versions)

	versions_by_shot_id = dict((v['shot_id'],v) for v in versions)
	versions = {}
	for s in entities:
		# THIS NEEDS TESTING!!!!
		version_on_current_shot = versions_by_shot_id.get(s['id']) # breakpoint
		if version_on_current_shot:
			versions[s['id']] = versions_by_shot_id.get(s['id'])
			if inject:
				s['version_latest'] = versions[s['id']]
				#s['_thumbnail'] = versions[s['id']]['_thumbnail']
				if inject_thumbnail:
					if s['version_latest'] and 'thumbnail' in versions[s['id']]:
						s['thumbnail'] = versions[s['id']]['thumbnail']
					else:
						s['thumbnail'] = {}
		else:
			s['version_latest'] = None
			s['thumbnail'] = None


	if all([x is None for x in versions_by_shot_id.values()]):
		versions # bug 38721
	return versions

def __speedtest_debug_version_query(fancyfind_args):
	column_names = ['Version.id',
	                    'Version.shot_id',
	                    'Version.code',
	                    'Version.step',
	                    'Version.status',
	                    'Version.newest',
	                    'Version.oldest',
	                    'Version._thumbnail',
	                    'Version.missing_frameranges',
	                    'Version.size',
	                    'Version.length'
	                ]

	# test same with specified column names
	fancyquery2 = api_find.fancyfind('Version',
	                                column_names = column_names,
	                                **fancyfind_args)
	tm_columns = time.time()
	versions = fancyquery2.execute(whats_this='add_master_version_to_shot')
	tm_columns =  time.time()-tm_columns


	# test same with specified column names
	fancyquery4 = api_find.fancyfind('Version',
	                                column_names = ['Version.shot_id','Version._thumbnail'],
	                                **fancyfind_args)
	tm_two = time.time()
	versions = fancyquery4.execute('versions')
	tm_two =  time.time()-tm_two

	tm_all1 = time.time()
	fancyquery = api_find.fancyfind('Version',  **fancyfind_args)
	fancyquery.execute(whats_this='add_master_version_to_shot')
	tm_all1 = time.time()-tm_all1

	tm_all2 = time.time()
	fancyquery = api_find.fancyfind('Version',  **fancyfind_args)
	fancyquery.execute(whats_this='add_master_version_to_shot')
	tm_all2 = time.time()-tm_all2

	versions = fancyquery.data

	print 'VERSION QUERY columns/two, all 1/2: %s/%s, %s/%s' \
          % (round(tm_columns, 4), round(tm_two, 4),
             round(tm_all1, 4), round(tm_all2, 4))


def _assert_add_master_version(ids, entities, step, versions_new):
	# old way
	oldquery = m.Version.query(precommit=False)\
	    .filter(m.Version.shot_id.in_(ids))

	if entities[0]['projectname'] != 'kongsberg_uae':
		oldquery = oldquery.filter(m.Version.master==True)

	if step not in ('date','status','step'):
		oldquery = oldquery.filter(m.Version.step==step)

	# assert old/new same
	tm = time.time()
	versions_old = oldquery.all()
	tm_old = time.time()-tm

	#print 'VERSIONS old/new, diff:', round(tm_old, 3), round(tm_fancy, 3),'>', round(tm_old-tm_fancy, 3)
	versions_old_dict = dict((v.id, v) for v in versions_old)
	versions_new_dict = dict((v['id'], v) for v in versions_new)
	assert sorted(versions_old_dict.keys()) == sorted(versions_new_dict.keys())


def find_versions(project=None, sequences=None, linked=None, text_search='',
                  layer = None,
                  joinedload=qshot.NO_VALUE_WHY, conditions=None, step='', uid=None):
	import qshot.api.version as api_version
	import qshot.entities.version.summary as summary

	if 1:# CONFIG.FANCY_VERSIONS:
		tm = time.time()
		versions_new = api_version.find(extract=True, fancy_execute=True, **locals())
		versions_new = versions_new.execute(True)
		tm_new = round(time.time()-tm, 3)

		versions = versions_new

		# add some shot data
		# if we're filtering by shot related data, this could be optimized even
		# more, since we'll be asking for the same shots twice
		if versions:
			shot_ids = [v['shot_id'] for v in versions]
			if shot_ids:
				shot_ids = ','.join(map(str, set(shot_ids)))
				tm = time.time()
				shots_on_versions = api_find.execute_query(
					'SELECT code,id,seqname,cut_duration FROM Shot WHERE id IN (%s)' % shot_ids)
				print 'Shots in versions', round(time.time()-tm, 3)
				shots_on_versions = dict((sv['id'], sv) for sv in shots_on_versions)
				for v in versions:
					#if v['shot_id'] in shots_on_versions:
					v['shot'] = shots_on_versions.get(v['shot_id'])
					v['shot']['entity_type'] = 'Shot'
			else:
				for v in versions:
					v['shot'] = None

		if CONFIG.FANCY_VERSIONS_DEBUG:
			tm = time.time()
			versions_old = api_version.find(extract=True, **locals())
			tm_old = time.time()-tm
			old_dict = dict((v['id'], v)    for v in versions_old)
			new_dict = dict((v['id'], v) for v in versions_new)
			assert sorted(old_dict.keys()) == sorted(new_dict.keys())

			print 'Version page old', round(tm_old, 3)
			print 'Version page new', round(tm_new, 3), 'diff',round(tm_old-tm_new, 3)
		else:
			print 'Version page new', round(tm_new, 3)
		print '-'*90

##	tm = time.time()
##
##	# OH MY GOD WHAT THE FUCK
##	#versions = version.find(extract=True, **locals())
##	#print 'VERSION QUERY',round(time.time()-tm, 4)

	if CONFIG.IS_DEV:
		versions = map(summary.get_version_summary2, versions)
	else:
		try:
			versions = map(summary.get_version_summary2, versions)
		except:
			pass
	return versions


# todo: why joinedload, fancyfilters NO_VALUE
def find_shots(conditions = None,
               project = None,
               sequences = None,
               linked = None,
               text_search = '',
               joinedload = qshot.NO_VALUE_WHY,
               fancyfilters = qshot.NO_VALUE_WHY,
               include_ids = None,
               caller = '',
               #LOAD_ID = None,
               **kwargs):
	tm = time.time()
	if FLUSH:
		SESSION.flush()
	import qshot.api.query as api_query
	import qshot.api.find as api_find
	if joinedload != qshot.NO_VALUE_WHY:
		joinedload # breakpoint!
	if not joinedload or joinedload==qshot.NO_VALUE:
		joinedload = []

	assert 'seqnames' not in kwargs
	if sequences:
		assert isinstance(sequences, list)
		assert 'id' in sequences[0]

	args = dict(conditions = conditions,
	            fancyfilters = fancyfilters,
	            include_ids = include_ids,
	            project = project,
	            sequences = sequences,
	            linked = linked,
	            text_search = text_search,
	            called_from = kwargs['called_from'],
	            joinedload = joinedload)

	# do query
	shots_query = api_find.fancyfind('Shot', **args)
	shots_query.execute(True, 'reader_new.find_shots')
	shotdata = shots_query.raw

	if CONFIG.FANCY_FIND_SHOT__COMPARE_TO_OLD:
		_assert_find_shots(args, api_query, shotdata) # debug

	for data in shotdata:
		data.update({
		    'hello':     'reader_new.find_shots(92921)',
		    'tasks':     'deferred_load',
		    'versions':  'deferred_load',
		    'thumbnail': 'deferred',
		    'version_latest': 'deferred_load'
		})

		try:
			if sequences:
				# huh?
				if ('solan' not in project or project=='solan2')\
			       or sequences[0]['code']=='q349.8':
					data['_thumbnail'] = 'deferred'
			elif ('solan' not in project or project=='solan2'):
				data['_thumbnail'] = 'deferred'
		except:
			pass

		data['audio_offset_frames'] = data['audio_offset'] # do we neeed this?

		if data['cut_duration'] in (None, ''):
			data['seconds'] = ''
		else:
			data['seconds'] = h.sec2str(float(data['cut_duration']) / 24, shortname=True, decimals=1)

	shots_query._SHITFUCK_ITER_HACK = True
	return shots_query


def _assert_find_shots(args, api_query, shotdata_new):
	# new style assert that Using Query and fancyfind are the same
	query2 = api_query.QuerySet('Shot', **args)
	shots = query2.all()
	shotdata_old = [s.extract(extract_thumbnails=False) for s in shots]

	new_dict   = dict((s['id'],s) for s in shotdata_new)
	old_dict  = dict((s['id'],s) for s in shotdata_old)
	assert sorted(old_dict.keys()) == sorted(new_dict.keys())


def find_tasks(filters, limit=CONFIG.TASK_TOTAL):
	"""Used by task page"""
	import qshot.api.find as api_find
	import qshot.sql.base as base
	import qshot.api.project as api_project

	filters = {'conditions': filters['conditions'],
	           'dates':       filters.get('dates'),
	           'text_search': filters.get('text_search')}
##	T = m.Task
##	tm_col = time.time()
##	result = api_find.fancyfind('Task',
##	                            columns=[T.id, T.code, T.step, T.status,  T.link_type],
##	                            caller='Main Grid.load',
##	                            **filters)
##	#result._queryset.query = result._queryset.query.limit(limit)
##	result.execute()
##	tm_col = round(time.time()-tm_col, 3)
##
##	tm_all = time.time()
	result = api_find.fancyfind('Task',
	                            caller='Main Grid.load',
	                            **filters)
##	#result2._queryset.query = result._queryset.query.limit(limit)
##	result2.execute()
##	tm_all = round(time.time()-tm_all, 3)
##
##	print '\nTASK all/cols: %s/%s' % (tm_all,tm_col)

	#total_count = result.count
	if limit and result.count > limit: # ugly
		result.limit(limit)


	#for d in result.

##	tm = time.time()
##	#if CONFIG.TASK_TOTAL:
##	#count = query.query.count()
##	limit = 0
##	#print 'COUNT %i %s' % (count, round(time.time()-tm, 3))
##	if limit and query.count > CONFIG.TASK_TOTAL:
##		limit = CONFIG.TASK_TOTAL
##	#if limit:
##	if limit:
##		query.query = query.query.limit(limit)

##	statement = query.format_query()
##
##	import qshot.sql.helpers as sqh
	#print 'RAW QUERY', round(time.time()-tm, 3)

	tm = time.time()

	import datetime
	from qshot import Path
	for record in result.execute():
		record['entity_type'] = 'Task'
####		if not record['project_id'] or \
####		   (not record['shot_id'] and not not record['shot_id']):
####			# Orphan task! These are old leftovers from Shotgun
####			print 'Error: Task %s has no project and/or shot/asset' % record
####			continue
####		else:
##		projects = api_project.ProjectCache().get_project(record['project_id'])
##		record['project'] = projects
##
####		if record['link_type'] == 'Shot':
####			record['linked_entity'] = {'entity_type': 'Shot', 'id': record['shot_id']}
####		else:
####			record['linked_entity'] = {'entity_type': 'Asset', 'id': record['asset_id']}
##
		for k,v in record.items():
			kk = k[1:]
			if kk == 'thumbnail':
				defer = CONFIG.LOAD_SETTINGS['task_thumbnails']['defer']
				if CONFIG.LOAD_SETTINGS['tasks']\
				   and (defer == 'all' or defer <= len(raw_result)):
					record[kk] = 'deferred'
				else:
					record[kk] = base.extract_thumbnail(v)
##			else:
##				if k.startswith('_'):
##					if v:
##						try:
##							record[kk] = eval(v)
##						except:
##							try:
##								record[kk] = v.split(',')
##							except:
##								record[kk] = None
##					else:
##						record[kk] = None
	print 'RAW extract', round(time.time()-tm, 3)

##	result.total_count = total_count
	return result

##	tm = time.time()
##
##	statement = statement.split('\nFROM ')[1]

##	if CONFIG.debug['show_request_as_tooltip']:
##		import pprint
##		self.view2().setToolTip('%s<pre>%s\n\nSELECT * FROM %s</pre>'
##		                        % (round(time.time()-tm, 3), pprint.pformat(filters), statement))

##	if CONFIG.TASK_TOTAL:
##		result = QueryResult({
##		    'api_version': 1,
##		    'query':      query,
##		    'load_id':    None, #return_settings['load_id'],
##		    'datatype':   'dict',
##		    'records':    None,
##		    'data':       raw_result,
##		    'count':      len(raw_result),
##		    'total_count':count,
##		    'limit':      limit,
##		    'offset':     0,
##		    'args':       None,
##		    'time':       None,
##		    'start_date': None,#query_start_date,
##		    'end_date':   None,#_dt.datetime.now(),
##		    'statement': statement
##		})
	return raw_result
##	else:
##		return raw_result