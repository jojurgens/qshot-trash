# -*- coding: utf-8-*-

import os
os.environ['QSHOT_SQLITE'] = 'True'

import unittest
import qshot
import qshot.sql.model_sqlite as m
import qshot.sql.base as base
import qshot.sql.events as events
import qshot.api._base as api_base
import qshot.api.note as api_note
import qshot.api.task as api_task
from qshot.lib.helpers import assert_raises, run_test


class test_Api_Note(unittest.TestCase):

	def test_create(self):
		events.NO_EVENTS2 = True

		project = m.Project('prj')
		ass = m.Asset('ass', project=project)
		task = api_task.create(ass, 'anim', commit=False)

		note1 = api_note.create(subject='N1',
		                        assets=ass,
		                        commit=False)

		# raises "Neither asset or shot passed, and task hasnt been committed, so
		# I'm just gonna give up here"
		err = assert_raises(qshot.UserError, api_note.create, 'x', tasks=task)
		assert 'Neither asset or shot passed' in str(err)

		# Okay, then commit the project
		project.add_to_session()
		project.commit()

		assert note1.code == 'N1', "note1.code"
		assert note1.tasks == [], "note1.tasks"
		assert ass.notes == [note1]

		# try again
		note2 = api_note.create('N2', tasks=task)

		assert note2.assets == [ass], 'note2.assets == [ass]'
		assert note2.linked_entity_type == 'Asset', "note2.linked_entity_type == 'Asset'"
		assert note2.link_code == 'ass', "note2.link_code"
		assert note2.code == 'N2', "note2.code"
		assert note2.tasks == [task], "note2.tasks"
		assert ass.notes == [note1, note2]

		assert note1.assets             == note2.assets             == [ass],   'note.assets == [ass]'
		assert note1.linked_entity_type == note1.linked_entity_type == 'Asset', "note.linked_entity_type == 'Asset'"
		assert note1.link_code          == note2.link_code          == 'ass',   "note.link_code == 'ass'"
		assert note1.project            == note2.project            == project, "note.project == project"

	def test_add_multiple_linked(self):
		project = m.Project('p')
		shot1 = m.Shot('s1', project=project)
		shot2 = m.Shot('s2', project=project)

		#api_note.create('x', 'y', shots=[shot1, shot2])
		err = assert_raises(NotImplementedError,
		              api_note.create, 'x', 'y', shots=[shot1, shot2])
		assert 'Notes can be linked to one shot only' in str(err)

	def test_missing_arguments(self):
		p = m.Project('p')
		s = m.Shot('s1', project=p)
		#api_note.create('x')

		assert_raises(ValueError, api_note.create,
		              error_message='Subject and content fields are empty')
		assert_raises(ValueError,  api_note.create, 'x',
		              error_message='Note must be linked to an asset or a shot')

	def test_1add_note_to_entitity_without_project(self):

		project = m.Project('p')
		shot1 = m.Shot('s1')
		shot2 = m.Shot('s2')

		# linked shot has no project - should raise error
		#api_note.create('x', shots=[shot1])
		err = assert_raises(qshot.UserError, api_note.create, 'x', shots=[shot1])
		assert 'does not belong to a project' in err.message

		# Should work if shot has no project, BUT we're passing project
		api_note.create('x', project=project, shots=[shot1])

"""
	def test_attach_image(self):
		project = m.Project('prj')
		ass = m.Asset('ass', project=project)
		note = api_note.create(subject='laidi dai',
		                        assets=ass,
		                        commit=False)
		from qshot.qt import QtGui
		qapp = QtGui.QApplication([])
		api_note.attach_image(note, r"C:\qvisten_pipeline\qshot-dev\splashscreens\qshot_2.2x.jpg")

##	def test_only_one_sticky(self):
##		print 'test_only_one_sticky not implemented'
##		project = m.Project('prj')
##		ass = m.Asset('ass', project=project)
##		task = m.Task('anim', step='anim', status='ip',
##		              usernames='bolla boing',
##		              asset=ass, project=project)
##
##		note1 = api_note.create(subject='note1', type='sticky',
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
##		note_1 = api_note.create(subject='note1', type='sticky',
##		                         assets=ass, tasks=task2, commit=False)
##
##		note_2 = api_note.create(subject='note2', type='sticky',
##		                         assets=ass, tasks=task2, commit=False)
##
##		note2
"""

def run():
	run_test(test_Api_Note)

if __name__=='__main__':
	run()