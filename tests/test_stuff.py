"""
Runs various test function that are spread out throgh the Qshot code.
These are not full fledged tests yet, but we should still run them.
Note that these all work against the production database, not a fake SqLite db,
so care should be taken not to change or add any data with these tests.
Several tests also require the Qvisten file server to be avilable
"""
import os
import unittest
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
import uuid
import qshot
from qshot.qsix import reload
from qshot import startup
from qshot.core import login
import qshot.sql.model_sqlite as m
import qshot.sql.helpers as sqh

class test_stuff(unittest.TestCase):

	#def test_context(self):
	#	import qshot.context
	#	qshot.context._test()

	def test_timecode(self):
		import qshot.lib.edl.timecode as tc
		tc.test()

	def test_timecode_docs(self):
		import qshot.lib.edl.timecode as tc
		import doctest
		dtest = doctest.DocTestSuite(tc)
		dtest.debug()

	def test_dbconfig(self):
		import qshot.config.dbconfig
		qshot.config.dbconfig._test()

class TestLoggedInUser(unittest.TestCase):

	def setUp(self):
		m.set_sqlite_session()
		sqh.replace_sessions()

		self.username = os.getenv('USERNAME', os.getenv('USER'))

	def tearDown(self):
		qshot.USERNAME = self.username
		reload(login)
		reload(startup)

	def test_1_auto_setting_user(self):
		# Create a random entity. The user will be fetched and set on
		# LoggedInUser automatically
		reload(login)
		reload(startup)

		assert startup.LoggedInUser._USERNAME == self.username
		assert startup.LoggedInUser._USER is None
		startup.create_default_user()
		m.Project('hello').add_to_session(commit=True)
		assert startup.LoggedInUser._USER.login == self.username

	def test_2_auto_set_user_from_email(self):
		reload(login)
		reload(startup)

		assert startup.LoggedInUser._USER is None

		#os.environ['DONT_SET_USER'] = '1'
		user = m.User(code='SkrotNisse',
					  shortname='bolla',
					  login='fiskebolle',
					  email='skrotnisse@qvisten.no')

		user.add_to_session(commit=True)
		assert startup.LoggedInUser._USER is None

		startup.LoggedInUser._USERNAME = 'skrotnisse'
		assert startup.LoggedInUser.id is user.id

	def test_3_set_user(self):
		code = str(uuid.uuid1())
		login = str(uuid.uuid1())
		email = str(uuid.uuid1())

		from qshot import startup as startup
		user = m.User(code=code, login=login, email=email+'@qvisten.no')
		user.add_to_session(True)

		startup.LoggedInUser._USERNAME = login
		startup.LoggedInUser.set_user(user)
		assert startup.LoggedInUser._USER.code == code
		assert startup.LoggedInUser._USER.login == login

if __name__=='__main__':
	unittest.main(verbosity=2)
