from qshot.api._base import _auto_session, m, h, UniqueNameError

@_auto_session
def create_user(firstname, lastname='', code='', commit=True, **kwargs):
	#kwargs.update(locals())
	#kwargs.pop('kwargs')
	name = kwargs.pop('name', '%s %s' % (firstname, lastname))
	if not code:
		code = h.str_safe(name).lower()

	U = m.User
	if U.find(U.code==code):
		raise UniqueNameError("A user with code '%s' already exists" % code)
	if U.find(U.name==name):
		raise UniqueNameError("A user with name '%s' already exists" % name)
	#if U.find(U.email==email):
	#	raise UniqueNameError("A user with email '%s' already exists" % email)

	entity = m.User(firstname=firstname, lastname=lastname, name=name, code=code, **kwargs)
	return entity