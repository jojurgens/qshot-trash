import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw

from . import config
from .ui import submit_cache_dialog_ui as ui


class SubmitCacheDialog(QtGui.QDialog):
	_checkBoxState = {'cache': True}
	#_qcacheVersion = QCACHE_DEFAULT_VERSION

	def __init__(
		    self,
		    parent, # type: QtGui.QWidget
		    projectname, # type: str
		    mayaScenes, # type: list[str]
		    env, # type: dict
		    qcache_config, # type: dict
		    showQuestion=False,
		    message='',
		    flags=None, # type: list[str]
		    buildCommandCallable=None # type: Callable
		):
		super(SubmitCacheDialog, self).__init__(parent)
		self.setWindowTitle('Submit Cache')
		self.setObjectName('SubmitCache-%s' % projectname)
		self._mayaScenes = mayaScenes
		self.projectname = projectname
		self._env = env
		self._flags = flags
		self._buildCommandCallable = buildCommandCallable # hack, I know

		qcacheVersions = qcache_config['values'][:]
		qcacheDefault = qcache_config['versions'].get(
			projectname, qcache_config['versions']['default']
		)
		if qcacheDefault not in qcacheVersions:
			qcacheVersions.append(qcacheDefault)

		self.ui = ui.Ui_Dialog()
		self.ui.setupUi(self)

		self.ui.optionsForm.changedOptions.connect(self.getCommand)
		self.ui.buttonBox.accepted.connect(self.accept)
		self.ui.buttonBox.rejected.connect(self.close)

		# Populate QCache menu
		self.ui.w_qcache_version.clear()
		for version in qcacheVersions:
			self.ui.w_qcache_version.addItem(version)
		self.ui.w_qcache_version.setCurrentIndex(qcacheVersions.index(qcacheDefault))
		self.ui.w_qcache_version.currentIndexChanged.connect(self.refreshGui)
		self.ui.w_qcache_version.currentIndexChanged.connect(self.getCommand)
		self.ui.w_qcache_version.setEditable(True)
		self.ui.w_qcache_version.lineEdit().textChanged.connect(self.refreshGui)
		self.ui.w_qcache_version.lineEdit().textChanged.connect(self.getCommand)
		self.ui.w_assets.setFocus()

		self.ui.w_args.setToolTip(config.QCACHE_DOC)

		for name in flags:
			cb = qtw.CheckBox(
				parent, name,
				checked = self._checkBoxState.get(name, False),
				clicked = self.getCommand,
				parentLayout = self.ui.optionsLayout,
				objectName = 'w_'+name
			)
			setattr(self.ui, 'w_'+name, cb)
		self.ui.w_assets.textChanged.connect(self.getCommand)
		self.ui.w_args.textChanged.connect(self.getCommand)

		self.getCommand()

		if showQuestion:
			self.ui.messageLabel.setText(message)
			self.ui.messageLabel.show()

		for b in ('b_assetPaste', 'b_argPaste'):
			if hasattr(self.ui, b):
				getattr(self.ui, b).hide()
		self._setupArgMenu()
		self.refreshGui()

	def qcacheVersion(self):
		version = self.ui.w_qcache_version.currentText()
		if version.startswith('2') or version=='dev2':
			return 2
		else:
			return 1

	def refreshGui(self):
		self.ui.optionsGroupBoxOld.setVisible(self.qcacheVersion()==1)
		self.ui.optionsForm.setVisible(self.qcacheVersion()==2)

	def _setupArgMenu(self):
		widget = self.ui.w_args
		def callback(widget, text):
			currentText = self.ui.w_args.toPlainText()
			newText = currentText + ' ' + text
			widget.setPlainText(newText)
			self.getCommand()

		self.argMenu = HistoryMenu(self, self.objectName()+'/ArgMenu')
		self.argMenu.somethingSelected.connect(
			lambda text: callback(widget, text)
		)
		def showContextMenu(position):
			globalPosition = widget.mapToGlobal(position)
			self.argMenu.exec_(globalPosition)
		widget.setContextMenuPolicy(Qt.CustomContextMenu)
		widget.customContextMenuRequested.connect(showContextMenu)

	# Aborted history menu for asset and arg fields. Deal with it later
	##def _setupHistoryButtons(self, app):
	##	def callback(text, widget):
	##		widget.setPlainText(text)
	##		self.getCommand()
	##	flags = ['-machine', '-']
	##	for butt, widget in ((self.ui.b_assetPaste, self.ui.w_assets),
	##						 (self.ui.b_argPaste, self.ui.w_args)):
	##		if app:
	##			butt.setIcon(qicons.actions.paste.QIcon)
	##			menu = HistoryMenu(self, app,
	##							   self.objectName()+'/HistoryMenu',
	##							   ['a', 'b', 'c'])
	##			menu.somethingSelected.connect(
	##				lambda text, wdg=widget: callback(text, wdg))
	##			butt.setMenu(menu)
	##		else:
	##			butt.hide()

	def accept(self):
		options = self.getOptions()
		if list(options.values())==[False, False, False]:
			QtGui.QMessageBox.information(self, "Nah, that's not enough",
										  "Enable at least one option",
										  QtGui.QMessageBox.Ok)
			return
		super(SubmitCacheDialog, self).accept()

	def getOptions(self):
		if self.qcacheVersion()==2:
			return self.ui.optionsForm.getValues()
		else:
			result = {}
			for k in self._flags:
				result[k] = qth.getValue(self.ui.__dict__['w_'+k])
			result['assets'] = qth.getValue(self.ui.w_assets)
			result['args'] = qth.getValue(self.ui.w_args)
			return result

	def getCommand(self):
		options = self.getOptions()
		self._saveCheckBoxState()
		#self.__class__._qcacheVersion = self.ui.w_qcache_version.currentText()

		commands = self._buildCommandCallable(
			self.projectname, self._mayaScenes,
			options, self._env,
			self.ui.w_qcache_version.currentText())
		guiText = '\n\n'.join(commands)
		if os.name=='nt':
			# Set command string in gui with zero-width space (\u200B) to ensure wrapping on backspace
			guiText = guiText.replace('/', '\\').replace('\\', '\\\u200B')
		self.ui.scenePath.setPlainText(guiText)
		return commands

	def _saveCheckBoxState(self): # not implemented
		self.__class__._checkBoxState = self.getOptions()
		#self._checkBoxState['dev'] = self.ui.w_beta.isChecked()

class HistoryMenu(QtGui.QMenu):
	somethingSelected = QtCore.Signal(str)

	def __init__(self, parent, objectName):
		super(HistoryMenu, self).__init__(parent)
		self.setObjectName(objectName)
		items = ['-machine Stasjon109 -priority 100',
				 '-wing',
				 '--qdead_beta',
				 '--qdead_beta --qapi_url http://stasjon109/qapi/v1',
				 '--qdead_beta --qapi_url https://api.qvisten.no/qapi-dev/v1'
				 ]
		self.addEntries(items)

	def addEntries(self, items):
		self.clear()
		for item in items:
			callback = lambda x, it=item: self.somethingSelected.emit(it)
			qth.makeAction(self, item, callback)
