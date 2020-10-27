from qshot.qt import QtGui, QtCore
import qshot.qt.qthelpers as qth
import qshot.qt.widgets as widgets
import qshot.icons2 as qicons2
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.entities.shot.page.shot_toolbar as shot_toolbar
from qshot.qt.widgets.misc import createCommandButton

class QuickAddWidget(ClearableLineEdit):
	pass

class ToolBar(shot_toolbar.ToolBar):
	page_type = 'Take'


##	def _addToolBarItemsFirst(self):
##		self._addTitleLabel()
##
##		import qshot.gui.widgets as widgets
##		import qshot.icons2 as qicons
##
##		##butt = widgets.FlatHoverButt(self, 'QTake',
##		##                             icon=qicons.film.camera_negative.getQIcon(), # camera_red_circle_16
##		##                             #icon=qicons.film.camera_negative.getQIcon(),
##		##                             tip = ("Open Qtake. If a take is selected below, "
##		##                                    "Qtake will open in edit mode \n"
##		##                                    "with that take loaded. If not, it will open in create mode"))
##		##butt.clicked.connect(lambda *x: self.signal_command.emit('show_qtake__called_from_takepage', {}))
##		##self.mainLayout.addWidget(butt)
##
##		createCommandButton(self.mainLayout, 'QSlate',
##							lambda x: self.signal_command.emit('show_qtake2__selected_shot',
##																{'caller': 'take toolbar'}),
##							qicons.film.camera_negative.QIcon,
##							flat=False,
##							e
##							objectName=self.objectName()+'/showQTakeButton')
##		super(ToolBar, self)._addToolBarItemsFirst()
##
##
####		butt = widgets.FlatHoverButt(self,
####		                             icon=qicons.actions.hammer_wrench_20x16.getQIcon())
####		butt.clicked[bool].connect(lambda *x: self.signal_create.emit())
####		self.mainLayout.addWidget(butt)
####		menu = MenuShitBang(self)
####		butt.setMenu(menu)
####		butt.setMaximumWidth(35)
####		butt.setIconSize(QtCore.QSize(20,16))
##
##		self._add_open_dir_button()
##
####	def _addToolBarItems(self):
####
####		self.quick_add_take_lineEdit = QuickAddWidget(self)
####		self.quick_add_take_lineEdit.setPlaceholderText('Quick Add...')
####		self.quick_add_take_lineEdit.pressedEnter.connect(lambda txt: self.quick_add_take(txt))
####		self.mainLayout.addWidget(self.quick_add_take_lineEdit)
####		self.quick_add_take_lineEdit.hide()
##
##
####	def quick_add_take(self, text):
####		self.signal_command.emit('quick_create_take', {'text': text})
####		qth.setValue(self.quick_add_take_lineEdit, '', True)
##
####class MenuShitBang(QtGui.QMenu):
####	def __init__(self, parent):
####		super(MenuShitBang, self).__init__(parent)
####		import qshot.icons2 as qicons2
####
####		qth.makeAction(self, 'Refresh Take Data')
####		qth.makeAction(self, 'Search for Takes')
####		self.addSeparator()
####		qth.makeAction(self, 'Virtual Conform')
####		self.addSeparator()
####		qth.makeAction(self, 'Request Approval')
####		qth.makeAction(self, 'Publish')