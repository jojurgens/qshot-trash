# -*- coding: utf-8-*-

import unittest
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
		task = api_task.create(ass, 'anim')
		#m.Task('anim', step='anim', status='ip',
		#              asset=ass, project=project)
		ass
		# api.note.create

		note1 = api_note.create(subject='laidi dai',
		                        assets=ass,
		                        commit=False)

		project.add_to_session()
		task.add_to_session()
		note1.add_to_session()
		note1.commit()


		assert_raises('ValueError', api_note.create, subject='laidi dai',
		            error_message='Note must be linked to an asset or a shot')

		assert note1.code == 'laidi_dai', "note1.code"
		assert note1.tasks == [], "note1.tasks"
		assert ass.notes == [note1]

		note2 = api_note.create(subject=u'svikk plaink æ ø å', tasks=task)

		assert note2.assets == [ass], 'note2.assets == [ass]'
		assert note2.linked_entity_type == 'Asset', "note2.linked_entity_type == 'Asset'"
		assert note2.link_code == 'ass', "note2.link_code"
		assert note2.code == 'svikk_plaink_e_o_a', "note2.code"
		assert note2.tasks == [task], "note2.tasks"
		assert ass.notes == [note1, note2]

		assert note1.assets             == note2.assets             == [ass],   'note.assets == [ass]'
		assert note1.linked_entity_type == note1.linked_entity_type == 'Asset', "note.linked_entity_type == 'Asset'"
		assert note1.link_code          == note2.link_code          == 'ass',   "note.link_code == 'ass'"
		assert note1.project            == note2.project            == project, "note.project == project"
		note1

"""
	def test_attach_image(self):
		project = m.Project('prj')
		ass = m.Asset('ass', project=project)
		note = api_note.create(subject='laidi dai',
		                        assets=ass,
		                        commit=False)
		from qshot.qt import QtGui
		app = QtGui.QApplication([])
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

def _run():
	run_test(test_Api_Note)

if __name__=='__main__':
	_run()