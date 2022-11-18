from __future__ import print_function, absolute_import
from qshot.qsix import long

import time
import qshot
from qshot import constants as c
import qshot.sql.model as m

from . import db
from . import _base
from ._base import Operators as op

from .find import _fnd
execute = db.execute_query

from qshot import loggers
LOG = loggers.getLogger('qshot.api.requests')


"""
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
	         'AND retired = 0 GROUP BY `{col}`')\
	    .format(col=column, prj=projectname, predicate=predicate)
	shit = db.execute_query(query)
	return shit
"""

def _asset_sidebar__get_stuff(column, projectname, asset_types=None):
	LOG.debug(column)
	ignore_projects = ''
	if projectname == 'qvisten_assets':
		# Show assets from multiple projects.
		ignore_projects =  ','.join(['"%s"'%p for p in qshot.config.projects.ASSETLIB_IGNORE])
		ignore_projects = ' AND projectname NOT IN (%s) ' % ignore_projects

	if column == 'tags':
		if projectname == 'qvisten_assets':
			querystr = ('SELECT tagstr, id FROM Asset '
			            'WHERE retired = 0 %s'
			            'GROUP BY `tagstr`') % ignore_projects
		else:
			querystr = ('SELECT tagstr, id FROM Asset '
			            'WHERE projectname="%s" AND retired = 0 '
			            'GROUP BY `tagstr`') % projectname
		return getTags('', '', querystr)

	if asset_types and len(asset_types)==1:
		predicate = "AND type='%s'"%asset_types[0]
	elif asset_types:
		asset_types_list = []
		for a in asset_types:
			asset_types_list.append('"%s"'%a)
		predicate = "AND type IN (%s)" % ', '.join(asset_types_list)
	else:
		predicate = ''

	if projectname == 'qvisten_assets':
		query = ('SELECT `{c}` AS value, COUNT(`{c}`) AS count FROM Asset'
		         ' WHERE retired=0'
		         ' {ignore_projects}'
		         ' {predicate}'
		         ' AND type!="Char Subasset"'
		         ' GROUP BY `{c}`')\
		    .format(c=column, predicate=predicate, ignore_projects=ignore_projects)
	else:
		query = ('SELECT `{c}` AS value, COUNT(`{c}`) AS count'
		         ' FROM Asset'
		         ' WHERE retired=0'
		         ' AND projectname="{prj}"'
		         ' {predicate}'
		         ' GROUP BY `{c}`')\
		    .format(c=column, prj=projectname, predicate=predicate)
	shit = db.execute_query(query, query_name = 'q::_asset_sidebar__get_stuff')
	return shit

def _element_sidebar__get_stuff(column, projectname, element_types=None):
	LOG.debug(column)


	if column == 'tags':
		querystr = ('SELECT tagstr, id FROM Element '
		            'WHERE projectname="%s" AND retired = 0 '
		            'GROUP BY `tagstr`') % projectname
		return getTags('', '', querystr)

	if element_types and len(element_types)==1:
		clause = "AND element_type='%s'" % element_types[0]
	elif element_types:
		element_types_list = []
		for a in element_types:
			element_types_list.append('"%s"'%a)
		clause = "AND element_type IN (%s)" % ', '.join(element_types_list)
	else:
		clause = ''

	query = ('SELECT `{c}` AS value, COUNT(`{c}`) AS count'
	         ' FROM Element'
	         ' WHERE retired=0'
	         ' AND projectname="{prj}"'
	         ' {clause}'
	         ' GROUP BY `{c}`')\
		    .format(c=column, prj=projectname, clause=clause)
	shit = db.execute_query(query, query_name = 'q::_element_sidebar__get_stuff')
	return shit

def getTags(entity_type, project_id, querystr=''):
	"""FixMe: There's a new and better way to do this in api.cache"""
	if not querystr:
		querystr = ('SELECT tagstr, id FROM %s '
		            'WHERE project_id=%s AND retired = 0 '
		            'GROUP BY `tagstr`') % (entity_type, project_id)
	tagstrs = db.execute_query(querystr, query_name = 'q::requests._asset_sidebar__get_stuff')
	tags = {}
	for entry in tagstrs:
		if entry['tagstr']:
			tgs = entry['tagstr'].split(c.TAG_SEPARATOR)
			#if tgs:
			for t in [x.strip() for x in entry['tagstr'].split(c.TAG_SEPARATOR) if x]:
				tags.setdefault(t, [])
				tags[t].append(entry['id'])
	values = []
	for t, ids in tags.items():
		values.append({'count': len(ids), 'value': t})
	return sorted([x['value'] for x in values], key=lambda x: x.lower())

def _take_sidebar__get_stuff(column, projectname):
	LOG.debug(column)
	if column == 'tags':
		query = ('SELECT tagstr, id FROM Take '
		         'WHERE projectname="%s" AND retired = 0 '
		         'GROUP BY `tagstr`') % projectname
		tagstrs = db.execute_query(query)
		tags = {}
		for entry in tagstrs:
			if entry['tagstr']:
				tgs = entry['tagstr'].split(c.TAG_SEPARATOR)
				#if tgs:
				for t in [x.strip() for x in entry['tagstr'].split(c.TAG_SEPARATOR) if x]:
					tags.setdefault(t, [])
					tags[t].append(entry['id'])
		values = []
		for t, ids in tags.items():
			values.append({'count': len(ids), 'value': t})
		return sorted([x['value'] for x in values], key=lambda x: x.lower())


def _sidebar_get_stuff(entity_type, column, projectname): # todo: merge w above
	LOG.debug(column)
	query = ('SELECT tagstr, id FROM %s '
             'WHERE projectname="%s" AND retired = 0 '
             'GROUP BY `tagstr`') % (entity_type, projectname)
	tagstrs = db.execute_query(query)
	tags = {}
	for entry in tagstrs:
		if entry['tagstr']:
			tgs = entry['tagstr'].split(c.TAG_SEPARATOR)
			#if tgs:
			for t in [x.strip() for x in entry['tagstr'].split(c.TAG_SEPARATOR) if x]:
				tags.setdefault(t, [])
				tags[t].append(entry['id'])
	values = []
	for t, ids in tags.items():
		values.append({'count': len(ids), 'value': t})
	return sorted([x['value'] for x in values], key=lambda x: x.lower())


def assets_linked_to_seqshots(link_type, link_ids):
	LOG.debug(link_type)
	pk = link_type.lower() + '_id'
	from qshot.sql.model import Asset, Shot, Sequence

	if link_type=='Sequence':
		# Assets are linked to seqs rather than shots on knutsen1, elias and kutoppen1
		# This is set by config.projects.link_asset_seq
		# Will either deprecate this or fully support linking assets to seqs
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
	condition = {op.CONDITIONS: {op.CONDITIONS: [['id', op.IS, asset_ids]],
	                             op.FILTER_OPERATOR: op.ALL}}
	return condition

def get_users_per_step(entity_type='', project_id='', step='', count=True,
                       thumbnail=False, scoped_session=False):
	"""
    Helper function to get all users with tasks on given step on given project.

    For example, ``get_users_per_step('Asset', 'knutsen', 'model')`` will produce the
    following query ::

      SELECT User.id AS "id", User.name AS "name", User.shortname AS "shortname",
              User.active AS "active", COUNT(User.id) AS "task_count"
        FROM (SELECT Task.id AS `Task_id`  FROM Task
            WHERE Task.retired = 0
                AND Task.link_type='Asset'
                AND Task.project_id=123
                AND Task.step='model'
        ) AS anon_1
        INNER JOIN `x_Task_User` AS `x_Task_User_1` ON anon_1.`Task_id` = `x_Task_User_1`.`Task_id`
        INNER JOIN USER ON User.id = `x_Task_User_1`.`User_id`
        GROUP BY User.id
        ORDER BY User.name

    ...and return a dict looking something like this: ::

      ['active': 1,
       'entity_type': 'Asset',
       'id': 826,
       'name': u'Chuckie Banana',
       'shortname': u'Chuckie',
       'task_count': 10}]

    Another way of doing the same, but doesn;t make much diference speed wise: ::

    q = Task.query(User.id)\
            .join(Task.users)\
            .filter(Task.projectname=='sabeltann',
                    Task.link_type=='Asset')\
            .group_by(Shot.id)

    SELECT `User`.id, User.code
    FROM `Task`
        INNER JOIN `x_Task_User` AS `x_Task_User_1` ON `Task`.id = `x_Task_User_1`.`Task_id`
        INNER JOIN `User` ON `User`.id = `x_Task_User_1`.`User_id`
    WHERE `Task`.retired = 0
        AND `Task`.project_id = 1003
        AND `Task`.asset_id IS NOT NULL

	"""
	# FIXME: This is just taking too bloody long - gui calls it in a thread though
	##	querystr = """
	##	SELECT User.id AS "id", User.name AS "name", User.shortname AS "shortname",
	##        Task.link_type as link_type, Task.step as step
	##     FROM `Task`
	##        INNER JOIN `x_Task_User` AS `x_Task_User_1` ON `Task`.id = `x_Task_User_1`.`Task_id`
	##        INNER JOIN `User` ON `User`.id = `x_Task_User_1`.`User_id`
	##    WHERE `Task`.retired = 0
	##        AND `Task`.project_id = {i}""" % project_id
	##	data = db.execute_query(querystr)
	##	#USERS_BY_STEP[project['id']] = dict((x['link_type'] for x in data)

	if not isinstance(project_id, (int, long)):
		raise TypeError('project_id')
	tm = time.time()

	tt = '\t\t'
	count = ('', 'COUNT(User.id) AS "task_count", ')[count]
	thumbnail = ('', 'User.path_thumbnail AS "path_thumbnail", ')[thumbnail]

	format_strings = {'count': ('COUNT(User.id) AS "task_count", '
	                            if count else ''),
	                  'thumbnail': ('User.path_thumbnail AS "path_thumbnail", '
	                                if thumbnail else '')}
	query = ["""
		SELECT	User.id AS "id", User.name AS "name", User.shortname AS "shortname",
		{count}{thumbnail} User.active AS "active"
		FROM (SELECT Task.id AS `Task_id`  FROM Task
	    	WHERE Task.retired = 0""".format(**format_strings)]

	if entity_type:
		query.append("\t\tAND Task.link_type='%s'" % entity_type)
	if project_id:
		query.append("\t\tAND Task.project_id='%s'" % project_id)
	if step:
		query.append("\t\tAND Task.step='%s'" % step)

	query.append(""") AS anon_1
		INNER JOIN `x_Task_User` AS `x_Task_User_1` ON anon_1.`Task_id` = `x_Task_User_1`.`Task_id`
		INNER JOIN USER ON User.id = `x_Task_User_1`.`User_id`
		GROUP BY User.id
		ORDER BY User.name /* 8798 */""")
	query = '\n'.join(query)

	result = db.execute_query(query,
	                          query_name = 'q::get_users_per_step #2342',
	                          scoped_session = scoped_session,
	                          inject = {'entity_type': entity_type,
	                                    'step': step,
	                                    'hellooo': '230292',
	                                    'project_id': project_id})

	##tm = time.time()-tm
	##LOG.debug(("get_users_per_step('{entity_type}', '{project_id}', '{step}')"
	##           " - {tm:.2f} second").format(**locals()))
    ##
	return result

def get_user_task_count_by_step(entity_type, project_id,
                                print_timing=False, scoped_session=False):
	"""Calls ``get_users_per_step`` for each task step on given ``entity_type``
	in given ``project``."""
	tm = time.time()
	LOG.debug('%s, %s' % (entity_type, project_id))
	import qshot.config.tasks as config_tasks
	users = {}
	for step in config_tasks.get_steps(entity_type, project_id):
		users[step] = get_users_per_step(entity_type, project_id, step,
		                                 scoped_session=scoped_session)

	tm = time.time()-tm
	logfunc = loggers.chooseLevel(LOG, tm, 0.6)
	logfunc('get_user_task_count_by_step() took {:.2f} seconds for {} steps'
	        .format(tm, len(users)))
	##print(('get_user_task_count_by_step() took {:.2f} seconds for {} steps'
	##        .format(tm, len(users))))
	return users

def qclock_get_user_tasks(user_id):
	querystr = """
SELECT tsk.code, tsk.id, tsk.usernames, tsk.projectname, prj.fm AS project_fm_id,
       tsk.status, tsk.step, usr.shortname, tsk.project_id
FROM   task AS tsk
       JOIN `x_task_user` X
         ON tsk.id = x.task_id
       JOIN `user` AS usr
         ON x.user_id = usr.id
       JOIN Project AS prj
         ON prj.id = tsk.project_id
WHERE  usr.id = %i
       AND tsk.status NOT IN ( 'wtg', 'apr', 'fin', 'omt' )
	   AND tsk.shot_id IS NULL
       AND tsk.retired = 0
       AND prj.status = 'Active'""".strip() % user_id
	return db.execute_query(querystr)