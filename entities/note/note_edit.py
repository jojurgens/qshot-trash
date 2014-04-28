from datetime import datetime
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.icons as qicons
import qshot.qt.qthelpers as qth
#import qshot.entities.note.note_sidepanel_scratch as sidepanel_scratch
import qshot.entities.note.note_edit_scratch as scratch
import qshot.entities.user.find as user_find

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

RELOAD = False#'jj' in __file__
SET_STATUS = False
SHOW_RECIPIENTS = False

class NoteEditArea(QtGui.QScrollArea):
	__debug = register_logger(_LOGNAME+'.NoteEditArea').debug
	signal_request_reload = QtCore.Signal(int)

	def __init__(self, parent, config_page, daddy):
		super(NoteEditArea, self).__init__(parent)
		self.__debug('')

		self.box = box = self
		self.DADDY = daddy

		self.config_page = config_page
		#self.creating_note = False
		self.creating_something = None
		self.editing_something = None
		self.reply_boxes = []
		self._note_values = {}
		self._last_shown_note_values = None
		self.DICT = self.__dict__
		self.popup = None
		self.JUST_SHUT_THE_FUCK_UP = False

		import qshot.entities.note.ui.note2_ui as ui # avoid cirtcular
		self.gui = gui = ui.Ui_ScrollArea()
		gui.setupUi(box)
		box.gui = gui

		self.gui.pictureBox_verticalLayout = QtGui.QVBoxLayout()
		self.gui.pictureBox_verticalLayout.addWidget(gui.note_picture)
		self.gui.pictureBox_verticalLayout.setContentsMargins(0,0,0,0)
		self.gui.pictureBox_verticalLayout.setSpacing(10)

		self.gui.horizontalLayout_3.addLayout(self.gui.pictureBox_verticalLayout)
		self.picture_boxes = [gui.note_picture]

		for i in range(5):
			self._add_picturebox()

		gui.frame_edit_note.receivedDrop.connect(self._on_received_drop)

		gui.frame_edit_note.hide()
		gui.frame_add_reply.hide()
		gui.type_radioButtons.hide()
		gui.button_save.hide()

		self.menu_status = MenuButton(self, 'status', gui.button_status, **self.config_page)
		self.menu_type = MenuButton(self,   'type',   gui.button_type, **self.config_page)
		self.menu_step = MenuButton(self,   'step',   gui.step_button, **self.config_page)
		self.menu_to   = MenuButton(self,   'to',     gui.to_button, **self.config_page)

		if not SHOW_RECIPIENTS:
			for widget in (self.gui.to_button, self.gui.to_combo, self.gui.to_label):
				widget.hide()

		gui.button_status.setMenu(self.menu_status)
		gui.button_type.setMenu(self.menu_type)
		gui.step_button.setMenu(self.menu_step)
		gui.to_button.setMenu(self.menu_to)
		gui.to_button.setIcon(qicons.qshot.User.getQIcon())

		gui.button_save.clicked.connect(lambda x: self.save_note())
		gui.button_revert.clicked.connect(lambda x: self.revert_note())
		gui.button_cancel.clicked.connect(lambda x: self.cancel_create_note())
		gui.button_reply_save.clicked.connect(self.save_reply)
		gui.button_reply_add.clicked.connect(self.add_reply)
		gui.button_reply_cancel.clicked.connect(self.cancel_add_reply)
		gui.note_picture.signal_save_annotated_image.connect(self.save_annotated_image)
		#gui.note_picture.clicked.connect(self._on_picture_clicked)

		self.gui.f_content.setAutoSize(True)
		self.gui.f_content.resized.connect(
		    lambda x,y: scratch.shitty_height_hack(self))

		self._monkeypatch(self.gui.f_content, self.gui.f_subject)

		import os
		here = os.path.dirname(__file__)
		icons = here+'/ui'

		for typ in ('info','sticky','todo'):
			rb = getattr(gui, 'type_'+typ)
			icon = QtGui.QIcon()
			icon.addPixmap(QtGui.QPixmap(icons+'/%s.png'%typ))
			rb.setIcon(icon)

		self.gui.note_picture.hide()
		self.gui.button_status.hide()
		self._setup_step_menu()
		self._setup_user_menu()

	def _monkeypatch(self, *textedits):
		self.__debug('')
		for textedit in textedits:
			textedit.CREATING_NOTE_HACK = False
			textedit.textChanged.connect(lambda: scratch.NOTEEDIT_set_dirty(self))

	def _setup_step_menu(self):
		import qshot.config_tasks as config_tasks
		steps = config_tasks.get_steps2(self.config_page['page_type'],
			                     self.config_page['projectname'])
		self.gui.step_combo.add_items(steps, 'name', True)


	def _setup_user_menu(self):
		users = user_find.CachedQueries()
		self.gui.to_combo.add_items(users.active, 'shortname', True)
		self.gui.to_combo.view().setMinimumHeight(100)


	def NOTEEDIT_set_mode(self, what, state):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_set_mode(self, what, state)

	def load_note_in_form(self, note):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_load_note_in_form(self, note)

	def add_note(self):
		#if RELOAD:reload(scratch)
		#self.set_create_note_mode(True)
		if RELOAD:reload(scratch)
		scratch.set_create_note_mode(self, True)

	def add_reply(self):
		if RELOAD:reload(scratch)
		scratch.add_reply(self)

	def cancel_add_reply(self):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_reply_cancel(self)

	def save_reply(self):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_save_reply(self)

	def save_note(self, **kwargs):
		if RELOAD:reload(scratch)
		return scratch.NOTEEDIT_save_note(self, creating_new=True)#, **kwargs)

	def save_annotated_image(self, scribbleWindow, which):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_save_annotated_image(self, scribbleWindow, which)

	def revert_note(self):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_revert_note(self)

	def cancel_create_note(self):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_cancel_create_note(self)

	def set_create_note_mode(self, on_off):
		if RELOAD:reload(scratch)
		scratch.set_create_note_mode(self, on_off)

	def load_note_in_form(self, note):
		if RELOAD:reload(scratch)
		## always clear before loading next note, so we can save any changes in time
		##scratch.NOTEEDIT_clear(self)
		scratch.NOTEEDIT_load_note_in_form(self, note)

	def load_replies(self, replies):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_load_replies(self, replies)

	def is_dirty(self):
		if RELOAD:reload(scratch)
		return scratch.NOTEEDIT_is_dirty(self)

	def set_dirty(self):
		if RELOAD:reload(scratch)
		return scratch.NOTEEDIT_set_dirty(self)

	def clear(self, totally=True):
		if RELOAD:reload(scratch)
		return scratch.NOTEEDIT_clear(self, totally)

	def _on_received_drop(self, path):
		if RELOAD:reload(scratch)
		return scratch.DATA_save_dropped_attachment(self, path)

	def _add_picturebox(self):
		self.__debug('')
		butt = ThumbnailButton(self)
		self.gui.pictureBox_verticalLayout.addWidget(butt)
		self.picture_boxes.append(butt)
		butt.signal_save_annotated_image.connect(self.save_annotated_image)

	def check_for_unsaved_changes(self, **kwargs):
		if RELOAD:reload(scratch)
		return scratch.NOTEEDIT_check_for_unsaved_changes(self, **kwargs)

	def is_writing_note(self):
		dirty = self.is_dirty()
		if not dirty and self.gui.button_save.isVisible():
			print 'not dirty and self.gui.button_save.isVisible'
		return dirty

	def is_writing_reply(self):
		return self.gui.frame_add_reply.isVisible()



class PlainTextEdit(QtGui.QPlainTextEdit):
	resized = QtCore.pyqtSignal(int, int)

	def __init__(self, parent):
		super(PlainTextEdit, self).__init__(parent)
		self._autoFitHeight = False
		self.document().contentsChanged.connect(self.fitHeight)
		self.shitty_height_hack = None
		self.setAcceptDrops(True)

	def setAutoSize(self, onoff):
		self._autoFitHeight = onoff
		if onoff:
			self.fitHeight()

	def fitHeight(self):
		if not self._autoFitHeight:
			return

		doc_height = self.document().size().height()
		grow = 18
	##		if doc_height==1:
	##			doc_height = 2
	##		elif doc_height < 4:
	##			grow = 17
	##		if doc_height > 10:
	##			grow = 14
	##		if doc_height > 30:
	##			grow = 13
		if doc_height==1:
			doc_height = 2
		elif doc_height < 4:
			grow = 20
		if doc_height > 10:
			grow = 15
		if doc_height > 30:
			grow = 14
		new_height = doc_height * grow
		#if self.heightMin <= docHeight <= self.heightMax:
		#self.box.gui.f_created_at.setText(str('g:%i, d:%i, n:%i' % (grow, doc_height, new_height)))
		#if self.height() == (new_height + self.contentsMargins().top()*2)
		# 'setFixedHeight', (new_height + self.contentsMargins().top()*2)
		self.setFixedHeight(new_height + self.contentsMargins().top()*2)

	def resizeEvent(self, event):
		super(PlainTextEdit, self).resizeEvent(event)
		self.resized.emit(self.width(), self.height())

	def focusInEvent(self, event):
		self.setStyleSheet('border: 1px solid grey')
		super(PlainTextEdit, self).focusInEvent(event)

	def focusOutEvent(self, event):
		if not self.__dict__.get('CREATING_NOTE_HACK'):
			self.setStyleSheet('border: 1px solid transparent')
		super(PlainTextEdit, self).focusInEvent(event)


from qshot.entities.note.page.note_columns import _ICONS2
class MenuButton(QtGui.QMenu):
	#__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryMenu').debug

	def __init__(self, parent, what, button, page_type, projectname, **swallow):
		QtGui.QMenu.__init__(self, parent)
		self.what = what
		self.button = button
		self.DICT = self.__dict__

		# gonna clean up how this gets the status/type values
		if what=='step':
			# this so ugly - almost same as NOTEEDIT_setup_step_menus
			# clean up later
			import qshot.config_tasks
			steps = qshot.config_tasks.get_steps2(page_type, projectname)
			self.values = steps
			for step in steps:
				callback = lambda x, c=step.code: self.on_changed(c)
				qth.makeAction(self, step.name, callback, step.icon.getQIcon())

		elif what=='to':
			def callbackarooni(id):
				print id

			users = user_find.CachedQueries()
			for usr in users.active:
				qth.makeAction(self, usr['shortname'],
				               lambda u=usr: callbackarooni(u['id']))

		else:
			self.values =_ICONS2[what]
			for code, name, icon in _ICONS2[what]:
				callback = lambda x, c=code: self.on_changed(c)
				qth.makeAction(self, name, callback, icon.getQIcon())

	def on_changed(self, code):
		if RELOAD:reload(scratch)
		kwargs = {self.what: code} # step, type, status
		#if self.what=='status':
		scratch.NOTEEDIT_save_note(self.parent(), **kwargs)

		if self.what=='step':
			values_by_code = dict((s.code,s) for s in self.values)
			self.button.setIcon(values_by_code[code].icon.getQIcon())
		else:
			values_by_code = dict((i[0],i) for i in _ICONS2[self.what])
			self.button.setIcon(values_by_code[code][2].getQIcon())




class DroppableFrame(QtGui.QFrame):
	receivedDrop = QtCore.pyqtSignal(str)
	#def __init__(self, parent):
	#	super(DropTargetFrame, self).__init__(parent)
	def dragEnterEvent(slef, e):
		if e.mimeData().hasFormat('application/qgrid_dragdrop'):
			e.accept()
		if e.mimeData().hasUrls():
			url = e.mimeData().urls()[0].toLocalFile().lower()
			if url.split('.')[-1] in 'jpg jpeg png gif tga tif tiff exr dpx'.split(' '):
				e.accept()
		super(slef.__class__, slef).dragEnterEvent(e)

	def dragLeaveEvent(slef, e):
		e.accept()
		super(slef.__class__, slef).dragLeaveEvent(e)

	def dropEvent(self, e):
		if RELOAD:reload(scratch)
		scratch.dropEvent(self, e)

	def resizeEvent(self, event):
		super(DroppableFrame, self).resizeEvent(event)
		note_widget = self.parent().parent().parent()
		note_widget.gui.note_picture.resizeThumbnail()


class ThumbnailButton(QtGui.QPushButton):
	signal_save_annotated_image = QtCore.pyqtSignal(object, list)

	def __init__(self, parent):
		super(ThumbnailButton, self).__init__(parent)
		#self.clicked.connect(self.onClicked)
		self.imageViewer = None
		self.THUMBNAIL = None
		self.mouseIsOver = False
		import os
		here = os.path.dirname(__file__)
		self.pixmap = QtGui.QPixmap(here+'/ui/icons/Paintbrush.png')

	def setIcon(self, pixmap):
		super(ThumbnailButton, self).setIcon(pixmap)
		if self.imageViewer:
			self.imageViewer.setImage(self.THUMBNAIL[-1]['path'])

	def resizeThumbnail(self):
		if RELOAD:reload(scratch)
		# TODO: DelayedSignalProxy
		scratch.THUMBNAIL_resizeThumbnail(self)

	def enterEvent(self, event):
		self.mouseIsOver = True
		return super(ThumbnailButton, self).enterEvent(event)

	def leaveEvent(self, event):
		self.mouseIsOver = False
		return super(ThumbnailButton, self).enterEvent(event)

	def mousePressEvent(self, event):
		if RELOAD:reload(scratch)
		scratch.THUMBNAIL_mousePressEvent(self, event)
		return super(ThumbnailButton, self).mousePressEvent(event)

	def paintEvent(self, event):
		super(ThumbnailButton, self).paintEvent(event)
		if self.mouseIsOver:
			rect = self.rect()
			w,y = rect.width(), rect.y()
			painter = QtGui.QPainter()
			painter.begin(self)
			painter.drawPixmap(w-20, y+5, self.pixmap)
			painter.end()

	def scribble(self):
		if RELOAD:reload(scratch)
		scratch.THUMBNAIL_scribble(self)

	def save_annotated_image(self):
		self.scribbleWindow.hide()
		self.signal_save_annotated_image.emit(self.scribbleWindow, self.THUMBNAIL)