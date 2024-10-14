"""
GUI application to scan for versions in selected shots.

This module provides a dialog window (`Window` class) that allows users to search for versions in multiple shots within a project. It integrates with the `ProcessWidget` to execute the scanning process and display the output.

**Example:**

::

	app = main(parent=None, project=project_data, shots=shot_list)
	app.window.show()
"""
import os,sys, imp
import datetime as dt

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del imp, startup

import qshot
from qshot.qt import QtCore, Qt, QtGui
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
import qshot.icons2 as qicons
import qshot.config.tasks as config_tasks
import qshot.qt.process_dialog as process_dialog
from qshot.qt.widgets.separator import Separator
import qshot.qt.widgets.pathWidget as pathWidget

from qshot import loggers
LOG = loggers.getLogger(__name__)


class Window(QtGui.QDialog):
	"""Dialog window to configure and run the version scanning process."""

	valueChanged = QtCore.Signal()

	_windowTitle = 'VersionScanner'
	_label = 'Search for Versions in %i Shots'
	__id__ = ('qshot', 'scan_versions')

	def __init__(self, parent, what,
	             seqs=None, shots=None, project=None):
		super(Window, self).__init__(parent)
		LOG.debug('')
		LOG.debug('')
		if project:
			self.project = project
		elif seqs:
			self.project = seqs[0]['project']
		else:
			self.project = shots[0]['project']

		self.WHAT = what
		self._windowTitle = 'VersionScanner'
		self._label = 'Search for Versions in %i Shots'
		if qshot.DEBUGMODE:
			self._windowTitle = __file__

		self.seqs = seqs
		self.shots = shots
		self.steps = config_tasks.get_steps('Shot', self.project['code'], playable=True)
		self.checkBoxes = {}

		self.setWindowTitle(self._windowTitle)
		self.setWindowModality(Qt.NonModal)
		self.setWindowIcon(qicons.actions.search.QIcon)
		self._app_id = self.__id__
		self.resize(800, 500)

		self.DICT = self.__dict__
		#self.setWindowFlags(Qt..WindowMinimizeButtonHint)
		self.build()
		self.applySettings()

	def build(self):
		"""Construct the main layout and widgets of the dialog."""
		LOG.nag('')
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.horLayout = QtGui.QHBoxLayout()
		self.mainLayout.addLayout(self.horLayout)
		self.setLayout(self.mainLayout)

		self.buttonBox = QtGui.QDialogButtonBox(self)
		self.buttonBox.setOrientation(Qt.Vertical)
		self.buttonBox.setStandardButtons(
			QtGui.QDialogButtonBox.Ok | QtGui.QDialogButtonBox.Close
		)

		self.horLayout.addWidget(self.buttonBox)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)

		self.processWidget = process_dialog.ProcessWidget(
			self, commands=None, showProgressBar=False, showReport=False
		)
		self.processWidget.setSizePolicy(
			QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding
		)

		self.horLayout.addWidget(self.processWidget)
		if len(sys.argv) > 1:
			text = ' '.join(sys.argv)
		else:
			text = __file__
		self._sysArgvLineEdit = QtGui.QLineEdit(text)
		self._sysArgvLineEdit.setReadOnly(True)
		self.mainLayout.addWidget(self._sysArgvLineEdit)

		title = QtGui.QLabel(self._label % len(self.shots))
		if title:
			title.setStyleSheet('font-size:12px;font-weight:bold')
			self.processWidget.verticalLayout.insertWidget(0, title)

		## self.info = QtGui.QLabel('You can close this window. The process will continue running in the background')
		## self.info = QtGui.QLabel('Running...')
		## if self.info:
		## 	self.processWidget.verticalLayout.addWidget(self.info)
		## 	self.info.hide()

		self.processWidget.finished.connect(self.onProcessFinished)

		self._buildControlPanel()
		qth.addObjectNames(self)

	def _buildControlPanel(self):
		"""Create the control panel with checkboxes and options."""
		with qtw.Widget(
			parent = self,
			fixedWidth = 145,
			parentLayout = self.horLayout,
			objectName='controlPanelWidget') as self.controlPanel:

			with qtw.VBoxLayout(parentLayout=self.controlPanel) as lay2:
				qtw.Label(
					self.controlPanel, 'Export Options:',
					styleSheet='font-size:12px;font-weight:bold',
				)
				self._addControlPanelBoxes(lay2)

				lay2.addItem(
					QtGui.QSpacerItem(
						1, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Fixed
					)
				)
				lay2.addWidget(self.buttonBox)
				lay2.addItem(
					QtGui.QSpacerItem(
						1, 1, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding
					)
				)

	def _addControlPanelBoxes(self, lay2):
		"""Add checkboxes for steps and export options."""
		self._addStepCheckBoxes(lay2)
		lay2.addWidget(Separator(self))

	def _addExportWhatCheckBoxes(self, layout):
		"""Add checkboxes for export options."""
		for code, label, default in [
			('create', 'Create missing', True),
			('update', 'Update outdated', True),
			('overwrite', 'Overwrite unchanged', False)
			]:
			cb = QtGui.QCheckBox(label)
			cb.setChecked(default)
			layout.addWidget(cb)
			self.checkBoxes[code] = cb
			cb.clicked.connect(self.valueChanged) # PySide OK

	def _addStepCheckBoxes(self, lay2):
		"""Add checkboxes for each step."""
		for step in self.steps:
			step = step['code']
			if step.startswith('animatic') or step in ('layout', 'block', 'anim', 'light'): # dbconfig
				# Scanner doesnt work with older movies where we blasted to footage folder.
				# Not sure when we changed this... on Knutsen 2/Kutoppen 2?
				# Biut will wqork fine on newer movies
				continue
			cb = QtGui.QCheckBox(step.capitalize())

			if step in ('layout', 'block', 'anim'):
				cb.setDisabled(True)
				cb.setChecked(False)
			else:
				cb.setChecked(True)

			lay2.addWidget(cb)
			self.checkBoxes[step] = cb
			cb.clicked.connect(self.valueChanged) # PySide OK

		with qtw.HBoxLayout(parentLayout=lay2) as lay3:
			qtw.Label('Select:', width=35)
			combo = qtw.Combo(self)
			combo.addItem('')
			combo.addItem('None')
			combo.addItem('All')

			def _toggleCheckBoxes(idx):
				if idx==0:
					return
				for step in self.steps:
					if step in self.checkBoxes:
						cb = self.checkBoxes[step]
						if cb.isEnabled():
							cb.setChecked(idx==2)
				combo.setCurrentIndex(0)
			combo.currentIndexChanged.connect(_toggleCheckBoxes)

	def getValues(self):
		"""Retrieve the selected steps and options."""
		LOG.debug('')
		steps = []
		for step, widget in self.checkBoxes.items():
			if step not in ('create','update','overwrite')\
		        and widget.isChecked():
					steps.append(step)
		result = {'steps':steps}
		LOG.debug(str(result))
		return result

	def accept(self):
		"""Handle the accept event."""
		LOG.debug('emit accepted')
		self.accepted.emit()

	def onProcessFinished(self):
		"""Handle the completion of the scanning process."""
		LOG.nag('')
		self.buttonBox.setEnabled(True)
		QtGui.QMessageBox.information(self, 'Finito', 'Finished',
		                              QtGui.QMessageBox.Ok)

	def reject(self):
		"""Handle the reject event, ensuring the process is stopped."""
		LOG.debug('')
		if self.processWidget._running:
			reply = QtGui.QMessageBox.question(self.parent(),
			            'Still running',
			            'The process is still running. Are you sure you want to quit?',
			            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			            QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.No:
				#event.reject()
				return
		self.saveSettings()
		super(Window, self).reject()

	def settings(self):
		"""Load saved settings for the GUI."""
		return QtCore.QSettings(*self._app_id)\
		       .value('scan_versions_gui-'+self.project['code'], {})

	def saveSettings(self):
		"""Save current settings of the GUI."""
		LOG.debug('')
		values = dict((k, cb.isChecked()) for k,cb in self.checkBoxes.items())
		QtCore.QSettings(*self._app_id)\
		    .setValue('scan_versions_gui-'+self.project['code'], values)

	def applySettings(self, settings=None):
		"""Apply saved settings to the GUI."""
		LOG.debug('')
		settings = settings or self.settings()
		if settings:
			for k, v in settings.items():
				if k in self.checkBoxes:
					if self.project['code'] in ('solan2','solan3','hakkebakke')\
					   and k in ('animatic','shoot','vfx'):
						continue
					self.checkBoxes[k].setChecked(v)



class _OutputSettingsWidget(QtGui.QGroupBox):
	"""Widget for configuring output settings."""

	valueChanged = QtCore.Signal()

	def __init__(self, parent, project, showFilename=False):
		LOG.debug('')
		super(_OutputSettingsWidget, self).__init__(parent)
		LOG.debug('')

		#if qshot.DEV:
		#	self.setStyleSheet('border:1px solid brown')
		self.project = project
		vbox = QtGui.QVBoxLayout()
		self.setLayout(vbox)
		if showFilename:
			hbox1 = QtGui.QHBoxLayout()
			self.fileNameLabel = QtGui.QLabel("File Name:")
			from qshot.qt.widgets.lineEdit2 import FunkyLineEdit
			self.fileNameEdit = FunkyLineEdit(self)
			hbox1.addWidget(self.fileNameLabel)
			hbox1.addWidget(self.fileNameEdit)
			vbox.addLayout(hbox1)

		hbox2 = QtGui.QHBoxLayout()
		vbox.addLayout(hbox2)

		lab = QtGui.QLabel("Output Path:")
		#lab.setStyleSheet('color:rgb(188,188,188)')
		self.outputEditorial = QtGui.QRadioButton('Editorial (default)', self)
		self.outputEditorial.setChecked(True)
		self.outputDailies   = QtGui.QRadioButton('Dailies', self)
		self.outputCustom    = QtGui.QRadioButton('Custom', self)
		hbox2.addWidget(lab)
		for x in (self.outputEditorial, self.outputDailies, self.outputCustom):
			hbox2.addWidget(x)
			x.clicked.connect(self._onChecked) # PySide OK
		hbox2.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
	                                QtGui.QSizePolicy.Minimum))

		self.customPath = pathWidget.PathWidget(self)
		self.customPath.setEnabled(False)
		self.customPath.setStyleSheet('')

		vbox.addWidget(self.customPath)
		for name, widget in self.__dict__.items():
			if hasattr(widget, 'setObjectName') and not widget.objectName():
				widget.setObjectName(name)

	def _onChecked(self):
		"""Handle changes in output type selection."""
		LOG.debug('')
		outType = self.outputType()
		LOG.debug('outType=%s'%outType)
		if outType == 'editorial':
			self.customPath.setEnabled(False)
			self.customPath.setText('')#self.project['path_root']+'/editorial')
		elif outType == 'dailies':
			self.customPath.setEnabled(True)
			pth = self.project['path_root']+'/dailies/%s' % dt.datetime.now().strftime('%Y-%m-%d')
			self.customPath.setText(os.path.normpath(pth))
		else:
			self.customPath.setEnabled(True)
			self.customPath.setText('')
		self.valueChanged.emit()

	def outputType(self):
		"""Get the selected output type."""
		outType = 'editorial'
		if self.outputDailies.isChecked():
			outType = 'dailies'
		elif self.outputCustom.isChecked():
			outType = 'custom'
		LOG.debug(outType)
		return outType

	def path(self):
		"""Get the custom output path if applicable."""
		if self.outputType() != 'editorial':
			path = self.customPath.text()
			LOG.nag(path)
		else:
			path = ''
		return path

	def fileName(self):
		"""Get the specified file name."""
		return self.fileNameEdit.text()


def scan_versions_command(entities, steps=None, projectname=''):
	"""Construct the command to run the version scanner.

	**Returns:**
	  * (*list[list[str]]*) - Command and arguments to execute.
	"""
	flags = ' '.join([
		'-project', projectname,
		'-steps', ' '.join(steps),
		'-shots', ' '.join([e['code'] for e in entities]),
		'-loglevel', 'DEBUG',
	])
	return [[os.path.normpath(qshot.ROOT + '/apps/scan_versions')] + flags.split(' ')]

import qshot.core
class BatchGuiApp(qshot.core.Application):
	"""Application class to handle the GUI and process execution."""

	def __init__(self, parent_app, parent_widget, project, what,
	             seqs=None, shots=None):
		LOG.debug('')
		self._initial_args = {'project':project,
		                      'WHAT': what,
		                      'seqs': seqs,
		                      'shots': shots}

		super(BatchGuiApp, self).__init__(parent_app, parent_widget,
		                                  id_2018=(qshot.__id2__, 'BatchGuiApp-%s' % what))
		self.__dict__.update(self._initial_args)
		del(self._initial_args)
		isinstance(self, qshot.core.Application)

	def run(self):
		"""Execute the scanning process with the compiled command."""
		LOG.info('')
		commands = self.compile_command()
		if not self._validate_command():
			return

		self.window.processWidget.setCommands(commands)
		self.window.processWidget.run()
		self.window.buttonBox.setEnabled(False)
		if qshot.DEBUGMODE:
			QtCore.QTimer.singleShot(100, lambda: self.window.buttonBox.setEnabled(True))

	def build_gui(self):
		"""Construct the GUI window."""
		self.window = Window(self._parent_widget, self.WHAT, project=self.project,
		                     seqs=self.seqs, shots=self.shots)
		self.window.accepted.connect(self.run)
		self.window.valueChanged.connect(self._update_cmd_preview)
		self._update_cmd_preview()

	def _update_cmd_preview(self):
		"""Update the command preview displayed in the GUI."""
		if hasattr(self.window, '_sysArgvLineEdit'):
			cmd = self.compile_command()[0]
			cmd = ('python %s %s' % (' '.join(cmd[:-1]), cmd[-1]))
			self.window._sysArgvLineEdit.setText(cmd)

	def compile_command(self):
		"""Compile the command to execute based on GUI selections."""
		LOG.debug('')
		values = self.window.getValues()
		commands = scan_versions_command(self.shots, values['steps'],
										 self.project['code'])
		for c in commands:
			LOG.debug(' '.join(c))
		return commands

	def _validate_command(self):
		"""Validate the compiled command before execution."""
		return True


def main(parent, project, shots):
	"""Main function to launch the scanning GUI.

	**Example:**

	::

		app = main(parent=None, project=project_data, shots=shot_list)
		app.window.show()
	"""
	app = BatchGuiApp(None, parent, project=project, shots=shots,
					  what='scan_versions_gui')
	app.build_gui()
	if not parent:
		from qshot.qt.style import applyQshotStyle
		applyQshotStyle(app.window)
	app.window.show()
	return app

if __name__ == "__main__":
	#qshot._entity_hash(shots[0]['project'])
	#qshot._entity_hash(shots[0]['project'], extra_columns=['path_root'])

	qapp = QtGui.QApplication([])
	args = {
		'project': {
			'code': 'heltsuper',
			'entity_type': 'Project',
			'id': 1007,
			'name': 'Helt Super',
			'path_root': 'N:/heltsuper/feature',
		},
		'seqs': None,
		'shots': [{
			'code': 'q901.0_s001.0',
			'entity_type': 'Shot',
			'id': 50486,
			}],
		'what': 'export_movie_dialog',
	}  # export_movie_dialog
	appx = BatchGuiApp(None, None, **args)
	appx.build_gui()
	from qshot.qt.style import applyQshotStyle
	applyQshotStyle(appx.window)
	appx.window.show()
	qapp.exec_()