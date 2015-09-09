"""
http://rowinggolfer.blogspot.no/2010/08/qtextedit-with-autocompletion-using.html
"""
from qshot.qt import Qg, Qc, Qt, QtGui, QtCore
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.icons2 as qicons

STARTTEXT = ('This TextEdit provides autocompletions for words that have ' +
'more than MINIMUM_LENGTH characters.\nYou can trigger autocompletion using %s\n\n'''% (
Qg.QKeySequence("Ctrl+E").toString(Qg.QKeySequence.NativeText)))

STARTTEXT = ''
MINIMUM_LENGTH = 2
HIGHLIGHT_COLOR = 119, 148, 174
SET_STYLESHEET = False
RELOAD = CONFIG.debug['reload_details_scratch']


from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

##class CheckBox(object):
##	valueChanged = Qc.pyqtSignal(object, unicode)
##
##	def __init__(self, parent):
##		super(CheckBox, self).__init__(parent)
##		self._defaultValue = None
##
##	def setChecked(self, value):
##		super(CheckBox, self).setChecked(value)
##		self._defaultValue = value
##
##	def clicked(self, value):
##		self._defaultValue = value
##
##	def afterSave(self, value):
##		self._defaultValue = value




class LineEdit(Qg.QLineEdit):
	valueChanged = Qc.pyqtSignal(object, unicode)
	looseFocus = Qc.pyqtSignal(object, unicode)
	__debug = register_logger(_LOGNAME+'.LineEdit').debug
	__debug2 = lambda *x: x

	def __init__(self, parent):
		super(LineEdit, self).__init__(parent)
		self.__debug2('init')
		self._defaultValue = None
		if SET_STYLESHEET:
			self.setStyleSheet('border: 1px solid rgb(%i, %i, %i)' % (99,99,99))

	def setText(self, *x):
		raise Exception('dont call setText, use setValue')

	def setValue(self, text, blockSignals=True):
		self.__debug2('setValue')
		self.blockSignals(blockSignals)
		super(LineEdit, self).setText(text)
		self._defaultValue = text
		self.blockSignals(False)
		#if not text:
		self.setDirty(False)

	def focusOutEvent(self, event):
		self.__debug2('')
		super(LineEdit, self).focusOutEvent(event)
		print 'focusOutEvent', self.objectName()
		self.looseFocus.emit(self, self.text())

	def setDirty(self, state):
		self.__debug2('')
		if state and SET_STYLESHEET:
			self.setStyleSheet('border: 1px solid rgb(%i, %i, %i)' % HIGHLIGHT_COLOR)
		elif SET_STYLESHEET:
			self.setStyleSheet('border: 2px solid transparent')
		self.dirty = state
		if not self._defaultValue and SET_STYLESHEET:
			self.setStyleSheet('border: 1px solid rgb(%i, %i, %i)' % (99,99,99))

	def afterSave(self, value):
		self.__debug2('')
		self._defaultValue = value
		self.setDirty(False)

	def _onTextChanged(self, *x):
		self.__debug(self.toPlainText())
		self.valueChanged.emit(self, self.toPlainText())
		self.setDirty(True)

	def keyPressEvent(self, event):
		self.__debug2('')
		if event.key() in (Qt.Key_Return, Qt.Key_Enter):
			self.looseFocus.emit(self, self.text())
			self.setDirty(False)
		else:
			super(LineEdit, self).keyPressEvent(event)


class ComboBox(Qg.QComboBox):
	"""ComboBo that emits the same signal - ``valueChanged`` - when the
	selection is changed (``currentIndexChanged``) AND when it is edited
	manually (``lineEdit().editingFinished``)."""
	# todo: emit data; in case we need custom stuff, not just string value
	valueChanged = Qc.pyqtSignal(object, unicode)

	__debug = register_logger(_LOGNAME+'.ComboBox').debug
	__debug2 = lambda *x: x

	def __init__(self, parent=None,
	             updateListWithEdit=True,
	             firstEmpty=False,
	             displayKey='name',
	             valueKey='code'):
		super(ComboBox, self).__init__(parent)
		self.__debug2('init')
		self.setLineEdit(Qg.QLineEdit(self))
		#self.setLineEdit( Clearable
		self.lineEdit().editingFinished.connect(self.onEditingFinished)
		#self.lineEdit().textChanged.connect(self.onTextChanged)
		self.currentIndexChanged[str].connect(self.onIndexChanged)
		self._updateListWithEdit = updateListWithEdit
		self._firstEmpty = firstEmpty
		self._displayKey = displayKey
		self._valueKey = valueKey
		self._data = None


	def onIndexChanged(self, value):
		text = self.lineEdit().text()
		self.__debug(text)
		#self.setStyleSheet('')
		self.valueChanged.emit(self, text)

##	def onTextChanged(self, *x):
##		print 'onTextChanged',x
##		self.setStyleSheet('color:orange')

	def onEditingFinished(self, *x):
		# this is ugly since it's fired when looses focus; should detect enter/return KeyEvents
		text = self.lineEdit().text()
		self.__debug(text)
		#print 'onEditingFinished',self.objectName(), text

		# this is auto inserted
		#print self.getItems()
		if self.lineEdit().text() not in self.getItems():
			self.valueChanged.emit(self, self.lineEdit().text())
##			# dont think this is ever called
##			if self._updateListWithEdit and :
##				self.addItem(text)
		#self.valueChanged.emit(self, self.lineEdit().text())

	def getItems(self):
		self.__debug2('')
		m = self.model()
		return [m.data(m.index(i, 0), 0) for i in range(m.rowCount())]

	def addItem(self, *x):
		self.__debug2(repr(x[0]))
		super(ComboBox, self).addItem(*x)

	def getValue(self):
		text = self.lineEdit().text()
		self.__debug2(text)
		return self.lineEdit().text()

	def getCondition(self, key='sm_mattepaint'):
		# todo: use contains if this is partial value; is if its same as original values
		value = self.getValue()
		self.__debug2(repr(value))
		return ([key, 'contains', value])

	def fill(self, data, displayKey=None, firstEmpty=None):
		self.__debug2('')
		self._data = data
		displayKey = displayKey or self._displayKey
		firstEmpty = firstEmpty or self._firstEmpty

		self.blockSignals(True)
		self.clear()
		if firstEmpty:
			self.addItem('')

		for entry in data:
			if isinstance(entry, basestring):
				self.addItem(entry)
			elif 'icon' in entry:
				icon = qicons.Icon(entry['icon']).getQIcon()
				self.addItem(icon, entry[displayKey])
			else:
				self.addItem(entry[displayKey])
		self.blockSignals(False)

##if __name__=='__main__':
##	app = Qg.QApplication([])
##	widget = ComboBox()
##	widget.fill([
##	    {'code': 'a', 'name': 'A'},
##	    {'code': 'b', 'name': 'B'},
##	    {'code': 'c', 'name': 'C'}])
##	widget.show()
##	widget2 = ComboBox()
##	widget2.fill([
##	    {'code': 'a', 'name': 'A'},
##	    {'code': 'b', 'name': 'B'},
##	    {'code': 'c', 'name': 'C'}])
##	app.exec_()


class DictionaryCompleter(Qg.QCompleter):
	def __init__(self, words, parent):
##        words = []
##        try:
##            f = open(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_2\qshot\top10000en.txt","r")
##            for word in f:
##                words.append(word.strip())
##            f.close()
##        except IOError:
##            print "dictionary not in anticipated location"
		Qg.QCompleter.__init__(self, words, parent)
		self.setCaseSensitivity(Qt.CaseInsensitive)

class CompletionTextEdit(Qg.QTextEdit):
	valueChanged = Qc.pyqtSignal(object, unicode)
	looseFocus = Qc.pyqtSignal(object, unicode)
	focusPrevious = Qc.pyqtSignal()
	focusNext = Qc.pyqtSignal()
	__debug = register_logger(_LOGNAME+'.CompletionTextEdit').debug
	__debug2 = lambda *x: x

	def __init__(self, parent=None, highlightDirty=True):
		super(CompletionTextEdit, self).__init__(parent)
		self.__debug2('init')
		#self.setCompleter(DictionaryCompleter())
		#self.moveCursor(Qg.QTextCursor.End)
		self.completer = None
		self._defaultValue = ''
		self._highlightDirty = highlightDirty
		self.minimumCompletionLength = MINIMUM_LENGTH
		self.textChanged.connect(self._onTextChanged)

	def focusOutEvent(self, event):
		super(CompletionTextEdit, self).focusOutEvent(event)
		self.__debug2('')
		#print 'focusOutEvent', self.objectName()
		self.looseFocus.emit(self, self.toPlainText())

	def setDirty(self, state=None):
		self.__debug2('')
		#print 'setDirty', state, 'default: %s, current: %s' % (self._defaultValue, self.toPlainText())
		if state is None:
			currentText = self.toPlainText()
			if currentText in (None, '') and self._defaultValue in (None, ''):
				state = False
			else:
				state = currentText != self._defaultValue
		if state and self._highlightDirty and SET_STYLESHEET:
			self.setStyleSheet('border: 2px solid rgb(%i, %i, %i)' % HIGHLIGHT_COLOR)
		elif SET_STYLESHEET:
			self.setStyleSheet('')
		self.dirty = state

	def hasChanged(self):
		self.__debug2('')
		# this is already covered by setDirty, but somehow it didnt work in QTake comment field
		if self.getValue() in ('',None) and self._defaultValue in ('',None):
			return False
		return self.getValue() != self._defaultValue

	def afterSave(self, value):
		self.__debug2('')
		self._defaultValue = value
		self.setDirty(False)

	def _onTextChanged(self, *x):
		text = self.toPlainText()
		self.__debug(text)
		self.valueChanged.emit(self, text)
		self.setDirty()

	def setText(self, *x):
		raise Exception('dont call setText, use setValue')

	def setPlainText(self, *x):
		raise Exception('dont call setPlainText, use setValue')

	def setValue(self, text, blockSignals=True):
		self.__debug2('')
		self._defaultValue = text
		self.blockSignals(blockSignals)
		super(CompletionTextEdit, self).setText(text)
		self.blockSignals(False)

	def getValue(self):
		text = self.toPlainText()
		self.__debug2(text)
		return self.toPlainText()

	def setCompleter(self, completer):
		self.__debug2('')
		# https://github.com/git-cola/git-cola/blob/master/cola/widgets/completion.py
		if self.completer:
			self.completer.deleteLater()
			#self.disconnect(self.completer.activated, self.insertCompletion)
			#self.disconnect(self.completer, 0, self, 0)

		completer.setWidget(self)
		completer.setCompletionMode(Qg.QCompleter.PopupCompletion)
		completer.setCaseSensitivity(Qc.Qt.CaseInsensitive)
		self.completer = completer
		self.completer.activated.connect(self.insertCompletion)

	def insertCompletion(self, completion):
		#print 'insertCompletion', completion
		self.__debug(completion)
		tc = self.textCursor()
		extra = (len(completion) - len(self.completer.completionPrefix()))
		tc.movePosition(Qg.QTextCursor.Left)
		tc.movePosition(Qg.QTextCursor.EndOfWord)
##		for i in (1,2,3,4,5,6,7):
##			tc.movePosition(Qg.QTextCursor.StartOfWord)
##			tc.deleteChar()
		tc.insertText(completion[len(self.completer.completionPrefix()):])#.right(extra)
		self.setTextCursor(tc)

	def textUnderCursor(self):
		tc = self.textCursor()
		tc.select(Qg.QTextCursor.WordUnderCursor)
		text = tc.selectedText()
		self.__debug(text)
		return text

	def focusInEvent(self, event):
		self.__debug2('')
		if self.completer:
			self.completer.setWidget(self);
		Qg.QTextEdit.focusInEvent(self, event)

	def keyPressEvent(self, event):
		self.__debug2('')
		if event.modifiers() == Qt.ControlModifier\
		   and event.key() in (Qt.Key_Return,Qt.Key_Enter):
			self.looseFocus.emit(self, self.toPlainText())
			return

##		if self.toPlainText() == self._defaultValue:
##			self.setDirty(False)

		if self.completer is None:
			return super(CompletionTextEdit, self).keyPressEvent(event)

		completionKeyPressed = False
##		print ('keyPressEvent',
##		       ' tab:', event.key() == Qc.Qt.Key_Tab,
##		       ' popup:', self.completer.popup().isVisible())

		if self.completer is not None and self.completer.popup().isVisible():
			if event.key() in (
		        Qc.Qt.Key_Enter,
		        Qc.Qt.Key_Return,
		        Qc.Qt.Key_Escape,
		        Qc.Qt.Key_Tab,
		        Qc.Qt.Key_Backtab):
				event.ignore()
				return

		if event.key() == Qc.Qt.Key_Tab:
			self.focusNext.emit()
			return
		elif event.key() == Qc.Qt.Key_Backtab:
			self.focusPrevious.emit()
			return

		## has ctrl-E been pressed??
		isShortcut = (event.modifiers() == Qc.Qt.ControlModifier and
	                  event.key() == Qc.Qt.Key_E)
		if (not self.completer or not isShortcut):
			Qg.QTextEdit.keyPressEvent(self, event)

		## ctrl or shift key on it's own??
		ctrlOrShift = event.modifiers() in (Qc.Qt.ControlModifier ,
	                                        Qc.Qt.ShiftModifier)
		if ctrlOrShift and not event.text():
			# ctrl or shift key on it's own
			return

		eow = Qc.QString("~!@#$%^&*()_+{}|:\"<>?,./;'[]\\-=") #end of word

		hasModifier = ((event.modifiers() != Qc.Qt.NoModifier) and
	                   not ctrlOrShift)

		completionPrefix = self.textUnderCursor()

##        if (not isShortcut and (hasModifier or event.text().isEmpty() or
##                                completionPrefix.length() < MINIMUM_LENGTH or
##                                eow.contains(event.text().right(1)))):
		if not isShortcut \
	       and (hasModifier \
	            or not event.text() \
	            or len(completionPrefix) < self.minimumCompletionLength \
	            or event.text()[-1] in eow):
			self.completer.popup().hide()
			return

		if (completionPrefix != self.completer.completionPrefix()):
			self.completer.setCompletionPrefix(completionPrefix)
			popup = self.completer.popup()
			popup.setCurrentIndex(
		        self.completer.completionModel().index(0,0))

		cr = self.cursorRect()
		cr.setWidth(self.completer.popup().sizeHintForColumn(0)
	                + self.completer.popup().verticalScrollBar().sizeHint().width())
		self.completer.complete(cr) ## popup it up!


		##import qshot.qt.projexui.xmultitagedit as _tagedit
		##class TagWidget(_tagedit.XMultiTagEdit):
		##	"""Used by Shot form"""
		##	valueChanged = Qc.pyqtSignal(object, unicode)
		##
		##	def __init__(self, parent=None):
		##		super(TagWidget, self).__init__(parent)
		##		self._defaultValue = None
		##
		##		self.tagCreated.connect(self._emitValueChanged)
		##		self.tagRemoved.connect(self._emitValueChanged)
		##
		##	def setValue(self, value, blockSignals=True):
		##		self._defaultValue = value
		##		self.clear()
		##		if not value:
		##			return
		##		if isinstance(value, basestring):
		##			value = value.split(CONFIG.tag_separator)
		##		self.setTags(value)
		##
		##	def _emitValueChanged(self, *x):
		##		self.valueChanged.emit(self, CONFIG.tag_separator.join(self.tags()))

import qshot.gui.tagEditor
class TagWidget(qshot.gui.tagEditor.Editor):
	pass
##	"""Used by Qgrid"""
##	def setValue(self, text, blockSignals=True):
##		self.blockSignals(blockSignals)
##		self._defaultValue = text
####		import qshot.gui.pages.details_scratch as scratch
####		reload(scratch)
####		text = scratch.tagsstr_setValue(self, text, blockSignals)
##		super(CompletionTextEdit, self).setText(text)
##		self.blockSignals(False)
##
##	def _onTextChanged(self, *x):
##		text = self.toPlainText()
##		if ',' in self.toPlainText():
##			Qg.QMessageBox.warning(self, 'Error',
##			                          'Commas not allowed', Qg.QMessageBox.Ok)
##		super(TagTextEdit, self)._onTextChanged(*x)
##
##	def focusOutEvent(self, event):
##		super(TagTextEdit, self).focusOutEvent(event)
##		print 'focusOutEvent', self.objectName()
##		tags = self.tags()
##		self.looseFocus.emit(self, ','.join(tags))
##
####			#self.blockSignals(True)
####			text = text.replace(',',' ').replace('  ',' ')
####			self.setValue(text)
####		text = text.replace('  ',' ')
####		self.valueChanged.emit(self, text)
####		self.setDirty()
##
####	def textChanged(self, *x):
####		print 'textChanged', x
####		super(TagTe xtEdit, self).textChanged(*x)
####	def textEdited(self, *x):
####		print 'textEdited', x
####		super(TagTe xtEdit, self).textEdited(*x)
##
##
##
class AssetTextWidget(QtGui.QWidget):
	focusPrevious = QtCore.Signal()
	focusNext = QtCore.Signal()
	def setTabChangesFocus(self, *x):
		pass
	def setAcceptRichText(self, *x):
		pass
	def setHtml(self, *x):
		pass


class DragDataBitch(Qg.QPushButton):
	def __init__(self, parent, DADDY_PANEL):
		super(DragDataBitch, self).__init__(parent)
		self.DADDY_PANEL = DADDY_PANEL
		self.setText('Drag Shit')
		self.setStyleSheet("""QPushButton {
	padding: 7px;
	font-weight: bold;
    background: #4479BA;
    color:  white;
    border: solid 1px #20538D;
    border-radius: 4px;
 }
QPushButton::hover {
    background: orange;
	color: black;
 }""")


	def mouseMoveEvent(self, e):
		if e.buttons() != Qc.Qt.LeftButton:
			return
		mimeData = Qc.QMimeData()
		mimeData.setText('Drag to the button, you butthole')
		ent = self.DADDY_PANEL.current_entity
		mimeData.setData('entity', str(ent['id']))
		pixmap = Qg.QPixmap.grabWidget(self)
		painter = Qg.QPainter(pixmap)
		painter.setCompositionMode(painter.CompositionMode_DestinationIn)
		painter.fillRect(pixmap.rect(), Qg.QColor(0, 0, 0, 127))
		painter.end()

		drag = Qg.QDrag(self)
		drag.setMimeData(mimeData)
		drag.setPixmap(pixmap)
		drag.setHotSpot(e.pos())
		if drag.exec_(Qc.Qt.CopyAction | Qc.Qt.MoveAction) == Qc.Qt.MoveAction:
			pass


class DroppableButt(Qg.QPushButton):
	receivedDrop = Qc.pyqtSignal(str)


	def __init__(self, parent, DADDY_FORM):
		super(DroppableButt, self).__init__(parent)
		self.setAcceptDrops(True)
		self.DADDY_FORM = DADDY_FORM
		self.setText('Drop Shit')
		self.styleSheet = """QPushButton {
		                           padding: 7px;
		                           font-weight: bold;
		                           background: grey;
		                           color:  white;
		                           border: solid 1px #20538D;
		                           border-radius: 4px;
		                        }"""
		self.setStyleSheet(self.styleSheet)

	def dragEnterEvent(slef, e):
		mime = e.mimeData()
		if mime.text()=='Drag to the button, you butthole':
			e.accept()
		slef.setStyleSheet("""QPushButton {
		                           padding: 7px;
		                           font-weight: bold;
		                           background: pink;
		                           color:  black;
		                           border: solid 5px blue;
		                           border-radius: 4px;
		                        }""")
		#self.repaint()
		super(slef.__class__, slef).dragEnterEvent(e)

	def dragLeaveEvent(slef, e):
		e.accept()
		slef.setStyleSheet(slef.styleSheet)
		super(slef.__class__, slef).dragLeaveEvent(e)

	def dropEvent(self, e):
		data = e.mimeData().data('entity')
		data = eval(str(data))
		import qshot.gui.pages.details_scratch as scratch
		if RELOAD: reload(scratch)
		scratch.Form__drag_drop_solan_data(self.DADDY_FORM, data, self.DADDY_FORM.DADDY.current_entity['id'])
		self.setStyleSheet(self.styleSheet)


def setup_shot_completer(widget):
	from qshot.sql.helpers import execute
	class LoaderThread(Qc.QThread):
		found_shit = Qc.pyqtSignal(list)

		def run(self):
			from qshot.sql.helpers import execute
			shots = execute(("SELECT code from Shot WHERE projectname='solan2' AND retired=0"))
			self.found_shit.emit([s['code'] for s in shots])

	def on_found_shit(names):
		completer = DictionaryCompleter(widget, names)
		widget.setCompleter(completer)
		print 'Ready to fuck'

	thread = LoaderThread(widget)
	thread.found_shit.connect(on_found_shit)
	thread.start()



##class LayersToShoot(Qg.QWidget):
##	def load(self, shot_ids):
##		if not isinstance(shot_ids, (list, tuple)):
##			shot_ids = [shot_ids]
##		self.entity_page.current_shots = shot_ids
##
##		fancyfilters = ['shots>Shot.id', 'is', shot_ids]
##		self.GRID.load(fancyfilters, LOAD_ID=shot_ids)
##
##	def build(self, DADDY):
##		layout = Qg.QVBoxLayout(self)
##		self.setContentsMargins(0,0,0,0)
##		layout.setMargin(0)
##		self.DADDY = DADDY
##
##		import qshot.entities.take.page.take_page as take_page
##		import qshot.entities.take.page.take_columns as take_columns
##		take_cols = take_columns.ColumnConfig()
##		hide_all = take_cols.columns_by_name.keys()
##		hide_all.pop(hide_all.index('description'))
##
##		config_page = DADDY.config_page.copy()
##		config_page.update({
##		    'gridConfig': {
##		        'prettyBlue': False,
##		        'alternatingRowColors': False, # bg color is after rowColor  ugly; must fix if using this
##		        'columnWidth_overrideShitbang': {'thumbnail': 30},
##		        'alwaysHideColumns': hide_all,
##		    },
##		    'page_type': 'Take',
##		    'has_details': False,
##		    'name':  'Shot/DetailsPage/LayersToShoot',
##		    'has_notes': False,
##		    'has_sidebar': False,
##		    'has_subtabs': False,
##		    'main_area_tabs_for_fucks_sake': False
##		})
##
##		args = dict(
##	            projectname    = config_page['projectname'],
##		        project        = config_page['project'],
##	            app_id         = config_page['app_id'],
##	            config_global  = config_page['config_global'],
##	            config_page    = config_page
##	            )
##
##		self.entity_page = take_page.Page(self, **args)
##		self.entity_page.PARENT_DETAILS_PAGE = self
##		self.entity_page.build()
##		self.GRID = self.entity_page.GRID
##
####		palette = self.GRID.CONTROLLER.VIEW.palette()
####		brush = Qg.QBrush(Qg.QColor(111,2,222))
####		brush.setStyle(Qt.SolidPattern)
####		palette.setBrush(Qg.QPalette.Active, Qg.QPalette.Base, brush)
####		self.GRID.CONTROLLER.VIEW.setPalette(palette)
##
##		grid_layout = self.GRID.views().setupLayout(self)
##		layout.addWidget(self.entity_page.toolBar.quick_add_take_lineEdit)
##		self.entity_page.toolBar.quick_add_take_lineEdit.setVisible(True)
##		self.entity_page.toolBar.quick_add_take_lineEdit.show()
##		self.entity_page.toolBar.quick_add_take_lineEdit.setPlaceholderText(
##		    'Add Layer to Shoot')
##		self.entity_page.toolBar.hide()
##		layout.addLayout(grid_layout)
##		self.GRID.CONTROLLER.VIEW.header().hide()



import qshot.icons2 as qicons2
from qshot.sql.helpers import execute

class ShotGroupHackParty(object): # ShotGroupController
	"""
	Hacky and deeply coupled manager of both the ShotGroup dialog and callbacks to main Shot Details form.

	``self.form`` is the Shot details panel

	``self.lineEdit`` is the shot_group lineEdit that show the name of shotgroup selected shot belongs to (if any)

	The ShotGroup dialog is opened when user clicks form.gui.button_showShotGroup.
	The form calls ``self.showDialog()``, which then calls ``qshot.qt.omnibar.shot_widget.main()``.
	"""
	__debug = register_logger(_LOGNAME+'.ComboBox').debug
	__debug2 = lambda *x: x

	def __init__(self, form):
		self.__debug2('init')
		self.form = form
		self.gui = form.gui
		self.lineEdit = form.gui.shot_group
		self.button_loadShotGroup = self.gui.button_loadShotGroup
		self.button_showShotGroup = self.gui.button_showShotGroup
		self.dialog = None

	def setText(self, shot):
		"""Set the text in the shotgroup field. Fires an SQL query"""
		# TODO 2015-09-08: Put this in a thread?
		self.__debug('%s - shotgroup_id: %s' % (shot['code'],shot['shotgroup_id']))
		if shot['shotgroup_id']:
			import qshot.api.shotgroup
			name = qshot.api.shotgroup.get_name(shot['shotgroup_id'])
			if name:
				self.lineEdit.setText(name)
##			querystr =  ("SELECT id, code, name FROM Shotgroup "
##			             "WHERE retired=0 and id=%i") % shot['shotgroup_id']
##			self.__debug(querystr)
##			collection = execute(querystr, scoped_session = True)
##			if collection:
##				self.__debug('shotgroup query result: %s' % collection[0]['name'])
##				self.lineEdit.setText(collection[0]['name'])
##				return
		else:
			self.lineEdit.setText('')



	def loadGroupInGrid(self):
		"""Loads members of current group in parent's shot grid"""
		self.__debug('')
		form = self.form
##		if hasattr(form.gui.button_loadShotGroup, 'CLEAR_SEARCH_hackhackhack')\
##		   and form.gui.button_loadShotGroup.CLEAR_SEARCH_hackhackhack:
##
##			form.gui.button_loadShotGroup.setIcon(qicons2.arrow.thin_right_8.getQIcon())
##			form.gui.button_loadShotGroup.CLEAR_SEARCH_hackhackhack = False
##
##			sidebar = form.DADDY.DADDY.sidebar
##			sidebar.custom_search_checkbox.setVisible(False)
##			sidebar.custom_search.setText('')
##			sidebar.custom_search_checkbox.setChecked(False)
##			sidebar.accordion_widget.setEnabled(True)
##			sidebar._emit_filters_changed()

		if 1:
			form.gui.button_loadShotGroup.setIcon(qicons2.actions.clear_small.getQIcon())
##			form.gui.button_loadShotGroup.CLEAR_SEARCH_hackhackhack = True

			current_entity__shotgroup_id = form.DADDY.current_entity['shotgroup_id']
			if current_entity__shotgroup_id:
				sidebar = form.DADDY.DADDY.sidebar
				try:
					sidebar.customSearch.checkBox.setVisible(True)
					sidebar.customSearch.lineEdit.setText('shotgroup_id:%s' % current_entity__shotgroup_id)
					sidebar.customSearch.checkBox.setChecked(True)
					sidebar.accordion_widget.setEnabled(False)
				except:
					# 2.5/3.0 difference
					sidebar.custom_search_checkbox.setVisible(True)
					sidebar.custom_search.setText('shotgroup_id:%s' % current_entity__shotgroup_id)
					sidebar.custom_search_checkbox.setChecked(True)
				sidebar._emit_filters_changed()
			else:
				#form.show_message(['Selected shot dfoes not belong to any groups'])
				form.DADDY.DADDY.widget.signal_command.emit('popupMessage',
					                {'message':  'Current shot does not belong to any ShotGroup',
					                 'timeout': 800,
					                 'underMouse':True})

	def showDialog(self):
		self.__debug('')
		form = self.form
		if self.dialog:
			if self.dialog.isVisible():
				return

		import qshot.qt.omnibar.shot_widget as shotcol
		self.dialog = shotcol.main(form.gui.widget,
		                           projectname = self.form.DADDY.projectname,
		                           CHEAP_UGLY_HACK = form)
	##	if form.DADDY.current_entity['shotgroup_id']:
	##		self.dialog.controller.
	####	                 preSelectCollection = form.DADDY.current_entity['shotgroup_id'],
	####	                 preSelectShot = form.DADDY.current_entity['code'])
	##	#self.dialog.
		self.dialog.signal_shot_added_to_collection.connect(
	        lambda: self._on_shot_added_to_collection())

		self.dialog.signal_shot_removed.connect(
	        lambda: self._on_shot_added_to_collection())

	def _on_shot_added_to_collection(self):
		"""Reload grid and force set *same* entity so that shotgroup shows in form
		and details grid. This is clumsy - should just inject"""
		self.__debug('')
		form = self.form
		form.DADDY.reloadPanels(reloadGrid=True)
##		GRID.reload()
####		entity = [e for e in form.DADDY.GRID.ENTITY_LIST2
####			      if e['id'] == form.DADDY.current_entity['id']]
##		if entity:
##			form.DADDY.set_entity(entity[0], force=True)

def AssetContextMenu(*args, **kwargs):
	# circular import issue 2015-08-13 - Qshot 3.0 only
	import qshot.gui.menus
	class AssetContextMenuClass(qshot.gui.menus.ViewContextMenu):

		def add_items(self):
			self.add_items()
			self.addSeparator()
			super(AssetContextMenu, self).add_items_first()
			super(AssetContextMenu, self).add_items_last()

		def add_items(self):
			code = self.first.columnConfig.code
		##	if code=='sm_puppet':
		##		for x in [x for x in self.pconfig.assets if x['type'].lower()=='char']:
		##			self.makeAction(x['code'], lambda value=x, *args: self.save_multi_shit(value))

			if code=='location':
				#for entry in [x for x in self.pconfig.assets if x['type'].lower()=='set']:
				for entry in self.pconfig.SETS:
					callback = lambda x, value=entry:\
				        self.save_MULTI_SHITBANG('location', value)
					self.makeAction(entry, callback)

		##	elif code in ('sm_prop_anim', 'sm_prop_special'):
		##		for x in [x for x in self.pconfig.assets if x['type'].lower()=='prop']:
		##			self.makeAction(x['code'], self.save_multi_shit)

			if code =='time_of_day':
				for entry in self.pconfig.TIME_OF_DAY:
					callback = lambda x, value=entry: \
				        self.save_MULTI_SHITBANG('time_of_day', value)
					self.makeAction(entry, callback)

			if code =='lut':# 2.37 pushCrop
				LUT = ['Interior', 'Exterior', 'Night']
				for entry in LUT:
					callback = lambda x, value=entry: \
				        self.save_MULTI_SHITBANG('lut', value)
					self.makeAction(entry, callback)

			if code =='sm_breakdown_status':
				for value in qshot.KNUTSEN_FIX_SHOT:
					callback = lambda x, value=value: \
				        self.save_MULTI_SHITBANG('sm_breakdown_status', value)
					self.makeAction(value, callback)

			if code =='sm_mattepaint':
				for entry in self.pconfig.MATTEPAINT:
					callback = lambda x, value=entry: \
				        self.save_MULTI_SHITBANG('sm_mattepaint', value)
					self.makeAction(entry, callback)

			self.addSeparator()
			self.makeAction('Clear', callback = \
		                    lambda *x: self.save_MULTI_SHITBANG(code, None))
			self.addSeparator()

		def add_items_first(self):
			pass
		def add_items_last(self):
			pass

		def save_MULTI_SHITBANG(self, colname, value):
			ids = [x.sourcedata['id'] for x in self.selected]
			self.signal_command.emit('save_multiple', {'colname':colname,
			                                           'ids':ids,
			                                           'value':value})
	return AssetContextMenuClass(*args, **kwargs)



class EditMenu(QtGui.QMenu):
	signal_command = QtCore.pyqtSignal(str)

	def __init__(self, parent):
		super(EditMenu, self).__init__(parent)
		self.setTearOffEnabled(True)

		copyIcon = qicons2.Icon(r"C:\qvisten_pipeline\qshot\qshot\ui\icons_gui\actions\copy.png")
		pasteIcon = qicons2.Icon(r"C:\qvisten_pipeline\qshot\qshot\ui\icons_gui\actions\paste.png")

		qth.makeAction(self, 'Copy Assets',   lambda x: self.command('copy_assets'), copyIcon)
		qth.makeAction(self, 'Paste Assets',  lambda x: self.command('paste_assets'), pasteIcon)
		self.addSeparator()
		qth.makeAction(self, 'Paste Puppets', lambda x: self.command('paste_char'), pasteIcon)
		qth.makeAction(self, 'Paste Set',     lambda x: self.command('paste_set'), pasteIcon)
		qth.makeAction(self, 'Paste Props',   lambda x: self.command('paste_prop'), pasteIcon)
		self.addSeparator()
		qth.makeAction(self, 'Clear Assets',  lambda x: self.command('clear_assets'), qicons.actions.clear_small)

	def command(self, what):
		import qshot.entities.shot.page.shot_actions as shat
		shat.copyPasteAssets(self.parent(), self.parent().GRID.CONTROLLER, what)

##	def command(self, what):
##		import qshot.gui.titsEditor as tits
##		slected = self.parent().GRID.CONTROLLER.selectedData()
##		projectname = self.parent().projectname
##		window = self.parent().topLevelWidget()
##		pasteBuffer = window.pasteBuffer
##		pasteBuffer.setdefault(projectname, {})
##		pasteBuffer[projectname].setdefault('Shot', {})
##		pasteBuffer = pasteBuffer[projectname]['Shot']
##
##		if what == 'copy_assets':
##			assets = []
##			if 'assets' not in slected[0]:
##				QtGui.QMessageBox.information(self, 'Error',
##				                              'No assets have been assigned to selected shot',
##				                              QtGui.QMessageBox.Ok)
##				return
##			for x in slected[0]['assets']:
##				assets.append({'code': x['code'], 'type': x['type'], 'id': x['id']})
##			pasteBuffer['assets'] = assets
##			print window.pasteBuffer
##
##		elif what.startswith('paste'):
##			if what=='paste_assets':
##				paste_assets = dict((x['id'],x)
##					                for x in pasteBuffer.get('assets'))
##			else:
##				typ = what.split('_')[1]
##				paste_assets = dict((x['id'],x)
##					                for x in pasteBuffer.get('assets')
##				                    if x['type'].lower().startswith(typ))
##
##			if not paste_assets:
##				QtGui.QMessageBox.warning(self, 'Error', 'Nothing to paste',
##				                          QtGui.QMessageBox.Ok)
##				return
##
##			for slectedShot in slected:
##				assets_on_shot = [x for x in slectedShot.get('assets', [])
##				                  if x['id'] not in paste_assets]
##				assets_on_shot.extend(paste_assets.values())
##
##				tits.save(window.current_page(),
##				          project_id = slectedShot['project_id'],
##				          shot_id = slectedShot['id'],
##				          assets = assets_on_shot,
##				          auto_create = False,
##				          commit = False,
##				          refreshGui=False)
##
##			from qshot.sql.model import Asset
##			Asset.commit()
##			tits.afterSave(self.parent())
##
##		elif what=='clear_assets':
##			tits.clear(self.parent(), [x['id'] for x in slected])


##		qth.makeAction(self, 'Copy Data',      lambda x: self.command.emit('copy'))
##		qth.makeAction(self, 'Paste Data',     lambda x: self.command.emit('paste'))
##		qth.makeAction(self, 'Clear Form',     lambda x: self.command.emit('clear'))
##		self.addSeparator()
##		qth.makeAction(self, 'Create Shot',    lambda x: self.command.emit('delete'))
##		qth.makeAction(self, 'Duplicate Shot', lambda x: self.command.emit('duplicate'))
##		qth.makeAction(self, 'Delete Shot',    lambda x: self.command.emit('delete'))
##		qth.makeAction(self, 'Split Shot',     lambda x: self.command.emit('delete'))



if __name__ == "__main__":
	app = Qg.QApplication([])
	te = CompletionTextEdit()
	setup_shot_completer(te)
	te.setToolTip('Enter tags, separated by spaces.\n'
	              'Each tag must be a single word without spaces (use underscores).\n'
	              'Any tags that don\'t exist will be added automatically.')
	te.show()
	app.exec_()

