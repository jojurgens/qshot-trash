# -*- coding: utf-8-*-
import qshot
import qshot.lib.helpers as _h
import qshot.sql.model as _m
User = _m.User
if qshot.debug.API_REORGANIZE:
	from .. _base import UniqueNameError
else:
	from _base import UniqueNameError

##def create_user(firstname, lastname='', code='', assert_unique=True, commit=True, **kwargs):
##	name = kwargs.pop('name', '%s %s' % (firstname, lastname))
##	if not code:
##		code = _h.str_safe(name).lower()
##
##	if assert_unique:
##		if U.find(U.code==code):
##			raise UniqueNameError("A user with code '%s' already exists" % code)
##		if U.find(U.name==name):
##			raise UniqueNameError("A user with name '%s' already exists" % name)
##		#if U.find(U.email==email):
##		#	raise UniqueNameError("A user with email '%s' already exists" % email)
##
##	entity = m.User(firstname=firstname, lastname=lastname, name=name, code=code, **kwargs)
##
##	entity.add_to_session()
##	if commit:
##		entity.commit()
##	return entity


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


def get_user(arg, users):
	"""
	Attempt to locate a specific user in given list of users.
	``args`` may be Windows display name or login - or Qshot username, shortname, first name etc"""
	#employee id or email."""
	arg = arg.lower()
	users_by_login      = dict((usr['login'].lower(),     usr) for usr in users)
	users_by_name_os    = dict((usr['name_os'].lower(),   usr) for usr in users)
	users_by_code       = dict((usr['code'].lower(),      usr) for usr in users)
	users_by_shortname  = dict((usr['shortname'].lower(), usr) for usr in users)
	users_by_name       = dict((usr['name'].lower(),      usr) for usr in users)
	users_by_firstname  = dict((unicode(usr['firstname']).lower(), usr) for usr in users)

	# --------------------------------------------------------------------------
	# Qvisten hacks
	if arg in users_by_name_os:
		return users_by_name_os[arg]
	elif arg in users_by_login:
		return users_by_login[arg]
	elif arg in users_by_shortname:
		return users_by_shortname[arg]
	elif arg in users_by_code:
		return users_by_code[arg]
	elif arg in users_by_name:
		return users_by_code[arg]
	elif arg in users_by_firstname:
		return users_by_firstname[arg]
	# --------------------------------------------------------------------------




##	shortname = firstname.lower()
##	if U.find(U.shortname==shortname):
##		shortname += '.'+lastname[0].lower()
##		if U.find(U.shortname==shortname):
##			shortname = '%s_%s' % (firstname, lastname)