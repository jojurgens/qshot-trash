import warnings
import qshot
import _qshot_core
import qshot.application
from qshot import Path
import __init__ as _note
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)


class NoteApplication(_qshot_core.Application):
	"""This is set on App as self._notes"""
	# how to do this whole app, engine controller structure
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-NoteApplication'

	def __init__(self, parent_app=None, widget=None):
		super(NoteApplication, self).__init__(parent_app, widget)

	def find_one(self, note_id, joinedload=None):
		from qshot.sql.model import Note
		return Note.find_one(Note.id==note_id, joinedload=joinedload)

	def find_notes_by_linked_entity(self, link_type, linked_entity,
	                                caller='', replies=None):
		import qshot.api.note as api_note
		if replies is True:
			warnings.warn('find_notes_by_linked_entity not implememnted argument: replies')
		link_type = linked_entity['entity_type']
		if linked_entity['entity_type'] == 'Note':
			# hacky. Suppose we're on the note page
			notes = [linked_entity]
		else:
			#self._log.debug2('')
			#if link_type=='Task':
			# fottland request 2014-09-18
			# show ALL notes when selecting a task
			find_by_ent = api_note.find_notes_by_linked_entity
			if qshot.QSHOT_3:
				notes = find_by_ent(link_type, linked_entity, caller=caller)
			else:
				notes = find_by_ent(link_type, linked_entity, caller=caller, extract=True)

##		elif linked_entity['entity_type'] == 'Note':
##			# hacky. Suppose we're on the note page
##			notes = [linked_entity]
##
##		else:
##			if qshot.QSHOT_3:
##				notes = self._find_qshot3(link_type, linked_entity,
##				                          caller = 'NoteWidget.load_notes',
##				                          replies = replies)
##			else:
##				notes = self._find_qshot2(link_type, linked_entity,
##				                          'NoteWidget.load_notes')

		if not qshot.QSHOT_3 and notes and not isinstance(notes[0], dict):
			raise TypeError('notes should be dict')
		return notes

	def open_note(self, note):
		from qshot.sql.model import Note
		note_id = note['id'] # rollbar
		note = Note.find_one(Note.id==note_id)
		note.closed = False
		note.commit()
		return note.extract()

	def close_note(self, note):
		from qshot.sql.model import Note
		note_id = note['id'] # rollbar
		note = Note.find_one(Note.id==note_id)
		note.closed = True
		note.commit()
		return note.extract()

	def create_note(self, data, callback=None, error_callback=None):
		# should use context for this maybe?
		import qshot.api.note as api_note
		note = api_note.create(**data)
		return note




class NoteGuiApp(NoteApplication):
	"""Extracting a lot of stuff so that the current NoteEditArea class only
	contains strictly gui related stuff. Might want to move a lot of this to
	App"""
	_log = register_logger(_LOGNAME+'.NoteEditArea')
	_log.debug2 = _log.debug if _note.LOTSALOG else lambda x: x

	config_page = {'app_id': ('qScripts', 'qShot_2.3'),
                   'gridConfig': {'enableDragXXX': True,
                                  'initialView': '',
                                  'thumbnailRatio': 1.7777777699999999},
                   'name': 'NotePanel',
                   'page_type': 'Shot',
                   'projectname': 'knutsen'
                   }

##	def __init__(self, *args, **kwargs):
##		super(NoteGuiApp, self).__init__(*args, **kwargs)
##		self.__reload_booger = _ReloadHack(self)
	def __init__(self, parent_app=None, widget=None):
		super(NoteGuiApp, self).__init__(parent_app, widget)
		self._preserve_attrs.append('form')

	def build(self, parent):
		import qshot.entities.note.note_sidepanel as note_sidepanel
		self.window = note_sidepanel.NoteWidget(parent,
		                                        MEGA = self,
		                                        config_page = self.config_page)
		self.window.note_signal.connect(lambda x: self.execute_command(x))
		self.window.box.note_signal.connect(lambda x: self.execute_command(x))
		self.form = self.window.box
		return self.window

	def execute_command(self, what, *args, **kwargs):
		if what=='copy_note':
			self.copy_note()
		elif what=='paste_note':
			self.paste_note()
		elif what=='restart_app':
			self.restart_app()
		else:
			super(NoteGuiApp, self).execute_command(what, *args, **kwargs)

	def copy_note(self):
		self._log.info('')
		print 'FITTE', self, id(self)
		from qshot.qt import QtGui,QtCore,Qt

		form = self.form
		if not form._note_values:
			self.show_info('No note selected')
			return

		data = dict((x, form._note_values.get(x))
			        for x in ('subject','content','type', 'step', 'attachments'))

		clipboard = QtGui.QApplication.clipboard()
		text = u'{subject}\n{content}'.format(**data)
		clipboard.setText(text)

		if not isinstance(data['step'], basestring):
			copied_note['step'] = copied_note['step']['code']

		pastefile = Path.gettempdir().mkfile('qshot_note_paste').write(data, pickle=True)

		check_paste = pastefile.read(pickle=True)
		if check_paste != data:
			raise qshot.QshotError('saved paste doesnt match copied note')


	def paste_note(self):
		self._log.info('')
		form = self.form

		paste = Path.gettempdir() / 'qshot_note_paste'
		if not paste.exists():
			self.show_warning('Could not find any paste data')
			return
		data = paste.read(pickle=True)
		linked = form.linked_entity
		data[linked['entity_type'].lower()+'s'] = [linked] # context!

		attachments = data.pop('attachments')

		# linked_entity, data, step, callback=None, error_callback
		note = self.create_note(data)

		form.JUST_SHUT_THE_FUCK_UP = True
		form._reload_grid_after_save(creating_new=True, note=note, step=note.step)
		form.JUST_SHUT_THE_FUCK_UP = False

		if attachments:
			for att in attachments:
				path = att[-1]['thumbnail_source']
				form._on_received_drop(path)

		form.set_create_note_mode(False, 'paste_note', hide_reply_boxes=True)

	def restart_app(self):
		_qshot_core.restart_app(self)




def demoWindow():
	from qshot.qt import QtGui, QtCore, Qt
	from qshot.qt.darkscheme import applyScheme
	import qshot.qt.qthelpers as qth
	from qshot.application import QshotApp
	import qshot.icons2 as qicons

	class _NoteDemoDialog(QtGui.QDialog):
		def __init__(self, parent=None):
			super(NoteDemoDialog, self).__init__(parent)
			lay = QtGui.QVBoxLayout(self)
			self.gui = NoteDemoWindow(self)
			lay.addWidget(self.gui)
			#self.setWidget(self.gui)


	class NoteDemoWindow(QtGui.QWidget):
		def __init__(self, parent=None, app=None):
			super(NoteDemoWindow, self).__init__(parent)
			self.APP = NoteGuiApp(widget=self)
			self.addToc()
			self.noteWidget = self.APP.build(self)

			lay = QtGui.QHBoxLayout(self)
			lay.addWidget(self.tocWidget)
			lay.addWidget(self.noteWidget)
			self.APP.restoreSettings()
			self.setWindowTitle('Note Browser')
			self.setWindowIcon(qicons.qshot.note_blue2_cc.QIcon)

			for hotkey, callback in [
				('Ctrl+S',      'Save Note'),
				('Ctrl+N',      'Create Note'),
				('Ctrl+K',      'Close Note'),
				('Ctrl+R',      'Reply'),
				('Ctrl+G',      'Focus Grid'),
				('Ctrl+E',      'Focus Subject Line')]:
				action = QtGui.QAction(self)
				action.setShortcut(hotkey)
				action.triggered.connect(lambda x, k=hotkey:
					                     self.noteWidget._on_hotkey_pressed(k))
				self.addAction(action)

		def addToc(self):
			import qshot.qt.projexui.xtreewidget as xtreewidget
			self.tocWidget = widget = xtreewidget.assetList('knutsen', cached=True)
			widget.setMinimumWidth(150)
			widget.setMaximumWidth(200)
			widget.itemClicked.connect(self.onTocClicked)

		def onTocClicked(self, item, colnum):
			print item.text(colnum)
			entity = item.data(0, 0)
			self.noteWidget.load(entity['entity_type'], entity)


	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	app = NoteApplication()
	demoWidget = NoteDemoWindow(None)
	demoWidget.resize(600,900)
	qth.addWidgetToolTips(demoWidget)
	applyScheme(demoWidget)
	demoWidget.show()
	qapp.exec_()

if __name__=='__main__':
	demoWindow()