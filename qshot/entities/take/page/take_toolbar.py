from qshot.qt import Qg, Qc
import qshot.qt.qthelpers as qth
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.entities.shot.page.shot_toolbar as shot_toolbar

class QuickAddWidget(ClearableLineEdit):
	pass

class ToolBar(shot_toolbar.ToolBar):
	page_type = 'Take'


	def add_items_first(self):
		self._addTitleLabel()

		import qshot.gui.widgets as widgets
		import qshot.icons2 as qicons
		self._addDebugLabel()

		butt = widgets.FlatHoverButt(self, 'QTake',
		                             icon=qicons.film.camera_negative.getQIcon(), # camera_red_circle_16
		                             #icon=qicons.film.camera_negative.getQIcon(),
		                             tip = ("Open Qtake. If a take is selected below, "
		                                    "Qtake will open in edit mode \n"
		                                    "with that take loaded. If not, it will open in create mode"))
		butt.clicked.connect(lambda *x: self.signal_command.emit('show_qtake__called_from_takepage', {}))
		self.mainLayout.addWidget(butt)

##		butt = widgets.FlatHoverButt(self,
##		                             icon=qicons.actions.hammer_wrench_20x16.getQIcon())
##		butt.clicked[bool].connect(lambda *x: self.signal_create.emit())
##		self.mainLayout.addWidget(butt)
##		menu = MenuShitBang(self)
##		butt.setMenu(menu)
##		butt.setMaximumWidth(35)
##		butt.setIconSize(Qc.QSize(20,16))

		self._add_open_dir_button()

# knerten hack
##	def add_items_last(self):
##		if self.config_page['projectname'] == 'knerten4':
##			self.KNERTEN_HACK_CUT      = Qg.QRadioButton('Match on Cut')
##			self.KNERTEN_HACK_NAME     = Qg.QRadioButton('Match on Name')
##			self.KNERTEN_HACK_NAME_CUT = Qg.QRadioButton('Match on Name/Cut')
##			self.mainLayout.addWidget(self.KNERTEN_HACK_CUT)
##			self.mainLayout.addWidget(self.KNERTEN_HACK_NAME)
##			self.mainLayout.addWidget(self.KNERTEN_HACK_NAME_CUT)
##			self.KNERTEN_HACK_CUT.setChecked(True)


##	def add_items(self):
##		super(ToolBar, self).add_items()
##
##		self.quick_add_take_lineEdit = QuickAddWidget(self)
##		self.quick_add_take_lineEdit.setPlaceholderText('Quick Add...')
##		self.quick_add_take_lineEdit.pressedEnter.connect(lambda txt: self.quick_add_take(txt))
##		self.mainLayout.addWidget(self.quick_add_take_lineEdit)
##		self.quick_add_take_lineEdit.hide()


##	def quick_add_take(self, text):
##		self.signal_command.emit('quick_create_take', {'text': text})
##		qth.setValue(self.quick_add_take_lineEdit, '', True)

##class MenuShitBang(Qg.QMenu):
##	def __init__(self, parent):
##		super(MenuShitBang, self).__init__(parent)
##		import qshot.icons2 as qicons
##
##		qth.makeAction(self, 'Refresh Take Data')
##		qth.makeAction(self, 'Search for Takes')
##		self.addSeparator()
##		qth.makeAction(self, 'Virtual Conform')
##		self.addSeparator()
##		qth.makeAction(self, 'Request Approval')
##		qth.makeAction(self, 'Publish')