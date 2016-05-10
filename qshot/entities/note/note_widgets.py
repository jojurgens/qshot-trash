import os
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.entities.user.find as user_find
import qshot.icons2 as qicons

import qshot.config as CONFIG
RELOAD = CONFIG.debug['reload_notes']
DELETE_ATTACHMENT_BUTTON = True
REMOVE_ANNOTATION = True

import qshot.qt.widgets.auto_resizing_text_edit as auto_resizing_text_edit

class NoteSubjectLineEdit(QtGui.QLineEdit):
	def focusInEvent(self, event):
		self.setStyleSheet('border: 1px solid grey')
		super(AutoSizeTextEdit, self).focusInEvent(event)

	def focusOutEvent(self, event):
		if not self.__dict__.get('CREATING_NOTE_HACK'):
			self.setStyleSheet('border: 1px solid transparent')
		super(AutoSizeTextEdit, self).focusInEvent(event)


class AutoSizeTextEdit(auto_resizing_text_edit.AutoResizingTextEdit):
	resized = QtCore.pyqtSignal(int, int)

	def __init__(self, parent):
		super(AutoSizeTextEdit, self).__init__(parent)
		self._autoFitHeight = False
##		self.document().contentsChanged.connect(self.fitHeight)
		self.shitty_height_hack = None
		self.setAcceptDrops(True)

	def setAutoSize(self, onoff):
		pass
##		self._autoFitHeight = onoff
##		if onoff:
##			self.fitHeight()
##
##	_UGLY_HACK = {
##        1: 20,
##        2: 20,
##        3: 20,
##        4: 19,
##        5: 19,
##        6: 18,
##        7: 17,
##        8: 17,
##        9: 16,
##        10: 16
##    }

	def fitHeight(self):
		self.setStyleSheet('background-color:fuchsia')
		#self.resize(self.sizeHint())
##		return
##		if not self._autoFitHeight:
##			return
##
##		doc_height = self.document().size().height()
##
##		if doc_height < 11:
##			new_height = doc_height * self._UGLY_HACK[int(doc_height)]
##		else:
##			new_height = doc_height * 16
##
####		if self.heightMin <= docHeight <= self.heightMax:
####		self.box.gui.f_created_at.setText(str('g:%i, d:%i, n:%i' % (grow, doc_height, new_height)))
####		if self.height() == (new_height + self.contentsMargins().top()*2)
####		 'setFixedHeight', (new_height + self.contentsMargins().top()*2)
##		self.setFixedHeight(new_height + self.contentsMargins().top()*2)
##
##	def resizeEvent(self, event):
##		super(AutoSizeTextEdit, self).resizeEvent(event)
##		self.resized.emit(self.width(), self.height())

	def focusInEvent(self, event):
		self.setStyleSheet('border: 1px solid grey')
		super(AutoSizeTextEdit, self).focusInEvent(event)

	def focusOutEvent(self, event):
		if not self.__dict__.get('CREATING_NOTE_HACK'):
			self.setStyleSheet('border: 1px solid transparent')
		super(AutoSizeTextEdit, self).focusInEvent(event)


from qshot.entities.note.page.note_cell import _ICONS2
class MenuButton(QtGui.QMenu):
##	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryMenu').debug

	def __init__(self, parent, what, button, page_type, projectname):
		QtGui.QMenu.__init__(self, parent)
		self.what = what
		self.button = button
		self.DICT = self.__dict__

		# gonna clean up how this gets the status/type values
		if what=='step':
			if page_type in ('Note', 'Task'):
				print 'BUTTONS DISABLED ON NOTE PAGE'
				return
			# this so ugly - almost same as NOTEEDIT_setup_step_menus
			# clean up later, and get rid of projectname argument
			import qshot.config_tasks
			steps = qshot.config_tasks.get_steps3(page_type, projectname)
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

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-4456')

	def on_changed(self, code):
		kwargs = {self.what: code} # step, type, status

		import qshot.entities.note.note_edit_scratch as note_edit_scratch
		if RELOAD: reload(note_edit_scratch)
		self.parent().save_note(**kwargs)

		if self.what=='step':
			values_by_code = dict((s.code,s) for s in self.values)
			self.button.setIcon(values_by_code[code].icon.getQIcon())
		else:
			values_by_code = dict((i[0],i) for i in _ICONS2[self.what])
			self.button.setIcon(values_by_code[code][2].getQIcon())




class DroppableFrame(QtGui.QFrame):
	receivedDrop = QtCore.pyqtSignal(str)

	def dragEnterEvent(slef, e):
		mime = e.mimeData()
		if str(mime.data('entity_type'))=='Version':
			e.ignore()
		elif mime.hasFormat('application/qgrid_dragdrop'):
			e.accept()
		elif mime.hasUrls():
			url = mime.urls()[0].toLocalFile().lower()
			if url.split('.')[-1] in 'jpg jpeg png gif tga tif tiff exr dpx'.split(' '):
				e.accept()
		super(slef.__class__, slef).dragEnterEvent(e)

	def dragLeaveEvent(slef, e):
		e.accept()
		super(slef.__class__, slef).dragLeaveEvent(e)

	def dropEvent(self, e):
		#self.__debug('')
		mime = e.mimeData()
		if mime.hasUrls():
			urls = map(unicode, [url.toLocalFile() for url in e.mimeData().urls()])
			print 'DROPEVENT', map(unicode, urls)
			for url in urls:
				self.receivedDrop.emit(url)
		elif mime.hasFormat('application/qgrid_dragdrop'):
			import cPickle
			sourcedata = cPickle.loads(mime.data('application/qgrid_dragdrop').data())
			print 'DROPEVENT application/qgrid_dragdrop'
			import pprint
			print pprint.pformat(sourcedata)

			e.ignore()
		super(self.__class__, self).dropEvent(e)

	def resizeEvent(self, event):
		super(DroppableFrame, self).resizeEvent(event)
		try:
			note_widget = self.parent().parent().parent()
			note_widget.gui.note_picture.resizeThumbnail()
		except Exception as err:
			print 'DroppableFrame.resizeEvent() > Resizing thumbnail failed'


class ThumbnailMenu(QtGui.QMenu):
	def __init__(self, parent):
		super(ThumbnailMenu, self).__init__(parent)
		from qshot import Path

		qth.makeAction(self, 'Annotate Image',
				           lambda *x: parent.show_scribble_window(),
			               (os.path.dirname(__file__)+'/ui/icons/Paintbrush.png'))

		if DELETE_ATTACHMENT_BUTTON:
			qth.makeAction(self, 'Delete Attachment',
				           lambda *x: parent._deleteAttachment(),
			               qicons.actions.trash_blue)

		if REMOVE_ANNOTATION and len(parent.THUMBNAIL) > 1:
			qth.makeAction(self, 'Remove Annotations',
				           lambda *x: parent._removeAnnotation(),
				           qicons.actions.undo_blue_16)


		thm = self.parent().THUMBNAIL[0]

		qth.makeAction(self, 'Show Attachment (original)',
		               lambda *x: self.showAttachment(),
		               qicons.folder_open,
		               enabled = Path(thm['thumbnail_origin']).exists())

		qth.makeAction(self, 'Show Attachments (cached)',
		               lambda *x: self.showAttachment(False),
		               qicons.folder_open)

	def showAttachment(self, original=True):
		thm = self.parent().THUMBNAIL[0]
		from qshot import Path
		if original:
			Path(thm['thumbnail_origin']).selectfile()
		else:
			Path(thm['thumbnail_source']).selectfile()



class ThumbnailButton(QtGui.QPushButton):
	signal_save_annotated_image = QtCore.pyqtSignal(object, list)
	signal_delete_attachment = QtCore.pyqtSignal(list)
	signal_revert_annotations = QtCore.pyqtSignal(list)

	def __init__(self, parent):
		super(ThumbnailButton, self).__init__(parent)
##		self.clicked[bool].connect(self.onClicked)
		self.DICT = self.__dict__
		self.imageViewer = None
		self.THUMBNAIL = None
		self.mouseIsOver = False
		#self.menu = ThumbnailMenu(self)
		#self.setMenu
		here = os.path.dirname(__file__)
		self.pixmap = QtGui.QPixmap(here+'/ui/icons/Paintbrush.png')
		self.pixmap_trash = qicons.actions.trash_blue.QPixmap
		self.pixmap_revert = qicons.actions.undo_blue_16.QPixmap
		self._dimensions = {
		    'thumbnail': (0, 0),
		    'pixmap':  (0, 0),
		    'button': (0, 0),
		    'result':  (0, 0),
		}

	def contextMenuEvent(self, event):
		self.menu = ThumbnailMenu(self)
		self.menu.exec_(event.globalPos())

##		self.contextMenu = QtGui.QMenu(self)
##		x = qth.makeAction(self.contextMenu, 'sjsjsjs')
##		self.contextMenu.addAction(x)
##		self.setMenu(self.contextMenu)

	def setIcon(self, pixmap):
		super(ThumbnailButton, self).setIcon(pixmap)
		if self.imageViewer:
			self.imageViewer.setImage(self.THUMBNAIL[-1]['thumbnail_path'])

	@qshot.swallow
	def setToolTip(self, attached):
		if isinstance(attached, basestring):
			return super(ThumbnailButton, self).setToolTip(attached)
		import pprint
		import qshot.lib.helpers as h
		import datetime as dt
		try:
			filedate = dt.datetime.strptime(attached[0]['thumbnail_source_date'],
		                                    '%Y-%m-%d %H:%M:%S')
			pretty_date = filedate.strftime('%B %d, %Y - %H:%M')
			age = h.time_ago(filedate)
		except TypeError:
			pretty_date = attached[0].get('thumbnail_source_date')
			age = ''
			# <b>Source:</b>
		tooltip = ('{thumbnail_origin}<br>'
	               '{pretty_date} ({age})')\
	        .format(thumbnail_origin = attached[0]['thumbnail_origin'],
	                pretty_date = pretty_date,
	                age = age)
		if 'qshot-dev' in __file__:
			tooltip += '<br><pre>%s</pre>' % pprint.pformat(attached[0])

		super(ThumbnailButton, self).setToolTip(tooltip)
		self.setStyleSheet('color:rgb(220,220,220)')


	def resizeThumbnail(self):
		"""Renamed from THUMBNAIL_resizeThumbnail"""
		# BUG: When resizing Note panel, only the FIRST picture box is called, so
		# the remaining boxes arent resized. Just skip this for now.
		if not hasattr(self, 'PIXMAP'):
			return
		pixmap = self.PIXMAP
		w, h = pixmap.width(), pixmap.height()
		if (w,h) == (0,0):
			print 'Image has no size'
			return
		aspect = w/h
		frame_width = self.parent().width()
		max_width = frame_width - 20
		scale_factor = float(w) / float(max_width)
		max_height = float(h) / scale_factor
		max_width, max_height = map(int, (max_width, max_height))
	##	prinxt max_width, max_height, '-', scale_factor
	##	if w < 300:
		if max_width > 320:
			max_width = 320
		if max_height > 320:
			max_height = 320
	##	if max_width < 220:
	##		max_width = 220
	##	if max_height < 220:
	##		max_height = 220
		self.setFixedWidth(max_width)
		self.setFixedHeight(max_height)
		self.setIconSize(QtCore.QSize(max_width, max_height))
		self._dimensions = {
	        'thumbnail': (w, h),
	        'pixmap': (max_width, max_height),
	        'button': (self.width(),self.height()),
	        'result': (max_width, max_height)
	    }
	##	print max_height, max_height, self.THUMBNAIL[-1]['thumbnail_path']


	def enterEvent(self, event):
		self.mouseIsOver = True
		return super(ThumbnailButton, self).enterEvent(event)

	def leaveEvent(self, event):
		self.mouseIsOver = False
		return super(ThumbnailButton, self).enterEvent(event)

	def mouseMoveEvent(self, event):
		print event.x(), event.y()
		super(ThumbnailButton, self).mouseMoveEvent(event)

	def mousePressEvent(self, event):
		"""Launch the Scribble window if mouse press is in upper right corner"""
##		if QtGui.QApplication.mouseButtons() == Qt.RightButton:
##			super(ThumbnailButton, self).mousePressEvent(event)
##			self.contextMenu.show()
##			return
		pos = event.pos()
		x, y = pos.x(), pos.y()
		rect = self.rect()
		w,y = rect.width(), rect.y()
		x,y,w,h = pos.x(),pos.y(), rect.width(), rect.height()
		print 'x/w: %i/%i - w-x: %i' % (x,w, (w-x))

		if x >= w-20 and y <= h+20:
			self.show_scribble_window()

		elif DELETE_ATTACHMENT_BUTTON\
		     and x >= w-45 and x < w-30  and y <= h+20:
			self._deleteAttachment()

		elif REMOVE_ANNOTATION\
		     and x >= w-72 and x < w-50  and y <= h+20\
		     and len(self.THUMBNAIL) > 1:
			self._removeAnnotation()
		else:
			self.onClicked(event)

	def _deleteAttachment(self):
		app = qshot._get_app_from_parent(self)
		reply = app.show_question2('Are you sure you want to this attachment?',
		                           'Delete attachment',
		                           move_to_cursor=True)

##		reply = QtGui.QMessageBox.question(self,
##	                        'Delete',
##	                        'Are you sure you want to this attachment?',
##	                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##	                        QtGui.QMessageBox.Yes)
##		reply
		if reply == QtGui.QMessageBox.Yes:
			self.signal_delete_attachment.emit(self.THUMBNAIL)

	def _removeAnnotation(self):
		app = qshot._get_app_from_parent(self)
		reply = app.show_question2('Are you sure you want to remove all annotations?',
		                           'Restore original',
		                           move_to_cursor=True)
		if reply == QtGui.QMessageBox.Yes:
			self.signal_revert_annotations.emit(self.THUMBNAIL)

	def onClicked(self, event):
		"""Launch the ImageViewer window if mouse press is in upper right corner"""
		if QtGui.QApplication.mouseButtons() == Qt.RightButton:
			return #super(ThumbnailButton, self).onClicked(event)

		images, startAt = [], 0
		for i, img in enumerate(self.THUMBNAILSSSS):
			if img == self.THUMBNAIL:
				startAt = i
			images.append(img[-1]['thumbnail_source'])

		import qshot.qt.imageviewer as imageviewer
		self.imageViewer = imageviewer.load(None, self, images, startAt,
			                                closeOnEscapePressed=True)

##	def removeAnnotationRect(self, event, rect):
##		w,y = rect.width(), rect.y()
##		xrect = QtCore.QRect(w-72, y+2, 16, 16)
##		print rect
##		print xrect
##		print self.cursor().pos()
##		print
##		return xrect, xrect.contains(self.cursor().pos())

	def paintEvent(self, event):
		super(ThumbnailButton, self).paintEvent(event)
		if not self.THUMBNAIL:
			# huh
			return
		painter = QtGui.QPainter()
		if self.mouseIsOver:
			rect = self.rect()
			w,y = rect.width(), rect.y()
			painter.begin(self)

##			painter.setPen(QtGui.QColor(22,22,22))
##			if REMOVE_ANNOTATION and  len(self.THUMBNAIL)>1:
##				painter.drawRect(w-75, 0, w, 25)
##				painter.fillRect(w-75, 0, w, 25, QtGui.QColor(1,1,1, 80))
##			elif DELETE_ATTACHMENT_BUTTON:
##				painter.drawRect(w-50, 0, w, 25)
##				painter.fillRect(w-50, 0, w, 25, QtGui.QColor(1,1,1, 80))


##			painter = QtGui.QPainter()
			painter.drawPixmap(w-20, y+5, self.pixmap)
			if DELETE_ATTACHMENT_BUTTON:
##				annotationrect, hovering = self.removeAnnotationRect(event, rect)
##				if hovering:
##					painter.fillRect(paintRect, QtGui.QColor('yellow'))
				painter.drawPixmap(w-45, y+5, self.pixmap_trash)

			if REMOVE_ANNOTATION and len(self.THUMBNAIL)>1:
				painter.drawPixmap(w-70, y+5, self.pixmap_revert)
			painter.end()
		painter.drawText(self.rect(), Qt.AlignLeft | Qt.AlignTop, str(self._dimensions))

	def show_scribble_window(self):
		import qshot.qt.scribble as scribble
		sourcefile = self.THUMBNAIL[-1]['thumbnail_source']#self.THUMBNAIL[-1].get('source', self.THUMBNAIL[-1]['path'])
		self.scribbleWindow = scribble.ScribbleWindow(None, sourcefile, doSaveFile=False)
		self.scribbleWindow.show()
		self.scribbleWindow.signal_saveFile.connect(self.save_annotated_image)

	def save_annotated_image(self):
		self.scribbleWindow.hide()
		self.signal_save_annotated_image.emit(self.scribbleWindow, self.THUMBNAIL)



class EllideLabel(QtGui.QLabel):
	"""http://stackoverflow.com/a/11764662/378409"""
	def __init__(self, parent=None):
		super(EllideLabel, self).__init__(parent)
		self.TEXT = ''

	def setText(self, text):
		self.TEXT = text
		self.repaint()

	def paintEvent( self, event ):
		painter = QtGui.QPainter(self)

		metrics = QtGui.QFontMetrics(self.font())
		elided  = metrics.elidedText(self.TEXT, Qt.ElideRight, self.width())

		painter.drawText(self.rect(), self.alignment(), elided)


class CreateNoteDialog(QtGui.QDialog):
	def __init__(self, parent, shot, task):
		super(CreateNoteDialog, self).__init__(parent)
		import qshot.entities.note.ui.create_note_dialog_ui as ui
		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)
		self.shot = shot
		self.task = task

	def accept(self):
		if qshot.USERNAME.lower() == 'unit':
			user = None
		else:
			try:
				user = qshot.LoggedInUser.user
			except Exception as err:
				print 'USERNAME ERROR:',repr(err)
				user = None
		import qshot.api.note as api_note
		api_note.create(subject = self.gui.f_subject.text(),
		                content = self.gui.f_content.toPlainText(),
		                author = user,
		                type = ('comment' if self.gui.type_info.isChecked()\
		                        else ('todo' if self.gui.type_todo.isChecked()\
		                              else 'sticky')),
		                step = 'shoot',
		                shots = [self.shot],
		                tasks = [self.task],
		                project = self.shot['project'],
		                commit = True)
		super(CreateNoteDialog, self).accept()


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = create_note_dialog()
	widget.show()
	app.exec_()

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = QtGui.QWidget()
	lay = QtGui.QVBoxLayout(widget)
	text = AutoSizeTextEdit(None)

	butt = QtGui.QPushButton('MenuButton')
	menu = MenuButton(None, 'status', butt, 'Shot', 'knutsen')
	butt.setMenu(menu)

	frame = DroppableFrame(None)

	lay.addWidget(text)
	lay.addWidget(butt)
	lay.addWidget(frame)

##	thumbButtton = ThumbnailButton(widget)
##	lay.addWidget(thumbButtton)

	widget.show()

	app.exec_()


class ClosedNotesCheckBox(QtGui.QCheckBox):
	def show(self):
		if self._alwaysHide:
			super(ClosedNotesCheckBox, self).setVisible(False)
		else:
			super(ClosedNotesCheckBox, self).show()
	def setVisible(self, state):
		if self._alwaysHide:
			super(ClosedNotesCheckBox, self).setVisible(False)
		else:
			super(ClosedNotesCheckBox, self).setVisible(state)


class _Splitter(QtGui.QSplitter):
	def createHandle(self):
		class SplitterHandle(QtGui.QSplitterHandle):
			def __init__(self, orientation,  parent):
				super(SplitterHandle, self).__init__(orientation, parent)
				palette = self.palette()
				palette.setBrush(QtGui.QPalette.Window, QtGui.QBrush(QtGui.QColor(199,199,199)))
				self.setPalette(palette)
		return SplitterHandle(self.orientation(), self)


class _NoteScrollArea(QtGui.QScrollArea):
	def show(self):
		super(_NoteScrollArea, self).show()
	def hide(self):
		super(_NoteScrollArea, self).hide()
	def setVisible(self, state):
		super(_NoteScrollArea, self).setVisible(state)

class _NoteWidget(QtGui.QWidget):
	def show(self):
		super(_NoteWidget, self).show()
	def hide(self):
		super(_NoteWidget, self).hide()
	def setVisible(self, state):
		super(_NoteWidget, self).setVisible(state)

	def setObjectName(self, name):
		super(_NoteWidget, self).setObjectName(name)
		if isinstance(self, QtGui.QGroupBox):
			self.setTitle(name)

	def setMinimumSize(self, size):
		if isinstance(self, QtGui.QGroupBox):
			size = QtCore.QSize(size.width(), size.height()+50)
		super(_NoteWidget, self).setMinimumSize(size)

class _NoteButton(QtGui.QPushButton):
	def show(self):
		super(_NoteButton, self).show()
	def hide(self):
		super(_NoteButton, self).hide()
	def setVisible(self, state):
		super(_NoteButton, self).setVisible(state)

class _NoteRadioButton(QtGui.QRadioButton):
	def show(self):
		super(_NoteRadioButton, self).show()
	def hide(self):
		super(_NoteRadioButton, self).hide()
	def setVisible(self, state):
		super(_NoteRadioButton, self).setVisible(state)

class _NoteComboBox(QtGui.QComboBox):
	def show(self):
		super(_NoteComboBox, self).show()
	def hide(self):
		super(_NoteComboBox, self).hide()
	def setVisible(self, state):
		super(_NoteComboBox, self).setVisible(state)

class _NoteLabel(QtGui.QLabel):
	def show(self):
		super(_NoteLabel, self).show()
	def hide(self):
		super(_NoteLabel, self).hide()
	def setVisible(self, state):
		super(_NoteLabel, self).setVisible(state)


def show_popup_message(parent, what, lines, timeout=4000, move_to=None):
	#LOG('')
	from qshot.qt.gpl.message import PopupMessageWidget
	popup = parent.popups[what]
##	if what=='subject_length':
##		popup
	if popup:
		# todo: reset timer instead of hiding
		popup.hide()
		popup.deleteLater()

	if isinstance(lines, basestring):
		lines = [lines]

	parent.popups[what] = PopupMessageWidget(parent)
	parent.popups[what].showMessage('<br>'.join(lines), timeout=timeout)

	pos_x = (parent.width()/2) - (parent.popups[what].width()/2)
	pos_y = 40 # parent.height() - (parent.popups[what].width()/2)

	if move_to:
		parent.popups[what].updatePosition(QtCore.QPoint(move_to.x(), move_to.y() + move_to.height()+10))
	else:
		parent.popups[what].updatePosition(QtCore.QPoint(pos_x, pos_y))
	return parent.popups[what]