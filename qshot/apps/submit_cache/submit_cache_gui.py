from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
from . import submit_cache_dialog_ui as ui
from qshot.qsix import reload

##try:
##	from . import submit_cache_gui as gui
##except ValueError:
##	# Fuck Python 3
##	sys.path.insert(0, '../')
##	from submit_cache import submit_cache_gui as gui
##	sys.path.pop(0)

class SubmitCacheDialog(QtGui.QDialog):
	_checkBoxState = {'cache': True}
	#_qcacheVersion = QCACHE_DEFAULT_VERSION

	def __init__(self, parent, projectname, mayaScenes, env, qcache_config,
				 showQuestion=False, message='', flags=None, buildCommandCallable=None):
		super(SubmitCacheDialog, self).__init__(parent)
		self.setWindowTitle('Submit Cache')
		self.setObjectName('SubmitCache-%s' % projectname)
		self._mayaScenes = mayaScenes
		self._projectname = projectname
		self._env = env
		self._flags = flags
		self._buildCommandCallable = buildCommandCallable # hack, I know

		qcacheVersions = qcache_config['values'][:]
		qcacheDefault = qcache_config['versions'].get(projectname,
													  qcache_config['versions']['default'])
		if qcacheDefault not in qcacheVersions:
			qcacheVersions.append(qcacheDefault)

		self.ui = ui.Ui_Dialog()
		self.ui.setupUi(self)

		self.ui.buttonBox.accepted.connect(self.accept)
		self.ui.buttonBox.rejected.connect(self.close)

		self.ui.w_qcache_version.clear()
		for version in qcacheVersions:
			self.ui.w_qcache_version.addItem(version)
		self.ui.w_qcache_version.setCurrentIndex(qcacheVersions.index(qcacheDefault))
		self.ui.w_qcache_version.currentIndexChanged.connect(self.getCommand)
		self.ui.w_qcache_version.setEditable(True)
		self.ui.w_qcache_version.lineEdit().textChanged.connect(self.getCommand)
		self.ui.w_assets.setFocus(True)

		from .submit_cache import FLAGS
		for name in FLAGS:
			if name in ('assets', 'args'):
				getattr(self.ui, 'w_'+name).textChanged.connect(self.getCommand)
			else:
				cb = getattr(self.ui, 'w_'+name)
				cb.setChecked(self._checkBoxState.get(name, False))
				cb.clicked.connect(self.getCommand)

		self.getCommand()

		if showQuestion:
			self.ui.messageLabel.setText(message)
			self.ui.messageLabel.show()

		for b in ('b_assetPaste', 'b_argPaste'):
			if hasattr(self.ui, b):
				getattr(self.ui, b).hide()
		self._setupArgMenu()

	def _setupArgMenu(self):
		widget = self.ui.w_args
		def callback(widget, text):
			currentText = self.ui.w_args.toPlainText()
			newText = currentText + ' ' + text
			widget.setPlainText(newText)
			self.getCommand()

		self.argMenu = HistoryMenu(self, self.objectName()+'/ArgMenu')
		self.argMenu.somethingSelected.connect(
			lambda text: callback(widget, text))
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
		result = {}
		for k in self._flags:
			result[k] = qth.getValue(self.ui.__dict__['w_'+k])
		return result

	def getCommand(self):
		options = self.getOptions()
		self._saveCheckBoxState()
		#self.__class__._qcacheVersion = self.ui.w_qcache_version.currentText()

		# build_command doesnt work with refresh, so moving to a different file while devving
		import qshot.actions.bloody_mess as bloody
		reload(bloody)

		commands = self._buildCommandCallable(
			self._projectname, self._mayaScenes,
			options, self._env,
			self.ui.w_qcache_version.currentText())
		self.ui.scenePath.setPlainText('\n\n'.join(commands))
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
		for it in items:
			callback = lambda x, it=it: self.somethingSelected.emit(it)
			qth.makeAction(self, it, callback)
