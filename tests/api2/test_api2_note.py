import os, sys, warnings, unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap()
_setup_testdata.create_current_user()
sys.path.pop(0)

import qshot
import qshot.sql
import qshot.sql.config
import qshot.sql.model as m
from qshot.lib.qdebug.helpers import run_test

if 'api2' in __file__:
	import qshot.api2 as api
	from qshot.api2 import note as api_note
else:
	import qshot.api as api
	from qshot.api import note as api_note


THUMBNAIL = """{'thumbnail_source_filesize': 69.29, 'thumbnail_sizes': [(320, 320)], 'thumbnail_fit': 'square',
				'thumbnail_origin': qshot.environment.STORAGE + '/thumbnails/HACK SHIT/User/889/thumbnail_320.png',
				'thumbnail_path': qshot.environment.STORAGE + '/thumbnails/HACK SHIT/User/906/thumbnail_320.png',
				'thumbnail_date': '2016-05-26 15:35:22', 'thumbnail_source_date': '2015-11-02 11:41:53',
				'thumbnail_source': qshot.environment.STORAGE + '/thumbnail_source/User/906/thumbnail_320.png',
				'thumbnail_source_dimensions': (320, 320)}"""


class test_Api_Note(unittest.TestCase):

	def _create_asset_entities(self):
		project	= m.Project('prj')
		ass		= m.Asset('ass', project=project)
		asstask	= api._create_task(ass, 'anim')
		return project, ass, asstask
		#m.Task('anim', step='anim', status='ip',

	def _create_shot_entities(self):
		project	= m.Project('prj')
		sequence   = m.Sequence('seq', project=project)
		shot	   = m.Shot('shot', project=project, sequence=sequence)
		take	   = m.Take('take', project=project, shots=[shot])
		version	= m.Version('version', project=project, sequence=sequence,
							   shot=shot, take=take, step='comp')
		shottask   = api._create_task(shot, step='comp')
		return project, sequence, shot, take, version, shottask

	def test_create_basic(self):
		if sys.version_info.major==3:
			print('Skip TestVariousStuff.test_api_cache2() in Python 3')
			return
		project = m.Project('prj')
		project.add_to_session() # @session-bind-bug
		ass = m.Asset('ass',
					  project = project,
					  _thumbnail = THUMBNAIL,
					  add_to_session = True)

		note1 = api_note.create(subject = 'unittest',
								author = 'unittest',
								assets = ass,
								commit = False)
		assert note1.project is project
		assert note1.assets == [ass]
		assert not note1.tasks
		assert note1.linked_entity_type == 'Asset'
		assert note1.link_code == 'ass'

	def test_create_note_on_task__auto_add_asset(self):
		#warnings.warn(
		#	qshot.constants.DISABLED_TEST+': test_Api_Note.test_create_note_on_task__auto_add_asset()'
		#)
		project, ass, task = self._create_asset_entities()
		note1 = api_note.create(
			subject='unittest', author='unittest',
			project=project, tasks=task, commit=False
		)
		assert note1.project is project
		assert note1.assets == [ass]
		assert note1.tasks == [task]
		assert note1.linked_entity_type == 'Asset'
		assert note1.link_code == 'ass'

	def test_1_create_take_note(self):
		warnings.warn(qshot.constants.DISABLED_TEST+': test_Api_Note.test_1_create_take_note')
		return
		project, sequence, shot, take, version, shottask = self._create_shot_entities()
		version.set_thumbnail(THUMBNAIL)
		# setting Note.shots by copying Take.shots will FAIL if they havent been committed yet
		take.add_to_session()
		#take.commit()
		note1 = api_note.create(subject='unittest', author='unittest',
								takes=take, commit=False)
		assert note1.takes == [take]
		assert note1.shots == [shot]
		assert note1.versions == []
		assert note1._thumbnail == THUMBNAIL

	def test_create_errors(self):
		project = m.Project('p')
		project.add_to_session() # @session-bind-bug

		with self.assertRaises(qshot.exc.CreateEntityError) as context:
			api_note.create(
				subject = 'unittest',
				author = 'unittest',
				project = project
			)
		self.assertEqual(
			str(context.exception), 'Notes must be linked to an entity'
		)

		with self.assertRaises(qshot.core.exceptions.CreateEntityError) as context:
			api_note.create(
				subject = 'unittest',
				author = 'unittest',
				assets = (
					m.Asset('ass', project=project),#, add_to_session=True),
					m.Asset('ass2', project=project)#, add_to_session=True)
				),
				project = project
			)
		self.assertEqual(
			str(context.exception), 'Notes can only be linked to a single entity'
		)

		with self.assertRaises(qshot.core.exceptions.NothingFoundError) as context:
			api_note.create(
				subject = 'unittest',
				author = 'unittest',
				assets = 999,
				project = project
			)
		self.assertIn(
			'Found no records matching clause Asset.id=999', str(context.exception)
		)

	def test_add_multiple_linked(self):
		test_Api_Note.test_add_multiple_linked
		project = m.Project('p')
		project.add_to_session() # @session-bind-bug

		shot1 = m.Shot('s1', project=project)
		shot2 = m.Shot('s2', project=project)

		with self.assertRaises(qshot.core.exceptions.CreateEntityError) as context:
			api._create_note('subject', 'content', shots=[shot1, shot2])
		assert str(context.exception) == 'Notes can only be linked to a single entity'

	def test_missing_arguments(self):
		p = m.Project('p')
		s = m.Shot('s1', project=p)

		with self.assertRaises(qshot.exc.ArgumentError) as context:
			api._create_note(shots = [s])
		self.assertEqual(str(context.exception), 'Subject and content fields are empty')

		with self.assertRaises(qshot.exc.CreateEntityError) as context:
			api._create_note('x', project=p)
		self.assertEqual(str(context.exception), 'Notes must be linked to an entity')

	def test_add_note_to_entity_without_project(self):

		project = m.Project('p')
		shot_with_project = m.Shot('s1', project=project)
		shot_with_project.add_to_session(True)
		shot_without_project = m.Shot('s2')

		api._create_note(subject='x', shots=shot_with_project.id)

		with self.assertRaises(qshot.exc.ArgumentError) as context:
			api._create_note(subject='x', shots=[shot_without_project])
		self.assertEqual(str(context.exception), 'Missing project')

		with self.assertRaises(qshot.exc.CreateEntityError) as context:
			api._create_note('x', project=m.Project('p2'), shots=[shot_with_project])
		self.assertEqual(str(context.exception), 'project/entity.project mismatch')



class NEWtests(unittest.TestCase):
	"""Tests for the Note API functionality excluding entity linking."""

	def setUp(self):
		# Set up a test project and other necessary setup
		self.project = m.Project('TestProject')
		self.project.add_to_session()  # Assuming add_to_session adds to SQLAlchemy session

	def test_create_note_minimal(self):
		"""Test creating a note with minimal required fields."""
		note = api_note.create(
			subject='Test Subject',
			content='Test Content',
			author='tester',
			type='todo',
			ticket=True,  # Since we're not linking to any entities
			commit=False
		)
		self.assertEqual(
			[note.project, note.content, note.author, note.type],
			[None, 'Test Content', 'tester', 'todo']
		)
		self.assertIsNone(note.project)

	def test_create_note_missing_subject_and_content(self):
		"""Test that creating a note without subject and content raises an error."""
		with self.assertRaises(qshot.exc.ArgumentError) as context:
			api_note.create(
				author='tester',
				type='todo',
				ticket=True,
				commit=False
			)
		self.assertEqual(str(context.exception), 'Subject and content fields are empty')

	def test_update_note(self):
		"""Test updating a note's fields."""
		note = api_note.create(
			subject='Original Subject',
			content='Original Content',
			author='tester',
			type='todo',
			ticket=True,
			commit=False
		)
		updated_note = api_note.update(
			note,
			subject='Updated Subject',
			content='Updated Content',
			status='closed',
			commit=False
		)
		self.assertEqual([
			updated_note.subject, updated_note.content, updated_note.status
		], [
			'Updated Subject', 'Updated Content', 'closed'
		])

	def test_create_note_no_project(self):
		"""Test that creating a note without a project raises an error when not a ticket."""
		with self.assertRaises(qshot.exc.ArgumentError) as context:
			api_note.create(
				subject='Test Note',
				content='Content',
				author='tester',
				type='todo',
				ticket=False,
				commit=False
			)
		self.assertEqual(str(context.exception), 'Missing project')

	#def test_create_note_no_entity(self):
	#	"""Test that creating a note without a project raises an error when not a ticket."""
	#	with self.assertRaises(qshot.exc.SchemaError) as context:
	#		api_note.create(
	#			subject='Test Note',
	#			content='Content',
	#			author='tester',
	#			type='todo',
	#			ticket=False,
	#			commit=False
	#		)
	#	self.assertEqual(str(context.exception), 'Notes must be linked to an entity')



class TestEntityLinking(unittest.TestCase):
	"""Tests for linking notes to entities like assets, shots, etc."""

	def setUp(self):
		self.project = m.Project('TestProject')
		self.asset = m.Asset('TestAsset', project=self.project)
		self.shot = m.Shot('TestShot', project=self.project)
		self.sequence = m.Sequence('TestSequence', project=self.project)
		self.version = m.Version('TestVersion', project=self.project, shot=self.shot)
		self.asset.add_to_session()
		self.shot.add_to_session()
		self.sequence.add_to_session()
		self.version.add_to_session()

	def test_create_note_linked_to_asset(self):
		"""Test creating a note linked to an asset."""
		note = api_note.create(
			subject='Note linked to asset',
			content='Content',
			author='tester',
			type='todo',
			project=self.project,
			assets=self.asset,
			commit=False
		)
		self.assertEqual(note.assets, [self.asset])
		self.assertEqual(note.linked_entity_type, 'Asset')
		self.assertEqual(note.link_code, self.asset.code)

	def test_create_note_linked_to_shot(self):
		"""Test creating a note linked to a shot."""
		note = api_note.create(
			subject='Note linked to shot',
			content='Content',
			author='tester',
			type='todo',
			project=self.project,
			shots=self.shot,
			commit=False
		)
		self.assertEqual(note.shots, [self.shot])
		self.assertEqual(note.linked_entity_type, 'Shot')
		self.assertEqual(note.link_code, self.shot.code)

	def test_create_note_with_multiple_links(self):
		"""Test that creating a note linked to multiple entities raises an error."""
		with self.assertRaises(qshot.exc.CreateEntityError):
			api_note.create(
				subject='Invalid multiple links',
				content='Content',
				author='tester',
				type='todo',
				project=self.project,
				assets=[self.asset, m.Asset('AnotherAsset', project=self.project)],
				commit=False
			)

	def test_create_note_invalid_entity(self):
		"""Test that linking to an invalid entity raises an error."""
		with self.assertRaises(qshot.core.exceptions.NothingFoundError):
			api_note.create(
				subject='Note linked to invalid entity',
				content='Content',
				author='tester',
				type='todo',
				project=self.project,
				assets=999,  # Assuming 999 is an invalid ID
				commit=False
			)


class TestAutoTaskSetting(unittest.TestCase):
	"""Tests for auto-setting tasks based on steps."""

	def setUp(self):
		self.project = m.Project('TestProject')
		self.asset = m.Asset('TestAsset', project=self.project)
		self.shot = m.Shot('TestShot', project=self.project)
		self.asset.add_to_session()
		self.shot.add_to_session()

	def test_auto_create_task_when_none_exist(self):
		"""Test that a task is auto-created when none exist for the step."""
		note = api_note.create(
			subject='Note with auto-created task',
			project=self.project,
			assets=self.asset,
			step='model',
			auto_create_tasks=True,
			commit=False
		)
		self.assertEqual(len(note.tasks), 1)
		task = note.tasks[0]
		self.assertEqual(task.step, 'model')
		self.assertEqual(task.asset, self.asset)

	def test_use_existing_task(self):
		"""
		Test that an existing task is used if it matches the step AND that
		the entity AND the project to link to is extracted from the task.
		"""
		existing_task = api.task.create(
			self.asset,
			step='model',
			status='wtg',
			project=self.project,
			commit=False
		)
		note = api_note.create(
			subject='Note using existing task',
			#content='Content',
			#author='tester',
			type='todo',
			#project=self.project,
			#assets=self.asset,
			tasks = existing_task,
			step='model',
			auto_create_tasks=True,
			commit=False
		)
		self.assertEqual(note.tasks, [existing_task])

	def test_no_auto_create_task(self):
		"""Test that no task is created when auto_create_tasks is False."""
		note = api_note.create(
			subject='Note without auto-created task',
			content='Content',
			author='tester',
			type='todo',
			project=self.project,
			assets=self.asset,
			step='model',
			auto_create_tasks=False,
			commit=False
		)
		self.assertEqual(len(note.tasks), 0)



class TestNoteOnVersions(unittest.TestCase):
	"""Tests for creating notes on versions."""

	def setUp(self):
		self.project = m.Project('TestProject')
		self.sequence = m.Sequence('TestSequence', project=self.project)
		self.shot = m.Shot('TestShot', project=self.project, sequence=self.sequence)
		self.version = m.Version('TestVersion', project=self.project, shot=self.shot, step='comp')
		self.sequence.add_to_session()
		self.shot.add_to_session()
		self.version.add_to_session()

	def test_create_note_on_version(self):
		"""Test creating a note linked to a version."""
		note = api_note.create(
			subject='Note on version',
##			content='Content',
##			author='tester',
##			type='todo',
##			project=self.project,
			versions=self.version,
##			step='comp',
##			auto_create_tasks=True,
			commit=False
		)
		self.assertEqual(note.versions, [self.version])
		self.assertEqual(note.shots, [self.shot])
		self.assertEqual(note.linked_entity_type, 'Shot')
		self.assertEqual(note.link_code, self.version.code)
		self.assertEqual(len(note.tasks), 1)
		task = note.tasks[0]
		self.assertEqual(task.step, 'comp')
		self.assertEqual(task.shot, self.shot)

	def test_note_thumbnail_set_from_version(self):
		"""Test that the note's thumbnail is set from the version's thumbnail."""
		self.version._thumbnail = '{"thumbnail_path": "/foo"}'
		note = api_note.create(
			subject='Note with thumbnail from version',
			versions=self.version,
			auto_create_tasks=True,
			commit=False
		)
		self.assertEqual(note._thumbnail, '{"thumbnail_path": "/foo"}')

	def test_create_note_on_version_without_step(self):
		"""Test that the note's step is set from the version's step if not provided."""
		note = api_note.create(
			subject='Note on version without step',
			content='Content',
			author='tester',
			type='todo',
			project=self.project,
			versions=self.version,
			auto_create_tasks=True,
			commit=False
		)
		self.assertEqual(note.step, 'comp')
		self.assertEqual(len(note.tasks), 1)
		task = note.tasks[0]
		self.assertEqual(task.step, 'comp')


def run():
	run_test(test_Api_Note)
	run_test(NEWtests)
	run_test(TestEntityLinking)
	run_test(TestAutoTaskSetting)
	run_test(TestNoteOnVersions)


if __name__=='__main__':
	run()
