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
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
import qshot.icons2 as qicons
import qshot.config.tasks as config_tasks
import qshot.qt.process_dialog as process_dialog
from qshot.qt.widgets.separator import Separator
import qshot.qt.widgets.pathWidget as pathWidget

from qshot.loggers2 import getLogger, getLogName
LOG = getLogger(getLogName(__file__))


class Window(QtGui.QDialog):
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
		if what=='export_movie_dialog':
			self._windowTitle = 'Export Quicktime'
			self._label = 'Exporting %i Shots'
		else:
			self._windowTitle = 'VersionScanner'
			self._label = 'Search for Versions in %i Shots'
		if qshot.DEV:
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
		LOG.nag('')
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

		self.horLayout.addWidget(self.processWidget)
		if len(sys.argv) > 1:
			text = ' '.join(sys.argv)
		else:
			text = __file__
		self._sysArgvLineEdit = QtGui.QLineEdit(text)
		self._sysArgvLineEdit.setReadOnly(True)
		self.mainLayout.addWidget(self._sysArgvLineEdit)

		#self.processWidget.layout().addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		#                                          QtGui.QSizePolicy.Minimum))

		#if self.WHAT=='scan_versions':
		#	self.processWidget.hide()

		if self.WHAT=='export_movie_dialog':
			self.outputSettings = _OutputSettingsWidget(self , self.project)
			self.processWidget.verticalLayout.addWidget(self.outputSettings)
			self.outputSettings.valueChanged.connect(self.valueChanged)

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
		qth.addObjectNames(self)

	def _buildControlPanel(self):
		with qtw.Widget(parent=self,
		                fixedWidth = 145,
		                parentLayout = self.horLayout,
		                objectName='controlPanelWidget') as self.controlPanel:

			with qtw.VBoxLayout(parentLayout=self.controlPanel) as lay2:
				qtw.Label(self.controlPanel, 'Export Options:',
				          styleSheet = 'font-size:12px;font-weight:bold')

				self._addControlPanelBoxes(lay2)

				lay2.addItem(QtGui.QSpacerItem(1, 20, QtGui.QSizePolicy.Fixed,
			                                   QtGui.QSizePolicy.Fixed))
				lay2.addWidget(self.buttonBox)
				lay2.addItem(QtGui.QSpacerItem(1, 1,
			                                QtGui.QSizePolicy.Fixed,
			                                QtGui.QSizePolicy.Expanding))

	def _addControlPanelBoxes(self, lay2):
		self._addStepCheckBoxes(lay2)
		lay2.addWidget(Separator(self))
		if self.WHAT=='export_movie_dialog':
			self._addExportWhatCheckBoxes(lay2)
			lay2.addWidget(Separator(self))
			self.w_submitQube = QtGui.QRadioButton('Export to Qube')
			self.w_submitQube.setChecked(True)
			self.w_runLocal = QtGui.QRadioButton('Run Locally')
			lay2.addWidget(self.w_submitQube)
			lay2.addWidget(self.w_runLocal)

	def _addExportWhatCheckBoxes(self, layout):
		for code, label, default in [('create', 'Create missing', True),
	                                 ('update', 'Update outdated', True),
	                                 ('overwrite', 'Overwrite unchanged', False)]:
			cb = QtGui.QCheckBox(label)
			cb.setChecked(default)
			layout.addWidget(cb)
			self.checkBoxes[code] = cb
			cb.clicked.connect(self.valueChanged) # PySide OK

	def _addStepCheckBoxes(self, lay2):
		for step in self.steps:
			step = step['code']
			cb = QtGui.QCheckBox(step.capitalize())
			if self.project['code'] in ('solan2', 'hakkebakke')\
			   and step in ('animatic','shoot','vfx'):
				cb.setDisabled(True)
			elif self.project['code'] == 'solan3'\
			   and step in ('shoot','vfx'):
				cb.setDisabled(True)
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
					cb = self.checkBoxes[step]
					if cb.isEnabled():
						cb.setChecked(idx==2)
				combo.setCurrentIndex(0)
			combo.currentIndexChanged.connect(_toggleCheckBoxes)


	def getValues(self):
		LOG.debug('')
		steps = []
		for step, widget in self.checkBoxes.items():
			if step not in ('create','update','overwrite')\
		        and widget.isChecked():
					steps.append(step)

		if self.WHAT=='export_movie_dialog':
			seqs  = map(str, [x['code'] for x in self.seqs] )  if self.seqs  else None
			shots = map(str, [x['code'] for x in self.shots])  if self.shots else None

			args = {
				'project':     str(self.project['code']),
				'steps':       map(str, steps),
				'seqs':        seqs,
				'shots':       shots,
				'output_dir':  self.outputSettings.path(),
				'create_new':  self.checkBoxes['create'].isChecked(),
				'update_changed': self.checkBoxes['update'].isChecked(),
				'overwrite_unchanged': self.checkBoxes['overwrite'].isChecked(),
			    'execute_local': self.w_runLocal.isChecked()
			}
			result = args
		else:
			result = {'steps':steps}
		LOG.debug(str(result))
		return result

	def accept(self):
		LOG.debug('emit accepted')
		self.accepted.emit()
		self.buttonBox.setEnabled(False)

	def onProcessFinished(self):
		LOG.nag('')
		self.buttonBox.setEnabled(True)
		QtGui.QMessageBox.information(self, 'Finito', 'Finished',
		                              QtGui.QMessageBox.Ok)

	def reject(self):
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
		return QtCore.QSettings(*self._app_id)\
		       .value('export_shots_to_mov-'+self.project['code'], {})

	def saveSettings(self):
		LOG.debug('')
		values = dict((k, cb.isChecked()) for k,cb in self.checkBoxes.items())
		QtCore.QSettings(*self._app_id)\
		    .setValue('export_shots_to_mov-'+self.project['code'], values)

	def applySettings(self, settings=None):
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
	valueChanged = QtCore.Signal()

	def __init__(self, parent, project):
		LOG.debug('')
		super(_OutputSettingsWidget, self).__init__(parent)
		LOG.debug('')

		#if qshot.DEV:
		#	self.setStyleSheet('border:1px solid brown')
		self.project = project
		vbox = QtGui.QVBoxLayout()
		self.setLayout(vbox)
		hbox = QtGui.QHBoxLayout()
		vbox.addLayout(hbox)

		lab = QtGui.QLabel("Output Folder:")
		#lab.setStyleSheet('color:rgb(188,188,188)')
		self.outputEditorial = QtGui.QRadioButton('Editorial (default)', self)
		self.outputEditorial.setChecked(True)
		self.outputDailies   = QtGui.QRadioButton('Dailies', self)
		self.outputCustom    = QtGui.QRadioButton('Custom', self)
		hbox.addWidget(lab)
		for x in (self.outputEditorial, self.outputDailies, self.outputCustom):
			hbox.addWidget(x)
			x.clicked.connect(self._onChecked) # PySide OK
		hbox.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
	                                QtGui.QSizePolicy.Minimum))

		self.customPath = pathWidget.PathWidget(self)
		self.customPath.setEnabled(False)
		self.customPath.setStyleSheet('')
##		except Exception as err:
##			warn(repr(err))
##			self.customPath = QtGui.QLineEdit(self)

		##self.customPath.setEnabled(False)
		vbox.addWidget(self.customPath)
##		for name, widget in self.__dict__.items():
##			if hasattr(widget, 'setObjectName') and not widget.objectName():
##				widget.setObjectName(name)

	def _onChecked(self):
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
		outType = 'editorial'
		if self.outputDailies.isChecked():
			outType = 'dailies'
		elif self.outputCustom.isChecked():
			outType = 'custom'
		LOG.debug(outType)
		return outType

	def path(self):
		if self.outputType() != 'editorial':
			path = self.customPath.text()
			LOG.nag(path)
		else:
			path = ''
		return path

def __scan_versions_command__QSHOT_2(entities, steps=None, projectname=''):
	LOG.debug('')
	if not projectname:
		if len(set([x['project']['code'] for x in entities])) > 1:
			raise qshot.exc.ArgumentError('entities belong to more than one project')
		projectname = entities[0]['project']['code']

	args = {
	    'python': qshot._PYTHON,
	    'root': qshot.ROOT,
	    'projectname': projectname or entities[0]['project']['code'],
	    'steps': ','.join(steps),
	    'shotnames': ','.join([e['code'] for e in entities])}

	commands = []
	if projectname in ('solan2', 'solan3', 'hakkebakke'):
		# Use different scripts when scanning stop motion footage
		if 'denoise' in steps:
			commands.append([qshot.ROOT+'/sm/footage/scan_plate_footage.py',
		                     'denoise',
		                     args['projectname'], args['shotnames'], 'x', 'x'])
		if 'cleanup' in steps:
			commands.append([qshot.ROOT+'/sm/footage/scan_plate_footage.py',
		                     'cleanup',
		                     args['projectname'], args['shotnames'], 'x', 'x'])
		if 'comp' in steps:
			commands.append([qshot.ROOT+'/entities/version/scan_folders_command_4.py',
		                 args['projectname'], 'comp', args['shotnames']])
	else:
		commands.append([qshot.ROOT+'/entities/version/scan_folders_command_4.py',
	                     args['projectname'], args['steps'], args['shotnames']])
	for c in commands:
		LOG.debug(c)
	return commands

def scan_versions_command(entities, steps=None, projectname=''):
	if not projectname:
		if len(set([x['project']['code'] for x in entities])) > 1:
			raise qshot.exc.ArgumentError('entities belong to more than one project')
		projectname = entities[0]['project']['code']

	args = {'python': qshot._PYTHON,
            'root': qshot.ROOT,
            'projectname': projectname or entities[0]['project']['code'],
            'steps': ','.join(steps),
            'shotnames': ','.join([e['code'] for e in entities])}

	commands = []
	if projectname  in ('solan2', 'solan3', 'hakkebakke'):
		# Use different scripts when scanning stop motion footage
		if 'denoise' in steps:
			commands.append([qshot.ROOT+'/sm/footage/scan_plate_footage.py',
		                     'denoise',
		                     args['projectname'], args['shotnames'], 'x', 'x'])
		if 'cleanup' in steps:
			commands.append([qshot.ROOT+'/sm/footage/scan_plate_footage.py',
		                     'cleanup',
		                     args['projectname'], args['shotnames'], 'x', 'x'])
		if 'comp' in steps:
			commands.append([qshot.ROOT+'/entities/version/scan_folders_command_4.py',
		                 args['projectname'], 'comp', args['shotnames']])
	else:
		commands.append([qshot.ROOT+'/entities/version/scan_folders_command_4.py',
	                     args['projectname'], args['steps'], args['shotnames']])
	return commands

import qshot.core
class BatchGuiApp(qshot.core.Application):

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

	def build_gui(self):
		self.window = Window(self._parent_widget, self.WHAT, project=self.project,
		                     seqs=self.seqs, shots=self.shots)
		self.window.accepted.connect(self.run)
		self.window.valueChanged.connect(self._update_cmd_preview)
		self._update_cmd_preview()

	def _update_cmd_preview(self):
		if hasattr(self.window, '_sysArgvLineEdit'):
			cmd = self.compile_command()[0]
			cmd = ('%s "%s"' % (' '.join(cmd[:-1]), cmd[-1]))
			self.window._sysArgvLineEdit.setText(cmd)

	def compile_command(self):
		LOG.debug('')
		values = self.window.getValues()
		if self.WHAT=='export_movie_dialog':
			pyscript = qshot.ROOT + r'\apps\export_shots_to_mov\export_shots_to_mov2.py'
			flags =  [pyscript,
					  '-project',
					  values.pop('project')]
			for k in ('steps', 'seqs', 'shots'):
				v = values.pop(k)
				if v:
					flags.extend(['-'+k, ','.join(v)])

			for k, v in values.items():
				if v not in (None, ''):
					flags.extend(['-'+k, str(v)])
			commands = [flags]
		else:
			import qshot.entities.version.scan_folders_command_4 as cmd
			commands = scan_versions_command(self.shots, values['steps'],
			                                 self.project['code'])
		for c in commands:
			LOG.debug(c)
		return commands

	def _validate_command(self):
		if self.WHAT=='export_movie_dialog':
			if self.window.outputSettings.path().lower().startswith('c:'):
				msg = ('Your output folder appears to be on your local C drive. '
				       'This will probably not work, as the movie conversion will '
				       'be run on the renderfarm.\nAre you sure you want to continue?')
				LOG.warn(msg)
				return self.show_question(msg)
		return True

	def run(self):
		LOG.info('')
		commands = self.compile_command()
		if not self._validate_command():
			return

		self.window.processWidget.setCommands(commands)
		self.window.processWidget.run()


if __name__ == "__main__":
	qapp = QtGui.QApplication([])
	ARGS = {'project': {'code': u'solan3', 'id': 1000, 'path_root': u'N:/solan3'},
	        'seqs': None,
	        'shots': [{'code': u'q001.0_s006.0', 'id': 28149}],
	        'what': 'export_movie_dialog'} # export_movie_dialog
	appx = BatchGuiApp(None, None, **ARGS)
	appx.build_gui()
	from qshot.qt.style import applyQshotStyle
	applyQshotStyle(appx.window)
	appx.window.show()
	qapp.exec_()