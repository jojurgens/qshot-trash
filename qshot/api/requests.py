import qshot.sql.model as m
import qshot.sql.helpers as sqh


from qshot.loggers import register_logger
__debug = register_logger('qshot.api.requests').debug
__critical = register_logger('qshot.api.requests').critical

def select(table, columns, where, group_by='', order_by='code', _secret_arg=None):
	if _secret_arg != '3jkedjeie':
		print 'api.requedst.select called' # breakpoint 2016-03-12
	if 'retired' not in where.lower():
		if where:
			where += ' AND retired=0'
		else:
			where = 'retired=0'
	query = 'SELECT {0} FROM {1} WHERE {2}'.format(columns, table, where)
	if group_by:
		query += ' GROUP BY '+group_by
	if order_by:
		query += ' ORDER BY '+order_by
	#print query
	return sqh.execute(query)


def set_value(entity_type, ids, key, value, _secret_arg=None):
	if entity_type=='Version' and key=='errors':
		key = '_errors' # fuckit

	if _secret_arg != '3jkedjeie':
		print 'api.requedst.select called' # breakpoint 2016-03-12
	assert isinstance(entity_type, basestring), 'entity_type: expected string'
	assert isinstance(ids, (int, long, list, tuple)), 'id: expected int, long, list or tuple'

	if isinstance(ids, (tuple, list, set))\
	   and len(ids) > 1:
		return _set_multi_value(entity_type, ids, key, value)
	else:
		if isinstance(ids, (list,tuple)):
			ids = ids[0]
		return _set_single_value(entity_type, ids, key, value)


def _set_single_value(entity_type, entity_id, key, value):
	__debug(u'_set_single_value: %s(%s).%s = %s' % (entity_type, entity_id, key, value))
	if entity_type=='Version' and key=='errors':
		key = '_errors' # fuckit

	#print(u'_set_single_value: %s(%s).%s = %s' % (entity_type, entity_id, key, value))
	import qshot.sql.model as model
	cls = model.TABLES[entity_type]
	#prinxt 'SELECT id, code, %s FROM `%s` WHERE id=%s' % (key, entity_type, entity_id)
	entity = cls.find_one(cls.id==entity_id)
	setattr(entity, key, value)
	entity.commit()
	return [entity.extract()]


def _set_multi_value(entity_type, ids, key, value):#, append=False, separator=''):
	"""Sets given value on matching entity/entities. ``ids`` can be a single int,
	in which case only a single record is updated, or a list of entities to update.

	NOT IMPLEMENTED: If column type is string and ``append`` is True, given
	value is added to each record's valueSets given ``value`` on ``column`` on
	table of ``entity_type`` matching ``id`` given ``value`` on
	``entity_type``'s table *same* value on several records at once. If
	``append`` adds to string or adds entities etc"""
	__debug(u'set_multi_value: %s(%s).%s = %s' % (entity_type, ids, key, value))
	#print('set_multi_value: %s(%s).%s = %s' % (entity_type, ids, key, value))
	if entity_type=='Version' and key=='errors':
		key = '_errors' # fuckit

	import qshot.sql.model as model
	cls = model.TABLES[entity_type]
	#prinxt 'SELECT id, code, %s FROM `%s` WHERE id=%s' % (key, entity_type, entity_id)
	records = cls.find(cls.id.in_(ids))
	for rec in records:
		setattr(rec, key, value)
	cls.commit()
	return [r.extract() for r in records]


def __asset_sidebar(): pass

def _asset_sidebar__get_values_and_count_1(projectname, column, asset_types):
	if asset_types and len(asset_types)==1:
		predicate = "AND type='%s'"%asset_types[0]
	elif asset_types:
		asset_types_list = []
		for a in asset_types:
			asset_types_list.append('"%s"'%a)
		predicate = "AND type IN (%s)" % ', '.join(asset_types_list)
	else:
		predicate = ''

	query = ('SELECT `{col}` AS value, '
	         'COUNT(`{col}`) AS count FROM Asset '
	         'WHERE projectname="{prj}" {predicate} '
	         'AND retired = 0 GROUP BY `{c}`')\
        .format(col=column, prj=projectname, predicate=predicate)
	shit = sqh.execute(query)
	return shit


def _asset_sidebar__get_stuff(column, projectname, asset_types=None):
	ignore_projects = ''
	if projectname.lower() in ('qvisten','qvisten characters'):
		import qshot.api as api_init
		if projectname.lower() == 'qvisten':
			ignore_projects =  ','.join(['"%s"'%p for p in api_init._ASSETLIB_IGNORE])
			ignore_projects = ' AND projectname NOT IN (%s) ' % ignore_projects
		elif projectname.lower() == 'qvisten characters':
			import qshot.api as api_init
			ignore_projects =  ','.join(['"%s"'%p for p in api_init._ASSETLIB_CHAR_IGNORE])
			ignore_projects = ' AND projectname NOT IN (%s) ' % ignore_projects

	if column == 'tags':
		if projectname.lower() == 'qvisten':
			querystr = ('SELECT tagstr, id FROM Asset '
			            'WHERE retired = 0 %s'
			            'GROUP BY `tagstr`') % ignore_projects
		elif projectname.lower() == 'qvisten characters':
			querystr = ('SELECT tagstr, id FROM Asset '
			            'WHERE retired = 0 %s AND type = "char"'
			            'GROUP BY `tagstr`') % ignore_projects
		else:
			querystr = ('SELECT tagstr, id FROM Asset '
			            'WHERE projectname="%s" AND retired = 0 '
			            'GROUP BY `tagstr`') % projectname
		return getTags("", None, querystr)

	if asset_types and len(asset_types)==1:
		predicate = "AND type='%s'"%asset_types[0]
	elif asset_types:
		asset_types_list = []
		for a in asset_types:
			asset_types_list.append('"%s"'%a)
		predicate = "AND type IN (%s)" % ', '.join(asset_types_list)
	else:
		predicate = ''

	if projectname.lower() in ('qvisten', 'qvisten characters'):
		query = ('SELECT `{c}` AS value, COUNT(`{c}`) AS count FROM Asset '
				 'WHERE retired=0 {ignore_projects} {predicate}  AND type!="Char Subasset" GROUP BY `{c}`')\
			.format(c=column, predicate=predicate, ignore_projects=ignore_projects)
	else:
		query = ('SELECT `{c}` AS value, COUNT(`{c}`) AS count FROM Asset '
				 'WHERE projectname="{prj}" {predicate} and retired=0 GROUP BY `{c}`')\
		    .format(c=column, prj=projectname, predicate=predicate)
	shit = sqh.execute(query)
	return shit

def getTags(entity_type, project_id, querystr=''):
	if not querystr:
		querystr = ('SELECT tagstr, id FROM %s '
		            'WHERE project_id=%s AND retired = 0 '
		            'GROUP BY `tagstr`') % (entity_type, project_id)
	tagstrs = sqh.execute(querystr)
	tags = {}
	for entry in tagstrs:
		if entry['tagstr']:
			tgs = entry['tagstr'].split('#')
			#if tgs:
			for t in [x.strip() for x in entry['tagstr'].split('#') if x]:
				tags.setdefault(t, [])
				tags[t].append(entry['id'])
	values = []
	for t, ids in tags.items():
		values.append({'count': len(ids), 'value': t})
	return sorted([x['value'] for x in values], key=lambda x: x.lower())



def _take_sidebar__get_stuff(column, projectname):
	if column == 'tags':
		query = ('SELECT tagstr, id FROM Take '
	             'WHERE projectname="%s" AND retired = 0 '
	             'GROUP BY `tagstr`') % projectname
		tagstrs = sqh.execute(query)
		tags = {}
		for entry in tagstrs:
			if entry['tagstr']:
				tgs = entry['tagstr'].split('#')
				#if tgs:
				for t in [x.strip() for x in entry['tagstr'].split('#') if x]:
					tags.setdefault(t, [])
					tags[t].append(entry['id'])
		values = []
		for t, ids in tags.items():
			values.append({'count': len(ids), 'value': t})
		return sorted([x['value'] for x in values], key=lambda x: x.lower())



def _sidebar_get_stuff(entity_type, column, projectname): # todo: merge w above
	query = ('SELECT tagstr, id FROM %s '
             'WHERE projectname="%s" AND retired = 0 '
             'GROUP BY `tagstr`') % (entity_type, projectname)
	tagstrs = sqh.execute(query)
	tags = {}
	for entry in tagstrs:
		if entry['tagstr']:
			tgs = entry['tagstr'].split('#')
			#if tgs:
			for t in [x.strip() for x in entry['tagstr'].split('#') if x]:
				tags.setdefault(t, [])
				tags[t].append(entry['id'])
	values = []
	for t, ids in tags.items():
		values.append({'count': len(ids), 'value': t})
	return sorted([x['value'] for x in values], key=lambda x: x.lower())

