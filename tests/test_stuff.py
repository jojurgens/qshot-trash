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
from qshot import startup as st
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
		st.LoggedInUser.clear()
		self.username = os.getenv('USERNAME', os.getenv('USER'))
		st.LoggedInUser._USERNAME = self.username

	def test_auto_setting_user(self):
		# no user set initially
		assert not hasattr(st.LoggedInUser, 'USER')

		# Create a random entity. The user will be fetched and set on
		# LoggedInUser automatically
		prj = m.Project('hello')
		assert st.LoggedInUser._USER.login == self.username

	def test_auto_set_user_from_login(self):
		# Create a user with the current login
		assert not hasattr(st.LoggedInUser, 'USER')

		# User is set automatically when LoggedInUser.user property method is called
		assert st.LoggedInUser.user.login == 'Demo User'

		# Create a user with the same login name as the username in current os session
		user = m.User(code=self.username, login=self.username)
		user.add_to_session(True)
		st.LoggedInUser.clear()

		assert st.LoggedInUser._USER is None
		assert st.LoggedInUser.user is user # property method
		assert st.LoggedInUser._USER is user

	def test_auto_set_user_from_email(self):
		user = m.User(code='SkrotNisse', login='XXX',
					  email='skrotnisse@qvisten.no')
		user.add_to_session(True)
		st.LoggedInUser.clear()
		assert st.LoggedInUser._USER is None
		st.LoggedInUser._USERNAME = 'skrotnisse'
		assert st.LoggedInUser.user is user

	def test_set_user(self):
		from qshot import startup as st
		user = m.User(code='bobby.bang', login='foo', email='bobby@bang.se')
		user.add_to_session(True)
		st.LoggedInUser._USERNAME = 'foo'
		st.LoggedInUser.set_user(user)
		assert st.LoggedInUser._USER is user
		assert st.LoggedInUser.user is user

if __name__=='__main__':
	unittest.main(verbosity=2)
