"""
Taken from Camelot

Todo: Complete rewrite (none-GPL)
"""

from qshot.qt import QtCore, QtGui, Qt


##def set_background_color_palette(widget, background_color):
##    """
##    Set the palette of a widget to have a cerain background color.
##    :param widget: a QWidget
##    :param background_color: a QColor
##    """
##    #
##    # WARNING : Changing this code requires extensive testing of all editors
##    # in all states on all platforms (Mac, Linux, Win XP, Win Vista, Win 7)
##    #
##    if background_color not in (None, ValueLoading):
##        palette = QtGui.QPalette( widget.palette() )
##        for x in [QtGui.QPalette.Active, QtGui.QPalette.Inactive, QtGui.QPalette.Disabled]:
##            #
##            # backgroundRole : role that is used to render the background, If role is QPalette.NoRole,
##            #                  then the widget inherits its parent's background role
##            # Window : general background color
##            # Base : background color for text entry widgets
##            #
##            for y in [widget.backgroundRole(), QtGui.QPalette.Window, QtGui.QPalette.Base]:
##                palette.setColor(x, y, background_color)
##        widget.setPalette( palette )
##    else:
##        widget.setPalette( QtGui.QApplication.palette() )


class EditorMixin(object):

	def addCompleter(self):

		model = QtGui.QStringListModel()
		wordList = ['John Doe','Jane Doe','Albert Einstein', 'Alfred E Newman']
		model.setStringList(wordList)

##        layout = QtGui.QVBoxLayout(self)
##        self.line = self#QtGui.QLineEdit(self)
##        layout.addWidget(self.line)
##
##        self.combobox = QComboBox(parent)
##        layout.addWidget(self.combobox)
##        self.combobox.addItems(wordList)
##        self.combobox.setEditable(True)
##
##        self.setLayout(layout)

		complete = CustomQCompleter2(self)
		complete.setModel(model)
		complete.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
		complete.setCompletionMode(QtGui.QCompleter.UnfilteredPopupCompletion)
		complete.setWrapAround(False)

		self.setCompleter(complete)


##    def __init__(self):
##        self._value_loading = True
##        self.value_is_none = False
##
##    def set_value(self, value):
##        return value
####        if value == ValueLoading:
####            self._value_loading = True
####            return None
####        else:
####            self._value_loading = False
####            if value is None:
####                self.value_is_none = True
####            else:
####                self.value_is_none = False
####            return value
##
##    def get_value(self):
##        if self._value_loading:
##            return ValueLoading
##        return None
##
##    def set_field_attributes(self, editable = True,
##                             background_color = None,
##                             tooltip = '', **kwargs):
##        #self.set_background_color(background_color)
##        pass
##
##    """
##    Get the 'standard' height for a cell
##    """
##    def get_height(self):
##        height = [QtGui.QLineEdit().sizeHint().height(),
##                  QtGui.QDateEdit().sizeHint().height(),
##                  QtGui.QDateTimeEdit().sizeHint().height(),
##                  QtGui.QSpinBox().sizeHint().height(),
##                  QtGui.QDateEdit().sizeHint().height(),
##                  QtGui.QComboBox().sizeHint().height()]
##
##        finalHeight = max(height)
##
##        return finalHeight
##
####    def set_background_color(self, background_color):
####        set_background_color_palette( self, background_color )


import time
tm = time.time()
from qshot.gui.pages.details_widgets import TagTextEdit, DictionaryCompleter

SHOT_TAGS = []

def refresh_tags():
	import qshot.sql.helpers as sqh
	global SHOT_TAGS
	tm = time.time()
	_tags_query = sqh.execute(("SELECT tagstr FROM Shot "
	                           "WHERE projectname!='solan2' AND retired=0 "
	                           "GROUP BY tagstr"))
	tags = []
	for t in _tags_query:
		if t['tagstr']:
			tags.extend(t['tagstr'].split(' '))
	SHOT_TAGS = sorted(set(tags))
	print 'tag query', round(time.time()-tm, 3)



class TagEditor(TagTextEdit):#, AbstractCustomEditor):
	def __init__(self, parent, item, readOnly=False):
		super(TagEditor, self).__init__(parent, highlightDirty=False)
		self._editing = False
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.minimumCompletionLength = 1
		
		self._fetch_bananas()

	def _fetch_bananas(self):
		# cheap shit hack
		import qshot.api.cache as api_cache
		tags = api_cache.Tags.get(item.sourceData_JUST_ONE()['entity_type'],
		                          item.sourceData_JUST_ONE()['project_id'])

		self.setCompleter(DictionaryCompleter(tags, self))
		

	def _onTextChanged(self, *x):
		super(TagEditor, self)._onTextChanged(*x)
		self._editing = True

	def afterSetModelData(self, index, value):
		item = index.internalPointer() # huh?


class AssetEditor(TagEditor):
	pass


class TextLineEditor(QtGui.QLineEdit):#, AbstractCustomEditor):
	def __init__(self, parent, readOnly=False):
		super(TextLineEditor, self).__init__(parent)
		#print 'TextLineEditor'
		#self.setStyleSheet('background-color:red;color:yellow')
		self._editing = False
		if readOnly:
			self.setReadOnly(True)
		else:
			self.textChanged.connect(self._onTextChanged)


	def _onTextChanged(self, *x):
		self._editing = True

	def setValue(self, value):
		if value is not None and not isinstance(value, basestring):
			value = str(value)
		self.setText(('',value)[value is not None])
		self.selectAll()
		return value

	def getValue(self):
		return self.text()

	def paintEvent(self, event):
		super(TextLineEditor, self).paintEvent(event)
		painter = QtGui.QPainter(self)
		#painter.drawLine(10, 10, 200, 10)
		if self.isReadOnly():
			import qshot.icons2 as qicons2
			pixmap = qicons2.shotgun.na.getQPixmap()
			rect = self.rect()
			iconRect = QtCore.QRect(rect.x()+rect.width()-14, rect.y()+2,
				                    12, 12)
			painter.drawPixmap(iconRect, pixmap)



class PlainTextEditor(QtGui.QPlainTextEdit):#, AbstractCustomEditor):
	def __init__(self, parent, allowLineBreaks, readOnly=False):
		super(PlainTextEditor, self).__init__(parent)
		self._editing = False
		self._allowLineBreaks = allowLineBreaks
		if readOnly:
			self.setReadOnly(True)
		else:
			self.textChanged.connect(self._onTextChanged)
		self.resize(222,222)

	def _onTextChanged(self, *x):
		self._editing = True

	def setValue(self, value):
		if not isinstance(value, basestring):
			value = str(value)
		self.setPlainText(('',value)[value is not None])
		self.selectAll()
		return value

	def getValue(self):
		return self.toPlainText()

	def keyPressEvent(self, event):
		key = event.key()
		if key == Qt.Key_Return and not self._allowLineBreaks:
			print 'lineBreak'
		if key == Qt.Key_Return and not self._allowLineBreaks\
		   or (key == Qt.Key_Return and event.modifiers() == Qt.ControlModifier)\
		   or key  == Qt.Key_Enter:
			self.parent().setFocus()
			return
		super(PlainTextEditor, self).keyPressEvent(event)

	def paintEvent(self, event):
		super(PlainTextEditor, self).paintEvent(event)
		painter = QtGui.QPainter(self.viewport())
		#painter.drawLine(10, 10, 200, 10)
		if self.isReadOnly():
			import qshot.icons2 as qicons2
			pixmap = qicons2.shotgun.na.getQPixmap()
			rect = self.rect()
			iconRect = QtCore.QRect(rect.x()+rect.width()-14, rect.y()+2,
				                    12, 12)
			painter.drawPixmap(iconRect, pixmap)

	def wheelEvent(self, event):
		'''Cancel scrolling when user reaches start or end of widget, to avoid
		scrolling parent grid'''
		verticalScrollBar = self.verticalScrollBar()
		minimum = verticalScrollBar.minimum()
		maximum = verticalScrollBar.maximum()
		value = verticalScrollBar.value()

		if value >= maximum and event.delta()==-120\
		   or value <= minimum and event.delta()==120:
			return

		super(PlainTextEditor, self).wheelEvent(event)



##	def getValue(self):
##		return self.text()
##        value_loading = AbstractCustomEditor.get_value(self)
##        if value_loading is not None:
##            return value_loading
##
##        value = unicode(self.text())
##        if self.value_is_none and not value:
##            return None
##
##        return value

##    def set_field_attributes(self, editable = True,
##                                   background_color = None,
##                                   tooltip = None, **kwargs):
##        self.set_background_color( background_color )
##        self.set_enabled( editable )
##        self.setToolTip(unicode(tooltip or ''))

##    def set_enabled(self, editable=True):
##        value = self.text()
##        self.setEnabled(editable)
##        self.setText(value)

##    def paintEvent(self, event):
##        super(TextLineEditor, self).paintEvent(event)
##
##        if self.toolTip():
##            draw_tooltip_visualization(self)


##from qshot.qt.QtCore import *
##from qshot.qt.QtGui import *
##
##from qshot.qt import QtGui,QtCore
##
##import sys
##
##import signal
##signal.signal(signal.SIGINT, signal.SIG_DFL)
##
##
##class TextLineEditor(TextLineEditorX):

##    def __init__(self, parent, length = 20, field_name = 'text_line', **kwargs):
##        QtGui.QLineEdit.__init__(self, parent)
#        AbstractCustomEditor.__init__(self)

##        self.combobox.setCompleter(complete)
##        self.combobox.setEditText('')
##
##        self.setGeometry(200, 100, 400, 300)


class CustomQCompleter2(QtGui.QCompleter):
	def __init__(self, parent=None):
		super(CustomQCompleter2, self).__init__(parent)
		#self.local_completion_prefix = ""
		#self.source_model = None
		self.popup().setMinimumWidth(150)

	def complete(self, cr):
		self

	def setModel(self, model):
		self.source_model = model
		super(CustomQCompleter2, self).setModel(self.source_model)

	def updateModel(self):
		local_completion_prefix = self.local_completion_prefix
		class InnerProxyModel(QtGui.QSortFilterProxyModel):
			def filterAcceptsRow(self, sourceRow, sourceParent):
				index0 = self.sourceModel().index(sourceRow, 0, sourceParent)
				searchStr = local_completion_prefix.lower()
				modelStr = self.sourceModel().data(index0,Qt.DisplayRole).lower()

				print searchStr,' in ',modelStr, searchStr in modelStr
				return searchStr in modelStr


		proxy_model = InnerProxyModel()
		proxy_model.setSourceModel(self.source_model)

		super(CustomQCompleter2, self).setModel(proxy_model)
		print 'match :',proxy_model.rowCount()


	def splitPath(self, path):
		self.local_completion_prefix = str(path)
		self.updateModel()
		return ""

if __name__ == '__main__':

	app = QtGui.QApplication(sys.argv)
	gui = MyGui()
	gui.show()
	sys.exit(app.exec_())