import os, sys
import qshot
from qshot import Path


class ErrorLogger(object):
	"""
	RollBar is an online error logging eror tracking tool, that Qvisten currently
	has a subscription to. We can use this to log errors and messages from any program.

	Support for other loggers may be added in the future

	This class is a simplified version of Qshot's RollBar implementation.
	This does not replace sys.excepthook, and allows multiple instances with
	different names. Feel free to roll your own (ha!) if yo dont't wanna depend
	on the Qshot version.
	"""
	_ROLLBAR_ACCESS_TOKEN = 'f976dc84a1d047af9051fe37d5dbaf1f'

	# Seriously! I managed to write this exact same class TWICE in two weeks!
	def __init__(self, environment):
		self.environment = environment
		self.rollbar = None

	def _connect(self):
		if self.rollbar:
			warnings.warn('Rollbar already inited')
			return
		import qshot
		if qshot.ROOT_EXTERNAL not in sys.path:
			sys.path.append(qshot.ROOT_EXTERNAL)

		import rollbar
		rollbar.init(self._ROLLBAR_ACCESS_TOKEN, self.environment)
		self.rollbar = rollbar


	def report_exception(self, exc_info=None, extra_data=None,
	                     request=None, payload_data=None, level=None,
	                     print_=False, return_all_data=False):
		"""
		Reports an exception to Rollbar, using exc_info (from calling sys.exc_info())

		Args:
		    exc_info (str): Optional, should be the result of calling sys.exc_info().
			    If omitted, sys.exc_info() will be called here.
		    request (object): Optional, a WebOb or Werkzeug-based request object.
		    extra_data (dict): Optional, will be included in the 'custom' section of the payload
		    payload_data (dict): Optional, dict that will override values in the final payload
		        (e.g. 'level' or 'fingerprint')
		::

		    logger = ErrorLogger('Test')
		    try:
		        do_something()
		    except:
		        logger.report_exception()
		"""
		if not self.rollbar:
			self._connect()
		if print_:
			print('{0}\nROLLBAR EXCEPTION\n{1}\n{0}'.format('-'*100, exc_info))
		result = self.rollbar.report_exc_info(exc_info, extra_data=extra_data)
		return result if return_all_data else result['uuid']

	def report_message(self, message, level='info', extra_data=None,
	                   request=None, payload_data=None):
		"""
		Reports an arbitrary string message to Rollbar.

		Args:
		   message (str): the string body of the message
		   level (str): level to report at. One of: 'critical', 'error', 'warning', 'info', 'debug'
		   request: Optional, the request object for the context of the message
		   extra_data: Optional, dictionary of params to include with the message. 'body' is reserved.
		   payload_data: Optional, param names to pass in the 'data' level of the payload; overrides defaults.
		::
		   logger = ErrorLogger('Test')
		   logger.report_message('Hey there, Boogie Bear', level='info')
		"""
		if not self.rollbar:
			self._connect()
		result = self.rollbar.report_message(message, level, request, extra_data, payload_data)
		return result if return_all_data else result['uuid']

if __name__=='__main__':
	logger = ErrorLogger('Test')
	logger.report_message('Hey there, Boogie Bear', level='info')

	try:
		billy_boing
	except:
		b = logger.report_exception()


def _list_pyfiles():
	IGNORE_DIRS = ('ui','checkpoints','gmail','omnibar','tank', 'conform',
	               'qcut','spyder','_fake_pymel', 'projects', 'projexui')
	IGNORE_STRINGS = ('docs','deprecated',' Copy','trash','simpleGrid')

	for f in Path('C:\qvisten_pipeline\qshot-dev\qshot').walk('*.py'):
		if any(['\\%s\\'%x in f for x in IGNORE_DIRS])\
		   or any([x in f for x in IGNORE_STRINGS]):
			continue
		if f.endswith('.py'):
			yield f


def wing(ignore_errors=True):
	"""Connect to WingIDE's debugger."""
	import traceback
	#for t in traceback.extract_stack():
	#	print t
	if 'wingide' in traceback.extract_stack()[0][0].lower():
		return

	try:
		if os.path.exists(r'C:\qvis22ten_pipeline\programfiles\WingIDE'):
			if r'C:\qvisten_pipeline\programfiles\WingIDE' not in sys.path:
				os.environ['WINGHOME']='C:\qvisten_pipeline\programfiles\WingIDE'
				sys.path.insert(0,r'C:\qvisten_pipeline\programfiles\WingIDE')
			import wingdbstub
			wingdbstub.Ensure()
		else:
			pth = r'C:/Program Files (x86)/Wing IDE 6.0'
			if not os.path.exists(pth):
				raise UserWarning('Wing IDE is not installed')
			#os.environ['WINGHOME'] = pth

			#os.environ['WINGHOME'] = pth
			#os.environ['WINGDB_HOSTPORT'] = 'localhost:50005'
			#print "os.environ['WINGHOME']: %s" % os.environ['WINGHOME']

			if not any(['Wing Ide' in x for x in sys.path]):
				sys.path.append(pth)
			import wingdbstub
			wingdbstub.Ensure()
			return wingdbstub
	except Exception as err:
		if not ignore_errors and 'qshot-dev' not in __file__:
			raise(err)
		print('Connecting to Wing failed')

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
	print '-'*100


def show_logwindow():
	"""Show the funky Qt LogWIndow"""
	import qshot.loggers
	qshot.loggers.LOGGING = True
	import subprocess
	subprocess.Popen('"%s" "%s/logview/logview3.pyw"' % (qshot.PYTHONW, qshot.ROOT_EXTERNAL))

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
	import qshot.qt.qtwidgets as qtw
	import qshot.icons2 as qicons
	tips = {
	    'wing': 'Connect to WingIde 6',
	    'reload': ('Reload all scripts that have been changed since %s was started. '
	               'Please note that this quite often will not work, and may cause '
	               'errors that will require a restart'),
	    'log': 'Show LogWindow. Logging must be enabled in qshot.logging'
	}
	icons = {
	    'wing': qicons.Icon(r"C:\qvisten_pipeline\qshot\qshot\apps\qtray\icons\wingIDE.png").QIcon,
	    'reload': qicons.actions.refresh.getQIcon(),
	    'log': qicons.Icon(r"C:\qvisten_pipeline\qshot-dev\external\logview\atagar.com__section_devLog.png").QIcon}
	signal = {
	    'wing': wing,
	    'reload': reload_scripts,
	    'log': lambda *x: os.startfile(qshot.ROOT_EXTERNAL+ '/logview/logview3.pyw')}

	button = qtw.FlatHoverButt2(parent, icon=icons[what],
	                            flat=True, fixedSize=(30, 16),
	                            tip = tips[what],
	                            parentLayout = parentLayout,
	                            clicked = signal[what])
	return button


def build_reload_button(parent, parentLayout=None):
	return build_debug_button('reload', parent, parentLayout)

def build_wing_button(parent, parentLayout=None):
	return build_debug_button('reload', parent, parentLayout)


def show_stacktrace(parent, err,
                    message2='',
                    raise_exception = True,
                    message = '', **kwargs):
	"""Show a Qt window with stacktrace extracted from given eception"""
	if isinstance(err, (list, tuple)):
		err = err[0]
	from qshot.lib.error_handling import stacktrace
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

##def literal_eval(node_or_string):
##	"""
##	Safely evaluate an expression node or a string containing a Python
##	expression.  The string or node provided may only consist of the following
##	Python literal structures: strings, numbers, tuples, lists, dicts, booleans,
##	and None.
##	"""


def simple_traceback():
	import traceback
	tb = [x for x in traceback.extract_stack()
          if 'Wing IDE' not in x[0] and 'wingide' not in x[0]]
	simpletrace = []
	for x in tb: # x = tb[0]
		filename = os.path.split(x[0])[-1].replace('.py','')
		simpletrace.append('{filename} {line} {func}'
	                       .format(filename=filename, line=x[1], func=x[2]))
	return simpletrace

def list_callable(filename, public_only=False, print_names=False, all_string=False):
	"""http://stackoverflow.com/questions/139180/listing-all-functions-in-a-python-module"""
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
	import pprint
	try:
		widget.setToolTip('<pre>%s\n%s</pre>' % (pprint.pformat(data), hello))
	except Exception as err:
		widget.setToolTip('_set_pprintTooltip error: %s>' % repr(err))



##IMPORTS = []
##import inspect
##def _track_imports():
##  import __builtin__
##  original_import_builtin = __builtin__.__import__
##  def newimp(name, *x):
##    tm = time.time()
##    caller = inspect.currentframe().f_back
##    imported = original_import_builtin(name, *x)
##    IMPORTS.append([time.time()-tm, name, caller.f_globals.get('__name__')])
##    #print round(time.time()-tm, 3), name, caller.f_globals.get('__name__')
##    return imported
##
##  __builtin__.__import__ = newimp
##
##if __name__=='__main__':
##  _track_imports()
##
##  import projex.sorting
##  import projex.enum
##  import projex.text
##
##  import projexui.resources
##  import projexui.xexporter
##  ##from projexui.widgets.xpopupwidget import XPopupWidget
##  import projexui.xpainter
##  from projexui.widgets.xtreewidget import *
##
##  for import_time, name, caller in sorted(IMPORTS):
##    print round(import_time, 3), name, caller

##if __name__=='__main__':
##	for f in __list_pyfiles():
##		text = f.read()
##		has_log = False
##		debug_lines = []
##		for i, line in enumerate(f.lines()):
##			starts = ['self.__debug','self.__info','self._debug','self.__log']
##			linex = line.strip()
##			if any([linex.startswith(x) for x in starts]):
##				has_log = True
##				if not linex.endswith(')'):
##					debug_lines.append([i, linex])
##		if debug_lines:
##			print f
##			for lineno, text in debug_lines:
##				print lineno, text
##			print '-'*100


if __name__=='__main__':
	list_callable(r"c:\qvisten_pipeline\qshot-dev\qshot\qgrid2\model.py", True, True, True)

##if __name__=='__main__':
##	from inspect import getmembers, isfunction, isclass
##	import activity as mod
##	print [o[0] for o in getmembers(mod) if (isfunction(o[1] or isclass(o[1])) and not o[0].startswith('_'))]
####	import qshot.lib.helpers as h
####	print sorted([k for k,x in globals().items()
####	              if not k.startswith('_') and callable(x) and k not in ('Path','ProjectCache')])

# various data used when debugging stuff

ANIMALS = '''aardvark alligator anteater antelope ape armadillo ass baboon
	badger bat bear bear beaver bighorn bison boar buffalo bull bunny burro camel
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


# find debug statements w line breaks. Patyly outdated, since we now use self.log.debug/self._log.debug, not self.__debug
##if __name__=='__main__':
##	for f in __list_pyfiles():
##		text = f.read()
##		has_log = False
##		debug_lines = []
##		for i, line in enumerate(f.lines()):
##			starts = ['self.__debug','self.__info','self._debug','self.__log']
##			linex = line.strip()
##			if any([linex.startswith(x) for x in starts]):
##				has_log = True
##				if not linex.endswith(')'):
##					debug_lines.append([i, linex])
##		if debug_lines:
##			print f
##			for lineno, text in debug_lines:
##				print lineno, text
##			print '-'*100

if __name__=='__main__':
	wingdbstub = wing(False)
	wingdbstub