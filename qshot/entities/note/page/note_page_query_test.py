import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime, date
from qshot.entities.note.page.note_page_scratch import find_notes  # Updated import

class TestFindNotes(unittest.TestCase):

    def make_filters(self, data):
        filters =  {
            'text_search': '',
            'active_projects': False,
            'project': None,
            'all': False,
            'tasks': False,
            'closed': False,
            'author': None,
            'type': None,
            'link_code': None,
            'subject': None,
            'sent': False,
            'step': None,
            'id': None,
            'note_created_enable': False  # Added key
        }
        filters.update(data)
        return filters

    def setUp(self):
        self.patcher_sq_exe = patch('qshot.entities.note.page.note_page_scratch.sqh._sq_exe')
        self.mock_sq_exe = self.patcher_sq_exe.start()
        self.addCleanup(self.patcher_sq_exe.stop)

        self.patcher_name = patch('qshot.entities.note.page.note_page_scratch.qshot.LoggedInUser.name', 'TestUser')
        self.patcher_name.start()
        self.addCleanup(self.patcher_name.stop)

    def test_no_filters(self):
        self.mock_sq_exe.return_value = []
        find_notes()
        expected_substrings = [
            'SELECT', 'FROM Task',
            'INNER JOIN x_Note_Task AS x_Note_Task_1 ON Task.id = x_Note_Task_1.Task_id',
            'INNER JOIN Note ON Note.id = x_Note_Task_1.Note_id',
            "AND Task.usernames='TestUser' AND Task.status NOT IN ('fin','omt','wtg')",
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_closed_filter_enabled(self):
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'closed': False})
        find_notes(filters=filters)
        expected_substrings = [
            "(Note.closed = 0 OR Note.closed IS NULL)"
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_closed_filter_disabled(self):
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'closed': False})
        find_notes(filters=filters)
        expected_substrings = [
            "(Note.closed = 0 OR Note.closed IS NULL)"
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_link_code_filter(self):
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'link_code': 'specific_code'})
        find_notes(filters=filters)
        expected_substrings = [
            "AND Note.link_code = 'specific_code'"
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_text_search_numeric(self):
        """Test find_notes with numeric text_search which should trigger id_search."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'text_search': '12345'})
        find_notes(filters=filters)
        expected_substrings = [
            'WHERE Note.id = 12345',
            'FROM Note',
            'GROUP BY Note.id'
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_sent_filter(self):
        """Test find_notes with sent=True filter."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'sent': True})
        find_notes(filters=filters)
        expected_substrings = [
            "AND Note.author = 'TestUser'",
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_author_filter(self):
        """Test find_notes with a specific author filter."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'author': 'SpecificAuthor'})
        find_notes(filters=filters)
        expected_substrings = [
            "AND Note.author = 'SpecificAuthor'",
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_project_filter_string(self):
        """Test find_notes with project filter as a string."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'project': 'ProjectName'})
        find_notes(filters=filters)
        expected_substrings = [
            "AND Note.projectname = 'ProjectName'",
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_project_filter_id(self):
        """Test find_notes with project filter as an integer ID."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'project': 1692})
        find_notes(filters=filters)
        expected_substrings = [
            "AND Note.project_id=1692",
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_task_filter_with_project_status(self):
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({
            'tasks': True,
            'active_projects': True
        })
        find_notes(filters=filters)
        expected_substrings = [
            'FROM Task',
            'INNER JOIN x_Note_Task AS x_Note_Task_1 ON Task.id = x_Note_Task_1.Task_id',
            'INNER JOIN Note ON Note.id = x_Note_Task_1.Note_id',
            "AND Task.usernames='TestUser' AND Task.status NOT IN ('fin','omt','wtg')",
            "AND Project_1.status = 'active'"
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_type_filter_info(self):
        """Test find_notes with type='info' filter."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'type': 'info'})
        find_notes(filters=filters)
        expected_substrings = [
            "AND Note.type IN ('info','comment')",
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_subject_filter(self):
        """Test find_notes with subject filter."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'subject': 'Important Subject'})
        find_notes(filters=filters)
        expected_substrings = [
            "AND (Note.subject LIKE '%Important Subject%' OR Note.content LIKE '%Important Subject%')",

        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_note_created_filter_on(self):
        """Test find_notes with note_created_enable=True and when='on'."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({
            'note_created_enable': True,
            'note_created': date(2023, 1, 1),
            'note_created_when': 'On'
        })
        find_notes(filters=filters)
        expected_substrings = [
            "AND Note.created_at > '2023-01-01 00:00:00'",
            "AND Note.created_at < '2023-01-01 23:59:59'",

        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    @patch('qshot.entities.note.page.note_page_scratch.sqh._sq_exe')  # Updated patch path
    @patch('qshot.entities.note.page.note_page_scratch.qshot.LoggedInUser.name', 'TestUser')  # Updated patch path
    def test_all_filters_combined(self, mock_sq_exe):
        """Test find_notes with multiple filters combined."""
        mock_sq_exe.return_value = []
        filters = {
            'active_projects': True,
            'all': True,
            'author': 'Bobby',
            'closed': True,
            'link_code': 'rabbit',
            'note_created': date(2018, 12, 1),
            'note_created_enable': True,
            'note_created_when': 'On',
            'project': 1692,
            'sent': False,
            'step': 'model',
            'subject': 'subject',
            'tasks': True,  # This will be overridden to False because 'all' is True
            'text_search': '',
            'type': 'todo',
            'id': None
        }
        find_notes(filters=filters)
        expected_substrings = [
            "AND Note.author = 'Bobby'",
            "AND Note.link_code = 'rabbit'",
            "AND (Note.subject LIKE '%subject%' OR Note.content LIKE '%subject%')",
            "AND Note.step = 'model'",
            "AND Note.type='todo'",
            "AND Note.project_id=1692",
            "AND Project_1.status = 'active'",
            "AND Note.created_at > '2018-12-01 00:00:00'",
            "AND Note.created_at < '2018-12-01 23:59:59'",
            'FROM Note',
            'LEFT OUTER JOIN Reply AS Reply_1 ON Note.id = Reply_1.note_id',
            'LEFT OUTER JOIN Project AS Project_1 ON Project_1.id = Note.project_id',
            'WHERE Note.retired = 0',
            'GROUP BY Note.id'
        ]
        # Since 'all' is True, 'tasks' is set to False, thus 'FROM Note' is used instead of 'FROM Task'
        actual_query = mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)


    def test_all_filters_combined2(self):
        """Test find_notes with multiple filters combined."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({
            'active_projects': True,
            'all': True,
            'author': 'Bobby',
            'closed': True,
            'link_code': 'rabbit',
            'note_created': date(2018, 12, 1),
            'note_created_enable': True,
            'note_created_when': 'On',
            'project': 1692,
            'step': 'model',
            'subject': 'subject',
            'tasks': True,
            'type': 'todo'
        })
        find_notes(filters=filters)
        expected_substrings = [
            "AND Note.author = 'Bobby'", "AND Note.link_code = 'rabbit'",
            "AND (Note.subject LIKE '%subject%' OR Note.content LIKE '%subject%')",
            "AND Note.step = 'model'", "AND Note.type='todo'", "AND Note.project_id=1692",
            "AND Project_1.status = 'active'", "AND Note.created_at > '2018-12-01 00:00:00'",
            "AND Note.created_at < '2018-12-01 23:59:59'", 'FROM Note',
            'LEFT OUTER JOIN Reply AS Reply_1 ON Note.id = Reply_1.note_id',
            'LEFT OUTER JOIN Project AS Project_1 ON Project_1.id = Note.project_id'
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_text_search_with_special_characters(self):
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'text_search': "test's query"})
        find_notes(filters=filters)
        expected_substrings = [
            "(Note.subject LIKE '%test's query%'",
            "OR Note.content LIKE '%test's query%'",
            "OR Note.projectname LIKE '%test's query%'",
            "OR Note.author LIKE '%test's query%'",
            "OR Reply_1.content LIKE '%test's query%')"
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_text_search_non_numeric(self):
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'text_search': 'some text'})
        find_notes(filters=filters)
        expected_substrings = [
            "WHERE Note.retired = 0",
            "LIKE '%some text%'",
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_id_filter_list(self):
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({
            'id': [1, 2, 3], 'active_projects': True, 'tasks': True
        })
        find_notes(filters=filters)
        expected_substrings = [
            "AND Note.id IN (1,2,3)",
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_tasks_filter(self):
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'tasks': True})
        find_notes(filters=filters)
        expected_substrings = [
            'FROM Task', 'INNER JOIN x_Note_Task AS x_Note_Task_1 ON Task.id = x_Note_Task_1.Task_id',
            'INNER JOIN Note ON Note.id = x_Note_Task_1.Note_id',
            "AND Task.usernames='TestUser' AND Task.status NOT IN ('fin','omt','wtg')",
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)


##import unittest
##from unittest.mock import patch, MagicMock
##from datetime import date
##from qshot.entities.note.page.note_page_scratch import find_notes

class TestFindNotesJoins(unittest.TestCase):

    def make_filters(self, data):
        filters = {
            'text_search': '',
            'active_projects': False,
            'project': None,
            'all': False,
            'tasks': False,
            'closed': False,
            'author': None,
            'type': None,
            'link_code': None,
            'subject': None,
            'sent': False,
            'step': None,
            'id': None,
            'note_created_enable': False
        }
        filters.update(data)
        return filters

    def setUp(self):
        self.patcher_sq_exe = patch('qshot.entities.note.page.note_page_scratch.sqh._sq_exe')
        self.mock_sq_exe = self.patcher_sq_exe.start()
        self.addCleanup(self.patcher_sq_exe.stop)

        self.patcher_name = patch('qshot.entities.note.page.note_page_scratch.qshot.LoggedInUser.name', 'TestUser')
        self.patcher_name.start()
        self.addCleanup(self.patcher_name.stop)

    def test_task_join(self):
        """Test inner join with Task table when tasks filter is enabled."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'tasks': True})
        find_notes(filters=filters)
        expected_substrings = [
            'FROM Task',
            'INNER JOIN x_Note_Task AS x_Note_Task_1 ON Task.id = x_Note_Task_1.Task_id',
            'INNER JOIN Note ON Note.id = x_Note_Task_1.Note_id'
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_reply_join(self):
        """Test outer join with Reply table."""
        self.mock_sq_exe.return_value = []
        find_notes()
        expected_substrings = [
            'LEFT OUTER JOIN Reply AS Reply_1 ON Note.id = Reply_1.note_id'
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_project_join_with_active_filter(self):
        """Test outer join with Project table when active_projects filter is enabled."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'active_projects': True})
        find_notes(filters=filters)
        expected_substrings = [
            'LEFT OUTER JOIN Project AS Project_1 ON Project_1.id = Note.project_id',
            "AND Project_1.status = 'active'"
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_project_id_join_with_project_filter(self):
        """Test inner join with Project table when project filter is enabled with an integer project ID."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'project': 123})
        find_notes(filters=filters)
        expected_substrings = [
            'AND Note.project_id=123'
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_project_name_join_with_string_project_filter(self):
        """Test join with Project table when project filter is a project name."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'project': 'MyProject'})
        find_notes(filters=filters)
        expected_substrings = [
            "AND Note.projectname = 'MyProject'"
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)

    def test_text_search_with_reply_content(self):
        """Test text search across Reply and Note tables."""
        self.mock_sq_exe.return_value = []
        filters = self.make_filters({'text_search': 'some text'})
        find_notes(filters=filters)
        expected_substrings = [
            "LIKE '%some text%'",
            "OR Reply_1.content LIKE '%some text%'"
        ]
        actual_query = self.mock_sq_exe.call_args[0][0]
        for substring in expected_substrings:
            self.assertIn(substring, actual_query)


if __name__ == '__main__':
    unittest.main(verbosity=1)
