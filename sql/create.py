from threading import Thread
from model import FUCK_THIS, User
from qshot.lib.helpers import str_safe

# This module uses is own session, so as not to interfere with the gui session.
# Otherwise, we'll get lits of obscure session errors when submittting a lot
# of data quickly
SESSION = FUCK_THIS(scoped=False)

class UniqueNameError(BaseException):
	pass

##class CreateEntity(object):
##	def __init__(self, session=None):
##		session = session or init()
##		self.shotgun_batch = []
##
##	#def ensure_umnique(self, entity_class, code):


##def set_value(task, key, value):
##	if value != -1:
##		if not hasattr(task, key):
##			raise AttributeError("Table 'Task' has no column '%s'"%key)
##		__debug(u'%s.%s = %s' % (task, key, value))
##		setattr(task, key, value)
##		updated.append(task)

def create_user(firstname, lastname,
                working=None, login=None, phone=None,
                email=None, email_private=None,
                shotgun_status='dis',
                callback=None):

	args = locals().copy()
	#for k in ('session', 'callback'):
	args.pop('callback')


	#SESSION = FUCK_THIS(scoped=True)

##	if session is None:
##		session = init()
##		session_close = True
##	else:
##		session_close = False

	# --------------------------------------------------------------------------
	code = str_safe(firstname+' '+lastname, scandinavian=False).lower()
	name = firstname+' '+lastname

	if SESSION.query(User).filter(User.name==name).all():
		raise UniqueNameError("A user named '%s' already exists")

	user = User(code=code, name=name, **args)
	SESSION.add(user)
	SESSION.commit()
	#session.rollback()

	# --------------------------------------------------------------------------

	def on_shotgun_create(result):
		user.sg = result['id']
		try:
			SESSION.commit()
		except Exception as err:
			print err
			raise err

		if callback is not None:
			callback(user)

		#SESSION.close()

	args['status_list'] = args.pop('shotgun_status')
	args['computer_login'] = args.pop('login')

	thread = Thread(target=shotgun_create,
	                args=('HumanUser', args.copy(), on_shotgun_create))
	thread.start()

	return user


def shotgun_create(entity_type, data, callback=None):
	import time
	print 'Connect to shotgun'
	from apps.shotgun import Shotgun
	from apps.shotgun.schema import ShotgunSchema
	sg = Shotgun()
	sg_schema = ShotgunSchema()

	schema = sg_schema.get(entity_type)
	translated = {}

	for k, v in data.items():
		translated[schema.key(k)] = v


	print 'Save to shotgun'
	result = sg.create(entity_type, translated, ['id'])
	print 'Save to shotgun done'

	if callable(callback):
		print 'callback:', callback
		callback(result)


if __name__=='__main__':

	import string, random
	def randstr():
		return ''.join(random.choice(string.letters) \
		               for i in xrange(random.randint(6,12)))

	def callback(entity):
		print 'CALLBACK', entity

	create_user('abc_test', randstr(),
	            login = randstr(),
	            working = True,
	            email = randstr()+'@qvisling.no',
	            email_private = randstr()+'@arse.az',
	            callback = callback)

	session = init(echo=0)
	users = session.query(User).order_by(User.id.desc()).all()
	data = [usr.extract() for usr in users]
	1

	#session.query(Shot).filter(Shot.t_light_artist.like('raymond')).group_by().join