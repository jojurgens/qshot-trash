import qshot.lib.helpers as _h
from qshot.api._base import m as _m
from qshot.api._base import UniqueNameError
User = _m.User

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


def create_user(firstname, lastname='', code='', assert_unique=True, commit=True, **kwargs):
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

	if U.find(U.code==code):
		raise UniqueNameError("A user with code '%s' already exists" % code)
	if U.find(U.name==name):
		raise UniqueNameError("A user with name '%s' already exists" % name)
	#if U.find(U.email==email):
	#	raise UniqueNameError("A user with email '%s' already exists" % email)

	shortname = firstname.lower()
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


##	shortname = firstname.lower()
##	if U.find(U.shortname==shortname):
##		shortname += '.'+lastname[0].lower()
##		if U.find(U.shortname==shortname):
##			shortname = '%s_%s' % (firstname, lastname)