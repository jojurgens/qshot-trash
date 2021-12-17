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
from qshot import helpers as h
from qshot.qt import QtGui, QtCore
import qshot.qt.qthelpers as qth

_RUN_IN_SUBPROCESS = False
FLAGS = ('cache', 'assetsim', 'runup', 'groom', 'assets')

QCACHE_VERSONS = ('1.8.1', '1.8.2', '1.8.3', 'dev')
QCACHE_DEFAULT_VERSION = '1.8.2'

class Dialog(QtGui.QDialog):
	_checkBoxState = {'cache': True}
	_qcacheVersion = QCACHE_DEFAULT_VERSION

	def __init__(self, parent, projectname, shitBalls, env, qcache_config):
		super(Dialog, self).__init__(parent)
		self.setWindowTitle('Submit your Shit')
		self._shitBalls = shitBalls
		self._projectname = projectname
		self._env = env

		qcacheVersions = qcache_config['values'][:]
		qcacheDefault = qcache_config['versions'].get(projectname,
													  qcache_config['versions']['default'])
		if qcacheDefault not in qcacheVersions:
			qcacheVersions.append(qcacheDefault)

		import qshot.ui.submit_cache_dialog_ui as ui
		self.ui = ui.Ui_Dialog()
		self.ui.setupUi(self)
		self.ui.buttonBox.accepted.connect(self.accept)
		self.ui.buttonBox.rejected.connect(self.close)
		self.resize(525, 280)

		self.ui.w_qcache_version.clear()
		for version in qcacheVersions:
			self.ui.w_qcache_version.addItem(version)
		self.ui.w_qcache_version.setCurrentIndex(qcacheVersions.index(qcacheDefault))
		self.ui.w_qcache_version.currentIndexChanged.connect(self.buildCommand)
		self.ui.w_qcache_version.setEditable(True)
		self.ui.w_qcache_version.lineEdit().textChanged.connect(self.buildCommand)

		if self._projectname=='rekorden': # dbconfig - Karijord request
			self._checkBoxState['runup'] = True
		if self._projectname=='rekorden': # dbconfig
			# Karijord hack - isnt this the same as above?
			self.ui.w_runup.setChecked(True)

		for name in FLAGS:
			if name=='assets':
				self.ui.w_assets.textChanged.connect(self.buildCommand)
			else:
				cb = getattr(self.ui, 'w_'+name)
				cb.setChecked(self._checkBoxState.get(name, False))
				cb.clicked.connect(self.buildCommand)

		self.buildCommand()

	def accept(self):
		options = self.getOptions()
		if options.values()==[False, False, False]:
			QtGui.QMessageBox.information(self, "Nah, that's not enough",
										  "Enable at least one option",
										  QtGui.QMessageBox.Ok)
			return
		super(Dialog, self).accept()

	def getOptions(self):
		result = {}
		for k in FLAGS:
			result[k] = qth.getValue(self.ui.__dict__['w_'+k])
		return result

	def buildCommand(self):
		options = self.getOptions()
		self._saveCheckBoxState()
		self.__class__._qcacheVersion = self.ui.w_qcache_version.currentText()

		# build_command doesnt work with refresh, so moving to a different file while devving
		import qshot.actions.bloody_mess as bloody
		reload(bloody)

		commands = bloody._submit_cache__build_command(self._projectname, self._shitBalls,
								  options, self._env, self.ui.w_qcache_version.currentText(),
								  FLAGS, QCACHE_DEFAULT_VERSION)
		self.ui.scenePath.setPlainText('\n\n'.join(commands))
		return commands

	def _saveCheckBoxState(self): # not implemented
		self.__class__._checkBoxState = self.getOptions()
		#self._checkBoxState['dev'] = self.ui.w_beta.isChecked()

def submit_cache(entities, options=None, widget=None, show_dialog=True):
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

	shitBalls = {}
	for shot in entities:
		scenePath = animpath / shot['scenename']
		if not scenePath[-2:].lower() in ('ma', 'mb'):
			scenePath += '.ma'
		if not scenePath.exists():
			fuck, boing = scenePath.splitext()
			scenePath = fuck+'_anim'+boing
		shitBalls.setdefault(scenePath, [])
		shitBalls[scenePath].append(shot)

	if not show_dialog:
		commands = buildCommand(entities[0]['projectname'], shitBalls, options, env)
		return _do_submit(commands)
	else:
		dialog = Dialog(widget, entities[0]['projectname'], shitBalls, env, QCACHE)
		if dialog.exec_():
			commands = dialog.buildCommand()
			output = _do_submit(commands)
			if output:
				import qshot.qt.widgets.dialogs as dlgs
				textDialog = dlgs.TextDialog(widget, title='Boom Schackalacka', text='\n'.join(output))
				textDialog.resize(800, 400)
				textDialog.exec_()
	qshot.core.support.Environment.restore()

"""
def buildCommand(projectname, shitBalls, options, env, qcache_version):
	flags = [x for x in FLAGS if options.get(x) and x!='assets']
	argstring = '--' + (' --'.join(flags)) if flags else ''

	commands = []
	for scenePath, shots in sorted(shitBalls.items()):
		env = env.copy()
		env['QCACHE_VERSION'] = qcache_version or QCACHE_DEFAULT_VERSION
		submitscript = (r'{MAIN_SCRIPTDIR}\qcache\qcache-{QCACHE_VERSION}'
						r'\qcache\submit\submit_cache_to_qube.py').format(**env)
		#submitscript = "S:\pipeline\qscripts\qcache\qcache_1.6.2\scripts\submit_cache.py"

		if not os.path.exists(submitscript):
			return ["QCache %s could not be found. Please select another version" % qcache_version]

		if options.get('assets'):
			assets = options.get('assets').strip().replace(' ',',').replace(',,',',')
			assets = ' --assets %s ' % assets
		else:
			assets = ''
		cmd = [r'c:\python27\python.exe {submitscript}',
			   (' --projectname "{project}"' if qcache_version != '1.7.6' else ''),
			   ' --shots "{shots}"',
			   ' --animfile "{scene}"',
			   ' {flags}{assets}']
		cmd = ' '.join(cmd).format(submitscript = submitscript,
								   project = projectname,
								   shots =  ','.join([s['code'] for s in shots]),
								   flags = argstring,
								   scene = scenePath,
								   assets = assets)
		if qcache_version != '1.7.6':
			cmd += ' --bootstrap'
		commands.append(str(cmd))
	return commands
"""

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
				 options = {'cache': True, 'cloth': False})
