from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.entities.user.find as user_find
import qshot.entities.note.note_widgets_scratch as widget_scratch

import qshot.config as CONFIG
RELOAD = CONFIG.debug['reload_notes']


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

	def __init__(self, parent, what, button, page_type, projectname):
		QtGui.QMenu.__init__(self, parent)
		self.what = what
		self.button = button
		self.DICT = self.__dict__


		# gonna clean up how this gets the status/type values
		if what=='step':
			if page_type in ('Note', 'Task'):
				print 'BUTTON SHITFUCKERS DISABLED ON NOTE PAGE'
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

	def on_changed(self, code):
		if RELOAD:reload(widget_scratch)
		kwargs = {self.what: code} # step, type, status
		#if self.what=='status':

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
		if RELOAD:reload(widget_scratch)
		widget_scratch.droppableFrame_dropEvent(self, e)

	def resizeEvent(self, event):
		super(DroppableFrame, self).resizeEvent(event)
		note_widget = self.parent().parent().parent()
		note_widget.gui.note_picture.resizeThumbnail()


class ThumbnailButton(QtGui.QPushButton):
	signal_save_annotated_image = QtCore.pyqtSignal(object, list)

	def __init__(self, parent):
		super(ThumbnailButton, self).__init__(parent)
		#self.clicked[bool].connect(self.onClicked)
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
		if RELOAD:reload(widget_scratch)
		# TODO: DelayedSignalProxy
		widget_scratch.THUMBNAIL_resizeThumbnail(self)

	def enterEvent(self, event):
		self.mouseIsOver = True
		return super(ThumbnailButton, self).enterEvent(event)

	def leaveEvent(self, event):
		self.mouseIsOver = False
		return super(ThumbnailButton, self).enterEvent(event)

	def mousePressEvent(self, event):
		if RELOAD:reload(widget_scratch)
		widget_scratch.THUMBNAIL_mousePressEvent(self, event)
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
		if RELOAD:reload(widget_scratch)
		widget_scratch.THUMBNAIL_scribble(self)

	def save_annotated_image(self):
		self.scribbleWindow.hide()
		self.signal_save_annotated_image.emit(self.scribbleWindow, self.THUMBNAIL)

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

	#thumbButtton = ThumbnailButton(widget)
	#lay.addWidget(thumbButtton)

	widget.show()

	app.exec_()