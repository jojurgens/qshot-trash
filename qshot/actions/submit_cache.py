import os
import qshot
from qshot import helpers as h
from qshot.qt import QtGui, QtCore
import qshot.qt.qthelpers as qth


class Dialog(QtGui.QDialog):
	def __init__(self, parent, projectname, shitBalls):
		super(Dialog, self).__init__(parent)
		self.setWindowTitle('Submit your Shit')
		self._shitBalls = shitBalls
		self._projectname = projectname
		import qshot.ui.submit_cache_dialog_ui as ui
		self.ui = ui.Ui_Dialog()
		self.ui.setupUi(self)
		self.ui.buttonBox.accepted.connect(self.accept)
		self.ui.buttonBox.rejected.connect(self.close)
		self.resize(525, 280)
		commands = buildCommand(projectname, shitBalls, self.get())

		for k in ('cache', 'hair', 'cloth'):
			self.ui.__dict__['submit_'+k].clicked.connect(self.buildCommand)
		self.buildCommand()

	def accept(self):
		options = self.get()
		if options.values()==[False, False, False]:
			QtGui.QMessageBox.information(parent, "Nah, that's not good enough",
		                                  "Select at least one of Cache, Cloth and Hair",
		                                  QtGui.QMessageBox.Ok)
			return
		super(Dialog, self).accept()

	def get(self):
		result = {}
		for k in ('cache', 'hair', 'cloth'):
			result[k] = qth.getValue(self.ui.__dict__['submit_'+k])
		return result

	def buildCommand(self):
		options = self.get()
		commands = buildCommand(self._projectname, self._shitBalls, options)
		commandstrs = [cmd.replace('.py', '.py\n') for cmd in commands]
		self.ui.scenePath.setPlainText('\n\n'.join(commandstrs))

def buildCommand(projectname, shitBalls, options):
	env = qshot.core.support.studio_env(projectname)
	flags = [x for x in ('cache', 'cloth', 'hair') if options.get(x)]
	argstring = '-' + (' -'.join(flags)) if flags else ''

	commands = []
	for scenePath, shots in sorted(shitBalls.items()):
		submitscript = (r'{MAIN_SCRIPTDIR}\qcache\qcache_{QCACHE_VERSION}'
	                         r'\scripts\submit_cache.py').format(**env.__dict__)
		cmd = (r'c:\python27\python.exe {submitscript}'
		       ' -project {project} -shots "{shots}" {flags} "{scene}"'
	           ).format(
	               submitscript = submitscript,
		           project = projectname,
	               shots =  ' '.join(shots),
	               flags = argstring,
	               scene = scenePath)
		commands.append(str(cmd))
	return commands

def submit_cache(entities, options=None, widget=None, show_dialog=True):
	if not len(set([x['seqname'] for x in entities]))==1:
		# fixme 2019-08-30: optionally resolve seq from shot, or fetch seqs here,
		#                   if not included in entity dict
		QtGui.QMessageBox.information(widget, 'Nope, sorry',
		                              'Can only submit cache for one sequence at a time',
		                              QtGui.QMessageBox.Ok)
		return

	import qshot.projectpaths as prp
	ppaths = prp.ProjectPaths(entities[0]['projectname'], entities[0]['seqname'])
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
		shitBalls[scenePath].append(shot['code'])

	def do_submit(shitBalls, options):
		commands = buildCommand(entities[0]['projectname'], shitBalls, options)
		output = []
		#os_env = os.environ.data.copy()
		# FUCK THIS and hardcode it until it works
		#os_env['MAYA_LOCATION'] = env.MAYA_EXE
		#os_env['MAYA_LOCATION'] = 'C:\\Program Files\\Autodesk\\Maya2019\\bin\\maya.exe'
		for cmd in commands:
			result = h.subprocess(cmd, communicate=True)
			output.extend(['\n', '-'*100, cmd, result[1]])
			if result[2]:
				output.append('ERROR:\n%s' % result[2])
		return output

	if not show_dialog:
		return do_submit(shitBalls, options)
	else:
		dialog = Dialog(widget, entities[0]['projectname'], shitBalls)
		if dialog.exec_():
			options = dialog.get()
			commands = buildCommand(entities[0]['projectname'], shitBalls, options)
			output = []

			#os_env = os.environ.data.copy()
			# FUCK THIS and hardcode it until it works
			#os_env['MAYA_LOCATION'] = env.MAYA_EXE
			#os_env['MAYA_LOCATION'] = 'C:\\Program Files\\Autodesk\\Maya2019\\bin\\maya.exe'
			for cmd in commands:
				result = h.subprocess(cmd, communicate=True)
				output.extend(['\n', '-'*100, cmd, result[1]])
				if result[2]:
					output.append('ERROR:\n%s' % result[2])

			import qshot.qt.widgets.dialogs as dlgs
			textDialog = dlgs.TextDialog(widget, title='Boom Schackalacka', text='\n'.join(output))
			textDialog.resize(800, 400)
			textDialog.exec_()

main = submit_cache

if __name__=='__main__':
	#print( buildCommand('knutsen2', 's001', {'cache': 1}))
	qapp = QtGui.QApplication([])
	submit_cache([{'code': u'q666.0_s001.0',
	               'seqname': 'q666.0',
	               'entity_type': 'Shot',
	               'scenename': 'babaababa.ma',
	               'id': 40406,
	               'projectname': u'sabeltann'},
	              {'code': u'q666.0_s002.0',
	               'seqname': 'q666.0',
	               'scenename': 'babaababa.ma',
	               'entity_type': 'Shot',
	               'id': 40407,
	               'projectname': u'sabeltann'}],
				 widget = None,
	             options = {'cache': True, 'cloth': False})
	#qapp.exec_()