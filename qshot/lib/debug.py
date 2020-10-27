import os, sys
import qshot
from qshot import Path

def __wing8(ignore_errors=True):
	"""Connect to WingIDE's debugger."""
	if os.getenv('WINGDB_ACTIVE'):
		return
	def do_IT(pth):
		try:
			print('Importing wingdbstub from %s' % pth)
			sys.path.insert(0, pth)
			import wingdbstub
			print(wingdbstub)
			wingdbstub.Ensure()
			print('Connected to Wing IDE')
			sys.path.pop(0)
		except Exception as err:
			sys.path.pop(0)
			print('Connecting to WingIDE failed:\n%s' % repr(err))
			if ignore_errors:
				return False
			else:
				raise err
		return True
	print(os.getenv('WINGHOME'))
	if os.getenv('WINGHOME'):
		# Not that WINGHOME is only set when te deugger is running.
		# So if we want to use a specific version of Wing when executing in
		# standalone Python or from Debug / Debug Environment, we need to set
		# this env var somewhere - like in Project Properties when launching as
		# external process from Wing.
		do_IT(os.getenv('WINGHOME'))
		return

	for pth in (
		#r'C:\Program Files (x86)\Wing Pro 8',
		r'C:\Program Files (x86)\Wing IDE 6.1',
        r'C:\Program Files (x86)\Wing IDE 6.0',
		r'C:\Program Files (x86)\Wing Pro 7.2',
		r'C:\Program Files (x86)\Wing Pro 7.1',
		r'C:\Program Files (x86)\Wing Pro 7.0',
        r'C:\qvisten_pipeline\programfiles\WingIDE'):
		if os.path.exists(pth):
			if do_IT(pth):
				return
	if ignore_errors:
		print('Could not find WingIDE')
	else:
		raise OSError('Could not find WingIDE')

def wing(ignore_errors=True):
	"""Connect to WingIDE's debugger."""
	if os.getenv('WINGDB_ACTIVE'):
		return
	for pth in (
		#r'C:\Program Files (x86)\Wing Pro 8',
		#r'C:\Program Files (x86)\Wing IDE 6.1',
		#r'C:\Program Files (x86)\Wing IDE 6.0',
		r'C:\Program Files (x86)\Wing Pro 7.2',
		#r'C:\Program Files (x86)\Wing Pro 7.1',
		#r'C:\Program Files (x86)\Wing Pro 7.0',
        #r'C:\qvisten_pipeline\programfiles\WingIDE'
		):
		if os.path.exists(pth):
			try:
				sys.path.insert(0, pth)
				print('Importing wingdbstub from %s' % pth)
				import wingdbstub
				print(wingdbstub)
				wingdbstub.Ensure()
				print('Connected')
				sys.path.pop(0)
				return wingdbstub
			except Exception as err:
				sys.path.pop(0)
				print('Connecting to WingIDE failed:\n%s' % repr(err))
				if ignore_errors:
					return
				else:
					raise err
	if ignore_errors:
		print('Could not find WingIDE')
	else:
		raise OSError('Could not find WingIDE')
if __name__=='__main__':
	wing()

def reload_scripts():
	"""
	Check for edited python files for modules that are live in the system. If one
	or more are found, reload the module in such a way that its new class and
	function definitions are used by all pre-existing objects in the system. This
	differs from a simple reload(module) which makes no attempt to provide the
	freshly loaded implementations of classes to objects created with a previous
	(outdated) version of the class.

	This feature allows you to make edits to a module while a program is
	running and not have to restart the program to get the new behavior in
	the system. It is particularly handy when working on large GUI
	applications where you want to update the core code in the system without
	a lengthy restart.

	Note that this very often fails to work when refreshing modules that contain
	parent classes that live in different modules. This is partuclarly the case
	with PyQt/PySide derrived classes.

	*Copyright (c) 2005, Enthought, Inc. - BSD License*
	"""
	print '\nqshot.lib.refresh.refresh()'
	import qshot.lib.refresh
	qshot.lib.refresh.refresh(None)

	# Some Qshot modules are imported by magic and then cached, so need
	# to clear the cache as well
	import qshot.core.support
	qshot.core.support._MODULES.clear()
	print '-'*100

def swallow_stdout():
	"""
	Disable stdout (printing). This is reccomended when running with Pythonw,
	as printing can sometimes cause 'Bad File Descriptor' errors.
	"""
	class SwallowStdOut:
		def write(self, string):
			pass
		def close(self):
			pass
		def flush(self):
			pass
	sys._original_sys_stdout = sys.stdout
	sys.stdout = SwallowStdOut()


def build_debug_button(what, parent, parentLayout):
	"""
	Create Qt buttons that can be added to any gui for Wing debug, reloading
	scripts and showing the log window."""
	import qshot_deploy
	import qshot.qt.qtwidgets as qtw
	import qshot.icons2 as qicons
	tips = {
	    'wing': 'Debug: Connect to WingIde',
	    'reload': ('Debug: Reload all scripts that have changed since the current session was started. '
	               'Please note that this may cause errors that will require a restart'),
	    'log': 'Show LogWindow. Logging must be enabled in qshot.logging'
	}
	icons = {
	    'wing': qicons.apps.wing_ide.QIcon,
	    'reload': qicons.actions.refresh.getQIcon(),
	    'log': qicons.Icon(qshot_deploy.SYS_PATH['logview'],
						   'logview/ui/atagar.com__section_devLog.png').QIcon}
	signal = {
	    'wing': wing,
	    'reload': reload_scripts,
	    'log': lambda *x: show_logwindow()}

	button = qtw.FlatHoverButt2(parent, icon=icons[what],
	                            flat=True, fixedSize=(30, 16),
	                            tip = tips[what],
	                            parentLayout = parentLayout,
	                            clicked = signal[what])
	return button


def build_reload_button(parent, parentLayout=None):
	return build_debug_button('reload', parent, parentLayout)

def build_wing_button(parent, parentLayout=None):
	return build_debug_button('wing', parent, parentLayout)

def build_logwindow_button(parent, parentLayout=None):
	return build_debug_button('log', parent, parentLayout)

def show_logwindow(level=10):
	import logging
	logging.getLogger('qshot').setLevel(level)
	os.startfile(qshot_deploy.SYS_PATH['logview'] + '/logview/MAIN.pyw')
	#qshot.loggers2.showWindow(level=qshot.loggers2.DEBUG)

def build_debugbar(parent, app=None):
	from qshot.qt import QtGui, QtCore, Qt
	import qshot.qt.qtwidgets2 as qtw2
	import qshot.qt.qthelpers as qth
	import qshot.icons2 as qicons
	from qshot.lib.debug import build_reload_button, build_wing_button

	class DebugBar(QtGui.QFrame):
		def __init__(self, parent, app):
			super(DebugBar, self).__init__(parent)
			if app:
				self.app18 = qshot.connect_app2018(self, app)

			with qtw2.HBoxLayout(margins=0) as self.buttonLayout:
				self.setLayout(self.buttonLayout)
				self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
															QtGui.QSizePolicy.Fixed))

				qtw2.PushButton(self, fixedSize=(20,29), flat = True,
					                icon = qicons.icons.info_12,
									toolTip = 'Debug: Show all names of all gui widget as tooltips',
					                clicked = lambda: qth.addWidgetToolTips(parent))

				if app:
					qtw2.PushButton(self, fixedSize=(20,29), flat = True,
					                icon = qicons.actions.save_grey,
					                clicked = self.app18.preferences2018.save_preferences)
				build_reload_button(self, self.buttonLayout)
				build_wing_button(self, self.buttonLayout)
				build_logwindow_button(self, self.buttonLayout)
	return DebugBar(parent, app)


def show_stacktrace(parent, err,
                    message2='',
                    raise_exception = True,
                    message = '', **kwargs):
	"""Show a Qt window with stacktrace extracted from given exception"""
	# FIXME: Confusing and messy arguments for deciding what text to show, and
	# whether to show repr of actual error
	if isinstance(err, (list, tuple)):
		err = err[0]
	from qshot.lib.error_reporting import stacktrace
	trace = stacktrace(err)
	print '\n'.join(trace)

	import qshot.qt.window as qtwin
	win = qtwin.MessageDialog(parent,
	                          title='Error',
	                          message = message or str(err),
	                          text='\n'.join(trace),
	                          message2 = message2,
	                          showDetails = kwargs.get('showDetails', False),
	                          showOk = kwargs.get('showOk', True),
	                          showYes = kwargs.get('showYes', False),
	                          showCancel = kwargs.get('showCancel', False),  **kwargs)
	win.show()
	if raise_exception:
		raise type(err), err, sys.exc_info()[2]

def simple_traceback(show_path=True):
	import traceback
	tb = [x for x in traceback.extract_stack()
          if ('Wing' not in x[0]
	          and 'wingide' not in x[0]
	          and x[2] not in ('simple_traceback', 'report_rollbar_message',
	                           'report_message', 'show_error'))]
	simpletrace = []
	for x in tb: # x = tb[0]
		if not show_path:
			filename = os.path.split(x[0])[-1].replace('.py','')
		else:
			filename = 'qshot/'+x[0].replace('\\', '/').split('/qshot/')[-1]
		simpletrace.append('{filename} {line} {func}'
	                       .format(filename=filename, line=x[1], func=x[2]))
	return simpletrace

def list_callable(filename, public_only=True, print_names=False, all_string=False):
	"""http://stackoverflow.com/questions/139180/listing-all-functions-in-a-python-module"""
	# print sorted([x[0] for x in list_callable(r'c:\qvisten_pipeline\qshot-dev\qshot\lib\debug.py')])

	import ast
	import sys
	def top_level_functions(body):
		return (f for f in body
		        if isinstance(f, ast.FunctionDef) or isinstance(f, ast.ClassDef))

	def parse_ast(filename):
		with open(filename, "rt") as file:
			return ast.parse(file.read(), filename=filename)

	tree = parse_ast(filename)
	result = []
	for func in top_level_functions(tree.body):
		if public_only is False or not func.name.startswith('_'):
			result.append((func.name,func))
	if print_names:
		if all_string:
			print '__all__ = %s' % sorted([o[0] for o in result])
		else:
			print sorted([o[0] for o in result])
	return result

def pprintTooltip(widget, data, hello):
	"""Add a prettyprinted tooltip to Qt widget."""
	if not qshot.DEBUGMODE:
		return
	import pprint
	try:
		widget.setToolTip('<pre>%s\n%s</pre>' % (pprint.pformat(data), hello))
	except Exception as err:
		widget.setToolTip('_set_pprintTooltip error: %s>' % repr(err))


def typecheck(value, objtype, required=False, name=''):
	if value in (None,'') and required:
		raise qshot.exc.ArgumentError('Required argument is None')
	elif value and not isinstance(value, objtype):
		raise TypeError('Argument is %s - expected %s' % (type(value), objtype))
# Various data used when debugging stuff
ANIMALS = '''aardvark alligator anteater antelope ape armadillo ass baboon
	badger bat bear beaver bighorn bison boar buffalo bull bunny burro camel
	canary cat chameleon chamois cheetah chimpanzee chinchilla chipmunk cow
	coyote crocodile crow deer dingo doe dog donkey dromedary duckbill
	elephant elk fawn ferret finch fish fox frog gazelle giraffe gnu goat
	gopher gorilla grizzly@bear ground@hog guanaco guinea@pig hamster hare
	hedgehog hippopotamus hog horse hyena ibex iguana impala jackal jaguar
	jerboa kangaroo kid kitten koala koodoo lamb lemur leopard lion lizard
	llama lovebird lynx mandrill mare mink mole mongoose monkey moose
	mountain@goat mouse mule musk@deer musk@ox muskrat mustang mynah@bird
	newt ocelot opossum orangutan otter ox panda panther parakeet parrot
	peccary pig platypus polar pony porcupine porpoise prairie@dog puma
	puppy rabbit raccoon ram rat reindeer reptile rhinoceros salamander seal
	sheep silver@fox skunk sloth snake springbok squirrel stallion steer
	tapir tiger toad turtle walrus warthog waterbuck weasel whale wildcat
	wolf wolverine wombat woodchuck'''
ANIMALS = ANIMALS.replace('\n', ' ').split(' ')
ANIMALS = sorted([w.strip().replace('@',' ') for w in ANIMALS if w], key=str.lower)

THINGS = ['accessories', 'accessory', 'airplane', 'animal', 'appliance',
          'architecture', 'background', 'bike', 'building', 'car', 'cargo',
          'cartoon_animal', 'cartoon_human', 'Character', 'city', 'clothes', 'comp',
          'electronics', 'environment', 'exterior', 'extra', 'food', 'furniture',
          'hero', 'hospital', 'human', 'instrument', 'interior', 'kitchen',
          'kitchenware', 'leisure', 'liquid', 'lowpoly', 'machine', 'main',
          'medical', 'minor', 'misc', 'money', 'nature', 'none', 'robot', 'scene',
          'setdress', 'stationary', 'stationery', 'tool', 'toy', 'trash',
          'vegetation', 'vehicle', 'weapon']