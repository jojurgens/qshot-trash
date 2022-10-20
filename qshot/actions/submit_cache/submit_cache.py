from __future__ import print_function, absolute_import
import os, sys

try:
	import qshot
except ImportError:
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del x, imp
	import qshot

from qshot import Path, helpers as h
from qshot.qt import QtGui, QtCore
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons

try:
	from . import submit_cache_dialog_ui as ui
except ValueError:
	# Fuck Python 3
	sys.path.insert(0, '../')
	from submit_cache import submit_cache_dialog_ui as ui
	sys.path.pop(0)

_RUN_IN_SUBPROCESS = False
FLAGS = ('cache', 'assetsim', 'runup', 'groom', 'assets',
		 'stichGroom', 'stichAssetsim', 'args')

QCACHE_DEFAULT_VERSION = '1.8.12' # I think this is overriden by studio.env setting

class SubmitCacheDialog(QtGui.QDialog):
	_checkBoxState = {'cache': True}
	_qcacheVersion = QCACHE_DEFAULT_VERSION

	def __init__(self, parent, projectname, mayaScenes, env, qcache_config,
				 showQuestion=False, message='', app=None):
		super(SubmitCacheDialog, self).__init__(parent)
		self.setWindowTitle('Submit Cache')
		self.setObjectName('SubmitCache-%s' % projectname)
		self._mayaScenes = mayaScenes
		self._projectname = projectname
		self._env = env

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
		widget.setContextMenuPolicy(qshot.qt.Qt.CustomContextMenu)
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
		if options.values()==[False, False, False]:
			QtGui.QMessageBox.information(self, "Nah, that's not enough",
										  "Enable at least one option",
										  QtGui.QMessageBox.Ok)
			return
		super(SubmitCacheDialog, self).accept()

	def getOptions(self):
		result = {}
		for k in FLAGS:
			result[k] = qth.getValue(self.ui.__dict__['w_'+k])
		return result

	def getCommand(self):
		options = self.getOptions()
		self._saveCheckBoxState()
		self.__class__._qcacheVersion = self.ui.w_qcache_version.currentText()

		# build_command doesnt work with refresh, so moving to a different file while devving
		import qshot.actions.bloody_mess as bloody
		reload(bloody)

		commands = build_commands(self._projectname, self._mayaScenes,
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
		items = ['-machine Stasjon109',
				 '-wing']
		self.addEntries(items)

	def addEntries(self, items):
		self.clear()
		for it in items:
			callback = lambda x, it=it: self.somethingSelected.emit(it)
			qth.makeAction(self, it, callback)

def submit_cache(entities, options=None, widget=None, app=None,
				 show_dialog=True, show_question=False, message=''):
	"""
	Constructs command for submitting cache jobs for given list of entities,
	and calls corresponding scripts in QCache.

	If running in gui mode, passes data on to the dialog widget, which again
	calls this function with `show_dialog=False` when user hits okay.
	"""
	if not len(set([x['seqname'] for x in entities]))==1:
		# fixme 2019-08-30: optionally resolve seq from shot, or fetch seqs here,
		#                   if not included in entity dict
		QtGui.QMessageBox.information(widget, 'Nope, sorry',
									  'Can only submit cache for one sequence at a time',
									  QtGui.QMessageBox.Ok)
		return
	projectname = entities[0]['project']['code']

	env = qshot.core.support.Environment.get('maya', projectname,
											 very_stupid_maya_qshot_hack=True)
	env = os.environ.data.copy()
	import studio.environment.config.packages as pkg
	reload(pkg)
	QCACHE = pkg.QCACHE
	qshot.core.support.Environment.restore()

	import qshot.projectpaths as prp
	ppaths = prp.ProjectPaths(projectname, entities[0]['seqname'])
	animpath = ppaths.get('animdir')

	maya_scenes = {}
	for shot in entities:
		scenePath = Path(animpath, shot['scenename'])
		if not scenePath[-2:].lower() in ('ma', 'mb'):
			scenePath += '.ma'
		if not scenePath.exists():
			fuck, boing = scenePath.splitext()
			scenePath = fuck+'_anim'+boing
		maya_scenes.setdefault(scenePath, [])
		maya_scenes[scenePath].append(shot)

	##if show_question:
	##	reply = QtGui.QMessageBox.question(widget,
	##			                           'Submit Cache',
	##			                           'Do you want to submit a final cache of your approved shots?',
	##			                           QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
	##			                           QtGui.QMessageBox.Yes)
	##	if reply == QtGui.QMessageBox.No:
	##		return
	##	else:
	##		show_dialog = False
	## standalone version not fully implemented, so enforce showing gui for now
	###if not show_dialog:
	###	commands = getCommand(entities[0]['projectname'], maya_scenes, options, env)
	###	return _do_submit(commands)
	###else:
	if 1:
		dialog = SubmitCacheDialog(widget, entities[0]['projectname'],
								   maya_scenes, env, QCACHE,
								   app=app, showQuestion=show_question,
								   message=message)
		if dialog.exec_():
			commands = dialog.getCommand()
			output = _do_submit(commands)
			if output:
				import qshot.qt.widgets.dialogs as dlgs
				textDialog = dlgs.TextDialog(widget, title='Boom Schackalacka',
											 text='\n'.join(output))
				textDialog.resize(800, 400)
				textDialog.exec_()
	qshot.core.support.Environment.restore()


def build_commands(projectname, maya_scenes, options, env, qcache_version):
	flags = [x for x in FLAGS if options.get(x) and x not in ('assets', 'args')]
	argstring = '--' + (' --'.join(flags)) if flags else ''
	assets = args = ''
	if options.get('assets'):
		assets = options['assets'].strip().replace(' ',',').replace(',,',',')
		assets = ' --assets %s ' % assets

	if options.get('args'):
		args = options['args'].strip()

	commands = []
	for scenePath, shots in sorted(maya_scenes.items()):
		shots = ','.join([s['code'] for s in shots])
		env = env.copy()
		env['QCACHE_VERSION'] = qcache_version or QCACHE_DEFAULT_VERSION
		submitscript = (r'{MAIN_SCRIPTDIR}\qcache\qcache-{QCACHE_VERSION}'
						r'\qcache\submit\submit_cache_to_qube.py').format(**env)

		if not os.path.exists(submitscript):
			return ["QCache %s could not be found. Please select another version" % qcache_version]


		cmd = [r'c:\python27\python.exe {submitscript}',
			   (' --projectname "{projectname}"' if qcache_version != '1.7.6' else ''),
			   ' --shots "{shots}"',
			   ' --animfile "{scenePath}"',
			   ' -boostrap {argstring} {assets} {args}']
		cmd = ' '.join(cmd).format(**locals())
		commands.append(str(cmd))
	return commands

def _do_submit(commands):
	output = []
	for cmd in commands:
		print(cmd)
		if _RUN_IN_SUBPROCESS:
			result = h.subprocess(cmd, communicate=True )
			output.extend(['\n', '-'*100, cmd, result[1]])
			if result[2]:
				output.append('ERROR:\n%s' % result[2])
		else:
			os.system('start '+cmd)
	return output

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	app = qshot.core.Application(id_2018=[qshot.__id2__,'Demo/SubmitCache'])
	submit_cache([{'code': u'q666.0_s001.0',
				   'seqname': 'q666.0',
				   'entity_type': 'Shot',
				   'project': qshot.config.default_projects['sabeltann'],
				   'scenename': 'q666.0_anim.ma',
				   'id': 40406,
				   'projectname': u'sabeltann'},
				  {'code': u'q666.0_s002.0',
				   'seqname': 'q666.0',
				   'scenename': 'q666.0_anim.ma',
				   'project': qshot.config.default_projects['sabeltann'],
				   'entity_type': 'Shot',
				   'id': 40407,
				   'projectname': u'sabeltann'}],
				 widget = None,
				 show_dialog=True,
				 app = app,
				 options = {'cache': True, 'cloth': False})
