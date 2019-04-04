#http://www.qtcentre.org/threads/16364-row-height-with-QTreeView-and-delegates
#
#I'm not sure if there is a better way of doing this, but your
#MyDelegate::sizeHint() will be leaking memory if you do not delete the editor
#after calling its sizeHint(). Usually view takes this responsibility but you
#are not returning the editor to the view

class CheckBoxDelegate(ImageDelegate):

	def paint(self, painter, option, index):
		if 1:
			#cursorLocalPos = self.parent().mapFromGlobal(QtGui.QCursor.pos())
			#cursorLocalPos = QtCore.QPoint(cursorLocalPos.x(),
			#                               cursorLocalPos.y() - self.parent().header().height())
				##visualRect = self.parent().visualRect(index)
			#hovering = cbRect.contains(cursorLocalPos)		##
					#pos = event.pos()
					#visualRect = self.parent().visualRect(index)
					#localPos = cursorLocalPos.x() - self.parent().visualRect(index).x()
					rect = option.rect
					middle = rect.width() / 2
					cbRect = QtCore.QRect(rect.x() + middle - 10, 0, rect.width() - middle + 10, 50)
					if cbRect.contains(cursorLocalPos):
						print 'cbRect', QtGui.QCursor.pos().x(), mouseLocalX
						underCursorTest = True
					print 'localPos cursorLocalPos',cursorLocalPos
					print 'localPos cbRect',cbRect
					print
		#mouseLocalX = self.parent().mapFromGlobal(QtGui.QCursor.pos()).x()
		#print 'mus2', QtGui.QCursor.pos().x(), mouseLocalX

class ComboDelegate:

	def onItemSelected(self, text):
		self._editorShowing = False
		self.parent().DELEGATE_WITH_EDITOR = None
		_show_message(self.parent(), 'onItemSelected: '+ text)
		self.commitData
		self.setModelData(text)

class GridDelegate(QtGui.QStyledItemDelegate):



##	# man, i dont understand this at all. Are we taking delegate colors from here or from config
##	gridColors2016 = {'colors_updated_by_gui': False,
##		              'gridLines': (47, 47, 47),
##		              'groupRowBackground': (33, 33, 33),
##		              'groupRowLine': (72, 100, 178),
##		              'hoverCells': (62, 76, 52),
##		              'light:rowHover': (255, 251, 209),
##		              'light:rowSelected': (218, 234, 254),
##		              'note:rowDark': (218, 234, 254),
##		              'note:rowLight': (255, 251, 209),
##		              'row Dark':  (47, 47, 47),
##		              'row Light': (53, 53, 53),
##		              'rowHover': (36, 50, 87),
##		              'rowSelected': '#394a68',
##		              'rowSelectedBlue': (1, 1, 1),
##		              'text': (220, 220, 220)}

	def _setEditorAlignment(self):

		#if getattr(option, 'version')option.version != 5:
		#	self.eeditor.setAutoFillBackground(True)
		#self.eeditor.editingFinished.connect(self.commitAndCloseEditor) # camelot specific. do we need this?
		return self.eeditor


	def commitAndCloseEditor(self):
		#camelot: editor = self.sender()
		#camelot: assert editor != None
		#camelot: assert isinstance(editor, (QtGui.QWidget,))
		self.__debug('')
		print 'commitAndCloseEditor > commitData', self.eeditor
		self.commitData.emit(self.eeditor)
		# * Closing the editor results in the calculator not working
		# * not closing the editor results in the virtualaddresseditor not
		#   getting closed always
		# jj: jan2014 - EditDelegateMixin raises OR CRASHES on commitAndCloseEditor()
		# if editor is unexpected type
		try:
			print 'closeEditor',self.eeditor, type(self.eeditor)
			self.closeEditor.emit(self.eeditor, QtGui.QAbstractItemDelegate.NoHint)
		except Exception as err:
			print 'EditDelegateMixin ERROR: ', err

class BaseDelegate(GridDelegate):

	def getColors2019(self, painter, option, index, columnConfig,
	                  itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):

		fontColor = COLORS['fontColor']
		DISABLE_FUCKERS
		if columnConfig.code in ('xsheet_created','audio_created')\
		   and cell.value and cell.value > dt.date(2015, 3, 1):
			fontColor = QtGui.QColor(246,255,0) # temp hack 2015-04-30
		elif cell.get('textColor'):
			fontColor = cell['textColor'].qcolor
		elif 'Shot>' in columnConfig.code:
			fontColor = COLORS['textDimmed']
		else:
			fontColor = COLORS['fontColor']

		#DISABLE_FUCKERS:
		if cell._rowSourceData.get('entity_type')=='Note'\
		   and 'new_value' not in cell._rowSourceData: # EventLog
			if cell._rowSourceData['closed']:
				# closed notes textColor hack
				fontColor = QtGui.QColor(133,133,133)
			elif columnConfig['code']=='subject':
				fontColor = QtGui.QColor(240,240,240)

		if isinstance(cell, dict):
			# version_latest error wtf
			return fontColor, QtGui.QBrush(QtGui.QColor('red'))

		# ...

		if cell['backgroundColor']:
			# user specified color
			color = cell['backgroundColor']
			self.__colorWhere = 4

			if (option.state & QtGui.QStyle.State_MouseOver):
				# mouseover; increase saturation and brightness
				color = color.mouseOver
				self.__colorWhere = 5

			elif index.row()%2==0:
				# odd row; increase brightness
				color = color.alternateRow
				self.__colorWhere = 6
			TIMING_COLOR['cell.backgroundColor'][0] += 1
			TIMING_COLOR['cell.backgroundColor'][1] += time.time()-tm1

		if qsconfig.HIGHLIGHT_ACTIVE_CELL:
			tm1 = time.time()
			#view = self.parent()
			#if hasattr(view, 'ACTIVE_ITEM'):
			#	HIHIHIJHIHIHI = self.parent().ACTIVE_ITEM == [index.row(), index.column()]

			#	if HIHIHIJHIHIHI:
			#		if columnConfig.code.startswith('task:'):
			#			backgroundColor = QtGui.QBrush(QtGui.QColor(28, 130, 123))
			#			return fontColor, backgroundColor
			self.__class__.__name__ != 'HtmlBoxDelegate'
			TIMING_COLOR['HIGHLIGHT_ACTIVE_CELL'][1] += time.time()-tm1
			TIMING_COLOR['HIGHLIGHT_ACTIVE_CELL'][0] += 1

		#print backgroundColor.rgb


DELEGATES = {
    'HtmlBoxDelegate': HtmlBoxDelegate,
    'SpinBoxDelegate':  SpinBoxDelegate,
    'ImageDelegate': ImageDelegate,
    'FilmStripDelegate': FilmStripDelegate,
    'HtmlBoxDelegate': HtmlBoxDelegate,
    'CheckBoxDelegate': CheckBoxDelegate,
    'ProgressBarDelegate': ProgressBarDelegate,
    'CompleterDelegate': CompleterDelegate,
    'ComboDelegate': ComboDelegate,
}



"""
ENORMOUS AMOUNT OF DEPRECATED CODE FROM editors.py
"""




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

##class EditorMixin(object):
##
##	def addCompleter(self):
##
##		model = QtGui.QStringListModel()
##		wordList = ['John Doe','Jane Doe','Albert Einstein', 'Alfred E Newman']
##		model.setStringList(wordList)
##
####        layout = QtGui.QVBoxLayout(self)
####        self.line = self#QtGui.QLineEdit(self)
####        layout.addWidget(self.line)
####
####        self.combobox = QComboBox(parent)
####        layout.addWidget(self.combobox)
####        self.combobox.addItems(wordList)
####        self.combobox.setEditable(True)
####
####        self.setLayout(layout)
##
##		complete = CustomQCompleter2(self)
##		complete.setModel(model)
##		complete.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
##		complete.setCompletionMode(QtGui.QCompleter.UnfilteredPopupCompletion)
##		complete.setWrapAround(False)
##
##		self.setCompleter(complete)
##
##
####    def __init__(self):
####        self._value_loading = True
####        self.value_is_none = False
####
####    def set_value(self, value):
####        return value
######        if value == ValueLoading:
######            self._value_loading = True
######            return None
######        else:
######            self._value_loading = False
######            if value is None:
######                self.value_is_none = True
######            else:
######                self.value_is_none = False
######            return value
####
####    def get_value(self):
####        if self._value_loading:
####            return ValueLoading
####        return None
####
####    def set_field_attributes(self, editable = True,
####                             background_color = None,
####                             tooltip = '', **kwargs):
####        #self.set_background_color(background_color)
####        pass
####
####    """
####    Get the 'standard' height for a cell
####    """
####    def get_height(self):
####        height = [QtGui.QLineEdit().sizeHint().height(),
####                  QtGui.QDateEdit().sizeHint().height(),
####                  QtGui.QDateTimeEdit().sizeHint().height(),
####                  QtGui.QSpinBox().sizeHint().height(),
####                  QtGui.QDateEdit().sizeHint().height(),
####                  QtGui.QComboBox().sizeHint().height()]
####
####        finalHeight = max(height)
####
####        return finalHeight
####
######    def set_background_color(self, background_color):
######        set_background_color_palette( self, background_color )

class TextLineEditor(QtGui.QLineEdit):#, AbstractCustomEditor):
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




if 0:
	def getValue(self):
		return self.text()
        value_loading = AbstractCustomEditor.get_value(self)
        if value_loading is not None:
			return value_loading

        value = unicode(self.text())
        if self.value_is_none and not value:
            return None

        return value

    def set_field_attributes(self, editable = True,
                                   background_color = None,
                                   tooltip = None, **kwargs):
        self.set_background_color( background_color )
        self.set_enabled( editable )
        self.setToolTip(unicode(tooltip or ''))

    def set_enabled(self, editable=True):
        value = self.text()
        self.setEnabled(editable)
        self.setText(value)

    def paintEvent(self, event):
        super(TextLineEditor, self).paintEvent(event)

        if self.toolTip():
            draw_tooltip_visualization(self)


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
	def __init__(self, parent):
		assert parent is not None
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