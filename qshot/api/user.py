# -*- coding: utf-8-*-
__all__ = ['create_user', 'resolve_username']

import qshot
import qshot.lib.helpers as _h
import qshot.sql.model as _m
User = _m.User
if qshot.debug.API_REORGANIZE:
	from .. _base import UniqueNameError
else:
	from _base import UniqueNameError


def create_user(firstname, lastname='', code='', shortname='', assert_unique=True, commit=True, **kwargs):
	name = kwargs.pop('name', '%s %s' % (firstname, lastname))
	U = User
	if not code:
		# todo: merge code and shortname
		import qshot.lib.helpers as _h
		code = _h.str_safe(name).lower()

	if assert_unique:
		if U.find(U.code==code):
			raise UniqueNameError("A user with code '%s' already exists" % code)
		if U.find(U.name==name):
			raise UniqueNameError("A user with name '%s' already exists" % name)
		if shortname and U.find(U.shortname==shortname):
			raise UniqueNameError("A user with shortname '%s' already exists" % shortname)

	if U.find(U.code==code):
		raise UniqueNameError("A user with code '%s' already exists" % code)
	if U.find(U.name==name):
		raise UniqueNameError("A user with name '%s' already exists" % name)
	#if U.find(U.email==email):
	#	raise UniqueNameError("A user with email '%s' already exists" % email)

	shortname = shortname.lower() or firstname.lower()
	if U.find(U.shortname==shortname):
		shortname += '.'+lastname[0].lower()
		if U.find(U.shortname==shortname):
			shortname = '%s_%s' % (firstname, lastname)
			if U.find(U.shortname==shortname):
				raise UniqueNameError("A user with the shortname '%s' already exists" % code)


	entity = User(firstname = firstname,
	              lastname = lastname,
	              name = name,
	              code = code,
	              shortname = shortname.capitalize(),
	              **kwargs)

	entity.add_to_session()
	if commit:
		entity.commit()

		import qshot.entities.user.find as usrfind
		usrfind.CachedQueries().clear()

	return entity

def create(*args, **kwargs):
	qshot.RAISE_HELL('renamed function create')
	return create_user(*args, **kwargs)

##def get_user(arg, users):
##	"""
##	Attempt to locate a specific user in given list of users.
##	``args`` may be Windows display name or login - or Qshot username, shortname, first name etc"""
##	#employee id or email."""
##	arg = arg.lower()
##	users_by_login      = dict((usr['login'].lower(),     usr) for usr in users)
##	users_by_name_os    = dict((usr['name_os'].lower(),   usr) for usr in users)
##	users_by_code       = dict((usr['code'].lower(),      usr) for usr in users)
##	users_by_shortname  = dict((usr['shortname'].lower(), usr) for usr in users)
##	users_by_name       = dict((usr['name'].lower(),      usr) for usr in users)
##	users_by_firstname  = dict((unicode(usr['firstname']).lower(), usr) for usr in users)
##
##	# --------------------------------------------------------------------------
##	# Qvisten hacks
##	if arg in users_by_name_os:
##		return users_by_name_os[arg]
##	elif arg in users_by_login:
##		return users_by_login[arg]
##	elif arg in users_by_shortname:
##		return users_by_shortname[arg]
##	elif arg in users_by_code:
##		return users_by_code[arg]
##	elif arg in users_by_name:
##		return users_by_code[arg]
##	elif arg in users_by_firstname:
##		return users_by_firstname[arg]
##	# --------------------------------------------------------------------------

_RESOLVE_USERNAME_DEBUG = False
USERNAME_RESOLVE_ORDER = ('aliases', 'shortname', 'login', 'name', 'name_os')

def resolve_username(name, userlist=None, resolve_order=None):
	"""

    Resolve a user from string, id or dict. Returns a ``UserEntity`` instance.

    We search for matches on several columns, as defined in ``qshot.api.user.USERNAME_RESOLVE_ORDER``. The default order is ``('aliases', 'shortname', 'login', 'name', 'name_os')``, so that if we have the following users...


        +------------+------------+-----------+
        | shortname   | aliases   | login     |
        +============+============+===========+
        | bobby.bang | bobby      | bang      |
        +------------+------------+-----------+
        | bobby.bing |            | bing      |
        +------------+------------+-----------+

    ...then searching for *'bobby'* gives us user ``bobby.bang``, since the alias takes precendence.

    If two users with the same name exists, a ``qshot.exc.ResolveError`` is raised. This can be avoided by adding the name to ``aliases``, since by default, that column takes precedence.

	"""
	# FixMe: Overlapping functionality in api.user.get_user(), api.user.resolve_username() and _base.resolve_user()
	if '@' in name:
		resolve_order = ['email', 'email_private']
	elif not resolve_order:
		resolve_order = USERNAME_RESOLVE_ORDER
	if not userlist:
		from qshot.api.find import _fnd
		cond = {
		    'operator': 'any',
		    'conditions': [[x, 'contains', name] for x in resolve_order]}
		userlist = _fnd('User', cond)
	name = name.lower()

	userdict = dict((k, {}) for k in resolve_order)#{'shortname':{}, 'login':{}, 'aliases':{}, 'name':{}, 'name_os':{}}
	errors   = dict((k, {}) for k in resolve_order)

	for k in userdict.keys():
		for usr in userlist:
			value = usr[k]
			if value:
				value = value.lower()
				if value in userdict[k] or value in errors[k]:
					if usr.code=='':
						continue
					elif usr.code=='':
						userdict[k][value] = usr
					else:
						if usr.code == 'Marcos_Valin':
							userdict[k][value] = usr # hack
						elif usr.code == 'marcos_valin_old':
							pass # hack
						else:
							errors[k].setdefault(value, [])
							errors[k][value].append(usr)
							if value in userdict[k]:
								errors[k][value].insert(0, userdict[k].pop(value))
				else:
					if k=='aliases':
						# usr.aliases is a comma separated list of alterative names.
						for v in [x.strip() for x in usr['aliases'].split(',')
						          if x.strip()]:
							userdict['aliases'][v.lower()] = usr
					userdict[k][value] = usr

	if any(errors.values()):
		import pprint
		pprint.pprint(errors)
		raise qshot.exc.FindOneError('Duplicate user entries')

	for k in resolve_order:
		if name in userdict[k]:
			return (k, userdict[k][name]) if _RESOLVE_USERNAME_DEBUG else userdict[k][name]
	return (None, None) if _RESOLVE_USERNAME_DEBUG else None

def _resolve_username_test():
	global _RESOLVE_USERNAME_DEBUG
	_RESOLVE_USERNAME_DEBUG = True

	from qshot.api.find import _fnd
	userlist = _fnd('User')
	debug = {}
	result1 = []
	names = ('eilef',
	         'svein', 'svein.otto', 'Svein.Otto', 'Vesteng',
	         'marcos', 'marcos valin',
	         'martin', 'martina', 'kristian', 'kristian.k', 'karijord', 'henrik',
	         'simon', 'simon.d', 'Simon Dahle Nyhus', 'Simon.Nyhus')
	for name in names:
		resolve_key, user = resolve_username(name, userlist)
		result1.append(user)
		debug[name] = (resolve_key, user)
	assert [usr.name for usr in result1] == [u'Eilef Sandnaes',
	                                         u'Vesteng',
	                                         u'Vesteng',
	                                         u'Vesteng',
	                                         u'Vesteng',
	                                         u'Marcos Valin',
	                                         u'Marcos Valin',
	                                         u'Martin Andersson',
	                                         u'Martin Andersson',
	                                         u'Kristian Arntzen Karijord',
	                                         u'Kristian Arntzen Karijord',
	                                         u'Kristian Arntzen Karijord',
	                                         u'Henrik Linnes',
	                                         u'Simon Dahle Nyhus',
	                                         u'Simon Dahle Nyhus',
	                                         u'Simon Dahle Nyhus',
	                                         u'Simon Dahle Nyhus']

	from qshot.api._base import resolve_user
	_RESOLVE_USERNAME_DEBUG = False

	result2 = []
	for name in names:
		user = resolve_user(name, userlist)
		result2.append(user)

	assert [usr.id for usr in result1] ==  [usr.id for usr in result2]

	wrong = []
	for name in names:
		user = resolve_username(name, userlist,
		                        resolve_order=('shortname', 'login', 'aliases', 'name', 'name_os'))
		wrong.append(user)

	assert [usr.name for usr in wrong] == [u'Eilef Sandnaes',
	                                       u'Vesteng',
	                                       u'Vesteng',
	                                       u'Vesteng',
	                                       u'Vesteng',
	                                       u'Marcos Valin',
	                                       u'Marcos Valin',
	                                       u'Martin Skarbo',
	                                       u'Martin Andersson',
	                                       u'Kristian Larsen',
	                                       u'Kristian Arntzen Karijord',
	                                       u'Kristian Arntzen Karijord',
	                                       u'Henrik Linnes',
	                                       u'Simon Furdal',
	                                       u'Simon Dahle Nyhus',
	                                       u'Simon Dahle Nyhus',
	                                       u'Simon Dahle Nyhus']
	return result1, result2

if __name__=='__main__':
	_resolve_username_test()