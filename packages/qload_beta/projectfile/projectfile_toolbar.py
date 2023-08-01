##from qshot.entities.shot.page.shot_toolbar import *
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets2 as qtw
from qshot.lib.qdebug import widgets as qdebug_widgets

from qshot import loggers
import qshot.gui.misc
import qshot.gui.widgets.statusCombo
import qshot.gui.toolbar3

if qshot.TYPE_CHECKING:
	from ..application import QloadGuiApp

class ToolBar(QtGui.QToolBar):
	_debug = loggers.getLogger(__name__+'.ToolBar').debug

	def __init__(self, parent, *x, **xx):
		super(ToolBar, self).__init__(parent)

		"""
		from qshot.qt.widgets.lineEdit import ClearableLineEdit
			self.searchLine = ClearableLineEdit(
			self,
			delay = (0.1),
			placeholderText = 'Filter by name',
			maximumWidth = 150,
			textEditedDelayed = lambda text: self.changeGuiValue('filter_text', text),
			parentLayout = self
		)
		self.addWidget(self.searchLine)


		self.searchLine = ClearableLineEdit(self)
		self.searchLine.setDelay(0.1)
		self.searchLine.setPlaceholderText('Filter by name')
		self.searchLine.setMaximumWidth(150)
		self.searchLine.textEditedDelayed.connect(
			lambda text: self.changeGuiValue('filter_text', text))
		self.addWidget(self.searchLine)

		qtw.Label(' ', parentLayout=self)
		"""

		self.hideMissing = qtw.CheckBox(
			'Hide Missing',
			self,
			clicked = lambda state: self.changeGuiValue('hide_missing', state),
			parentLayout = self
		)
		qtw.Label('  ', parentLayout=self)

		self.showPublishedOnly = qtw.CheckBox(
			'Published Only',
			self,
			clicked = lambda state: self.changeGuiValue('published_only', state),
			parentLayout = self
		)

		qtw.Label('  Grouping: ', parentLayout=self)
		self.groupingCombo = qtw.Combo(
			self,
			['Asset', 'Step', 'Asset/Step', ],
			parentLayout=self,
			currentIndexChanged = lambda x: self.changeGuiValue(
				'grouping', self.groupingCombo.currentText()
			)
		)
		qtw.PushButton(
			self, 'reload',
			None,
			flat=True, fixedSize=(20,20),
			parentLayout=self,
			clicked=lambda: self.requestReload()
			)

	def getFilters(self):
		return {
		    'exists': self.hideMissing.isChecked(),
		    'published': self.showPublishedOnly.isChecked()
		}

	def changeGuiValue(self, what, value):
		app = qshot.get_app(self) # type: QloadGuiApp
		app._set_gui_option({what: value})

	def requestReload(self):
		app = qshot.get_app(self) # type: QloadGuiApp
		app.reload()