from qshot.lib.qpath import Path
from qscripts_config import cachedir
from entities_shotgun import get_entity_class


def _get_cached_entity_list(entity_type, cached):
	cachefile = Path(cachedir, 'shotgun/%s.pcl' % entity_type)
	entitylist_class = get_entity_class(entity_type, True)

	if cached and cachefile.exists():
		data = cachefile.read(pickle=True)
		entitylist = entitylist_class(data)
		return entitylist
	else:
		entitylist = entitylist_class.find(all_fields=True)
		cachefile.write(entitylist.extract(pickleable=True), pickle=True)
		return cachefile

def get_users(cached=True):
	return _get_cached_entity_list('HumanUser', cached)

def get_user(cached=True, *args):
	'''Tries to figure out user. Arguments may be firstname/lastname, firstname only,
	Shotgun login name or email adress.

	#Note thatthis function always uses the cached user list (if one exists),
	#so call get_users(cache=False) first if you need to If ``cached`` is True (default), uses
	#previously cached list of users rather than fetching from Shotgun'''


	found_something = []

	# silly magic stuff to make it easy to call this
	if len(args)==2 and args[1] in (True, False):
		cached = args[1]
		args = args[0],
	if isinstance(cached, basestring):
		args = cached,
		cached = True

	if not args:
		raise TypeError('no args')

	users = get_users(cached)

	if len(args)>2:
		raise ValueError('Maximum two arguments')

	def get_firstname_lastname(firstname, lastname):
		firstname, lastname = firstname.lower(), lastname.lower()
		for user in users:
			if user.firstname.lower()==firstname and user.lastname.lower()==lastname:
				return user

	if len(args)==2:
		first_last = get_firstname_lastname(*args)
		if first_last:
			return first_last

	if ' ' in args[0]:
		firstname, lastname = args[0].split(' ')[0], ' '.join(args[0].split(' ')[1:])
		first_last = get_firstname_lastname(firstname, lastname)
		if first_last:
			return first_last
	else:
		arg = args[0].lower()
		for user in users:
			if user.firstname.lower()==arg:
				found_something.append(user)

			if user.email.lower()==arg:
				found_something.append(user)

			if user.login.lower()==arg:
				found_something.append(user)

	if found_something:
		found_something = list(set(found_something))
		if len(found_something)>1:
			raise Exception('Found more than one User')
		return found_something[0]

	return None


if __name__=='__main__':
	even = get_user('Even')
	even2 = get_user('Even Holte')
	joju = get_user('jo')
	joju3 = get_user('jo.j')
	moov = get_user('morten overlie')
	users = get_users()
	1