from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.gui.toolbar3 as tb3

class ToolBar(tb3.ToolBar):
	pass

##	def add_items(self):
##		def enable_fastload(slef, state):
##			CONFIG.LOAD_SETTINGS['defer_thumbs'] = True
##			CONFIG.LOAD_SETTINGS['defer_paint'] = [False, 500][state]
##			CONFIG.LOAD_SETTINGS['tasks'] = state
##			print 'enable_fastload', state
##			slef.signal_reload_grid.emit()
##		self.new_load = QtGui.QCheckBox('Enable Fast Load (beta)')
##		self.new_load.setStyleSheet('color:yellow')
##		self.new_load.setChecked(CONFIG.LOAD_SETTINGS['tasks'])
##		self.new_load.clicked[bool].connect(lambda x: enable_fastload(self, x))
##		self.addWidget(self.new_load)
##		super(ToolBar, self).add_items()
##
##	def showEvent(self, event):
##		super(ToolBar, self).showEvent(event)
##		print 'showEvent'
##		self.new_load.blockSignals(True)
##		self.new_load.setChecked(CONFIG.LOAD_SETTINGS['tasks'])
##		self.new_load.blockSignals(False)