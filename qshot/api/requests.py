# -*- coding: utf-8-*-

import qshot
import qshot.sql.model as m

import db
import _base
from find import find
execute = db.execute

from qshot.loggers import register_logger
__debug = register_logger('requests').debug


def __asset_sidebar(): pass

def __asset_sidebar__get_values_and_count_1(projectname, column, asset_types):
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
	shit = execute(query)
	return shit


def _asset_sidebar__get_stuff(column, projectname, asset_types=None):
	ignore_projects = ''
	if projectname.lower() in ('qvisten','qvisten characters'):
		# Show assets from multiple projects. Broken. Should be made into its own custom page
		# dbconf
		_ASSETLIB_IGNORE = ('assetlib_demo', 'kutoppen_tv', 'pelle2_animatic1', 'solan',
	                        'big_buck_bunny', 'pelle1_KILL', 'sintel', 'test_project',
	                        'solan2', 'solan', 'hakkebakke', 'dmt', 'DELETE',
	                        'hakkebakke_pilot', 'mayarigs', 'matrevolusjon',
	                        'elias_filmkam','elias_island')

		_ASSETLIB_CHAR_IGNORE = ('assetlib_demo', 'kutoppen_tv', 'pelle2_animatic1', 'solan',
	                             'big_buck_bunny', 'pelle1_KILL', 'sintel', 'test_project',
	                             'solan2', 'solan', 'hakkebakke', 'dmt', 'DELETE',
	                             'hakkebakke_pilot', 'mayarigs', 'matrevolusjon')

		if projectname.lower() == 'qvisten':
			ignore_projects =  ','.join(['"%s"'%p for p in _base._ASSETLIB_IGNORE])
			ignore_projects = ' AND projectname NOT IN (%s) ' % ignore_projects
		elif projectname.lower() == 'qvisten characters':
			ignore_projects =  ','.join(['"%s"'%p for p in _base._ASSETLIB_CHAR_IGNORE])
			ignore_projects = ' AND projectname NOT IN (%s) ' % ignore_projects

	if column == 'tags':
		if projectname.lower() == 'qvisten':
			query = ('SELECT tagstr, id FROM Asset '
			         'WHERE retired = 0 %s'
			         'GROUP BY `tagstr`') % ignore_projects
		elif projectname.lower() == 'qvisten characters':
			query = ('SELECT tagstr, id FROM Asset '
			         'WHERE retired = 0 %s AND type = "char"'
			         'GROUP BY `tagstr`') % ignore_projects
		else:
			query = ('SELECT tagstr, id FROM Asset '
			         'WHERE projectname="%s" AND retired = 0 '
			         'GROUP BY `tagstr`') % projectname
		tagstrs = execute(query, query_name = 'q::requests._asset_sidebar__get_stuff')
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
	shit = execute(query, query_name = 'q::_asset_sidebar__get_stuff')
	return shit


def _take_sidebar__get_stuff(column, projectname):
	if column == 'tags':
		query = ('SELECT tagstr, id FROM Take '
		         'WHERE projectname="%s" AND retired = 0 '
		         'GROUP BY `tagstr`') % projectname
		tagstrs = execute(query)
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
	tagstrs = db.execute(query)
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


def assets_linked_to_seqshots(link_type, link_ids, execute=False):
	pk = link_type.lower() + '_id'
	from qshot.sql.model import Asset, Shot, Sequence

	if link_type=='Sequence':
		"""
		SELECT `Asset`.id FROM `Asset`
		WHERE `Asset`.retired = 0
			AND (EXISTS (SELECT 1
			FROM `x_Shot_Asset`, `Shot`
			WHERE `Asset`.id = `x_Shot_Asset`.`Asset_id`
				AND `Shot`.id = `x_Shot_Asset`.`Shot_id`
			AND `Shot`.id IN (37595)))
		"""
		query = Asset.query(Asset.id)\
		             .filter(Asset.sequences.any(Sequence.id.in_(link_ids)))
	else:
		query = Asset.query(Asset.id)\
		              .filter(Asset.shots.any(Shot.id.in_(link_ids)))

	asset_ids = [x[0] for x in query.all()]
	condition = {'conditions': {'conditions': [['id', 'is', asset_ids]],
	                            'operator': 'and'}}
	if execute:
		return find('Asset', condition, map_entity=qshot._QGRID_ENTITY)
	else:
		return condition