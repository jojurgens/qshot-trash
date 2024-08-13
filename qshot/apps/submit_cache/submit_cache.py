from __future__ import absolute_import
import os, sys

# Attempt to import a custom module; adjust sys.path dynamically if necessary
try:
	import qshot
except ImportError:
	# Dynamically adjust sys.path to find the qshot module
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)
	import qshot

# Main entry point for running the script directly
if __name__ == '__main__':
	import qshot.apps.submit_cache as sub
	sub._demo()  # Run demonstration of cache submission
	sys.exit(0)  # Exit the script after the demo

from qshot import Path, helpers as h
from qshot.qsix import reload
from qshot.qt import QtGui
from .config import COMMAND_FLAGS, _RUN_IN_SUBPROCESS
from . import config

# Attempt to import a module relative to the current package; handle Python 3 ImportError
try:
	from . import submit_cache_gui as gui
except ValueError:
	# Adjust sys.path to import module in a Python 3 environment
	sys.path.insert(0, '../')
	from submit_cache import submit_cache_gui as gui  # Ignore type checking
	sys.path.pop(0)

FLAGS = ('cache', 'assetsim', 'runup', 'groom', 'assets',
		 'stichGroom', 'stichAssetsim', 'args')

_RUN_IN_SUBPROCESS = False  # Configuration flag to control subprocess execution

QCACHE_DEFAULT_VERSION = '1.8.12'  # Default version of the cache, might be overridden by env settings

def submit_cache(
	    entities, # type: list[dict]
	    widget=None, # type: QtGui.QWidget
	    #app=None,
	    #show_dialog=True,
	    show_question=False,
	    message='',
	    **swallow
	):
	"""
	Constructs command for submitting cache jobs for given list of entities,
	and calls corresponding scripts in QCache.

	If running in gui mode, passes data on to the dialog widget, which again
	calls this function with `show_dialog=False` when user hits okay.
	"""
	if not len(set([x['seqname'] for x in entities])) == 1:
		# fixme 2019-08-30: optionally resolve seq from shot, or fetch seqs here,
		#				   if not included in entity dict
		QtGui.QMessageBox.information(
			widget, 'Nope, sorry',
			'Can only submit cache for one sequence at a time',
			QtGui.QMessageBox.Ok
		)
		return

	projectname = entities[0]['project']['code']

	# Qshot doesn't normally use the Studio packlage. Init a temporary studio environment
	# in order to grab the data we need, such as QCache path and version.
	env = qshot.core.support.Environment.get(
		'maya', projectname, very_stupid_maya_qshot_hack=True
	)
	env = (os.environ._data if qshot._PY3 else os.environ.data).copy()

	import studio.environment.config.packages as pkg # type: ignore
	reload(pkg)

##	QCACHE = pkg.QCACHE
	qshot.core.support.Environment.restore()  # Restore original environment settings

	from qshot.filesys.path_template import PathTemplate
	from qshot.filesys import constants as ppk
	ppaths = PathTemplate(projectname, entities[0]['seqname'])  # Path templates for file locations
	animpath = ppaths._ppget(ppk.ANIMDIR)  # Retrieve animation directory path

	maya_scenes = {}  # Dict to hold Maya scene paths and related shots
	for shot in entities:
		# Construct full path to Maya scene
		scenePath = Path(animpath, shot['scenename'])
		if not scenePath[-2:].lower() in ('ma', 'mb'):
			scenePath += '.ma'
		if not scenePath.exists():
			# Adjust path if file does not exist
			ding, dong = scenePath.splitext()
			scenePath = ding + '_anim' + dong
		# Group shots by scene path
		maya_scenes.setdefault(scenePath, []).append(shot)

	# If running in GUI mode, show the dialog and proceed based on user interaction
	dialog = gui.SubmitCacheDialog(
		parent = widget,
		projectname = entities[0]['projectname'],
		mayaScenes = maya_scenes,
		env = env,
		qcache_config = pkg.QCACHE,
		showQuestion = show_question,
	    flags = FLAGS,
		buildCommandCallable = build_commands,
		submitCallable = _do_submit(commands),
		message = message
	)
	if dialog.exec_():  # User confirmed the dialog
		commands = dialog.getCommand()  # Retrieve commands from dialog
		output = _do_submit(commands)  # Execute the commands
		if output:
			# Show output in a text dialog
			import qshot.qt.widgets.dialogs as dlgs
			textDialog = dlgs.TextDialog(
				widget, title='Boom Schackalacka',
				text='\n'.join(output)
			)
			textDialog.resize(800, 400)
			textDialog.exec_()  # Display the dialog

	# Restore environment after operation (haven't we already done this?)
	qshot.core.support.Environment.restore()

# Further functions for building commands and handling submissions are defined below...


def build_commands(projectname, maya_scenes, options, env, qcache_version):
	# Filter relevant flags from options that are neither 'assets' nor 'args',
	#then concatenate flags into a command line string
	argstring = '--' + (' --'.join(flags)) if flags else ''
	del flags

	# Initialize variables for additional command line arguments
	assets = args = ''
	# Format and add assets to the command if provided
	if options.get('assets'):
		assets = options['assets'].strip().replace(' ', ',').replace(',,', ',')
		assets = ' --assets %s ' % assets

	# Add custom arguments to the command if provided
	if options.get('args'):
		args = options['args'].strip()

	# List to store all constructed commands
	commands = []

	# Iterate over each scene and its associated shots to build individual commands
	for scenePath, shots in sorted(maya_scenes.items()):
		# Join all shot codes for a scene into a single string
		shots = ','.join([s['code'] for s in shots])
		# Copy the environment and update with the specific cache version
		env = env.copy()
		env['QCACHE_VERSION'] = qcache_version
		# Construct the path to the submission script
		submitscript = (
			r'{MAIN_SCRIPTDIR}\qcache\qcache-{QCACHE_VERSION}'
			r'\qcache\submit\submit_cache_to_qube.py'
			).format(**env)

		# Return an error message if the script does not exist
		if not os.path.exists(submitscript):
			return [
				"QCache %s could not be found. Please select another version"
				% qcache_version
			]

		# Format the complete command including all parts
		cmd = [
			r'c:\python27\python.exe {submitscript}',
			(' --projectname "{projectname}"' if qcache_version != '1.7.6' else ''),
			' --shots "{shots}"',
			' --animfile "{scenePath}"',
			' --bootstrap {argstring} {assets} {args}'
		]
		cmd = ' '.join(cmd).format(**locals())
		commands.append(str(cmd))
	return commands  # Return the list of commands

def _do_submit(commands):
	# List to store outputs of command execution
	output = []

	# Execute each command
	for cmd in commands:
		print(cmd)  # Print command for tracking or debugging
		# Execute the command using subprocess if configured to run in a subprocess
		if _RUN_IN_SUBPROCESS:
			result = h.subprocess(cmd, communicate=True)
			# Collect standard output and append it with command and separator
			output.extend(['\n', '-'*100, cmd, result[1]])
			if result[2]:  # Append any errors to the output
				output.append('ERROR:\n%s' % result[2])
		else:
			# Execute the command using a system call in a new window
			os.system('start ' + cmd)
	return output  # Return the collection of outputs

def _demo():
	# Initialize a Qt application for the GUI
	qapp = QtGui.QApplication([])
	# Set up a demo application instance with specific configurations
	#app = qshot.core.DemoApplication(id_2018=[qshot.__id2__, 'Demo/SubmitCache'])
	# Call the submit_cache function with demo data
	submit_cache(
		[{
			'code': u'q999.0_s001.0',  # Unique identifier for the cache item
			'seqname': 'q999.0',  # Sequence name associated with the cache
			'entity_type': 'Shot',  # Type of entity being cached
			'project': qshot.config.default_projects['fullgass'],  # Project configurations
			'scenename': 'q999.0_anim.ma',  # Name of the scene file
			'id': 59323,  # Unique ID for tracking or reference
			'projectname': u'fullgass',  # Name of the project
		}],
		widget=None,  # GUI widget if any (None if running headless)
		show_dialog=True,  # Whether to show dialog boxes during execution
		#app=app,  # Application context
		options={'cache': True, 'cloth': False},  # Options affecting the caching behavior
	)
