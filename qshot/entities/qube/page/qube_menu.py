import sys, time
import datetime as dt
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
from qshot import Path
import qshot.entities.user.find as find
import qshot.entities.asset.asset_menus as asset_menus
import qshot.gui.menus

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

SHOW_EXTRA_SHIT = True

"""
asset actions refactor
def file_operations_menu(self, parent_menu=None, task_specific=True):
	import qshot.programs.maya.maya_overrides as maya_overrides
	maya_overrides.file_operations_menu(self, parent_menu)
"""


# removed
##def sm_comp_actions(parent_menu_entity_type, menu, data):

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn
	_qubePlugins = {}

	def add_items_first(self):
		#slected = self.selectedEntities()
		#for label, plugin in [('Retry', 'QubeMenuJobBlock'),
		#                      ('Kill', 'QubeMenuJobKill'),
		#                      ('Retry Failed Frames', 'QubeMenuJobRetryFailedFrames'),
		#                      ('Browse Output Dir', 'QubeMenuJobBrowser')]:
		#	self.makeAction(label, lambda x, pl=plugin: self.executePlugin(pl))
		def copy(column):
			values = [x[column] for x in self.selectedEntities()]
			text = ' '.join(map(str, values))

			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(text)

		self.makeAction('Copy Job Id(s)', lambda *x: copy('id'),
		                qicons.actions.paste.getQIcon())
		self.makeAction('Copy Job Names(s)', lambda *x: copy('job_name'),
		                qicons.actions.paste.getQIcon())

		self.addSeparator()


	def add_items(self):
		pass

	def add_items_last(self):
		pass