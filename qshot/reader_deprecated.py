import time
##def find_takes(fancyfilters=None, text_search=''):
##	import qshot.scratch as scratch
##	return scratch.find_takes(fancyfilters)

"""

from 2.5.4 - move where it belongs
filters contains way too much, so recreate
	{'asset_only': False,
	 'asset_steps': [],
	 'conditions': {'conditions': [['projectname', 'is', [u'odd']],
								   ['status', 'is', ['rev']],
								   ['link_type', 'is', ['Asset', 'Shot']],
								   ['step',
									'is_not',
									['breakdown', 'shoot', 'xsheet']]],
					'operator': 'and'},
	 'dates': {},
	 'default_projects': False,
	 'my_tasks': False,
	 'project': [u'odd'],
	 'shot_only': False,
	 'shot_steps': [],
	 'status': ['rev'],
	 'step_asset': [],
	 'step_shot': [],
	 'text_search': u'',
	 'users': [],
	 'work_only': True}
"""

##from UserList import UserList
##class QueryResult(UserList):
##	def __init__(self, result):
##
##		defaults = {'api_version': 1,
##		            'args': None,
##		            'count': None,
##		            'data': None,
##		            'datatype': 'dict',
##		            'limit': 0,
##		            'load_id': None,
##		            'offset': 0,
##		            'query': None,
##		            'records': None,
##		            'start_date': None,
##		            'end_date': None,
##		            'statement': '',
##		            'time': None,
##		            'total_count': None}
##		for k,v in defaults.items():
##			if k not in result:
##				result[k] = v
##		if not result['count'] and result['data']:
##			result['count'] = len(result['data'])
##			if not result['total_count']:
##				result['total_count'] = result['count']
##
##		self.__dict__ = result


##def find_playlist(filters):
##	if not filters:
##		return []
##	entries = m.Playlistentry.find(
##	    m.Playlistentry.playlist_id==filters['HACK-playlist_id'],
##	    joinedload=['shot','version'])
##	for i, ent in enumerate(entries):
##		ent = ent.extract()
##		ent['shot'] = ent['shot'].extract()
##		ent['version'] = ent['version'].extract()
##		ent['_thumbnail'] = ent['version']['_thumbnail']
##		entries[i] = ent
##
##	return entries




def _fetch_linked_tasks(link_type,):
	if 1:
		if t.get('_note_count'):
			t['note_count'] = eval(t['_note_count'])
		else:
			t['note_count'] = None

		tasks_by_entity.setdefault(t[link_id_column], [])
		tasks_by_entity[t[link_id_column]].append(t)

	tasks = {}
	for e in entity_list:
		tasks[e['id']] = tasks_by_entity.get(e['id'], [])
		for t in tasks[e['id']]:
			t.update({
			    'projectname': e['projectname'],
			    'project_id': e['project_id'],
			    'project': e['project'],
			    'link_type': entity_type,
			    entity_type.lower()+'name': e['code'],
			    entity_type.lower(): e
			})
		if inject:
			e['tasks'] = tasks_by_entity.get(e['id'], [])




# gives wrong shit on shots; smaller query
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
		SELECT x_Shot_Asset.Asset_id, COUNT(Shot.id) AS shot_count,
		Shot.seqname AS seqname, Shot.cut_duration
		 FROM Shot, x_Shot_Asset
		WHERE x_Shot_Asset.Asset_id IN (%s)
		AND Shot.id = x_Shot_Asset.Shot_id
		GROUP BY x_Shot_Asset.Asset_id, Shot.id""" % ids

	query_result = sqh.execute(query)#, inject={'entitytype': 'Asset'})
	#shotcounts = dict((x['Asset_id'],0) for x in query_result)
	#result = dict((ass['id'],{'shot_count':0}) for ass in assets)
	result = {'shot_count': dict((ass['id'],0) for ass in assets),
	          'frames':     dict((ass['id'],0) for ass in assets),}

	for row in query_result:
		id = row['Asset_id']
		result['shot_count'][id] += row['shot_count']
		#print result['frames'][id], '+', row['cut_duration'],'=',result['frames'][id] += row['cut_duration']
		result['frames'][id]     += row['cut_duration']

		if projectname not in ('knutsen','elias'):
			result.setdefault(row['seqname'], {})
			result[row['seqname']].setdefault(id, 0)
			result[row['seqname']][id] += 1

	result['text'] = {}
	typ = 'seq' if projectname in ('elias','knutsen') else 'shot'
	for id, shotcount in result['shot_count'].items():
		if result['frames'][id] > 3600:
			length = '{0:.1f} min'.format((float(result['frames'][id]) / 24) / 60)
		else:
			length = '{0:01d} sec'.format(result['frames'][id] / 24)

		result['text'][id] = '%i %s%s\n%s' % (shotcount, typ,
		                                      's' if shotcount==1 else '',
		                                      length)

	result['shot_count_data'] = result['shot_count']
	result['shot_count'] = result['text']

	print './----/-/-/-/-   Asset>shotcount threaded query', round(time.time()-tm, 3)

	callback(result)

def load_takes(self, projectname, filters, step, load_id):


	__tm_processEvents = time.time()
	QtGui.QApplication.processEvents()
	__tm_processEvents = time.time()-__tm_processEvents


	SHIT = {
	    'query take':      round(result_takes._timing['execute'],3),
	    'query_versions':  round(result_versions._timing['execute'],3),
		'count versions':  result_versions['count'],
		'count takes':     result_takes['count'],
	    'load_grid':       round(__tm_load_shot,3),
	    'inject_versions': round(__tm_inject,3),
	}

	# get versions
	result_versions_old = api.find('Version',
	                           fancyfilters = ['take_id', 'is',  [x['id'] for x in data]],
	                           load_id = load_id,
	                           order_by='newest',
	                           return_new = True)
	SHIT['query_versions_old'] = round(result_versions_old['time'],3)
	print '\n',load_id
	for k in sorted(SHIT.keys()):
		print k.ljust(20,'.')+str(SHIT[k])


def __reader_new(): pass

"""
SELECT Shot.id AS shot_id,
       COUNT(Asset_1.id) AS asset_count,
       Asset_1.id AS Asset_1_id,
       Asset_1.code AS Asset_1_code
FROM Shot
LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
                 JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id) ON Shot.id = x_Shot_Asset_1.Shot_id
WHERE Shot.retired = 0
  AND Shot.id IN (22003, 22002)
  AND Asset_1.type = 'char'
GROUP BY Shot.id
"""


def find_tasks(filters, limit=None, query_name=''):
	tm = time.time()
	# fastgrid disabled
	for task in tasks:
		task.__dict__['_thumbnail_'] = task.__dict__.pop('_thumbnail')
		record['entity_type'] = 'Task'

		for k,v in record.items():
			kk = k[1:]
			if kk == 'thumbnail':
				defer = CONFIG.LOAD_SETTINGS['task_thumbnails']['defer']
				if CONFIG.LOAD_SETTINGS['tasks']\
				   and (defer == 'all' or defer <= len(raw_result)):
					record[kk] = 'deferred'
				else:
					record[kk] = base.extract_thumbnail(v)
	print 'find_tasks: extract', round(time.time()-tm, 3)




def __speedtest_debug_version_query(**fancyfind_args):
	import qshot.api as api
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
		            'Version.length']

	# test same with specified column names
	fancyquery2 = api.find('Version',
		                   columns = column_names,
		                   **fancyfind_args)
	tm_columns = time.time()
	versions = fancyquery2.execute(query_name = 'q::add_master_version_to_shot')
	tm_columns =  time.time()-tm_columns


	# test same with specified column names
	# todo: Entity.__init__ fails if id and code are missing
	fancyquery4 = api.find('Version',
		                   columns = ['Version.shot_id','Version._thumbnail',
	                                  'Version.code','Version.id'],
		                   **fancyfind_args)
	tm_two = time.time()
	versions = fancyquery4.execute(query_name='versions')
	tm_two =  time.time()-tm_two

	tm_all1 = time.time()
	fancyquery = api.find('Version', **fancyfind_args)
	fancyquery.execute(query_name = 'q::add_master_version_to_shot')
	tm_all1 = time.time()-tm_all1

	tm_all2 = time.time()
	fancyquery = api.find('Version',  **fancyfind_args)
	fancyquery.execute(query_name = 'q::add_master_version_to_shot')
	tm_all2 = time.time()-tm_all2

	versions = fancyquery.data

	print """VERSION QUERY - %i entities
  columns: %s
  two:     %s
  all 1:   %s
  all 2:   %s""" % (len(versions),
	                round(tm_columns, 4),
	                round(tm_two, 4),
	                round(tm_all1, 4),
	                round(tm_all2, 4))

if __name__=='__main__':
	filters = [['projectname','is','knutsen'],
	           ['step','is_not','anim']]
	__speedtest_debug_version_query(magic=filters)
	print
	__speedtest_debug_version_query(magic=filters)
