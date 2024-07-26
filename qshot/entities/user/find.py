from __future__ import print_function
import time
import qshot
from qshot import api
from qshot import loggers
from qshot.qsix import unicode
from qshot.api._base import DEFAULT_USER_COLUMNS
assert isinstance(DEFAULT_USER_COLUMNS, tuple)
_debug = loggers.getLogger(__name__).debug


class CachedQueries(object):
	__shared_state__ = {}

	def __init__(self):
		self.active = []
		self.inactive = []
		self.users = []
		self.users_dict = {}
		if self.__class__.__shared_state__:
			self.__dict__ = self.__shared_state__
		else:
			self.__class__.__shared_state__ = self.__dict__

		if not self.users:
			self.get_users()

	def get_users(self, extra_columns=None):
		self.clear()
		columns = list(DEFAULT_USER_COLUMNS)
		if extra_columns:
			columns += extra_columns

		if qshot.REST:
			users = qshot._api_request(
				'qclock/qshot/users',
				post=True,
				columns=columns, filters=[]
			)
		else:
			querystr = (
				"SELECT %s FROM User WHERE retired=false ORDER BY code" %
				', '.join(columns)
			)
			users = api.execute_query(
				querystr, query_name = 'q::user.find.CachedQueries'
			)

		#if print_calls['startup']:
		#	print 'CachedQueries', round(time.time()-tm,4), query, '# 33j3j1l'

		for usr in users:
			usr['entity_type'] = 'User'

		for usr in users:
			self.users_dict[usr['id']] = usr
			self.users.append(usr)
			if usr['active']:
				self.active.append(usr)
			else:
				self.inactive.append(usr)

	def clear(self):
		self.users[:] = []
		self.active[:] = []
		self.inactive[:] = []
		self.users_dict.clear()



def get_step_users(entity_type='', projectname='', step='', count=False,
                   thumbnail=False, print_timing=False):
	# TODO: custom_task
	_debug('%s, %s, %s' % (entity_type, projectname, step))
	tt = '\t\t'
	count = ('', 'COUNT(User.id) AS "task_count", ')[count]
	thumbnail = ('', 'User.path_thumbnail AS "path_thumbnail", ')[thumbnail]

	query = ['''
SELECT	User.id AS "id", User.name AS "name", User.shortname AS "shortname",
User.active AS "active", {count}{thumbnail}User.sg AS "sg"
FROM (SELECT Task.id AS `Task_id`  FROM Task
    WHERE Task.retired = 0'''.format(**locals())]
	if entity_type:
		query.append("\t\tAND Task.link_type='%s'"%entity_type)
	if projectname:
		query.append("\t\tAND Task.projectname='%s'"%projectname)
	if step:
		query.append("\t\tAND Task.step='%s'"%step)

	query.append(''') AS anon_1
INNER JOIN `x_Task_User` AS `x_Task_User_1` ON anon_1.`Task_id` = `x_Task_User_1`.`Task_id`
INNER JOIN USER ON User.id = `x_Task_User_1`.`User_id`
GROUP BY User.id
ORDER BY User.name /* 8798 */''')

	query = '\n'.join(query)

	result = api.execute_query(query,
	                           query_name = 'q::user.find.get_step_users')
	for r in result:
		r['entity_type'] = entity_type
		r['user_task_count_conditions'] = {'step': step, 'projetname': projectname}

	return result

def get_user_task_count(entity_type='', projectname='', step='', print_timing=False):
	_debug('%s, %s, %s' % (entity_type, projectname, step))
	tt = '\t\t'
	query = ['''
SELECT	User.id AS "id", User.name AS "name", User.shortname AS "shortname",
    User.active AS "active", COUNT(User.id) AS "task_count", User.active AS "active"
FROM (SELECT Task.id AS `Task_id`  FROM Task
	WHERE Task.retired = 0''']
	if entity_type:
		query.append("\t\tAND Task.link_type='%s'"%entity_type)
	if projectname:
		query.append("\t\tAND Task.projectname='%s'"%projectname)
	if step:
		query.append("\t\tAND Task.step='%s'"%step)

	query.append(''') AS anon_1
INNER JOIN `x_Task_User` AS `x_Task_User_1` ON anon_1.`Task_id` = `x_Task_User_1`.`Task_id`
INNER JOIN USER ON User.id = `x_Task_User_1`.`User_id`
GROUP BY User.id
ORDER BY User.name /* 8798 */''')

	query = '\n'.join(query)

	result = api.execute_query(query, print_query=False, print_timing=print_timing)
	for r in result:
		r['entity_type'] = entity_type
		r['user_task_count_conditions'] = {'step': step, 'projetname': projectname}

	return result

def get_user_task_count_by_step(entity_type, projectname, print_timing=False):
	_debug('%s, %s' % (entity_type, projectname))
	import qshot.config.tasks as config_tasks
	users = {}
	#tm = time.time()
	for step in config_tasks.get_steps(entity_type,projectname):
		users[step] = get_user_task_count(entity_type, projectname, step, print_timing)
	#prinxt 'user_task_count__by_step', entity_type, round(time.time()-tm, 4)
	return users

##def get_step_users(entity_type, projectname, step):
##	query = ['''
##	SELECT	User.id AS "id", User.name AS "name", User.shortname AS "shortname", COUNT(User.id) AS "task_count",
##		User.code AS  "code", User.sg AS "sg", User.active AS "active", User.path_thumbnail AS "path_thumbnail"
##	FROM (SELECT Task.id AS `Task_id`  FROM Task
##		WHERE Task.retired = 0''']
##		if entity_type:
##			query.append("\t\tAND Task.link_type='%s'"%entity_type)
##		if projectname:
##			query.append("\t\tAND Task.projectname='%s'"%projectname)
##		if step:
##			query.append("\t\tAND Task.step='%s'"%step)

if __name__=='__main__':
	print('first query:', end=' ')
	api.execute_query('SHOW PROCESSLIST', print_query=True, print_timing=True)

	users = [
	    get_user_task_count_by_step('Asset', 'pelle2', print_timing=True),
	    get_user_task_count_by_step('Shot', 'pelle2', print_timing=True),
	    get_user_task_count('Project', 'big_buck_bunny', print_timing=True)]
	users


if __name__=='__main__':
	u_asset = get_user_task_count('Shot', 'pelle2', 'comp')