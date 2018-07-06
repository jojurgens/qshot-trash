from __future__ import print_function

__all__ = ['NoteSubjectLineEdit', 'AutoSizeTextEdit', 'ButtonMenu', 'DroppableFrame',
           'ClosedNotesCheckBox', '_Splitter', '_NoteScrollArea _NoteWidget',
           '_NoteButton', '_NoteRadioButton', '_NoteComboBox', 'show_popup_message',
           '_widgetOrQGroup_GROUP', '_widgetOrQGroup_WIDGET']
import os, time
import warnings
import datetime as dt

import qshot
import qshot.qt

from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.lib.helpers as h
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.config_tasks as config_tasks
import qshot.entities.note as note_init
import qshot.entities.note.page.note_delegates as note_delegates
DROP_FILETYPES=('jpg jpeg png gif tga tif tiff exr dpx cr2').split(' ') # move to central config

from qshot.loggers import get_logname, register_logger
_LOGNAME = note_init.get_logname(__file__)

import qshot.config as CONFIG
DELETE_ATTACHMENT_BUTTON = True
REMOVE_ANNOTATION = True

import qshot.qt.widgets.auto_resizing_text_edit as auto_resizing_text_edit

class _Mixin_EditWidget(object):
	# TODO: Setting border highlighting on subject and content lines is buggy -
	# we want to set border visible on either when one of them has focus. Not so
	# important, so fix later

	def setBorder(*x):
		pass

	def _getText(self):
		if hasattr(self, 'toPlainText'):
			return self.toPlainText(ignorePlaceHolderText=False)
		else:
			return self.text()

	def focusInEvent(self, event):
		currentText = self._getText()
		self.setBorder(False)
		if hasattr(self, '_placeholderText') and currentText==self._placeholderText:
			self.setStyleSheet('color:yellow')
			super(AutoSizeTextEdit2, self).setPlainText('')
		#else:
		#	self.setBorder()
		#elif hasattr(self, '_defaultText'):
		#	if currentText == text:
		#		#self.setStyle Sheet('border: 1px solid rgb(100,100,100)')
		#		self.setBorder(True)
		#	else:
		#		self.setStyleSheet('changed')
		super(AutoSizeTextEdit2, self).focusInEvent(event)

	def focusOutEvent(self, event):
		self._log.debug('')
		#text = self._getText()
		self.setBorder()
		if hasattr(self, '_placeholderText') and self._getText()=='':
			self.setStyleSheet('color:grey')
			self.setPlaceholderText(self._placeholderText)
##		elif hasattr(self, '_defaultText'):
##			if currentText == text:
##				self.setStyle Sheet('border: 1px solid transparent')
		super(AutoSizeTextEdit2, self).focusOutEvent(event)

	def keyPressEvent(self, event):
		if hasattr(self, 'toPlainText'):
			# This class can be inherited by AutoResizingTextEdit, QTextEdit and QLineEdit
			try:
				text = self.toPlainText(ignorePlaceHolderText=False)
			except AttributeError:
				text = self.toPlainText()
		else:
			text = self.text()

		if text=='Add Reply':
			self.setPlainText('')
			self.setStyleSheet('')

		if event.modifiers() & Qt.ControlModifier:
			if event.key()==Qt.Key_V:
				self._log.debug('Control+V')
				mimedata = QtGui.QApplication.clipboard().mimeData()
				if mimedata.hasImage() or mimedata.hasUrls():
					self.pasteImage.emit()
					event.ignore()
					return
			elif event.key()==Qt.Key_Backspace:
				# In Qshot, Control+backspace will set the grid to show only
				# selected rows. The behavior here should be the expected default:
				# To delete the word to the left of the cursor. But for now just
				# swallow the event
				self._log.debug('Control+Backspace')
				event.ignore()
				return
			elif event.key() in (Qt.Key_Enter, Qt.Key_Return):
				self._log.debug('Control+Enter/Return')
				event.ignore()
				self.enterKeyPressed.emit()
				return

		return super(self.__class__, self).keyPressEvent(event)

##		text = self.toPlainText()
##		placeHolderText = 'Add Reply' # temp fix, need to implement properly on AutoSizeTextEdit
##		print (text, placeHolderText, (placeHolderText in text and len(text)-len(placeHolderText)==1))
##		print( len(text), len(placeHolderText), len(text)-len(placeHolderText))
##		if (placeHolderText in text and len(text)-len(placeHolderText)==1):
##			self.setPlainText(text.replace(placeHolderText,''))
##		return eventResult


class NoteSubjectLineEdit(QtGui.QLineEdit, _Mixin_EditWidget):
	enterKeyPressed = QtCore.Signal()
	pasteImage = QtCore.Signal()

	_log = register_logger(_LOGNAME+'.NoteSubjectLineEdit')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	i = 0
	def __init__(self, parent):
		super(NoteSubjectLineEdit, self).__init__(parent)
		self._nag('')
		self._defaultText = ''
		self.textChanged.connect(self.onTextChanged)
		self._noteLengthWarning = None

	def setText(self, text, blockSignals=False):
		self._nag(text)
		self._defaultText = text
		if blockSignals:
			self.blockSignals(True)
		super(NoteSubjectLineEdit, self).setText(text)
		self.blockSignals(False)
		self.setStyleSheet(note_init.CSS['subjectEdit']['default'])

	def onTextChanged(self, text):
		"""Checks subject text length. Sets widget border"""
		noteWidget = self.parent().parent().parent().parent().parent().parent() # oh, you jerk

		if len(text) > note_init.SUBJECT_MAX_LENGTH:
			self._nag(text)
			self.setStyleSheet(note_init.CSS['subjectEdit']['textTooLong'])
			if self._noteLengthWarning \
			   and not qshot.qt.isdeleted(self._noteLengthWarning)\
			   and self._noteLengthWarning.isVisible():
				return
			else:
				pop = show_popup_message(noteWidget, 'subject_length_warning',
					                     ("%i: Subject line shouldn't be more than %i "
					                      "characters") % (self.i, note_init.SUBJECT_MAX_LENGTH),
					                     timeout = 2000)
				self.i += 1
				self._noteLengthWarning = pop
		else:
			self._hidePopup()
			self.setStyleSheet(note_init.CSS['subjectEdit']['textChanged'])

	def focusInEvent(self, event):
		"""Sets widget border"""
		self._nag('')
		self.setBorder(True)
		super(NoteSubjectLineEdit, self).focusInEvent(event)

	def focusOutEvent(self, event):
		"""Removes widget border if text is unchanged"""
		self._nag('')
		if not self.__dict__.get('CREATING_NOTE_HACK')\
		   and self._defaultText==self.text().strip():
			# hmm, this is kind'a crappy, you know
			self.setBorder(False)
		super(NoteSubjectLineEdit, self).focusOutEvent(event)

	def _hidePopup(self):
		self._nag('')
		if self._noteLengthWarning \
	       and not qshot.qt.isdeleted(self._noteLengthWarning):
			self._nag('')
			self._noteLengthWarning.hide()
			self._noteLengthWarning.deleteLater()



class AutoSizeTextEdit(auto_resizing_text_edit.AutoSizeTextEdit2,
                       _Mixin_EditWidget):
	resized = QtCore.pyqtSignal(int, int)
	enterKeyPressed = QtCore.Signal()
	pasteImage = QtCore.Signal()

	_log = register_logger(_LOGNAME+'.AutoSizeTextEdit')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	def __repr__(self):
		text = super(AutoSizeTextEdit, self).__repr__()
		objectName = self.objectName()
		if objectName:
			text = text.replace('object at', ' (%s)' % self.objectName())
		return text

	def __init__(self, parent):
		super(AutoSizeTextEdit, self).__init__(parent)
		self._nag('')
		self.setAcceptDrops(True)

##	def focusOutEvent(self, event):
##		self._nag('')
##		if not self.__dict__.get('CREATING_NOTE_HACK'):
##			self.setBorder(False)
##		super(AutoSizeTextEdit, self).focusOutEvent(event)

##	def setStyleSheet(self, x):
##		super(AutoSizeTextEdit, self).setStyleSheet(x)


class StepStatusTypeButtons(QtGui.QWidget):
	"""Buttons with icon and menus for showing and setting note type, status, step"""
	menuValueChanged = QtCore.Signal(str, str)
	_log = register_logger(_LOGNAME+'.StepStatusTypeButtons')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	def _setupButtonMenus(self, pageType, button_status, button_type, button_step):
		#def callback(what, value):
		#	parent.updateNote(key=what, value=value)
		self._nag('%s %s %s %s' % (pageType, button_status, button_type, button_step))
		self.button_status = button_status
		if not note_init.ENABLE_NOTE_STATUS:
			button_status.hide()

		self.button_type = button_type
		self.button_step = button_step

		for what in ('status', 'type', 'step'):
			button = getattr(self, 'button_'+what)

			menu = ButtonMenu(self, what, pageType)
			button.setMenu(menu)
			menu.menuValueChanged.connect(
				lambda key, value: self.menuValueChanged.emit(key, value))
			setattr(self, 'menu_'+what, menu)

	def refreshMenus(self, note):
		self._log.debug('')
		stylesheet = """QPushButton::menu-indicator {
							subcontrol-origin: padding;
							subcontrol-position: right center;
							left:21px; /* push ugly pulldown arrow out of the way */
						}"""
		icon_type, icon_status = None, None

		def setEmpty(button):
			button.setIcon(qicons.gui.transparent.getQIcon())
			button.setStyleSheet('')

		if note:
			# FIXME: Type and
			icon_type = note_delegates._ICONS['type'].get(note['type'])
			icon_status = dict((x.code, x.icon.QIcon)
		                       for x in config_tasks.get_statuses('Note', ''))
			icon_status = icon_status.get(note['status'])

		if icon_type:
			self.button_type.setIcon(icon_type.getQIcon())
		else:
			self.button_type.setIcon(QtGui.QIcon())

		if icon_status:
			self.button_status.setIcon(icon_status)
			self.button_status.setStyleSheet(stylesheet)
		else:
			setEmpty(self.button_status)

		if not note:
			# Why this here? Probably rendundant. User probably cancelled writing new note
			return

		if 'project' in note:
			projectname = note['project']['code']
		else:
			projectname = note['projectname']

		# Set step button icon and menu contents
		steps = config_tasks.get_steps3(note['linked_entity_type'], projectname)

		if not note['step']:
			setEmpty(self.button_step)
			current_step = ''
		else:
			current_step = [st for st in steps if st.code == note['step']]
			current_step = current_step[0] if current_step else ''

			if not current_step:
				setEmpty(self.button_step)
			else:
				icons = [st.icon for st in steps if st.code == current_step['code']]
				if icons:
					self.button_step.setIcon(icons[0].getQIcon())
					self.button_step.setStyleSheet(stylesheet)
				else:
					setEmpty(self.button_step)

		# Refresh step menu - we're creating a new one each time, since the note's
		# link_type/project may change. Perhaps we should store them for reuse
		self.menu_step.refreshStepMenu(steps, current_step)
		#menu = entity_widgets.EntityMenu(self.button_step)
		#menu.add_items(steps, 'name', True, current_step)
		#self.button_step.setMenu(menu)
		#note_scratch._set_step_button_icon(self, steps, current_step)

		#menu.signal_entitymenu_changed.connect(lambda step: note_scratch.set_step(self, note, step))
		#menu.signal_entitymenu_changed.connect(lambda step: note_scratch._set_step_button_icon(self, steps, step))


class ButtonMenu(QtGui.QMenu):
	_log = register_logger(_LOGNAME+'.ButtonMenu')
	menuValueChanged = QtCore.Signal(str, str) # these signals should all be named the same

	def __init__(self, parent, what, page_type):
		QtGui.QMenu.__init__(self, parent)
		self._log.nag('')
		self.what = what
		self.page_type = page_type
		self.DICT = self.__dict__

		if what == 'step':
			# Do NOT fill the menu at this point. The contents change depending on
			# entity type and project, so there is no point doing it until the user
			# selects a note
			return
		elif what=='status':
			data = config_tasks.get_statuses('Note', '')
			self.values = [(x.code, x.name, x.icon.QIcon) for x in data]
		elif what=='type':
			self.values = note_delegates._ICONS2['type']
		else:
			raise qshot.ArgumentError(what)

		if what != 'type':
			self.values.insert(0, ['', '', None])

		for code, name, icon in self.values:
			callback = lambda x, code=code: self.valueChanged(code)
			qth.makeAction(self, name, callback, icon)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-4456')

	def refreshStepMenu(self, steps, select_step):
		self._log.debug('')
		self.clear()
		##if self.page_type in ('Note', 'Task'):
		##	# Step button is disabled on Note and Task pages. They ought
		##	# to be enabled, but then we must show the correct steps for
		##	# whichever entity_type/project is selected - BUT WE ARE, YOU SHITHEAD
		##	return
		##data = config_tasks.get_steps3(self.page_type, projectname)
		self.values = [['','',None]] + [(x.code, x.name, x.icon.QIcon) for x in steps]

		for code, name, icon in self.values:
			callback = lambda x, code=code: self.valueChanged(code)
			if isinstance(select_step, basestring):
				if select_step=='':
					checkable = checked = False # checkBox with no icon looks ugly
				else:
					checkable = code != ''
					checked = select_step==code
			else:
				checkable = code != ''
				checked = code==select_step.code

			qth.makeAction(self, name, callback, icon,
			               checkable = checkable,
			               checked = checked)

	def valueChanged(self, code):
		self._log.debug(code)
		#try:
		#icons = dict((s[0], s[2]) for s in self.values)
		#self.button.setIcon(icons[code])
		self.menuValueChanged.emit(self.what, code)


class DroppableFrame(QtGui.QFrame):
	receivedDrop = QtCore.Signal(str)
	requestResize = QtCore.Signal()
	pasteImage = QtCore.Signal()

	_highlightWhenDragging = True

	_log = register_logger(_LOGNAME+'.DroppableFrame')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	def __init__(self, parent=None):
		super(DroppableFrame, self).__init__(parent)
		if self._highlightWhenDragging:
			self.setStyleSheet('DroppableFrame{border: 1px solid transparent}')

##	def focusInEvent(self, e):
##		self.setStyleSheet('DroppableFrame{border: 1px solid magenta}')
##		super(DroppableFrame, self).focusInEvent(e)

	def focusOutEvent(self, e):
		self._nag('')
		self.showDragHighlight(False)
		super(DroppableFrame, self).focusInEvent(e)

	def dragEnterEvent(self, e):
		self._nag('')
		mime = e.mimeData()
		if str(mime.data('entity_type'))=='Version':
			e.ignore()
		elif mime.hasFormat('application/qgrid_dragdrop'):
			self.showDragHighlight(False)
			e.accept()
		elif mime.hasUrls():
			url = mime.urls()[0].toLocalFile().lower()
			if url.split('.')[-1] in DROP_FILETYPES:
				self.showDragHighlight(True)
				e.accept()
		super(self.__class__, self).dragEnterEvent(e)

	def showDragHighlight(self, state):
		if self._highlightWhenDragging:
			if state:
				self.setStyleSheet('DroppableFrame{border: 1px solid rgb(183, 197, 223);}')
			else:
				self.setStyleSheet('DroppableFrame{border: 1px solid transparent}')
			self.repaint()

	def dragLeaveEvent(self, e):
		self._nag('')
		e.accept()
		self.showDragHighlight(False)
		super(self.__class__, self).dragLeaveEvent(e)

	def dropEvent(self, e):
		mime = e.mimeData()
		if mime.hasUrls():
			urls = map(unicode, [url.toLocalFile() for url in e.mimeData().urls()])
			#print('DROPEVENT', map(unicode, urls))
			for url in urls:
				self._log.info(url)
				self.showDragHighlight(False)
				QtGui.QApplication.processEvents()
				self._log.info('Received drop: %s' % url)
				self.receivedDrop.emit(url)
		elif mime.hasFormat('application/qgrid_dragdrop'):
			import cPickle
			import pprint
			sourcedata = cPickle.loads(mime.data('application/qgrid_dragdrop').data())
			#print( pprint.pformat(sourcedata))
			self._log.info('DROPEVENT application/qgrid_dragdrop')
			e.ignore()
		super(self.__class__, self).dropEvent(e)

	def resizeEvent(self, event):
		super(DroppableFrame, self).resizeEvent(event)
		self.requestResize.emit()
##		self._nag('')
##		#try:
##		note_widget = self.parent().parent().parent()
##		note_widget.gui.note_picture.resizeThumbnail()
##		#except Exception as err:
##		#	print('DroppableFrame.resizeEvent() > Resizing thumbnail failed', repr(err))


class _ThumbnailMenu(QtGui.QMenu):
	_log = register_logger(_LOGNAME+'.ThumbnailMenu')

	def __init__(self, parent):
		super(_ThumbnailMenu, self).__init__(parent)
		from qshot import Path
		self._log.nag('')

		qth.makeAction(self, 'Annotate Image',
		               lambda *x: parent.show_scribble_window(),
		               (os.path.dirname(__file__)+'/ui/icons/Paintbrush.png'))

		if DELETE_ATTACHMENT_BUTTON:
			qth.makeAction(self, 'Delete Attachment',
			               lambda *x: parent._deleteAttachment(),
			               qicons.actions.trash_blue)

		if REMOVE_ANNOTATION and len(parent.ALL_ATTACHMENTS) > 1:
			qth.makeAction(self, 'Remove Annotations',
			               lambda *x: parent._removeAnnotation(),
			               qicons.actions.undo_blue_16)


		thm = self.parent().THUMBNAIL[-1]

		qth.makeAction(self, 'Show Attachment (original)',
		               lambda *x: self.showAttachment(),
		               qicons.folder_open,
		               enabled = Path(thm['thumbnail_origin']).exists())

		qth.makeAction(self, 'Show Attachments (cached)',
		               lambda *x: self.showAttachment(False),
		               qicons.folder_open)

	def showAttachment(self, original=True):
		self._log.debug('')
		thm = self.parent().THUMBNAIL[0]
		from qshot import Path
		if original:
			Path(thm['thumbnail_origin']).selectfile()
		else:
			Path(thm['thumbnail_source']).selectfile()


class ThumbnailButton(QtGui.QPushButton):
	signal_saveAnnotations = QtCore.Signal(object, list)
	signal_deleteAttachment = QtCore.pyqtSignal(list)
	signal_revertAnnotations = QtCore.pyqtSignal(list)

	_log = register_logger(_LOGNAME+'.ThumbnailButton')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x
	_nag2 = _log.nag if note_init.LOTSALOG else lambda *x: x

	def __init__(self, parent):
		super(ThumbnailButton, self).__init__(parent)
		self._nag('')
		self.DICT = self.__dict__
		self.PIXMAP = None
		self.THUMBNAIL = None
		self.mouseIsOver = False
		#self.menu = _ThumbnailMenu(self)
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
		self._nag('')
		self.menu = _ThumbnailMenu(self)
		self.menu.exec_(event.globalPos())

##		self.contextMenu = QtGui.QMenu(self)
##		x = qth.makeAction(self.contextMenu, 'sjsjsjs')
##		self.contextMenu.addAction(x)
##		self.setMenu(self.contextMenu)


	def setThumbnail(self, attachment, all_attachments):
		self._nag('')
		#print( i, Path(attached[-1]['thumbnail_path']).exists(),
		#      str(button).split(' ')[-1][:-1], attached[-1]['thumbnail_path'])
		pixmap = QtGui.QPixmap(attachment[-1]['thumbnail_path'])
		self.THUMBNAIL = attachment
		#self.THUMBNAILSSSS = thumbnails
		self.PIXMAP = pixmap
		self.ALL_ATTACHMENTS = all_attachments
		self.resizeThumbnail()
		self.setToolTip(attachment)
		self.setIcon(QtGui.QIcon(self.PIXMAP))
		# Update MediaViewwer if it's torn off. Fix later
##		import qshot.qt.imageviewer as imageviewer
##		if not imageviewer.PARENT_TO_MAIN_WINDOW and self.imageViewer:
##			self.imageViewer.setImage(self.THUMBNAIL[-1]['thumbnail_path'])
##
##	def setIcon(self, pixmap):
##		self._log.debug('')
##		super(ThumbnailButton, self).setIcon(pixmap)
	"""

	def setIcon(self, pixmap):
		self._log.debug('')
		super(ThumbnailButton, self).setIcon(pixmap)
		import qshot.qt.imageviewer as imageviewer
		if not imageviewer.PARENT_TO_MAIN_WINDOW and self.imageViewer:
			self.imageViewer.setImage(self.THUMBNAIL[-1]['thumbnail_path'])

	"""
	def clearThumbnail(self):
		self._nag('')
		self.PIXMAP = None
		self.THUMBNAIL = None
		self.setIcon(QtGui.QIcon())

	@qshot.swallow
	def setToolTip(self, attached):
		self._nag('')
		if isinstance(attached, basestring):
			return super(ThumbnailButton, self).setToolTip(attached)
		import pprint
		import qshot.lib.helpers as h
		import datetime as dt
		try:
			filedate = dt.datetime.strptime(attached[0]['thumbnail_source_date'],
			                                '%Y-%m-%d %H:%M:%S')
			_prettyDate = filedate.strftime('%B %d, %Y - %H:%M')
			age = h.time_ago(filedate)
		except TypeError:
			_prettyDate = attached[0].get('thumbnail_source_date')
			age = ''

		tooltip = ('{thumbnail_origin}<br>'
		           '{_prettyDate} ({age})')\
		    .format(thumbnail_origin = attached[0]['thumbnail_origin'],
		            _prettyDate = _prettyDate,
		            age = age)
		if 'qshot-dev' in __file__:
			tooltip += '<br><pre>%s</pre>' % pprint.pformat(attached[0])

		super(ThumbnailButton, self).setToolTip(tooltip)
		self.setStyleSheet('color:rgb(220,220,220)')


	def resizeThumbnail(self):
		# BUG: When resizing Note panel, only the FIRST picture box is called, so
		# the remaining boxes arent resized. Just skip this for now.
		if not getattr(self, 'PIXMAP', None):
			return

		w, h = self.PIXMAP.width(), self.PIXMAP.height()
		if (w,h) == (0,0):
			print('Image has no size', self.THUMBNAIL[0]['thumbnail_path'])
			return
		aspect = w/h
		frame_width = self.parent().width()
		max_width = frame_width - 20
		scale_factor = float(w) / float(max_width)
		max_height = float(h) / scale_factor
		max_width, max_height = map(int, (max_width, max_height))

		if max_width > 320:
			max_width = 320
		if max_height > 320:
			max_height = 320
		##if max_width < 220:
		##	max_width = 220
		##if max_height < 220:
		##	max_height = 220

		if self.width()!=max_width or self.height()!=max_height:
			self._log.nag2('resizeThumbnail: %i/%i' % (max_width, max_height))
			self.setFixedWidth(max_width)
			self.setFixedHeight(max_height)
			self.setIconSize(QtCore.QSize(max_width, max_height))
			self._dimensions = {
				'thumbnail': (w, h),
				'pixmap': (max_width, max_height),
				'button': (self.width(),self.height()),
				'result': (max_width, max_height)}
		if self.iconSize().width()!=max_width or self.iconSize().height()!=max_height:
			qshot.RAISE_HELL('iconSize')

	##	print( max_height, max_height, self.THUMBNAIL[-1]['thumbnail_path'])
	def enterEvent(self, event):
		self._nag2('')
		self.mouseIsOver = True
		return super(ThumbnailButton, self).enterEvent(event)

	def leaveEvent(self, event):
		self._nag2('')
		self.mouseIsOver = False
		return super(ThumbnailButton, self).enterEvent(event)

	def mouseMoveEvent(self, event):
		self._nag2('')
		super(ThumbnailButton, self).mouseMoveEvent(event)

	def mousePressEvent(self, event):
		"""Launch the Scribble window if mouse press is in upper right corner"""
		pos = event.pos()
		x, y = pos.x(), pos.y()
		rect = self.rect()
		w,y = rect.width(), rect.y()
		x,y,w,h = pos.x(),pos.y(), rect.width(), rect.height()
		##print('x/w: %i/%i - w-x: %i' % (x,w, (w-x)))

		if x >= w-20 and y <= 25:
			self._log.debug('show_scribble_window')
			self.show_scribble_window()

		elif DELETE_ATTACHMENT_BUTTON\
		     and x >= w-45 and x < w-30  and y <= 25:
			self._log.debug('_deleteAttachment')
			self._deleteAttachment()

		elif REMOVE_ANNOTATION\
		     and x >= w-72 and x < w-50  and y <= 25\
		     and len(self.THUMBNAIL) > 1:
			self._log.debug('_removeAnnotation')
			self._removeAnnotation()
		else:
			self._log.debug('call onClicked')
			self.onClicked(event)

	def _deleteAttachment(self):
		self._log.debug('')
		appi = qshot.core.get_app_from_parent(self);
		reply = appi.gui.show_question2('Are you sure you want to remove this attachment?',
		                                'Delete attachment',
		                                move_to_cursor=True)
		if reply == QtGui.QMessageBox.Yes:
			self.signal_deleteAttachment.emit(self.THUMBNAIL)

	def _removeAnnotation(self):
		self._log.debug('')
		appi = qshot.core.get_app_from_parent(self)
		reply = appi.gui.show_question2('Are you sure you want to remove all annotations?',
		                           'Restore original',
		                           move_to_cursor=True)
		if reply == QtGui.QMessageBox.Yes:
			self.signal_revertAnnotations.emit(self.THUMBNAIL)

	def onClicked(self, event):
		"""Launch the ImageViewer window if mouse press is in upper right corner"""
		if QtGui.QApplication.mouseButtons() == Qt.RightButton:
			return
		self._log.debug('')
		# allAttachments = self.ALL_ATTACHMENTS
		images, startAt = [], 0
		for i, attachment in enumerate(self.ALL_ATTACHMENTS):
			if attachment[-1] == self.THUMBNAIL:
				startAt = i
			images.append(attachment[-1])

		# Not sure about this, but seems we need to modify `images`	to make
		# compatible, since ImageViewer excepts Assetfile data
		for i, img in enumerate(images):
			img = img.copy()
			img['path'] = img['thumbnail_source']
			img['entity_type'] = 'atttachment_hack'
			images[i] = img

		import qshot.entities.assetfile.page.gallery_viewer as viewer
		viewer.load(parent=self, mediaItems=images, startAt=startAt,
		            showGalleryStatusWidgets=False) #  what='Note-ThumbnailButton',

# draw a dark rectangle under attachment iconButtons
##	def removeAnnotationRect(self, event, rect):
##		w,y = rect.width(), rect.y()
##		xrect = QtCore.QRect(w-72, y+2, 16, 16)
##		print( rect)
##		print( xrect)
##		print( self.cursor().pos())
##		print()
##		return xrect, xrect.contains(self.cursor().pos())

	def paintEvent(self, event):
		super(ThumbnailButton, self).paintEvent(event)
		if not self.THUMBNAIL:
			return
		painter = QtGui.QPainter()
		if self.mouseIsOver:
			rect = self.rect()
			w,y = rect.width(), rect.y()
			painter.begin(self)

# draw a dark rectangle under attachment iconButtons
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
		self._log.debug('')
		import qshot.qt.scribble as scribble
		sourcefile = self.THUMBNAIL[-1]['thumbnail_source']#self.THUMBNAIL[-1].get('source', self.THUMBNAIL[-1]['path'])
		self.scribbleWindow = scribble.ScribbleWindow(self, sourcefile, doSaveFile=False)
		self.scribbleWindow.show()
		self.scribbleWindow.signal_saveFile.connect(self.save_annotated_image)

	def save_annotated_image(self):
		self._log.debug('')
		self.scribbleWindow.hide()
		self.signal_saveAnnotations.emit(self.scribbleWindow, self.THUMBNAIL)


class NotePanelHeader(QtGui.QWidget):
	"""Header text - eg 'Notes on shot s001'"""
	_log = register_logger(_LOGNAME+'.EllideLabel')
	def __init__(self, parent):
		super(NotePanelHeader, self).__init__(parent)
		self.setObjectName('NotePanelHeader')

		layout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)

		self.titleLabel = EllideLabel(self)
		self.titleLabel.setText('')
		self.titleLabel.setFixedHeight(33)
		self.titleLabel.setAlignment(Qt.AlignCenter)

		self.setStyleSheet('font-size:14px;font-weight:bold')

		self.tearoffButton = QtGui.QPushButton('')
		self.tearoffButton.setFixedSize(QtCore.QSize(20,20))
		self.tearoffButton.setFlat(True)
		self.tearoffButton.setIcon(qicons.gui.open_in_new_window.QIcon)
		self.tearoffButton.hide() # not working

		layout.addWidget(self.titleLabel)
		layout.addWidget(self.tearoffButton)

	def setText(self, link_type, linked_entity):
		if link_type == 'Task':
			# fottland request 2014-09-18
			name = '_'.join(linked_entity['code'].split('_')[:-1])
			text = ("Notes on %s \n'%s'" % (linked_entity['entity_type'], name))

		elif link_type == 'Note' and linked_entity:
			text = "Notes on {entity_type} \n'{code}'".format(**linked_entity)
		elif not linked_entity:
			text = ''

		elif linked_entity['entity_type'] == 'Cut':
			text = ("Notes on shot \n'%s'" % (linked_entity['shotname']))

		elif linked_entity['entity_type'] == 'Assetfile':
			text = ("Notes on Gallery item \n'%s'" % (linked_entity['name']))

		else:
			text = "Notes on {entity_type} \n'{code}'".format(**linked_entity)
		self.titleLabel.setText(text)
		self._log.nag(text)



class EllideLabel(QtGui.QLabel):
	"""http://stackoverflow.com/a/11764662/378409"""

	def __init__(self, parent=None):
		super(EllideLabel, self).__init__(parent)
		self._text = []

	def setText(self, text):
		self._text = text.split('\n')
		self.repaint()

	def paintEvent( self, event ):
		painter = QtGui.QPainter(self)
		metrics = QtGui.QFontMetrics(self.font())
		lines = []
		for line in self._text:
			lines.append(metrics.elidedText(line, Qt.ElideLeft, self.width()))
		painter.drawText(self.rect(), self.alignment(), '\n'.join(lines))


class CreateNoteDialog(QtGui.QDialog):
	_log = register_logger(_LOGNAME+'.CreateNoteDialog')

	def __init__(self, parent, shot, task):
		super(CreateNoteDialog, self).__init__(parent)
		self._log.nag('')
		import qshot.entities.note.ui.create_note_dialog_ui as ui
		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)
		self.shot = shot
		self.task = task

	def accept(self):
		self._log.debug('')
		if qshot.USERNAME.lower() == 'unit':
			user = None
		else:
			try:
				user = qshot.LoggedInUser.user
			except Exception as err:
				print('USERNAME ERROR:',repr(err))
				user = None
		import qshot.api.note as api_note
		subject, content = self.gui.f_subject.text(), self.gui.f_content.toPlainText()
		if subject or content:
			api_note.create(subject, content, author = user,
		                type = ('comment' if self.gui.button_type_info.isChecked()\
		                        else ('todo' if self.gui.button_type_todo.isChecked()\
		                              else 'sticky')),
				            step = 'shoot',
				            shots = [self.shot],
				            tasks = [self.task],
				            project = self.shot['project'],
				            commit = True)
		super(CreateNoteDialog, self).accept()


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

	def hideHack(self, state):
		if state:
			self.setStyleSheet('QCheckBox::indicator{image: url(:/x.png);}')
			self.setText('')
			self.setFixedWidth(0)
		else:
			self.setStyleSheet('')
			self.setFixedWidth(120)

	def setText(self, text):
		if text.startswith('Show 0'):
			self.hideHack(True)
		else:
			self.hideHack(False)
			super(ClosedNotesCheckBox, self).setText(text)


class CopyPasteMenu(QtGui.QMenu):
	def __init__(self, parent, app, junior=False):
		super(CopyPasteMenu, self).__init__(parent)
		self.NoteApp = qshot.connect_app2018(self, app)
		if junior:
			qth.makeAction(self, 'Paste as New Note',
				           lambda: parent.note_signal.emit('paste_note', {}),
				           icon = ima.icon2('fa.paste'))
		else:
			qth.makeAction(self, 'Copy Note',
				           lambda: parent.note_signal.emit('copy_note', {}),
				           icon = ima.icon2('fa.copy'))
			qth.makeAction(self, 'Paste as New Note',
				           lambda: parent.note_signal.emit('paste_note', {}),
			               enabled = self.NoteApp._i_haz_paste_lol(),
				           icon = ima.icon2('fa.paste'))
			self.addSeparator()
			qth.makeAction(self, 'Paste Image',
				           lambda: parent.note_signal.emit('paste_image_with_warning', {}),
				           icon = ima.icon2('fa.image'))
			self.addSeparator()
			qth.makeAction(self, 'Refresh App',
				           lambda: parent.note_signal.emit('restart_app', {}),
				           icon = ima.icon2('fa.repeat'))


import qshot.qt.tank.playback_label as plb
from qshot.qt.QtGui import QColor
from qshot.configg.gui import look
from qshot.config2.color import ColorConfig2
_COLORS = ColorConfig2.accordion()

class LinkedVersionButton(QtGui.QPushButton):
	playLinkedVersion = QtCore.Signal(object)
	_log = register_logger(_LOGNAME+'.LinkedVersionButton')

	config = {'dayLabelHeight': 30,
		      'emptySucker': 20,
		      'shotBoxHeight': 105,
		      'shotBoxSpacing': 5,
		      'shotBoxWidth': 138,
		      'shotSpacing': 15,
		      'showThumbnails': True,
		      'thumbnailHeight': 72,
	          'offsetTop': 5,
	          'offsetLeft': 7,
	          'titleTop': True}
	_offset = 7
	_height = 105

	def __init__(self, parent):
		super(LinkedVersionButton, self).__init__(parent)
		self._log.nag('')
		self._version = None
		self._hover = False
		self._playIcon = qicons.Icon(qshot.ROOT+r'\qt\tank\playback_label\play_icon.png').QPixmap
		self._playIconInactive = qicons.Icon(qshot.ROOT+r'\qt\tank\playback_label\play_icon_inactive.png').QPixmap

		#self.setFixedWidth(140)
		self.setFixedHeight(self._height)
		self.setStyleSheet('background-color:fuchsia')
		self.setObjectName('LinkedVersionButton')

		boldFont = QtGui.QFont()
		boldFont.setBold(True)
		self._painting = {
		    'rectColor': QColor(*_COLORS['headerColor']),
		    'shotNamePen': QtGui.QPen(QColor('lightBlue')),
		    'shotNameFont': boldFont,
		    'infoPen': QtGui.QPen(QColor(150,150,150)) # QtGui.QPalette.Shadow
		    }
		self._paintOptions = {
		    'title_below_thumbnail': False,
		    'shorten_shotname': True
		}

	def load(self, version):
		self._log.nag('')
		self.show()
		self._version = version
##		self.repaint()

	def clear(self):
		self._log.nag('')
		self.hide()
		self._version = None


##	def playCommand(self):
##		self._log.debug('')
##		import qshot.gui.main_config as main_config
##		import qshot.programs.rv.rv as rv
##		import qshot.reader2 as read2
##
##		self.config_global = main_config.Config(self)
##		self.page_type = 'Shot'
##		read2.add_master_version_to_shot(shotlist, inject=True)
##
##		playback, playlist = rv.get_playlist_from_shotlist(self, shotlist)
##		rv.Rv(playlist).play()


	def paintEvent( self, event ):
		if not self._version:
			return

		painter = QtGui.QPainter()
		painter.begin(self)

		rect = self.rect()
		x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()

		rect = QtCore.QRect(x, y, w, self._height)
		painter.fillRect(rect, self._painting['rectColor'])

		self._paintShotName(painter, x, y, w, h)
		pixmap = self._paintThumbnail(painter, x, y, w, h)
		self._paintVersionInfo(painter, pixmap.width())

		if self._hover:
			thumbnailRect = self._thumbnailRect(pixmap, x, y, w, h)
##			x = w / 2
##			y = y / 2
##			x = (128/2)-(41/2) + self._offset
			x = (thumbnailRect.width() / 2) - 20 + self._offset
			y = thumbnailRect.y() + (thumbnailRect.height()/2) - (self._playIcon.height() / 2)
			painter.setRenderHint(QtGui.QPainter.Antialiasing)
			if QtGui.QApplication.mouseButtons() == Qt.LeftButton:
				painter.drawPixmap(x, y, self._playIcon)
			else:
				painter.drawPixmap(x, y, self._playIconInactive)
		painter.end()

	def _paintThumbnail(self, painter, x, y, w, h):
		thumbnail = self._version['thumbnail']

		if thumbnail and thumbnail['thumbnail_path']:
			img = thumbnail['thumbnail_path']
			if '%' in img:
				img = img % 64
			pixmap = QtGui.QPixmap(img)
			pixmap = pixmap.scaled(pixmap.width()*2, pixmap.height()*2)\
		                    .scaled(120, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation)

			thumbNailRect = self._thumbnailRect(pixmap, x, y, w, h)
			painter.drawPixmap(thumbNailRect.x(), thumbNailRect.y(), pixmap)
			return pixmap

	def _paintShotName(self, painter, x, y, w, h):
		painter.save()
		painter.setPen(self._painting['shotNamePen'])
		painter.setFont(self._painting['shotNameFont'])

		text = self._version['code']

		# Ellide text from left, since usually that will be the shot name
		rect = self._shotNameRect(x, y, w, h)
		vis = self.visibleRegion().rects()[0]
		metrics = QtGui.QFontMetrics(self._painting['shotNameFont'])
		title =  (self._version['code'] + ' (%s)'
		          %  ('Gallery' if self._version['entity_type']=='Assetfile'
		              else self._version['entity_type']))
		elided  = metrics.elidedText(title, Qt.ElideLeft, vis.width())

		painter.drawText(rect,  Qt.AlignLeft | Qt.AlignTop, elided)

		rect.setY(rect.y()+20)
		painter.drawText(rect,  Qt.AlignLeft | Qt.AlignTop, str(self))

		painter.restore()

	def _paintVersionInfo(self, painter, thumbnailWidth, ):
		painter.setPen(self._painting['infoPen'])
		x,y,w,ht = self._versionInfoRectNumbers(thumbnailWidth)
		if self._version['entity_type']=='Version':
			prefix = 'Rendered '
			date = self._version['newest']
		else:
			prefix = 'Modified '
			date = self._version['file_modified']

		painter.drawText(x, y, w, ht,
				         Qt.AlignLeft | Qt.AlignTop,
		                 prefix+self._prettyDate(date))

		painter.drawText(x, y+18, w, ht,
				         Qt.AlignLeft | Qt.AlignTop,
				         '(%s)' % h.time_ago(date))

		if self._version['length']:
			frames = ('1 frame' if self._version['length'] ==1 \
		          else '%i frames' % self._version['length'])
			painter.drawText(x, y+36, w, ht,
		                     Qt.AlignLeft | Qt.AlignTop,
		                     frames)

	def _shotNameRect(self, x, y, w, h):
		cnf = self.config
		if cnf['titleTop']:
			y += 4
		else:
			if cnf['showThumbnails']:
				y += cnf['thumbnailHeight'] + cnf['shotBoxSpacing'] * 2
			else:
				y += cnf['shotBoxSpacing']
		return QtCore.QRect(x + cnf['offsetLeft'],
		                    y + cnf['offsetTop'], w,  16)

	def _thumbnailRect(self, pixmap, x, y, w, h):
		cnf = self.config
		pixw, pixh = pixmap.width(), pixmap.height()
		if cnf['titleTop']:
			return QtCore.QRect(x + cnf['offsetLeft'],
			                    y + cnf['offsetTop'] + 25,
				                pixw, pixh)
		else:
			return QtCore.QRect(x + self._offset,
				                y + self._offset,
				                pixw, pixh)

	def _versionInfoRectNumbers(self, thumbnailWidth):
		cnf = self.config
		if cnf['titleTop']:
			return (thumbnailWidth + cnf['offsetLeft'] + 10, cnf['offsetTop'] + 25, 200, 20)
		else:
			return (thumbnailWidth + cnf['offsetLeft'] + 10, cnf['offsetTop'], 200, 20)


	def _prettyDate(self, date):
		# This code is repeated in so many places
		ddate = date.date()
		datestring = date.strftime('%Y-%m-%d')
		timestr = date.strftime('%H.%M.%S')
		today = dt.datetime.now().date()

		time_ago = ''
		if ddate == today:
			datestring = 'Today, '+timestr
		elif ddate == today - dt.timedelta(1):
			datestring = 'Yesterday, '+timestr
		elif self.is_this_week(date):
			datestring = date.strftime('%A %d,') + timestr
		elif self._isLastWeek(date):
			datestring = date.strftime('%A %d')
		else:
			datestring = date.strftime('%B %d, %Y')
			datestring = datestring.replace(', 2017','')
		return datestring

	def is_this_week(self, day):
		return day.isocalendar()[1] == dt.date.today().isocalendar()[1]

	def _isLastWeek(self, day):
		return day.isocalendar()[1] == dt.date.today().isocalendar()[1]-1


	# Shotgun Tank:
	def enterEvent(self, event):
		"""
		Fires when the mouse enters the widget space
		"""
		QtGui.QPushButton.enterEvent(self, event)
		#if self._playable:
		self._hover = True
		self.repaint()

	def leaveEvent(self, event):
		"""
		Fires when the mouse leaves the widget space
		"""
		QtGui.QPushButton.leaveEvent(self, event)
		#if self._playable:
		self._hover = False
		self.repaint()

	def mousePressEvent(self, event):
		"""
		Fires when the mouse is pressed
		"""
		QtGui.QPushButton.mousePressEvent(self, event)
		#if self._playable and self._hover:
		self.playLinkedVersion.emit(self)


class LinkedAssetfileButton(LinkedVersionButton):
	_height = 155

	def _paintVersionInfo(self, painter, thumbnailWidth, ):
		painter.setPen(self._painting['infoPen'])
		x,y,w,ht = self._versionInfoRectNumbers(thumbnailWidth)

		painter.drawText(x, y, w, ht,
				         Qt.AlignLeft | Qt.AlignTop,
		                 self._prettyDate(self._version['file_modified']))

		painter.drawText(x, y+18, w, ht,
				         Qt.AlignLeft | Qt.AlignTop,
				         '(added by %s, %s)' % (self._version['created_by_str'],
		                                        self._prettyDate(self._version['created_at'])))

##		frames = ('1 frame' if self._version['length'] ==1 \
##		          else '%i frames' % self._version['length'])
##		painter.drawText(x, y+36, w, ht,
##				         Qt.AlignLeft | Qt.AlignTop,
##				         frames)


from qshot.gui.widgets import EntityCombo
class NoteStepCombo(EntityCombo):
	def populate(self, context):
		"""
		Populate the StepCombo (the one in the CreateNote form, not EditNote) with
		the steps for current entity. Entity steps are project dependent, so the
		combo will show different steps depending on entity type and project.
		"""
		ctx = context
		if not ctx.entity:
			self.clear()
			self._log.nag("No entity - clear steps")
			return
		link_type = ctx.get_link_type()

		steps = config_tasks.get_steps3(ctx.get_link_type(), ctx.projectname)
		stepcodes = [x['code'] for x in steps]
		#self._log.important('fillStepCombo: %s' % ','.join([x.code for x in steps]))

		self.add_items(steps, display_key='name', first_empty=True)

		if ctx.entity_type in ('Assetfile', 'Version', 'Task'):
			step = ctx.entity['step']
			if not step and ctx.entity_type=='Assetfile':
				# Backw compatibility - not all Assetfiles have step set,
				# but they may have a type matching available steps
				if ctx.entity['type'].lower() in stepcodes:
					self._log.nag("Set Assetfile step from type: '%s'/%s" % (step, stepcodes))
					step = ctx.entity['type'].lower()
			if step:
				self.set_value(step)
		else:
			# FixMe: Set step to previous value
			step = ''
		self._log.debug("Populate steps: '%s'/%s" % (step, stepcodes))

# ******************************************************************************

def __QtWidgets(): pass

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

##	def resizeEvent(self, event):
##		gui = self.parent().parent().gui
##		gui.f_created_at.setVisible(self.width()>225)
##		gui.f_author.setToolTip('%s/%s' % (self.width(), gui.f_author.width()))
##		return super(_NoteScrollArea, self).resizeEvent(event)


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


def show_popup_message(parent, what, lines, timeout=4000):
	popupParent = parent
	popup = parent.NoteApp.gui.showPopupThing('Step not set', parent=popupParent,
	                                      point=False, closable=True)

	subjectLine = parent.DADDY.newNoteBox.f_subject
	posSubjectLineGlobal = subjectLine.mapToGlobal(subjectLine.pos())
	#print('subjectLine global',posSubjectLineGlobal)

	posSubjectLineLocal = popupParent.mapFromGlobal(posSubjectLineGlobal)
	#print('subjectLine mapped to popupParent',posSubjectLineLocal)

	pos_x = posSubjectLineLocal.x() + subjectLine.width() -10 - popup.width()
	#print('pos_x', pos_x)
	pos = QtCore.QPoint(pos_x, posSubjectLineLocal.y()+15)
	#print('pos', pos)

	popup.updatePosition(point=pos)
	return popup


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


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = create_note_dialog()
	widget.show()
	qapp.exec_()

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = QtGui.QWidget()
	lay = QtGui.QVBoxLayout(widget)
	text = AutoSizeTextEdit(None)

	butt = QtGui.QPushButton('ButtonMenu')
	menu = ButtonMenu(None, 'status', butt, 'Shot', 'knutsen')
	butt.setMenu(menu)

	frame = DroppableFrame(None)

	lay.addWidget(text)
	lay.addWidget(butt)
	lay.addWidget(frame)

	widget.show()
	qapp.exec_()
