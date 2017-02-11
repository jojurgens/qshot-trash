# -*- coding: utf-8-*-
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
NULL = qshot.NULL

def APP_save(self, id=None, link_type=NULL, link_ids=None,
	         subject=NULL, content=NULL, status=NULL, step=NULL,
	         type=NULL, author=NULL,
	         auto_create_tasks = True, all_steps_hack=None):
	try:
		self.log.debug(u'App save note: %s/%s' % (subject, id))
	except UnicodeDecodeError:
		self.log.debug(u'App save note: %s' % id)

	def _strip_step_from_subject(subject, steps):
		firstword, step = self._get_step_from_text(subject, all_steps_hack)
		if step:
			if subject.lower().startswith(firstword+':'):
				subject = subject[len(firstword)+1:].strip()
		return subject

	creating_new = id is None
	loc = locals()
	args = dict((x, loc[x]) for x in loc
                if x not in ('creating_new','self', 'id', 'link_type', 'all_steps_hack', 'loc',
                             'link_ids', 'auto_create_tasks', '_strip_step_from_subject'))
	if link_ids: # If given link_ids create a new note
		args[link_type.lower()+'s'] = link_ids
		args['subject'] = _strip_step_from_subject(args['subject'], all_steps_hack)

		import qshot.api.note as api_note
		note = api_note.create_note(auto_create_tasks=auto_create_tasks, **args)
		self.log.debug('api created note')
	else:
		from qshot.sql.model import Note
		note = Note.find_one(Note.id==id)
		for k, v in args.items():
			if v is not qshot.NULL:
				note[k] = v
		note.commit()
		self.log.debug('SqlAlchemy updated note')

	if not hasattr(self, '_dont_do_shit_after_saving_HACK'):
		self.set_context(self.context.entity, note.extract(),
	                     creating_new_note=creating_new)
	return note



def APP_set_current_note(self, note):
	# ehhh...
	# Super calls self.context.set_current_note(note)
	# Maybe this is too complicated, having separate gui and controller methods
	if self.window.box.hasUnsavedChanges():
		self._dont_do_shit_after_saving_HACK = True
		self.window.box.save_note(set_focus_to_grid=False) # creating_new?
		del(self._dont_do_shit_after_saving_HACK)


def set_step(self, note, step):
	self.log.debug('Set step: %s' % step)
	import qshot.api.note as note_api
	note_api.set_step(note, step)
	self.signal_request_reload.emit(note['id'])

def set_step_multi(menu, notes, step):
	self.log.debug(step)
	assert isinstance(notes, (list,tuple))
	import qshot.api.note as note_api
	note_api.set_step(notes, step)
	menu.signal_entitymenu_saved.emit(notes)


def _set_step_button_icon(self, steps, current_step):
	self.log.debug(current_step)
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