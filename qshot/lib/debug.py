import os, sys
import qshot
from qshot import Path

def list_pyfiles():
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
	except Exception as err:
		if not ignore_errors:
			raise(err)

if __name__=='__main__':
	wing()

def reload_scripts():
	print '\nqshot.lib.refresh.refresh()'
	import qshot.lib.refresh
	qshot.lib.refresh.refresh(None)
	print '-'*100


def show_logwindow():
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
			string #breakpoint
		def close(self):
			pass
		def flush(self):
			pass
	sys._original_sys_stdout = sys.stdout
	sys.stdout = SwallowStdOut()


def build_debug_button(what, parent, parentLayout):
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
	build_debug_button('reload', parent, parentLayout)

def build_wing_button(parent, parentLayout=None):
	build_debug_button('reload', parent, parentLayout)


def show_stacktrace(parent, err,
                    message2='',
                    raise_exception = True, **kwargs):
	if isinstance(err, (list, tuple)):
		err = err[0]
	from qshot.lib.error_handling import stacktrace
	trace = stacktrace(err)
	print '\n'.join(trace)

	import qshot.qt.window as qtwin
	win = qtwin.MessageDialog(parent,
	                          title='Error',
	                          message = (message2 or str(err))+'\n',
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
##	for f in list_pyfiles():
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

	# find debug statements w line breaks
