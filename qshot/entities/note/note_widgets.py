import os
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.entities.user.find as user_find
import qshot.entities.note.note_widgets_scratch as widget_scratch
import qshot.icons2 as qicons

import qshot.config as CONFIG
RELOAD = CONFIG.debug['reload_notes']
DELETE_ATTACHMENT_BUTTON = True
REMOVE_ANNOTATION = True


class _widgetOrQGroup_GROUP(QtGui.QGroupBox):
	def __init__(self, parent, name='', contentsMargin=False):
		super(_widgetOrQGroup_GROUP, self).__init__(parent)
		if name:
			self.setTitle(name)
			self.setObjectName(name)
		if contentsMargin:
			self.setContentsMargins(*contentsMargin)

class _widgetOrQGroup_WIDGET(QtGui.QWidget):
	def __init__(self, parent, name='', contentsMargin=False):
		super(_widgetOrQGroup_WIDGET, self).__init__(parent)
		if name:
			self.setObjectName(name)
		if contentsMargin:
			self.setContentsMargins(*contentsMargin)

	def setTitle(self, x):
		pass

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

	_UGLY_HACK = {
        1: 20,
        2: 20,
        3: 20,
        4: 19,
        5: 19,
        6: 18,
        7: 17,
        8: 17,
        9: 16,
        10: 16
    }

	def fitHeight(self):
		if not self._autoFitHeight:
			return

		doc_height = self.document().size().height()

		if doc_height < 11:
			new_height = doc_height * self._UGLY_HACK[int(doc_height)]
		else:
			new_height = doc_height * 16

##		if self.heightMin <= docHeight <= self.heightMax:
##		self.box.gui.f_created_at.setText(str('g:%i, d:%i, n:%i' % (grow, doc_height, new_height)))
##		if self.height() == (new_height + self.contentsMargins().top()*2)
##		 'setFixedHeight', (new_height + self.contentsMargins().top()*2)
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
##				print 'BUTTONS DISABLED ON NOTE PAGE'
				return
			# this so ugly - almost same as NOTEEDIT_setup_step_menus
			# clean up later, and get rid of projectname argument
			import qshot.config_tasks as config_tasks
			steps = config_tasks.get_steps3(page_type, projectname)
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
		if RELOAD:reload(widget_scratch)
		kwargs = {self.what: code} # step, type, status

		import qshot.entities.note.note_edit_scratch as note_edit_scratch
		if RELOAD: reload(note_edit_scratch)
		note_edit_scratch.NOTEEDIT_save_note(self.parent(), **kwargs)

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
		if RELOAD:reload(widget_scratch)
		widget_scratch.droppableFrame_dropEvent(self, e)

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
		import qshot.qt.imageviewer as imageviewer
		if not imageviewer.PARENT_TO_MAIN_WINDOW and self.imageViewer:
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
		# BUG: When resizing Note panel, only the FIRST picture box is called, so
		# the remaining boxes arent resized. Just skip this for now.
		if RELOAD:reload(widget_scratch)
		widget_scratch.THUMBNAIL_resizeThumbnail(self)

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
		self.imageViewer = imageviewer.load('note', self, images, startAt,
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
	text = PlainTextEdit(None)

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
