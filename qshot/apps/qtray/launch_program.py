import os
from functools import partial

from qshot import Path
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.apps.qtray.launcher_config as cnf
import qshot.icons2 as qicons

import qshot.loggers as logging
LOG = logging.register_logger('qshot.qtray.launch_program')

class LaunchMenu(QtGui.QMenu):
	"""
	Maya/Houdini launch menu
	"""

	programVersionSelected = QtCore.Signal(str, str)

	def __init__(self, parent):
		super(LaunchMenu, self).__init__(parent)
		LOG.debug('')
		self.DICT = self.__dict__

	def showEvent(self, event):
		LOG.debug('')
		self.clear()
		if not self.scriptDir.exists():
			return

		bats = self.scriptDir.files('*.bat')
		for bat in bats:
			self._addBat(self, bat)

		self.addSeparator()
		for subdir in self.scriptDir.dirs():
			self._addSubdirMenu(self, subdir)

		self.addSeparator()

		qth.makeAction(self, 'QBoot...',
		               lambda: os.startfile(self.scriptDir.parent/'qboot.pyw'),
		               qicons.Icon(r"S:\pipeline\qscripts\studio\studio-master\studio\qboot\ui\if_command_prompt_98682.png"))

		qth.makeAction(self, 'Open LaunchScript Folder...',
		               lambda: os.startfile(self.scriptDir),
		               qicons.folders.folder_open)

		env_py = self.scriptDir.parent / 'studio/environment/environment.py'
		qth.makeAction(self, 'Edit environment.py',
		               lambda: Path(env_py).selectfile(),
		               qicons.fileicons.python_file_16)

		super(LaunchMenu, self).showEvent(event)

	def _addSubdirMenu(self, parent, subdir):
		LOG.nag('')
		bats = subdir.files('*.bat')
		if bats:
			menu = QtGui.QMenu(self)
			menu.setTitle(subdir.name.capitalize()),
			menu.setIcon(qicons.folders.folder_open.QIcon)
			parent.addMenu(menu)

			for subsub in subdir.dirs():
				self._addSubdirMenu(menu, subsub)

			for bat in bats:
				self._addBat(menu, bat)

	def _addBat(self, menu, batfile):
		menuLabel, buttonLabel = get_startscript_name(batfile)
		icon = qicons.logos.houdini if 'houdini' in batfile.lower() else qicons.logos.maya

		action = qth.makeAction(menu, menuLabel,
		                        partial(self.launchProgram, buttonLabel+'\n', batfile),
		                        icon)
		return action

	def launchProgram(self, label, batfile):
		LOG.info('%s - %s' % (label, batfile))
		self.programVersionSelected.emit(label, batfile)


class MayaLaunchMenu(LaunchMenu):
	software = 'maya'
	scriptDir = Path(cnf.MAYA_LAUNCHSCRIPT_FOLDER)


class MayaBETALaunchMenu(LaunchMenu):
	software = 'MayaBETA'
	scriptDir = Path(cnf.MAYABETA_LAUNCHSCRIPT_FOLDER)


class HoudiniLaunchMenu(LaunchMenu):
	software = 'houdini'
	scriptDir = Path(cnf.HOUDINI_LAUNCHSCRIPT_FOLDER)

def get_startscript_name(batfile):
	batfile = Path(batfile)
	if not batfile.exists():
		return '', ''
	else:
		text = batfile.read()
		if text.startswith(':'):
			menuLabel = buttonLabel = text[2:].split('\n')[0].strip()
		else:
			menuLabel = buttonLabel = batfile.stem.replace('_', ' ').capitalize()
		if 'qlaunch_label' in text:
			buttonLabel = text.split('qlaunch_label')[1].split('\n')[0].replace('=','').strip()

	return menuLabel, buttonLabel
