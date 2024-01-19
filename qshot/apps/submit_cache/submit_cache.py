from __future__ import print_function, absolute_import
import os, sys

try:
	import qshot
except ImportError:
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)
	import qshot

from qshot import Path, helpers as h
from qshot.qsix import reload
from qshot.qt import QtGui

try:
	from . import submit_cache_gui as gui
except ValueError:
	# Fuck Python 3
	sys.path.insert(0, '../')
	from submit_cache import submit_cache_gui as gui # type: ignore
	sys.path.pop(0)

_RUN_IN_SUBPROCESS = False
FLAGS = ('cache', 'assetsim', 'runup', 'groom', 'assets',
		 'stichGroom', 'stichAssetsim', 'args')

QCACHE_DEFAULT_VERSION = '1.8.12' # I think this is overriden by studio.env setting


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
	env = (os.environ._data if qshot._PY3 else os.environ.data).copy()
	import studio.environment.config.packages as pkg
	reload(pkg)
	QCACHE = pkg.QCACHE
	qshot.core.support.Environment.restore()

	from qshot.filesys.path_template import PathTemplate
	from qshot.filesys import constants as ppk
	ppaths = PathTemplate(projectname, entities[0]['seqname'])
	animpath = ppaths._ppget(ppk.ANIMDIR)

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
		dialog = gui.SubmitCacheDialog(widget, entities[0]['projectname'],
									   maya_scenes, env, QCACHE,
									   showQuestion=show_question,
									   flags=FLAGS,
									   buildCommandCallable=build_commands,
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
			   ' --bootstrap {argstring} {assets} {args}']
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

def _demo():
	qapp = QtGui.QApplication([])
	app = qshot.core.DemoApplication(id_2018=[qshot.__id2__,'Demo/SubmitCache'])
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

if __name__=='__main__':
	_demo()