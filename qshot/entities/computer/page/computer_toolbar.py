import logging
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qtwidgets2 as qtw
from qshot.entities.shot.page.shot_toolbar import *
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.icons2 as qicons
import qshot.lib.debug as debug
import qshot.qgrid2.menus as qgrid_menus
import qshot.qgrid2.toolbar as qgrid_toolbar

_LOGNAME = getLogName(__file__)
qb_hostState_str = {
            0 : 'none',
            1 : 'active',
            2 : 'panic',
            257 : 'down',
    }

class ToolBar(ToolBar):
	page_type = 'Computer'
	_log = logging.getLogger(__name__+'.ToolBar')
	__debug = _log.debug

	def _addToolBarItemsFirst(self):
		pass

	def _addToolBarItems(self):
		self.__debug('')
		self.mainLayout.setContentsMargins(0,0,0,0)

		self._syncButton = qtw.PushButton(" Sync SpiceWorks ", self,
										  icon = qicons.actions.sync.QIcon,
										  clicked = self._sync,
										  parentLayout = self.mainLayout)

		self._syncButton = qtw.PushButton(" Save Qube conf ", self,
										  icon = qicons.filetypes.txt.QIcon,
										  clicked = self._saveQubeConfig,
										  parentLayout = self.mainLayout)

		if qshot.DEBUGMODE:
			debug.build_reload_button(self, self.mainLayout)
			debug.build_wing_button(self, self.mainLayout)

	def _sync(self):
		QtGui.QMessageBox.information(self, 'Boom Dah Boom',
		                              "A command prompt should open now. Please refresh the page when it's done",
		                              QtGui.QMessageBox.Ok)
		import qshot.entities.computer
		script = os.path.normpath(os.path.dirname(qshot.entities.computer.__file__)
								  + '/scripts/sync_computer_info.py')
		cmd = 'START python %s' % script
		print(cmd)
		os.system(cmd)

	def _saveQubeConfig(self):
		outpath = selectOutputPath(self)
		command = (r'C:\python27\python.exe "S:\pipeline\qscripts\qblib\qblib\wrkconf_util\wrkconf_util.py"'
				   r' update -i "\\qfile02\qb_logs_v7\qbwrk.conf" -o "%s"'
				   ' --overwrite'
				   ' --no-update-only-existing') % outpath
		#dlg = QtGui.QDialog
		#print(command)
		##import qshot.qt.widgets.dialogs as dialogs
		##dlg = dialogs.showQuestion2(self,
		##							title = 'Ho Hey',
		##							text = 'Execute Python command?',
		##							detailed_text = command,
		##							informative_text = command)
		os.environ['PYTHONPATH'] = 'S:\pipeline\qscripts\studio\studio-master;C:\Program Files\pfx\qube\api\python' # fuck this
		print(command)
		##clipboard = QtWidgets.QApplication.clipboard()
		##clipboard.setText(command)
		os.system('START '+command)


def selectOutputPath(parent, fileMode='AnyFile', startdir=r'\\qfile02\qb_logs_v7'):
	if os.path.exists(startdir):
		os.chdir(str(startdir))

	fd = QtGui.QFileDialog(parent, 'Select output file or write the name of a new one', startdir)
	fd.setFileMode(QtGui.QFileDialog.AnyFile)
	fd.setViewMode(QtGui.QFileDialog.Detail)
	#fd.setOption(QtGui.QFileDialog.DontUseNativeDialog, False)

	fd.exec_()
	selected = fd.selectedFiles()

	if selected:
		if isinstance(selected, list):
			return selected[0]
		else:
			return selected