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

from qshot import startup as st
import qshot.sql.model_sqlite as m
import qshot.sql.helpers as sqh
##
import qshot.api2.project.tests as api_project
class TestValidateProject(api_project.TestValidateProject):
	pass
class TestValidateProject2(api_project.TestValidateProject):
	pass


import qshot.apps.bid_days.sequence_bid_days_tests as bid_days
import qshot.apps.bid_days.sum_sec_per_day_test as sum_sec_per_day

class BidDays_test_stuff(sum_sec_per_day.TestStuff):
	pass
class BidDays_layout(bid_days.TestLayoutBid	):
	pass
class BidDays_anim(bid_days.TestAnimBid	  ):
	pass
class BidDays_mock(bid_days.TestMockedBidDays):
	pass

# ..............................................................................

import qshot.entities.note.page.note_page_query_test as note_query

class TestFindNotes(note_query.TestFindNotes):
	pass

class TestFindNotesJoins(note_query.TestFindNotesJoins):
	pass

import qshot.apps.cfx_manager._tests as cfx_manager
class TestCfxManager(cfx_manager.TestDataConversion):
	pass


import qshot.filesys.projectpaths.resolve_path_test
class ResolvePathTest(qshot.filesys.projectpaths.resolve_path_test.ResolvePathTest):
	pass


import qshot.lib.daterange
class TestDateRange(qshot.lib.daterange.TestDateRangeCalculator):
	pass


##import qshot.lib.qtemplates.pathobject_test
##class Qtemplates_pathobject(qshot.lib.qtemplates.pathobject_test.PathTemplateTest):
##	pass

class test_stuff(unittest.TestCase):

	#def test_context(self):
	#	import qshot.core.context
	#	qshot.core.context._test()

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
		m.User(code=self.username,
			   login=self.username)\
			.add_to_session(commit=True)

		st.LoggedInUser.clear(refetch=False)
		st.LoggedInUser._USERNAME = self.username

	def test_auto_setting_user(self):
		# Create a random entity. The user will be fetched and set on
		# LoggedInUser automatically
		# THIS TEST ISNT DOING WHAT ITS SUPPOSED TO
		assert st.LoggedInUser._USERNAME == self.username
		prj = m.Project('hello').add_to_session(commit=True)
		assert st.LoggedInUser._USER.login == self.username

	def test_auto_set_user_from_email(self):
		user = m.User(code='SkrotNisse', login='skrotnisse',
					  email='skrotnisse@qvisten.no')
		user.add_to_session(True)
		st.LoggedInUser.clear(refetch=False)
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



# Inject external test cases into class
##def load_external_tests(testclass, test_cases):
##	if not isinstance(test_cases, (list, tuple)):
##		test_cases = [test_cases]
##	for test_case in test_cases:
##		for name in dir(test_case):
##			if name.startswith("test") or name.startswith('_assert'):
##				attr = getattr(test_case, name)
##				if callable(attr):
##					setattr(testclass, name, attr)


'''
from unittest.mock import patch, MagicMock
class TestLoggedInUserMocky(unittest.TestCase):
	def setUp(self):
		self.username = 'testuser'
		# Clear any existing user data before each test
		st.LoggedInUser.clear(refetch=False)
		st.LoggedInUser._USERNAME = self.username

	@patch('qshot.sql.model.User.find')
	def test_get_user_not_found(self, mock_find):
		# Mock the User.find method to return an empty list
		mock_find.side_effect = [[], [{'shortname': 'Real User'}]]

		user = st.LoggedInUser.user
		self.assertIsNotNone(user)
		self.assertEqual(user, {'shortname': 'Real User'})

		user = st.LoggedInUser.user  # Call again to trigger second return value
		self.assertIsNotNone(user)
		self.assertEqual(user['shortname'], 'Real User')

		# Assert the mock was called exactly twice
		self.assertEqual(mock_find.call_count, 2)

		user = st.LoggedInUser.user

		self.assertIsNotNone(user)
		self.assertEqual(user['shortname'], 'Unknown User')

	@patch('qshot.sql.model.User.find')
	def test_set_user_with_username(self, mock_find_one):
		# Mock the User.find_one method to return a user object
		mock_user = MagicMock()
		mock_user.login = self.username
		mock_find_one.return_value = mock_user

		user = st.LoggedInUser.set_user(self.username)

		self.assertEqual(st.LoggedInUser._USER.login, self.username)

	def test_set_user_with_dict(self):
		user_data = {
			'login': self.username,
			'shortname': 'Test User',
			'id': 1,
			'active': True
		}

		user = st.LoggedInUser.set_user(user_data)

		self.assertEqual(st.LoggedInUser._USER['login'], self.username)
		self.assertEqual(st.LoggedInUser._USER['shortname'], 'Test User')
		self.assertEqual(st.LoggedInUser._USER['id'], 1)

	def test_clear_user(self):
		# Set a user first
		user_data = {'login': self.username}
		st.LoggedInUser.set_user(user_data)

		# Clear the user
		st.LoggedInUser.clear(refetch=False)

		self.assertIsNone(st.LoggedInUser._USER)
		self.assertFalse(hasattr(st.LoggedInUser, '_userdata'))
'''
if __name__=='__main__':
	unittest.main(verbosity=2)
