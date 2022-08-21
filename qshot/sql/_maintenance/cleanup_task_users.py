from __future__ import print_function

import time

import qshot
from qshot import api as api
from qshot.sql import model as m
from . import maintenance as maint
from .maintenance import PRINT

_TASK_USERS_API_TEST = True

_TASK_USERS_API_TEST = False
def _cleanup_task_users_get_stuff(projectname):
	tm = time.time()
	if projectname:
		tasks = m.Task.find(m.Task.projectname==projectname,
	                        #m.Task.usernames != '',
	                        joinedload=['users'])
	else:
		tasks = m.Task.find(m.not_(m.Task.projectname.in_(SKIP_PROJECTS)),
	                        joinedload=['users'])
	PRINT('Found %i db  tasks in %s seconds' % (len(tasks), round(time.time()-tm, 3)))


	##if _TASK_USERS_API_TEST:
	##	tm = time.time()
	##	if projectname:
	##		api_tasks  = api._fnd('Task', [['projectname','is',projectname]])
	##	else:
	##		api_tasks  = api._fnd('Task', [['projectname','is_not',SKIP_PROJECTS]])
	##	api_tasks.execute()
	##	PRINT('Found %i api tasks in %s seconds' % (len(tasks), round(time.time()-tm, 3)))
    ##
	##	api_tasks._fetch_many_to_many('User')
	##	api_tasks.users

	users = m.User.find(precommit=qshot._NOCOMMIT)
	users = dict((usr.shortname.lower(), usr) for usr in users)

	##if _TASK_USERS_API_TEST:
	##	api_users = api._fnd('User')
    ##
	##	assert len(api_tasks) == len(tasks)
	##	assert len(api_users) == len(users)
	##	assert sorted([x.id for x in users.values()]) == sorted([x.id for x in api_users])
	##	assert sorted([x.id for x in tasks]) == sorted([x.id for x in api_tasks])
	##	usrs = api_tasks.users
	##	return (tasks, users,
	##	        dict((x.id, x) for x in api_tasks),
	##	        dict((x.id, x) for x in api_users))
	return tasks, users, [], []


def cleanup_task_users(projectname='', commit=True, events=False, print_=False):
	"""This makes a really big and heavy query, oh man"""
	qshot.sql.events.NO_EVENTS2 = not events
	tasks, users, api_tasks, api_users = _cleanup_task_users_get_stuff(projectname)

	changed = []
	errors = []
	for i, t in enumerate(tasks):
		task_usernames = t.usernames.lower()
		task_user_records = t.users
		##if _TASK_USERS_API_TEST:
		##	t2 = api_tasks[t.id]
		##	assert sorted([x.id for x in t.users]) == sorted([x.id for x in t2.users])
		##	assert t.usernames == t2.usernames
		##usr_0_shortname = t.users[0].shortname.lower()
		if task_usernames and ',' in task_usernames:
			continue
		if t.users: # if task_usernames=='ola.haldor'
			if not t.usernames:
				if t.link_type!='Sequence':
					PRINT(('ERROR: usernames not set on %s/%s - link_type: %s, status: %s, users: %s, retired: %s')
						   % (t.projectname,  t, t.link_type, t.status, t.users, t.retired))
					continue
			if t.usernames != t.users[0].shortname:
				if task_usernames == t.users[0].shortname.lower():
					# Fix upper/lowercase difference
					setattr(t, 'usernames', t.users[0].shortname) # (u'ola.haldor', u'Ola.Haldor')
					##if _TASK_USERS_API_TEST:
					##	t2.setattr('usernames', t2.users[0].shortname)
				elif t.usernames:
					if task_usernames not in users:
						PRINT('UNKNOWN username %s, on %s/%s' % (t.usernames, t.projectname, t.code))
						errors.append(t)

					else:
						if task_usernames != t.users[0].shortname.lower():
							PRINT('MISMATCH: %s usernames:%s,  user_shortname:%s - was %s'\
								  % (t.projectname, t.usernames, users.get(task_usernames).shortname, t.users))

						user_records = users.get(task_usernames)
						if user_records and t.users != [user_records]:
							# fuck faen, api klarer ikke dette!!!
							setattr(t, 'users', [user_records]) # print(t.usernames, t.users, user_records)
							##if _TASK_USERS_API_TEST:
							##	t2.setattr('users', [user_records])
						elif t.users != []:
							setattr(t, 'users', [])
							##if _TASK_USERS_API_TEST:
							##	t2.setattr('users', [])
						changed.append(t)
				else:
					PRINT('ERROR: %s %s %s' % (t.projectname,  t, t.users))
					errors.append(t)
		elif t.usernames:
			if 'Day' in t.usernames or t.step=='shoot':
				continue
			user = users.get(task_usernames)

			if user:
				qshot.PRINT("Link User on %s/%s - usernames:'%s' user:%s - was %s"
							% (t.projectname, t, t.usernames, user, t.users))
			else:
				qshot.PRINT("SKIP %s/%s - usernames:'%s' - User record not found"
							% (t.projectname, t, t.usernames))

			if user and t.users != [user]:
				setattr(t, 'users', [user])
			elif not user and t.users != []:
				setattr(t, 'users', [])
			changed.append(t)

	if changed:
		PRINT('%i changes' % len(changed))
		if commit:
			m.Task.commit()
	else:
		PRINT('No Changes')

	qshot.sql.events.NO_EVENTS2 = False

if __name__=='__main__':
	cleanup_task_users('heltsuper')
	cleanup_task_users('kardemommeby')
	cleanup_task_users('kutoppen3')
