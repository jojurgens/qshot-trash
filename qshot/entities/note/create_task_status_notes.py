from __future__ import print_function
import six

import qshot
from qshot import loggers, constants as c
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore
from qshot.api._base import resolve
from qshot.api import note as api_note
import qshot.entities.note.ui.create_taskstatus_note_dialog_ui as ui
from qshot.qsix import unicode

_SHOW_DIALOG_WHEN_SETTING_STATUSES = ('rej', 'tfix', 'hld') # dbconfig
LOG = loggers.getLogger(__name__)

class CreateTaskStatusNoteDialog(QtGui.QDialog):
	statusNames = {
		'rej': 'Rejected',
		'tfix': 'TechFix',
		'hld': 'Paused'
	}

	saveNote = QtCore.Signal(object, unicode, unicode, unicode, unicode)

	def __init__(self, parent, step, entity, status='', multiEntities=None):
		super(CreateTaskStatusNoteDialog, self).__init__(parent)
		self.entity = entity
		self.entity_type = entity['entity_type']
		self.step = step
		self.status = status
		self.build()

	def build(self):
		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)

		self.gui.label_entity_code.setText(self.getLabel())
		statusName = self.statusNames.get(self.status, '')
		self.gui.f_subject.setText(
			(statusName + ' ' if statusName else '') + self.step)
		self.gui.f_content.setFocus()

		self.setWindowTitle('qshot.entities.note.create_task_status_notes'
							if qshot.DEBUGMODE else 'Task Status Note')
		self.setWindowIcon(qicons.shotgun.rej.QIcon)

	def getLabel(self):
		return self.entity['code']

	def accept(self):
		LOG.debug('Save note')
		subject = self.gui.f_subject.text()
		content = self.gui.f_content.toPlainText()
		if not content:
			QtGui.QMessageBox.warning(
				self, 'Empty Note', "Please write something first", QtGui.QMessageBox.Ok)
			self.gui.f_content.setFocus()
			return

		if self.gui.type_info.isChecked():
			notetype = 'comment'
		elif self.gui.type_todo.isChecked():
			notetype = 'todo'
		else:
			notetype = 'sticky'

		self.createNote(subject, content, notetype)
		super(CreateTaskStatusNoteDialog, self).accept()

	def createNote(self, subject, content, notetype):
		entity = resolve(self.entity_type, self.entity)

		versions = None
		if self.entity_type == 'Shot' and isinstance(entity.get('version_latest'), dict):
			if (self.step in ('render', 'light', 'preview', 'comp')
				and entity['version_latest']['step'] == self.step):
				# Include version on note when rejecting versioned steps.
				# Anim, Cache etc aren't versioned, so including the version
				#  makes no semse, as the version may have been updated by
				# the time someone reads the note
				versions = resolve('Version', entity['version_latest'])
		elif self.entity_type in ('PlayItem', 'CutItem'):
			versions = resolve('Version', entity['version'])


		self._doCreateNote(subject = subject.strip(),
						   content = content.strip(),
						   type = notetype,
						   step = self.step,
						   shots = (self.entity
									if self.entity_type == 'Shot' else None),
						   assets = (self.entity
									 if self.entity_type == 'Asset' else None),
						   #tasks = tasks,
						   versions = versions,
						   project = entity.project,
						   commit = True)

	def _doCreateNote(self, **kwargs):
		try:
			api_note.create(**kwargs)
		except:
			import sys
			QtGui.QMessageBox.critical(self, 'No such luck',
									   'Saving note failed',
									   QtGui.QMessageBox.Ok)
			six.reraise(*sys.exc_info())


class DeadJobNoteDialog(CreateTaskStatusNoteDialog):
	saveNote = QtCore.Signal(QtGui.QWidget, list, list, list, unicode, unicode, str)

	def __init__(self, parent, shots, tasks, versions, step, status=''):
		QtGui.QDialog.__init__(self, parent)
		self.shots, self.tasks, self.versions = shots, tasks, versions
		self.step, self.status = step, status
		self.build()

	def getLabel(self):
		return ', '.join([j['code'] for j in self.shots])

	def createNote(self, subject, content, notetype):
		self._doCreateNote(subject = subject.strip(),
						   content = content.strip(),
						   entity_type = 'Shot',
						   type = notetype,
						   step = self.step,
						   shots = self.shots,
						   tasks = self.tasks,
						   versions = self.versions,
						   project = self.shots[0].project,
						   commit = True)

def showNoteDialog(page, entities, step='', status='', force=False):
	"""
	Show Note dialog if new status is Rejected, TechFix or Pause
	"""
	def _showTaskStatusNotesDialog(page, entity_type, entities, step, status, force):
		if entity_type=='Task':
			# Use task's link_type as entity type
			entity_type = entities[0]['link_type']
			ids = [x[entity_type.lower() + '_id'] for x in entities
				   if x[entity_type.lower() + '_id']]
			entities = resolve(entity_type, ids)

		if entity_type in ('Shot', 'Asset', 'PlayItem', 'CutItem')\
		   and status in (_SHOW_DIALOG_WHEN_SETTING_STATUSES or force):
			for ent in entities:
				LOG.debug('Show CreateTaskStatusNoteDialog')
				dialog = CreateTaskStatusNoteDialog(page.widget, step, ent, status)
				dialog.exec_()
			return True
		return False

	entity_type = entities[0]['entity_type']
	#if entity_type in ('PlayItem', 'CutItem'):
	#	entities = [ent['version'] for ent in entities if ent['version']]
	#	entity_type = 'Version
	if not step:
		step   = entities[0]['task']['step']
		status = entities[0]['task']['status']

	if force or status in _SHOW_DIALOG_WHEN_SETTING_STATUSES:
		createdNote = _showTaskStatusNotesDialog(page, entity_type, entities,
												 step, status, force)
		if createdNote and page.rightPane:
			# todo: Reload parent when this is called from subtab
			_reloadNotePanelUglyHack(page)

	if step == 'anim' \
	   and all([e.get('status') in ('apr', 'fin') for e in entities]):
		page._command_delegator(
			c.SUBMIT_CACHE,
			{
				'show_question': True,
				'message': (
					'Do you want to submit a final cache' ' of approved shots?'
				),
			},
		)


def _reloadNotePanelUglyHack(page):
	# Only called after showeing the note dialog
	if page.rightPane:
		if page.rightPane.tabs:
			if (page.rightPane.tabs or {}).get('NotePanelXYZ'):
				if page.rightPane.tabs['NotePanelXYZ'].content:
					try:
						page.rightPane.tabs['NotePanelXYZ'].content.reloadNotes()
					except Exception as err:
						print('Reload notes failed: %s' % repr(err))
						qshot.report_exception()