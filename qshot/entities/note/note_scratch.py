# -*- coding: utf-8-*-

from qshot.qt import QtGui, QtCore
import qshot.icons2 as qicons


def set_step(self, note, step):
	import qshot.api.note as note_api
	note_api.set_step(note, step)
	self.signal_request_reload.emit(note['id'])

def set_step_multi(menu, notes, step):
	assert isinstance(notes, (list,tuple))
	import qshot.api.note as note_api
	note_api.set_step(notes, step)
	menu.signal_entitymenu_saved.emit(notes)


def get_step_from_text(text, steps):
	if not steps\
	   or (' ' not in text and ':' not in text):
		return '', None

	if ' ' not in text and ':' not in text:
		return '', None
	firstword = firstword2 = text.strip().split(' ')[0].split(':')[0].lower()
	if firstword=='clean':
		firstword2 = 'cleanup'
	if firstword=='edit':
		firstword2 = 'editorial'

	if firstword2 in [x['code'] for x in steps]:
		return firstword, [x for x in steps if x['code']==firstword2][0]
	return '', None


def _set_step_button_icon(self, steps, current_step):
	if not current_step:
		self.gui.button_step.setIcon(qicons.gui.transparent.getQIcon())
	else:
		icons = [st.icon for st in steps if st.code == current_step['code']]
		if icons:
			self.gui.button_step.setIcon(icons[0].getQIcon())
		else:
			self.gui.button_step.setIcon(qicons.gui.transparent.getQIcon())

class CopyPasteNote(object):
	def __init__(self, widget):
		self.widget = widget
		slef._copied_note = None

		#def _addCopyPasteButton(self):
		#self._log.debug2('')
		#widget = self.widget
		gui = widget.gui

		class CopyPasteMenu(QtGui.QMenu):
			copy_note = QtCore.pyqtSignal()
			paste_note = QtCore.pyqtSignal()
			def __init__(self, parent):
				super(CopyPasteMenu, self).__init__(parent)
				qth.makeAction(self, 'Copy Note', slef.copy_note)
				qth.makeAction(self, 'Paste as New Note', slef.paste_note)

		slef.menu = CopyPasteMenu(widget)
		slef.menu.copy_note.connect(slef.copy_note)
		slef.menu.paste_note.connect(slef.paste_note)
		gui.button_toolsMenu.setMenu(menu)
		gui.button_toolsMenu.setFlat(True)
		gui.button_toolsMenu.setIcon(qicons.actions.hammer_wrench.getQIcon())


	def copy_note(slef):
		#self._log.info('')
		widget = slef.widget
		gui = widget.gui
		import socket
		alvaro = socket.gethostname().lower() in ('sm05', 'stasjon70')

		def do_it():
			if not widget._note_values:
				QtGui.QMessageBox.information(widget, 'Nope', 'No note selected',
				                              QtGui.QMessageBox.Ok)
				return
			slef._copied_note = {'subject': gui.f_subject_edit.text(),
			                     'content': gui.f_content_edit.toPlainText(),
			                     'type':   'todo',
			                     'author': qshot.LoggedInUser.name.capitalize(),
			                     'step':   gui.combo_step.get_value(),
			                     'attachments': widget._note_values['attachment']}

			if gui.button_type_sticky.isChecked():
				slef._copied_note['type'] = 'sticky'
			elif gui.button_type_info.isChecked():
				slef._copied_note['type'] = 'comment'

			try:
				clipboard = QtGui.QApplication.clipboard()
				text = u'{subject}\n{content}'.format(**slef._copied_note)
				clipboard.setText(text)
			except:
				if alvaro:
					QtGui.QMessageBox.information(widget, 'Goddamn',
					                              'Tell Jo that the clipboard error ocurred',
					                              QtGui.QMessageBox.Ok)

			from qshot import Path
			copied_note = slef._copied_note.copy()
			if copied_note['step'] and not isinstance(copied_note['step'], basestring):
				# FIXED THAT GODDAMN COPY/PASTE BUG (i hope)
				copied_note['step'] = copied_note['step'].code
			pastefile = Path.gettempdir().mkfile('qshot_note_paste')\
			    .write(copied_note, pickle=True)

			check_paste = pastefile.read(pickle=True)
			if check_paste != copied_note:
				qshot.DEBUG['copy_note'] = copied_note
				print Exception('saved paste doesnt match copied note')
		try:
			do_it()
		except Exception as err:
			if alvaro:
				qshot.lib.debug.show_stacktrace(widget, err)


	def paste_note(slef):
		#self._log.info('')
		widget = slef.widget
		gui = widget.gui

		import qshot.sql.model as m # lazy import

		def do_it():
			from qshot import Path, DEBUG
			debughack = []

			paste = Path.gettempdir() / 'qshot_note_paste'
			debughack.append(0)
			if not paste.exists():
				QtGui.QMessageBox.warning(widget, 'Paste what?',
				                          'Could not find any paste data',
				                          QtGui.QMessageBox.Ok)
				return
			data = paste.read(pickle=True)
			debughack.append(1); DEBUG['paste_note']= locals()

			import qshot.api.note as api_note
			attachments = data.pop('attachments')
			debughack.append(2); DEBUG['paste_note']=locals()

			data[widget.linked_entity['entity_type'].lower()+'s'] = [widget.linked_entity]
			debughack.append(3); DEBUG['paste_note']=locals()

			note = api_note.create(**data)
			debughack.append(4); DEBUG['paste_note']=locals()

			m.Note.commit()
			debughack.append(5); DEBUG['paste_note']=locals()

			step = ''
			if slef._copied_note:
				step = slef._copied_note['step']
			widget._reload_grid_after_save(True, note, step)
			debughack.append(6); DEBUG['paste_note']=locals()

			if attachments:
				for att in attachments:
					path = att[-1]['thumbnail_source']
					widget._on_received_drop(path)
					debughack.append(7); DEBUG['paste_note']=locals()

			widget.set_create_note_mode(False, 'paste_note', hide_reply_boxes=True)
			debughack.append(8); DEBUG['paste_note']=locals()

		try:
			do_it()
		except Exception as err:
			qshot.lib.debug.show_stacktrace(widget, err)