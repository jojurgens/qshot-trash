# -*- coding: utf-8-*-
from __future__ import print_function


import os, sys
import unittest
import warnings
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import qshot
import qshot.sql
import qshot.sql.config
import qshot.sql.base as base
import qshot.sql.events as events
events.NO_EVENTS2 = True
import qshot.sql.model as m
import qshot.api as api
import qshot.api.task as api_task
import qshot.api.note as api_note
from qshot.lib.qdebug.helpers import assert_raises, run_test

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

THUMBNAIL = """{'thumbnail_source_filesize': 69.29, 'thumbnail_sizes': [(320, 320)], 'thumbnail_fit': 'square',
                'thumbnail_origin': qshot.STORAGE + '/thumbnails/HACK SHIT/User/889/thumbnail_320.png',
                'thumbnail_path': qshot.STORAGE + '/thumbnails/HACK SHIT/User/906/thumbnail_320.png',
                'thumbnail_date': '2016-05-26 15:35:22', 'thumbnail_source_date': '2015-11-02 11:41:53',
                'thumbnail_source': qshot.STORAGE + '/thumbnail_source/User/906/thumbnail_320.png',
                'thumbnail_source_dimensions': (320, 320)}"""


class test_Api_Note(unittest.TestCase):

	def _create_asset_entities(self):
		project    = m.Project('prj')
		ass        = m.Asset('ass', project=project)
		asstask    = api._create_task(ass, 'anim')
		return project, ass, asstask
		#m.Task('anim', step='anim', status='ip',

	def _create_shot_entities(self):
		project    = m.Project('prj')
		sequence   = m.Sequence('seq', project=project)
		shot       = m.Shot('shot', project=project, sequence=sequence)
		take       = m.Take('take', project=project, shots=[shot])
		version    = m.Version('version', project=project, sequence=sequence,
		                       shot=shot, take=take, step='comp')
		shottask   = api._create_task(shot, step='comp')
		return project, sequence, shot, take, version, shottask

	def test_create_basic(self):
		if sys.version_info.major==3:
			print('Skip TestVariousStuff.test_api_cache2() in Python 3')
			return
		project = m.Project('prj')
		ass = m.Asset('ass',
					  project = project,
					  _thumbnail = THUMBNAIL,
					  add_to_session = True)
		#task = api_task.create(ass, 'anim')
		#task._thumbnail = 'taskthumb'

		note1 = api_note.create(subject = 'unittest',
								author = 'unittest',
								assets = ass,
								commit = False)
		assert note1.project is project
		assert note1.assets == [ass]
		assert not note1.tasks
		assert note1.linked_entity_type == 'Asset'
		assert note1.link_code == 'ass'


	def __test_create_note_on_task__auto_add_asset(self):
		project, ass, task = self._create_asset_entities()
		note1 = api_note.create(subject='unittest', author='unittest', tasks=task, commit=False)
		assert note1.project is project
		assert note1.assets == [ass]
		assert note1.tasks == [task]
		assert note1.linked_entity_type == 'Asset'
		assert note1.link_code == 'ass'


	def test_1_create_take_note(self):
		print('test_1_create_take_note is disabled')
		return
		project, sequence, shot, take, version, shottask = self._create_shot_entities()
		version._thumbnail = THUMBNAIL
		# setting Note.shots by copying Take.shots will FAIL if they havent been committed yet
		take.add_to_session()
		#take.commit()
		note1 = api_note.create(subject='unittest', author='unittest',
		                        takes=take, commit=False)
		assert note1.takes == [take]
		assert note1.shots == [shot]
		assert note1.versions == []
		assert note1._thumbnail == THUMBNAIL

	def test_set_default_author(self):
		# By default, current Qshot user is set as author when none is passed
		warnings.warn('Qshot LoggedInUser diasabled for now')
		return
		project, sequence, shot, take, version, shottask = self._create_shot_entities()
		default_user = m.User(qshot.USERNAME, shortname=qshot.USERNAME)
		default_user.add_to_session()
		default_user.commit()
		#qshot.LoggedInUser.set_user(default_user)
		note = api_note.create(subject='unittest', shots=[shot], commit=False)
		assert note.author == default_user.shortname

	def __test_setting_thumbnail(self):
		project, ass, task = self._create_asset_entities()
		ass._thumbnail = THUMBNAIL
		task._thumbnail = THUMBNAIL
		#task.add_to_session() # mus commit, or note won't know about the thumbnail

		note1 = api_note.create(subject='unittest', author='unittest',
		                        assets=ass, tasks=task, commit=False)
		assert note1._thumbnail==THUMBNAIL

		note2 = api_note.create(subject='unittest', author='unittest',
		                        assets=ass, commit=False)
		if note2._thumbnail!=THUMBNAIL:
			warnings.warn('Assign thumbnail to note failed')
		#project, sequence, shot, take, version, shottask


	def test_create_errors(self):
		#n = api_note.create(subject='unittest', author='unittest')
		assert_raises('SchemaError', api_note.create, subject='unittest', author='unittest',
	              error_message='Notes must be linked to an entity')

		assets = (
			m.Asset('ass'),#, add_to_session=True),
			m.Asset('ass2')#, add_to_session=True)
		)
		assert_raises('SchemaError', api_note.create,
		              subject='unittest', author='unittest', assets=assets,
		              error_message='Notes can only be linked to a single asset')

		assert_raises('SchemaError', api_note.create,
		              subject='unittest', author='unittest', assets=assets,
		              error_message='Notes can only be linked to a single asset')

		assert_raises('NothingFoundError', api_note.create,
		              subject='unittest', author='unittest', assets=999,
		              error_message='Found no records matching clause Asset.id==999')


	def __test_add_multiple_linked(self):
		project = m.Project('p')
		shot1 = m.Shot('s1', project=project)
		shot2 = m.Shot('s2', project=project)

		#api._create_note('x', 'y', shots=[shot1, shot2])
		err = assert_raises(NotImplementedError,
		              api._create_note, 'x', 'y', shots=[shot1, shot2])
		assert 'Notes can be linked to one shot only' in str(err)

	def __test_missing_arguments(self):
		p = m.Project('p')
		s = m.Shot('s1', project=p)
		#api._create_note('x')

		assert_raises(ValueError, api._create_note,
		              error_message='Subject and content fields are empty')
		assert_raises(ValueError,  api._create_note, 'x',
		              error_message='Note must be linked to an asset or a shot')

	def __test_1add_note_to_entitity_without_project(self):

		project = m.Project('p')
		shot1 = m.Shot('s1')
		shot2 = m.Shot('s2')

		# linked shot has no project - should raise error
		#api._create_note('x', shots=[shot1])
		err = assert_raises(qshot.UserError, api._create_note, 'x', shots=[shot1])
		assert 'does not belong to a project' in err.message

		# Should work if shot has no project, BUT we're passing project
		api._create_note('x', project=project, shots=[shot1])

"""
	def test_attach_image(self):
		project = m.Project('prj')
		ass = m.Asset('ass', project=project)
		note = api._create_note(subject='unittest', author='unittest',
		                        assets=ass,
		                        commit=False)
		from qshot.qt import QtGui
		qapp = QtGui.QApplication([])
		api.note.attach_image(note, r"C:\qvisten_pipeline\qshot-dev\splashscreens\qshot_2.2x.jpg")

##	def test_only_one_sticky(self):
##		print 'test_only_one_sticky not implemented'
##		project = m.Project('prj')
##		ass = m.Asset('ass', project=project)
##		task = m.Task('anim', step='anim', status='ip',
##		              usernames='bolla boing',
##		              asset=ass, project=project)
##
##		note1 = api._create_note(subject='note1', type='sticky',
##		                        assets=ass, commit=False)
##		note1.commit()
##		try:
##			note2 = create(subject='note1', type='sticky',
##			               assets=ass, commit=False)
##			raise Exception('should have raised')
##		except:
##			pass
##
##		task2 = m.Task('anim', step='anim', status='ip',
##		              usernames='bolla boing',
##		              asset=ass, project=project)
##		assert any([n.type=='sticky' for n in ass.notes])
##		note_1 = api._create_note(subject='note1', type='sticky',
##		                         assets=ass, tasks=task2, commit=False)
##
##		note_2 = api._create_note(subject='note2', type='sticky',
##		                         assets=ass, tasks=task2, commit=False)
##
##		note2
"""

def run():
	run_test(test_Api_Note)

if __name__=='__main__':
	run()
