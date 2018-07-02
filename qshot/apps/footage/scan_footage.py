import os,sys, imp
import datetime as dt
from warnings import warn
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

import qshot
from qshot.qt import QtCore, Qt, QtGui
import qshot.icons2 as qicons
import qshot.config_tasks as config_tasks
import qshot.qt.process_dialog as process_dialog
from qshot.qt.widgets.separator import Separator
import qshot.qt.widgets.pathWidget as pathWidget
from qshot.loggers2 import getLogger, getLogName
_LOG = getLogger(getLogName(__file__))


class Window(QtGui.QDialog):
	_windowTitle = 'VersionScanner'
	_label = 'Search for Versions in %i Shots'
	__id__ = ('qshot', 'scan_versions')

	def __init__(self, parent, what,
	             seqs=None, shots=None, project=None):
		super(Window, self).__init__(parent)
		_LOG.debug('')
		if project:
			self.project = project
		elif seqs:
			self.project = seqs[0]['project']
		else:
			self.project = shots[0]['project']

		self.WHAT = what
		if what=='export_movie_dialog':
			self._windowTitle = 'Export Quicktime'
			self._label = 'Exporting %i Shots'
		else:
			self._windowTitle = 'VersionScanner'
			self._label = 'Search for Versions in %i Shots'

		self.seqs = seqs
		self.shots = shots
		self.steps = config_tasks.get_steps3('Shot', self.project['code'], playable=True)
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
		_LOG.nag('')
		settings = self.settings()
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.horLayout = QtGui.QHBoxLayout()
		self.mainLayout.addLayout(self.horLayout)
		self.setLayout(self.mainLayout)

		self.buttonBox = QtGui.QDialogButtonBox(self)
		self.buttonBox.setOrientation(Qt.Vertical)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok |  QtGui.QDialogButtonBox.Close)

		self.horLayout.addWidget(self.buttonBox)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)

		self.processWidget = process_dialog.ProcessWidget(self,
		                                                  commands=None,
		                                                  showProgressBar=False,
		                                                  showReport=False)
		self.processWidget.setSizePolicy(QtGui.QSizePolicy.Expanding,
		                                 QtGui.QSizePolicy.Expanding)
		#self.processWidget.setStyleSheet('background-color:pink')
		#if self.processWidget:
##		self.processWidget.setMinimumWidth(800)
		self.horLayout.addWidget(self.processWidget)
		if 'qshot-dev' in __file__:
			if len(sys.argv) > 1:
				text = ' '.join(sys.argv)
			else:
				text = __file__
			self._sysArgvLineEdit = QtGui.QLineEdit(text)
			self._sysArgvLineEdit.setReadOnly(True)
			self.mainLayout.addWidget(self._sysArgvLineEdit)

		#self.processWidget.layout().addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		#                                          QtGui.QSizePolicy.Minimum))

##		if self.WHAT=='scan_versions':
##			self.processWidget.hide()

		if self.WHAT=='export_movie_dialog':
			self.outputSettings = _OutputSettingsWidget(self , self.project)
			self.processWidget.verticalLayout.addWidget(self.outputSettings)

		title = QtGui.QLabel(self._label % len(self.shots))
		if title:
			title.setStyleSheet('font-size:12px;font-weight:bold')
			self.processWidget.verticalLayout.insertWidget(0, title)


####		self.info = QtGui.QLabel('You can close this window. The process will continue running in the background')
##		self.info = QtGui.QLabel('Running...')
##		if self.info:
##			self.processWidget.verticalLayout.addWidget(self.info)
##			self.info.hide()

		self.processWidget.finished.connect(self.onProcessFinished)
		#self.setLayout(lay)

		self._buildControlPanel()

		self.addAction

	def _buildControlPanel(self):
		self.controlPanel = QtGui.QWidget()
		if self.controlPanel:
			self.controlPanel.setFixedWidth(145)
			self.horLayout.addWidget(self.controlPanel)
			lay2 = QtGui.QVBoxLayout()
			self.controlPanel.setLayout(lay2)

			x = QtGui.QLabel('')
			if x:
				x.setStyleSheet('font-size:12px;font-weight:bold')
				lay2.addWidget(x)

				if lay2:
					self._addControlPanelBoxes(lay2)

					lay2.addItem(QtGui.QSpacerItem(1, 20, QtGui.QSizePolicy.Fixed,
				                                   QtGui.QSizePolicy.Fixed))

			##		self.button = QtGui.QPushButton('Submit')
			##		self.button.setStyleSheet(process_dialog.ProcessWidget._buttonStyleSheet)
			##		self.button.clicked.connect(self.go)
					lay2.addWidget(self.buttonBox)
					lay2.addItem(QtGui.QSpacerItem(1, 1,
				                                QtGui.QSizePolicy.Fixed,
				                                QtGui.QSizePolicy.Expanding))

	def _addControlPanelBoxes(self, lay2):
		self._addStepCheckBoxes(lay2)
		lay2.addWidget(Separator(self))
		if self.WHAT=='export_movie_dialog':
			self._addExportWhatCheckBoxes(lay2)

	def _addExportWhatCheckBoxes(self, layout):
		for code, label, default in [('create', 'Create missing', True),
	                                 ('update', 'Update outdated', True),
	                                 ('overwrite', 'Overwrite unchanged', False)]:
##			                             ('latest', 'Latest Version Only', True)]:
			cb = QtGui.QCheckBox(label)
			cb.setChecked(default)
##				if code=='latest': # bah
##					cb.setDisabled(True)
##					lay2.addWidget(Separator(self))
			layout.addWidget(cb)
			self.checkBoxes[code] = cb

	def _addStepCheckBoxes(self, lay2):
		for step in self.steps:
			step = step['code']
			cb = QtGui.QCheckBox(step.capitalize())
			if self.project['code'] in ('solan2','hakkebakke')\
			   and step in ('animatic','shoot','vfx'):
				cb.setDisabled(True)
			elif self.project['code'] == 'solan3'\
			   and step in ('shoot','vfx'):
				cb.setDisabled(True)
			else:
				cb.setChecked(True)
			lay2.addWidget(cb)
			self.checkBoxes[step] = cb

	def getValues(self):
		steps = []
		for step, widget in self.checkBoxes.items():
			if step not in ('create','update','overwrite')\
		        and widget.isChecked():
					steps.append(step)
		if self.WHAT=='export_movie_dialog':
			pyscript = r'C:\qvisten_pipeline\qshot_beta\qshot\apps\export_shots_to_mov\export_shots_to_mov2.py'

			seqs  = [x['code'] for x in self.seqs]   if self.seqs  else None
			shots = [x['code'] for x in self.shots]  if self.shots else None

			args = {
				'project':     self.project['code'],
				'steps':       steps,
				'seqs':        seqs,
				'shots':       shots,
				'output_dir':  self.outputSettings.path(),
				'create_new':  self.checkBoxes['create'].isChecked(),
				'update_changed': self.checkBoxes['update'].isChecked(),
				'overwrite_unchanged': self.checkBoxes['overwrite'].isChecked()}
			result = args
##			commands = [[pyscript, str(self.args)]]
##			return commands
		else:
##			import qshot.entities.version.scan_folders_command_4 as cmd
##			args = {'steps': [x['code'] for x in steps]}
			#'shots': ','.join([x['code'] for x in self.shots]),
			#','.join([x['code'] for x in self.steps])
			result = {'steps':steps}
			#commands = cmd.scan_versions_command(self.shots, steps, execute=False)
			#self.processWidget.output.setPlainText(commands)
		_LOG.debug(str(args))
		return result


##	def compile_command(self):
##		if self.WHAT=='export_movie_dialog':
##			steps = []
##			for step, widget in self.checkBoxes.items():
##				if step not in ('create','update','overwrite')\
##					and widget.isChecked():
##						steps.append(step)
##			pyscript = r'C:\qvisten_pipeline\qshot_beta\qshot\apps\export_shots_to_mov\export_shots_to_mov2.py'
##
##			seqs  = [x['code'] for x in self.seqs]   if self.seqs  else None
##			shots = [x['code'] for x in self.shots]  if self.shots else None
##
##			self.args = {
##				'project':     self.project['code'],
##				'steps':       steps,
##				'seqs':        seqs,
##				'shots':       shots,
##				'output_dir':  self.outputSettings.path(),
##				'create_new':  self.checkBoxes['create'].isChecked(),
##				'update_changed': self.checkBoxes['update'].isChecked(),
##				'overwrite_unchanged': self.checkBoxes['overwrite'].isChecked()}
##			commands = [[pyscript, str(self.args)]]
##			return commands
##		else:
##			shots = ','.join([x['code'] for x in self.shots])
##			steps = ','.join([x['code'] for x in self.steps])

	def accept(self):
		_LOG.debug('emit accepted')
		self.accepted.emit()
		#commands = self.compile_command()
		#if not self._validate_command():
		#	return

		#self.processWidget.setCommands(commands)
		#self.processWidget.run()
		#self.info.show()

		self.buttonBox.setEnabled(False)

	def onProcessFinished(self):
		_LOG.nag('')
		self.buttonBox.setEnabled(True)
		QtGui.QMessageBox.information(self, 'Finito', 'Finished',
		                           QtGui.QMessageBox.Ok)
##		self.info.close()

	def reject(self):
		_LOG.debug('')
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
		return QtCore.QSettings(*self._app_id)\
		       .value('export_shots_to_mov-'+self.project['code'], {})

	def saveSettings(self):
		values = dict((k, cb.isChecked()) for k,cb in self.checkBoxes.items())
		QtCore.QSettings(*self._app_id)\
		    .setValue('export_shots_to_mov-'+self.project['code'], values)

	def applySettings(self, settings=None):
		settings = settings or self.settings()
		if settings:
			for k, v in settings.items():
				if k in self.checkBoxes:
					if self.project['code'] in ('solan2','solan3','hakkebakke')\
					   and k in ('animatic','shoot','vfx'):
						continue
					self.checkBoxes[k].setChecked(v)



class _OutputSettingsWidget(QtGui.QGroupBox):
	def __init__(self, parent, project):
		super(_OutputSettingsWidget, self).__init__(parent)
		_LOG.debug('')
		self.project = project
		vbox = QtGui.QVBoxLayout()
		self.setLayout(vbox)
		hbox = QtGui.QHBoxLayout()
		vbox.addLayout(hbox)

		lab = QtGui.QLabel("Output Folder:")
		lab.setStyleSheet('color:rgb(188,188,188)')
		self.outputEditorial = QtGui.QRadioButton('Editorial (default)', self)
		self.outputEditorial.setChecked(True)
		self.outputDailies   = QtGui.QRadioButton('Dailies', self)
		self.outputCustom    = QtGui.QRadioButton('Custom', self)
		hbox.addWidget(lab)
		for x in (self.outputEditorial, self.outputDailies, self.outputCustom):
			hbox.addWidget(x)
			x.clicked.connect(self._onChecked)
		hbox.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
	                                QtGui.QSizePolicy.Minimum))

		self.customPath = pathWidget.PathWidget(self)
##		except Exception as err:
##			warn(repr(err))
##			self.customPath = QtGui.QLineEdit(self)

		self.customPath.setEnabled(False)
		vbox.addWidget(self.customPath)

	def _onChecked(self, *x):
		outType = self.outputType()
		_LOG.debug('outType=%s'%outType)
		self.customPath.setEnabled(True)
		if outType == 'editorial':
			self.customPath.setEnabled(False)
			self.customPath.setText(self.project['path_root']+'/editorial')
		elif outType == 'dailies':
			self.customPath.setText(self.project['path_root']+'/editorial/%s'\
			                        % dt.datetime.now().strftime('%Y-%m-%d'))
		else:
			self.customPath.setText('')


	def outputType(self):
		outType = 'editorial'
		if self.outputDailies.isChecked():
			outType = 'dailies'
			self.customPath
		elif self.outputCustom.isChecked():
			outType = 'custom'
		return outType


	def path(self):
		if self.outputType() != 'editorial':
			return self.customPath.text()
		return ''


class _OutputSettingsWidget(QtGui.QGroupBox):
	def __init__(self, parent, project):
		super(_OutputSettingsWidget, self).__init__(parent)
		self.project = project
		vbox = QtGui.QVBoxLayout()
		self.setLayout(vbox)
		hbox = QtGui.QHBoxLayout()
		vbox.addLayout(hbox)

		lab = QtGui.QLabel("Output Folder:")
		lab.setStyleSheet('color:rgb(188,188,188)')
		self.outputEditorial = QtGui.QRadioButton('Editorial (default)', self)
		self.outputEditorial.setChecked(True)
		self.outputDailies   = QtGui.QRadioButton('Dailies', self)
		self.outputCustom    = QtGui.QRadioButton('Custom', self)
		hbox.addWidget(lab)
		for x in (self.outputEditorial, self.outputDailies, self.outputCustom):
			hbox.addWidget(x)
			x.clicked.connect(self._onChecked)
		hbox.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
	                                QtGui.QSizePolicy.Minimum))
		self.customPath = pathWidget.PathWidget(self)
		vbox.addWidget(self.customPath)
		self._onChecked()

	def _onChecked(self, *x):
		outType = self.outputType()
		self.customPath.setText('')
		self.customPath.setEnabled(True)
		if outType == 'editorial':
			self.customPath.setEnabled(False)
			self.customPath.setText(self.project['path_root']+'/editorial')
		elif outType == 'dailies':
			self.customPath.setText(self.project['path_root']+'/dailies/%s'\
			                        % dt.datetime.now().strftime('%Y-%m-%d'))

	def outputType(self):
		outType = 'editorial'
		if self.outputDailies.isChecked():
			outType = 'dailies'
			self.customPath
		elif self.outputCustom.isChecked():
			outType = 'custom'
		return outType


	def path(self):
		if self.outputType() != 'editorial':
			_LOG.debug("path=''" % self.customPath.text())
			return self.customPath.text()
		return ''



import qshot.core
class BatchGuiApp(qshot.core.Application):

	def __init__(self, parent_app, parent_widget, project, what,
	             seqs=None, shots=None):
		self._initial_args = {'project':project,
		                      'WHAT': what,
		                      'seqs': seqs,
		                      'shots': shots}

		super(BatchGuiApp, self).__init__(parent_app, parent_widget,
		                                  id_2018=(qshot.__id2__, 'BatchGuiApp-%s' % what))
		self.__dict__.update(self._initial_args)
		del(self._initial_args)
		#isinstance(self, qshot.core.Application)


	def build_gui(self):
		self.window = Window(self._parent_widget, self.WHAT, project=self.project,
		                     seqs=self.seqs, shots=self.shots)
		self.window.accepted.connect(self.run)

	def compile_command(self):
		values = self.window.getValues()
		if self.WHAT=='export_movie_dialog':
			pyscript = qshot.ROOT + r'\apps\export_shots_to_mov\export_shots_to_mov2.py'
			commands = [[pyscript, str(values)]]
			return commands
		else:
			import qshot.entities.version.scan_folders_command_4 as cmd
			commands = cmd.scan_versions_command(self.shots, values['steps'],
			                                     self.project['code'], execute=False)
			return commands

	def _validate_command(self):
		if self.WHAT=='export_movie_dialog':
			if self.window.outputSettings.path().lower().startswith('c:'):
				return self.show_question(('Your output folder appears to be on your local C drive. '
				                           'This will probably not work, as the movie conversion will '
				                           'be run on the renderfarm.\nAre you sure you want to continue?'))
		return True

	def run(self):
		commands = self.compile_command()
		if not self._validate_command():
			return

		self.window.processWidget.setCommands(commands)
		self.window.processWidget.run()
##		self.window.info.show()


##		else:
##			import qshot.entities.version.scan_folders_command_4 as cmd
##			shots = ','.join([x['code'] for x in self.shots])
##			steps = ','.join([x['code'] for x in self.steps])
##			commands = cmd.scan_versions_command(self.shots, steps, execute=False)
##			self.processWidget.output.setPlainText(commands)





if __name__ == "__main__":
	qapp = QtGui.QApplication([])
	ARGS = {'project': {'code': u'solan3', 'id': 1000, 'path_root': u'N:/solan3'},
	        'seqs': None,
	        'shots': [{'code': u'q001.0_s006.0', 'id': 28149}],
	        'what': 'export_movie_dialog'} # export_movie_dialog
	appx = BatchGuiApp(None, None, **ARGS)
	appx.build_gui()
	from qshot.qt.style import applyStyle
	applyStyle(appx.window)
	appx.window.show()
	qapp.exec_()
# C:\qvisten_pipeline\qshot_beta\qshot\apps\export_shots_to_mov\export_shots_to_mov2.py
#  {'project': u'solan3', 'overwrite_unchanged': False, 'steps': ['animatic'], 'output_dir': '', 'shots': [u'q001.0_s006.0'], 'seqs': None, 'update_changed': True, 'create_new': True}
