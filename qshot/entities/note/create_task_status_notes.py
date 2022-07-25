from __future__ import print_function
import six

import qshot
from qshot import loggers
import qshot.icons2 as qicons
from qshot.qt import QtGui,QtCore,Qt
from qshot.api._base import resolve
import qshot.entities.note.ui.create_taskstatus_note_dialog_ui as ui
from qshot.qsix import unicode

LOG = loggers.getLogger(__name__)

class CreateTaskStatusNoteDialog(QtGui.QDialog):
	create_taskstatus_note = QtCore.Signal(object, unicode, unicode, unicode, unicode)
	def __init__(self, parent, step, shot, status=''):
		super(CreateTaskStatusNoteDialog, self).__init__(parent)
		self.shot = shot
		self.step = step
		label = {
			'rej': 'Rejected',
			'tfix': 'TechFix',
			'hld': 'Paused'
		}
		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)

		self.gui.label_entity_code.setText(shot['code'])
		self.gui.f_subject.setText(((label.get(status, '')+' ') or '') + step)
		self.gui.f_content.setFocus()
		if qshot.DEBUGMODE:
			self.setWindowTitle('qshot.entities.note.create_task_status_notes')
		else:
			self.setWindowTitle('Task Status Note')
		self.setWindowIcon(qicons.shotgun.rej.QIcon)

	def accept(self):
		LOG.debug('Save note')
		subject = self.gui.f_subject.text()
		content = self.gui.f_content.toPlainText()
		if not content:
			QtGui.QMessageBox.information(self, 'Empty Note',
			                              "Eh? Maybe write something first?",
			                              QtGui.QMessageBox.Ok)
			self.gui.f_content.setFocus()
			return

		notetype = ('comment' if self.gui.type_info.isChecked()\
		            else ('todo' if self.gui.type_todo.isChecked()\
		                  else 'sticky'))
		self.create_taskstatus_note.emit(self.shot, self.step, subject, content, notetype)
		super(CreateTaskStatusNoteDialog, self).accept()


def show_taskstatus_notes_dialog(parent, entity_type, step, entities, values):
	if entity_type=='Task':
		entity_type = entities[0]['link_type']
		entities = resolve('Shot', [x['shot_id'] for x in entities if x['shot_id']])

	if entity_type in ('Shot', 'Asset')\
	   and values.get('status') in ('rej','tfix','hld'): # dbconfig
		#entities = resolve(entity_type, entities, joinedload=)
		for ent in entities:
			LOG.debug('Show CreateTaskStatusNoteDialog')
			dialog = CreateTaskStatusNoteDialog(parent, step, ent, values['status'])
			dialog.create_taskstatus_note.connect(lambda *x: create_taskstatus_note(parent, *x))
			dialog.exec_()
		return True
	return False


def create_taskstatus_note(widget, linked_entity, step, subject, content, notetype):
	if not content:
		return
	try:
		user = qshot.LoggedInUser.user.id
		user = resolve('User', user)
	except Exception as err:
		print('USERNAME ERROR:',repr(err))
		qshot.report_exception()
		user = None
	enttyp = linked_entity['entity_type']
	entity, tasks, versions = resolve_entity(enttyp, linked_entity, step)
	try:
		import qshot.api.note as api_note
		note = api_note.create(subject = subject.strip(),
		                       content = content.strip(),
		                       author = user,
		                       type = notetype,
		                       step = step,
		                       shots = linked_entity if enttyp=='Shot' else None,
		                       assets = linked_entity if enttyp=='Asset' else None,
		                       tasks = tasks,
		                       project = entity.project,
		                       commit = True)
	except Exception as err:
		import sys
		from qshot.qt import QtGui
		QtGui.QMessageBox.critical(widget, 'Damnit', 'Saving note failed',
		                           QtGui.QMessageBox.Ok)
		six.reraise(*sys.exc_info())

	if versions:
		note.versions = versions

	if widget.page.rightPane:
		if widget.page.rightPane.tabs:
			if (widget.page.rightPane.tabs or {}).get('NotePanelXYZ'):
				if widget.page.rightPane.tabs['NotePanelXYZ'].content:
					try:
						widget.page.rightPane.tabs['NotePanelXYZ'].content.reloadNotes()
					except Exception as err:
						print('Reload notes failed: %s' % repr(err))
						qshot.report_exception()
	return True

def resolve_entity(entity_type, entity, step):
	try:
		versions = resolve('Version', entity['version_latest'])
		if versions[0].step == step:
			versions = [versions]
		else:
			versions = []
	except:
		versions = []
	entity = resolve(entity_type, entity)
	tasks = [t for t in entity.tasks if t.step==step]
	return entity, tasks, versions
