# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import
import sys

__all__ = ['create_user', 'resolve_username']

import qshot
import qshot.lib.helpers as _h
import qshot.sql.model as _m
User = _m.User
from . _base import UniqueNameError

from qshot import loggers
LOG = loggers.getLogger(__name__)

def create_user(firstname='', lastname='', shortname='', email='',
				login='', code='', fm=None, active=True, assign_tasks=True,
				assert_unique=True, commit=True, **kwargs):
	"""
	Create a user in database.

	``shortname`` is what will be displayed in Qshot gui. Usually this is
	first name, or first name and first letter of surname - eg Mickey.m.
	This must be lowercase and ASCII characters only

	``login`` - the user's computer name. This is usually the same as the
	name part of the email address, so passing ``email`` is usually enough.

	``fm`` - The user's id in FileMaker (Qvisten only).

	``kwargs`` - any additional values to set on user's database record. ::

	   create_user('Bobby', 'Bang', shortname='bobby.b', email='bobby.bang@qvisten.no', fm=123)
	   $ qshot create_user --firstname bobby --lastname bang --email bobby.bang@qvisten.no --description "Junior animator and CEO" --fm 123

	Here's a more or less complete list of what values may be added to the user record: ::


        ===================  ============   ===========================================
        name                 type           Description
        ===================  ============   ===========================================
        **active**           *Boolean*      User is currently working
        **assign_tasks**     *Boolean*      Show user name in task menus
        **code**             *String*       Internal
        **email**            *String*       User's work email
        **email_private**    *String*       User's private email. This may be deprecated because of GDPR
        **firstname**        *String*
        **fm**               *Integer*      Qvisten only. The user's id in FileMaker
        **info**             *String*       Usually the user's job title
        **lastname**         *Unicode*
        **location**         *String*       Oslo, external, Kristiansand, etc
        **login**            *String*       Computer user name. This is what is used to automatically log in the user in Qshot gui
        **long_gone**        *Boolean*      User hasn't worked for Qvisten in a long while. Will be hidden in gui by default
        **name**             *Unicode*
        **phone**            *String*
        **shortname**        *Unicode*
        ===================  ============   ===========================================

	"""
	## from qshot import wing
	## wing()

	User = _m.User
	loggers.addStdoutHandler(LOG, format_template='create_user: %(message)s')
	LOG.setLevel(loggers.DEBUG)

	name = kwargs.pop('name', '')
	if not name:
		name = kwargs.pop('name', '%s %s' % (firstname, lastname))
		name = ' '.join([x.capitalize() for x in name.split(' ')])
		LOG.debug('Setting `name` to %s (firstname+lastname)' % name)

	if not login:
		if email:
			login = email.split('@')[0]
			LOG.debug('Setting `login` to same as `email` - %s' % login)
		else:
			raise qshot.ArgumentError('Missing login')

	if shortname:
		shortname = shortname.capitalize()
	else:
		shortname = firstname.capitalize() + '.'+lastname[0].lower()
		LOG.debug("Setting shortname to %s" % shortname)

	if not code:
		# todo: merge code and shortname, or maybe login
		import qshot.lib.helpers as _h
		code = _h.str_safe(name).lower()

	if assert_unique:
		for colname in ('shortname', 'code', 'email', 'login', 'fm', 'name'):
			col = getattr(User, colname)
			value = locals()[colname]
			if value:
				if User.find(col==value):
					raise UniqueNameError("A user with %s '%s' already exists" % (colname, value))
			
	record = User(firstname=firstname, lastname=lastname,
	              name=name, code=code, shortname=shortname,
	              login=login, email=email, fm=fm,
	              **kwargs)
		
	if commit:
		_commit_user(record)
	return record

def _commit_user(record):
	record.add_to_session()
	record.commit()
	LOG.info('Committed %s' % record)

	# Clear various caches, so that the new user is included next time the cache is used
	import qshot.entities.user.find as usrfind
	import qshot.api.cache as cache
	usrfind.CachedQueries().clear()
	cache.GigaCache.clear('User')
	
	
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

    We search for matches on several columns, as defined in
    ``qshot.api.user.USERNAME_RESOLVE_ORDER``. The default order is
    ``('aliases', 'shortname', 'login', 'name', 'name_os')``, so that if we
    have the following users...


        +------------+------------+-----------+
        | shortname   | aliases   | login     |
        +============+============+===========+
        | bobby.bang | bobby      | bang      |
        +------------+------------+-----------+
        | bobby.bing |            | bing      |
        +------------+------------+-----------+

    ...then searching for *'bobby'* gives us user ``bobby.bang``, since the
    alias takes precendence.

    If two users with the same name exists, a ``qshot.exc.ResolveError`` is
    raised. This can be avoided by adding the name to ``aliases``, since by
    default, that column takes precedence.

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
					if usr['code']=='':
						continue
					elif usr['code']=='':
						userdict[k][value] = usr
					else:
						if usr['code'] == 'Marcos_Valin':
							userdict[k][value] = usr # Qvisten hack
						elif usr['code'] == 'marcos_valin_old':
							pass # Qvisten hack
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
	         'martin', 'martina', 'kristian', 'kristian.k', 'henrik',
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