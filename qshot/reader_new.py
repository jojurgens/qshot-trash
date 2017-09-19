"""
Manages communication between the qShot gui and the api.
All requests should go through here
"""
import time
import qshot
import qshot.api as api
import qshot.api.db as db
import qshot.lib.helpers as h
import qshot.lib.qpath.pathstr as pathstr
import qshot.sql.model as m
from qshot.sql.session import SESSION
import qshot.entities.version.version as version
import qshot.config as CONFIG
import qshot.sql.helpers as sqh
NO_VALUE = qshot.NO_VALUE


LOAD_COLUMNS = {
    'Version': {
        'main': ['Version.id',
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

                 # some more, to make Shots work and all. Fix later
                 'Version.project_id', # could inject it, but fuckit
                 'Version.path_root',
                 'Version.path_base',
                 'Version._filetypes',

                 # The following is needed for Rv playback only. Should inject later
                 'Version.source_in',
                 'Version.source_out',
                 #'Version.path_proxy',
                 ]
    }
}
if CONFIG.VERSIONS_IN_SHOTLIST:
	LOAD_COLUMNS['Version']['main'].append('Version.movie_path')


_MASTER_VERSIONS_DEBUG = True
def add_master_version_to_shot(entities,
                               step = 'date',
                               inject = False,
                               inject_thumbnail = None,
                               columns = False,
                               caller = '',
                               prnt = False,
                               REFACTOR_GROUPED_QUERY = False):
	"""Called by find_shots"""
	tm = time.time()
	if _MASTER_VERSIONS_DEBUG:
		if 1:
			if 1:
				if 1:
					if inject_thumbnail:
						raise qshot.FUCK_THIS_SHIT('inject_thumbnail')

					# Careful with argument order; ShotList.fetch_master_versions is different
					if 'ShotList.fetch_master_versions' not in caller\
					   and caller not in ('_loadVersions','maintenance.sequence_thumbnail'):
						raise qshot.FUCK_THIS_SHIT('add_master_version_to_shot')
					caller += 'reader_new.add_master_version_to_shot >'

					if isinstance(step, basestring) and '{' in step:
						raise qshot.ArgumentError('This is NOT supposed to happen any longer')

					if isinstance(step, dict):
						raise qshot.ArgumentError('This is NOT supposed to happen any longer')

					if not entities:
						#return []
						raise qshot.FUCK_THIS_SHIT('entities=[]')

	# --------------------------------------------------------------------------


	fancyfind_args = {'shot_id': [s['id'] for s in entities],
	                  'master': True}

	if step not in ('date','status','step'):# huh?
		# When filtering by date, status or step, we currently fetch all versions
		# and then figure out which one to use. This is of course very inefficient
		fancyfind_args['step'] = step

	qtm = time.time()
	if REFACTOR_GROUPED_QUERY:
		# Attempted grouping instead of fetching everything, but got no speed difference
		# Step and newest probably need to be ints and have column keys
		V = m.Version
		elist = api.find('Version',
		                 columns = columns,
		                 project = entities[0]['project'],
		                 order_by = V.newest,
		                 qq_group_by = (V.step, V.newest),
		                 query_name = 'q::reader.add_master_version_to_shot',
			             **fancyfind_args)
		#query = elist._queryset.query
		#query = query.order_by(V.newest)
		#query = query.group_by(V.shot_id, V.step, V.newest)
		#elist._queryset.query = query
	else:
		elist = api.find('Version',
			             columns = columns,
			             project = entities[0]['project'],
			             query_name = 'q::reader.add_master_version_to_shot',
			             **fancyfind_args)
##	elist.print_query()
	versions = elist.execute(expire=True, query_name=caller)
##		big_time = time.time()-qtm
##		print '-'*40
##		print 'BIG QUERY', round(big_time, 3)

##	if _MASTER_VERSIONS_DEBUG:
##		if 1:
##			if 1:
##				if 1:
##					# ho ho hum; make sure we only got ONE version per entity - if not, that
##					# should be fixed in Qshot gui
##					more_than_one_version_for_shot = {}
##					for v in versions:
##						more_than_one_version_for_shot.setdefault(v['shot_id'], [])
##						more_than_one_version_for_shot[v['shot_id']].append(v)
##					for v in more_than_one_version_for_shot.values():
##						if len(v)>1:
##							raise qshot.FUCK_THIS_SHIT('add_master_version_to_shot') # breakpoint 2015-03-12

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

				# First we sort by step, then - usually - by newest frame.
				# Except on Hakkebakke we can't do that, because reasons
				secondary_sort_key = 'newest'
				if entities[0]['projectname'] == 'hakkebakke': # qvisten hack
					secondary_sort_key = 'code'

				for v in shot_versions:
					# Version has no step, or steps we don't want to use for playback. Put
					# them at end of list, so they're only played if nothing else exists
					if v['step'] in (None,'', 'vfx'):
						by_step.append((-1, v['step'], v[secondary_sort_key], v))
					else:
						if not STEPS3['Shot'].get(v['step']):
							by_step.append((666, v['step'], v[secondary_sort_key], v))
						else:
							step = STEPS3['Shot'][v['step']]
						by_step.append((step.weight, v['step'], v[secondary_sort_key], v))

				# this was in 2.3; probably not needed
				versions.append(sorted(by_step)[-1][-1])

	# Make sure we only got ONE version per entity
	import qshot.entities.version.summary as summary
	#versions = map(summary.get_version_summary2, versions)

	versions_by_shot_id = dict((v['shot_id'],v) for v in versions)
	versions = {}
	for s in entities:
		# THIS NEEDS TESTING!!!!
		latest_version = versions_by_shot_id.get(s['id']) # breakpoint
		if latest_version:
			# 3.0 CHANGED: Add project data, since that will always be the same as the shot and
			# we're not fetching that by default
##			latest_version.update_data({
##				'project': s['project'],
##				'projectname': s['projectname'],
##				'project_id': s['project_id']})
			versions[s['id']] = latest_version
			if inject:
				s['version_latest'] = latest_version
				if inject_thumbnail:
					if s['version_latest'] and 'thumbnail' in latest_version:
						s['thumbnail'] = latest_version['thumbnail']
					else:
						s['thumbnail'] = {}
		else:
			if inject:
				# todo: Maybe should have empty version placeholder here
				# at least dict is better than None, so that shot.version_latest.get('key') wont fail
				s['version_latest'] = {}
				if inject_thumbnail:
					s['thumbnail'] = {}

	if _MASTER_VERSIONS_DEBUG:
		if 1:
			if 1:
				if 1:
					if all([x is None for x in versions_by_shot_id.values()]):# breakpoint
						print Exception('all versions are None') # bug 38721 breakpoint

	if prnt:
		print '* Linked versions query', round(time.time()-tm, 3)

##	qtm2 = time.time()
	V = m.Version
# test separating query
##	elist2 = api.find('Version',
##	                  columns = [V.id, V.shot_id, V.newest, V.step ],
##	                  #
##	                  project = entities[0]['project'],
##	                  query_name = 'q::reader.add_master_version_to_shot',
##	                  **fancyfind_args)
##	versions2 = elist2.execute(expire=True, query_name=caller)
##	print 'SMALL QUERY 2: %s (%i versions)' % (round(time.time()-qtm2, 3), len(versions2))
##
##	qtm3 = time.time()
##	elist3 = api.find('Version',
##	                  columns = columns,
##	                  id = versions.keys(),
##	                  query_name = 'q::reader.add_master_version_to_shot')
##	versions3 = elist3.execute(expire=True, query_name=caller)
##	print 'SMALL QUERY 3: %s (%i versions)' % (round(time.time()-qtm3, 3), len(versions3))
##	small_time = time.time()-qtm2
##	print 'SMALL QUERY TOTAL:', round(time.time()-qtm2, 3)
##	print 'DIFF =', big_time - small_time

##	V = m.Version
##	qtm4 = time.time()
##	elist4 = api.find('Version',
##	                  columns = columns,
##	                  id = versions.keys(),
##	                  query_name = 'q::reader.add_master_version_to_shot')
##	query = elist4._queryset.query
##
##	import sqlalchemy
##	query = query.order_by(V.newest)#options(sqlalchemy.orm.joinedload('takes'))
##	query = query.group_by(V.shot_id, V.step, V.newest)#options(sqlalchemy.orm.joinedload('takes'))
##	elist4._queryset.query = query

##	versions4 = elist4.execute(expire=True, query_name=caller)
##	print 'GROUPED QUERY: %s (%i versions)' % (round(time.time()-qtm4, 3), len(versions4))
##	print '         DIFF: %s (%i versions)' % (round(big_time-(time.time()-qtm4), 3), len(versions4))
##	ids = [v['id'] for v in versions4]
##	#for id in versions.keys():
##	#	if id not in versions4:
##	#		print 'Missing in second', versions[id]['code']
##
##	qtm2 = time.time()
	return versions


#def READ_find_versions(project=None, sequences=None, linked=None, text_search='',
#                       layer = '', status='',  step='', conditions=None,
#                       query_name='', uid=None):
def READ_find_versions(filters, query_name='q::READ_find_versions'):

	import qshot.entities.version.summary as summary

	tm = time.time()
	versions = api.find('Version',
		                conditions = filters['conditions'],
		                project = filters['project'],
		                #linked = linked,
		                query_name = query_name,
		                text_search = filters.get('text_search'))
	#versions.execute(True)
	#tm_new = round(time.time()-tm, 3)

	# add some shot data
	# if we're filtering by shot related data, this could be optimized even
	# more, since we'll be asking for the same shots twice
	if versions:
		shot_ids = [v['shot_id'] for v in versions if v['shot_id']]
		if shot_ids:
			shot_ids = ','.join(map(str, set(shot_ids)))
			tm = time.time()
			shots_on_versions = db.execute(
				'SELECT code,id,seqname,cut_duration FROM Shot WHERE id IN (%s)' % shot_ids)
			##print '    Shots in versions query: %s sec' % round(time.time()-tm, 3)
			shots_on_versions = dict((sv['id'], sv) for sv in shots_on_versions)
			for v in versions:
				if qshot.QGRID_ENTITY: # @ent_or_dict
					v.set_relationship_attr('shot',
										    shots_on_versions.get(v['shot_id']))
					v.shot['entity_type'] = 'Shot'
				else:
					v['shot'] = shots_on_versions.get(v['shot_id'])
					if v['shot']:
						v['shot']['entity_type'] = 'Shot'
		else:
			for v in versions:
				v['shot'] = None

	for v in versions:
		summary.get_version_summary2(v)
	return versions


# todo: why fancyfilters NO_VALUE
def find_shots(conditions = None,
               project = None,
               #sequences = None,
               qq_linked = None,
               text_search = '',
               fancyfilters = None,
               include_ids = None,
               caller = '',
               query_name = '',
               loadObject = None):#,
	#           **swallow):
	tm = time.time()
	#import qshot.api.query as api_query

	# bug 2015-07-06: conditions are emptied during query execution
	args = dict(conditions = conditions,
		        fancyfilters = fancyfilters,
		        include_ids = include_ids,
		        project = project,
		        #sequences = sequences,
		        qq_linked = qq_linked,
		        text_search = text_search,
		        caller = caller,
		        query_name = query_name)

	if loadObject:
		loadObject.do_query_ding_dong('reader_new.find_shots', **args)

	# do query
	shotlist = api.find('Shot', **args)

	for entity in shotlist:
		func = entity.update_data if qshot.QGRID_ENTITY else entity.update
		func({
			'hello':     'reader_new.find_shots(92921)',
			'hello-defer':     'reader_new.find_shots(98989899)',
			'tasks':     'deferred_load',
			'versions':  'deferred_load',
			'thumbnail': 'deferred',
			'version_latest': 'deferred_load'
		})

		try:
			if sequences:
				# what's this good for?
				if ('solan' not in project or project=='solan2')\
				   or sequences[0]['code']=='q349.8':
					entity['_thumbnail'] = 'deferred' # b
			elif ('solan' not in project or project=='solan2'):
				entity['_thumbnail'] = 'deferred'
		except:
			pass

		entity['audio_offset_frames'] = entity['audio_offset'] # do we neeed this?

		if entity['cut_duration'] in (None, ''):
			entity['seconds'] = ''
		else:
			entity['seconds'] = h.sec2str(float(entity['cut_duration']) / 24, shortname=True, decimals=1)

	return shotlist

if __name__=='__main__':
	find_shots({'conditions': [{'_hello': u'Shot/knutsen/seqlist/e891',
		                        'conditions': ['id', 'is',
		                                       [{'code': u'q010.0',
		                                         'entity_type': 'Sequence',
		                                         'id': 1679}]],
		                        'join_path': 'sequence.Sequence',
		                        'operator': 'all'}]})


def find_tasks(filters, limit=None, query_name=''):
	"""Used by task page"""
	import qshot.sql.base as base
	import qshot.api.project as api_project

	filters = {'conditions': filters['conditions'],
		       'dates':       filters.get('dates'),
		       'text_search': filters.get('text_search')}

	result = api.find('Task',
		              caller='Main Grid.load',
		              query_name=query_name,
		              **filters)

	if CONFIG.TASK_LIMIT_BANG:
		if limit and result.count > limit: # ugly
			result.limit(limit) # gonna fail, fix later
			result._queryset.query.count()

	tm = time.time()

	import datetime
	from qshot import Path
	tasks = result.execute()
	print 'find_tasks: execute %s sec #378383', round(time.time()-tm, 3)

	return result