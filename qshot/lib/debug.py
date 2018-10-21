import os, sys
import qshot
from qshot import Path


def wing(ignore_errors=True):
	"""Connect to WingIDE's debugger."""
	try:
		if os.path.exists(r'C:\qvisten_pipeline\programfiles\WingIDE'):
			if r'C:\qvisten_pipeline\programfiles\WingIDE' not in sys.path:
				os.environ['WINGHOME']=r'C:\qvisten_pipeline\programfiles\WingIDE'
				sys.path.insert(0,r'C:\qvisten_pipeline\programfiles\WingIDE')
			import wingdbstub
			wingdbstub.Ensure()
		else:
			pth = r'C:/Program Files (x86)/Wing IDE 6.0'
			if not os.path.exists(pth):
				raise UserWarning('Wing IDE is not installed')

			##os.environ['WINGHOME'] = pth
			##os.environ['WINGDB_HOSTPORT'] = 'localhost:50006'
			##os.environ['WINGDB_ATTACHPORT'] = '50016'
			##print "os.environ['WINGHOME']: %s" % os.environ['WINGHOME']

			if not any(['Wing Ide' in x for x in sys.path]):
				sys.path.append(pth)
			import wingdbstub
			wingdbstub.Ensure()
			return wingdbstub
	except Exception as err:
		if not ignore_errors and 'qshot-dev' not in __file__:
			raise(err)
		print('Connecting to Wing failed', repr(err))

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
	    'log': qicons.Icon( qshot.ROOT_EXTERNAL+r"\logview\ui\atagar.com__section_devLog.png",).QIcon}
	signal = {
	    'wing': wing,
	    'reload': reload_scripts,
	    'log': lambda *x: os.startfile(qshot.ROOT_EXTERNAL+ '/logview/MAIN.pyw')}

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

def build_debugbar(parent, app):
	from qshot.qt import QtGui, QtCore, Qt
	import qshot.qt.qtwidgets2 as qtw2
	import qshot.qt.qthelpers as qth
	import qshot.icons2 as qicons
	from qshot.lib.debug import build_reload_button, build_wing_button

	class DebugBar(QtGui.QFrame):
		def __init__(self, parent, app):
			super(DebugBar, self).__init__(parent)
			self.app18 = qshot.connect_app2018(self, app)
			self.setToolTip('fg31a3')
			with qtw2.HBoxLayout(margins=0) as self.buttonLayout:
				self.setLayout(self.buttonLayout)
				self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
					                                           QtGui.QSizePolicy.Fixed))

				qtw2.PushButton(self, fixedSize=(20,29), flat = True,
					                icon = qicons.icons.info_12,
					                clicked = lambda: qth.addWidgetToolTips(parent))

				#self.setMaximumWidth(190)

				#qtw2.PushButton(self, flat = True,
				#                    fixedSize = (18, 18),
				#                    icon = qicons.actions.duplicate_window.getQIcon(),
				#                    clicked = self._startNew)

				qtw2.PushButton(self, fixedSize=(20,29), flat = True,
					                icon = qicons.actions.save_grey,
					                clicked = self.app18.preferences2018.save_preferences)
				build_reload_button(self, self.buttonLayout)
				build_wing_button(self, self.buttonLayout)
	return DebugBar(parent, app)


def show_stacktrace(parent, err,
                    message2='',
                    raise_exception = True,
                    message = '', **kwargs):
	"""Show a Qt window with stacktrace extracted from given eception"""
	# FIXME: Confusing and messy arguments for deciding what text to show, and
	# whether to show repr of actual error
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

##def list_callable2(filepath):
##	import imp
##	module = imp.load_source('module', __file__)
##
##	def _do_print(module):
##		md = module.__dict__
##		names = [md[c].__name__ for c in md
##	             if (callable(md[c])
##	                 and md[c].__module__ == module.__name__
##	                 and md[c].__name__[0]!='_')]
##		print module.__name__, '-', ', '.join(sorted(names))
##		return sorted(names)
##
##	globs = globals().copy()
##	for k in sorted(globs.keys()):
##		v = globs[k]
##		if k!='_do_print' and not k.startswith('_'):
##			try:
##				_do_print(v)
##			except AttributeError:
##				pass


def pprintTooltip(widget, data, hello):
	"""Add a prettyprinted tooltip to Qt widget."""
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

##if __name__=='__main__':
##	from inspect import getmembers, isfunction, isclass
##	import activity as mod
##	print [o[0] for o in getmembers(mod) if (isfunction(o[1] or isclass(o[1])) and not o[0].startswith('_'))]
####	import qshot.lib.helpers as h
####	print sorted([k for k,x in globals().items()
####	              if not k.startswith('_') and callable(x) and k not in ('Path','ProjectCache')])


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

KNUTSEN_SEQS = [
    {'status': u'rej', 'code': u'q001.0', 'id': 1680L, 'title': u'Intro tunnel - K L appear'},
    {'status': u'wish', 'code': u'q002.0', 'id': 2045L, 'title': u'Grevling i taket'},
    {'status': u'wish', 'code': u'q002.5', 'id': 1677L, 'title': u'Go to bed'},
    {'status': u'fin', 'code': u'q003.0', 'id': 1682L, 'title': u'Trainyard action, A leaves on train'},
    {'status': u'wish', 'code': u'q004.0', 'id': 1689L, 'title': u'A on train - hit by light'},
    {'status': u'wish', 'code': u'q005.0', 'id': 1672L, 'title': u'Wake up and fight'},
    {'status': u'fin', 'code': u'q006.0', 'id': 1673L, 'title': u'Into tunell w flash lights'},
    {'status': u'fin', 'code': u'q008.0', 'id': 1852L, 'title': u'Amanda awakes'},
    {'status': u'fin', 'code': u'q008.4', 'id': 1853L, 'title': u'Rocking chair'},
    {'status': u'wish', 'code': u'q008.7', 'id': 1854L, 'title': u'KL decide to help A'},
    {'status': u'ip', 'code': u'q009.0', 'id': 2318L, 'title': u'Intro of Bergen'},
    {'status': u'fin', 'code': u'q010.0', 'id': 1679L, 'title': u'R falls down stairs'},
    {'status': u'ip', 'code': u'q011.0', 'id': 2001L, 'title': u'Ras enters lab with RoPzFe'},
    {'status': u'wish', 'code': u'q012.0', 'id': 1683L, 'title': u'KL packing draisine'},
    {'status': u'ip', 'code': u'q014.0', 'id': 2361L, 'title': u'God Morgen Norge'},
    {'status': u'fin', 'code': u'q015.0', 'id': 1851L, 'title': u'KL brag about saving'},
    {'status': u'fin', 'code': u'q015.5', 'id': 1671L, 'title': u'On draisine in tunell'},
    {'status': u'wish', 'code': u'q016.0', 'id': 1674L, 'title': u'Train chase 1'},
    {'status': u'rev', 'code': u'q016.5', 'id': 1675L, 'title': u'Train chase 2, railroad shift'},
    {'status': u'ip', 'code': u'q017.0', 'id': 2374L, 'title': u'K forgot breaks'},
    {'status': u'ip', 'code': u'q017.5', 'id': 2375L, 'title': u'INT train PizzRor see draisine'},
    {'status': u'paused', 'code': u'q018.0', 'id': 2376L, 'title': u'train crash PizzRor follow tracks'},
    {'status': u'rev', 'code': u'q019.0', 'id': 2092L, 'title': u'Draisine has no breaks'},
    {'status': u'ip', 'code': u'q020.0', 'id': 2519L, 'title': u'Draisine lands enters whale'},
    {'status': u'paused', 'code': u'q021.0', 'id': 2422L, 'title': u'Whale intestine after entry'},
    {'status': u'paused', 'code': u'q022.0', 'id': 2423L, 'title': u' Roret Pizz on hill top'},
    {'status': u'ip', 'code': u'q023.0', 'id': 2424L, 'title': u'Whale intesine shark'},
    {'status': u'paused', 'code': u'q023.5', 'id': 2520L, 'title': u'Shark spits follow skeleton'},
    {'status': u'ip', 'code': u'q025.0', 'id': 2490L, 'title': u'Ghost skjellet follow to exit'},
    {'status': u'paused', 'code': u'q026.0', 'id': 2491L, 'title': u'Pizz Ror run out of whale'},
    {'status': u'ip', 'code': u'q027.0', 'id': 2492L, 'title': u'Knutsen calls grevling behind bars'},
    {'status': u'hld', 'code': u'q028.0', 'id': 2392L, 'title': u'Pizzatrynet and Roret enters castle'},
    {'status': u'rev', 'code': u'q029.0', 'id': 1685L, 'title': u'G bites off nose'},
    {'status': u'ip', 'code': u'q029.5', 'id': 1686L, 'title': u'G thrown down toilet'},
    {'status': u'ip', 'code': u'q030.0', 'id': 2425L, 'title': u'Graater naar jeg vil part1'},
    {'status': u'ip', 'code': u'q031.0', 'id': 2426L, 'title': u'Amanda looks for exit'},
    {'status': u'rev', 'code': u'q032.0', 'id': 2427L, 'title': u'Graater naar jeg vil part2'},
    {'status': u'ip', 'code': u'q033.0', 'id': 2521L, 'title': u'Amanda outside Tivoli'},
    {'status': u'paused', 'code': u'q034.0', 'id': 2522L, 'title': u'KandL look for Amanda'},
    {'status': u'paused', 'code': u'q035.0', 'id': 2493L, 'title': u'Ext whale pre-kick'},
    {'status': u'paused', 'code': u'q036.0', 'id': 2494L, 'title': u'Knutsen kicks uvula'},
    {'status': u'paused', 'code': u'q037.0', 'id': 2495L, 'title': u'Lud flies out of whale'},
    {'status': u'ip', 'code': u'q038.0', 'id': 2496L, 'title': u'K and L land'},
    {'status': u'ip', 'code': u'q039.0', 'id': 2097L, 'title': u'K&L and A discover Bergen'},
    {'status': u'ip', 'code': u'q040.0', 'id': 2099L, 'title': u'KL fight on hill'},
    {'status': u'ip', 'code': u'q041.0', 'id': 2428L, 'title': u'Rats find sack'},
    {'status': u'ip', 'code': u'q042.0', 'id': 2429L, 'title': u'Rat colony capture'},
    {'status': u'paused', 'code': u'q044.0', 'id': 2104L, 'title': u'K hurts his toes'},
    {'status': u'rev', 'code': u'q046.0', 'id': 2337L, 'title': u'rat colony - crowning of grevling'},
    {'status': u'ip', 'code': u'q047.0', 'id': 2294L, 'title': u'harpoon G rats A onto castle'},
    {'status': u'paused', 'code': u'q049.0', 'id': 2295L, 'title': u'Rat prison EXT INT'},
    {'status': u'rev', 'code': u'q052.0', 'id': 2081L, 'title': u'A sneaks into lab'},
    {'status': u'rev', 'code': u'q052.3', 'id': 2082L, 'title': u'R serum on 1 rat'},
    {'status': u'rev', 'code': u'q052.7', 'id': 2083L, 'title': u'R calls in rat army'},
    {'status': u'rev', 'code': u'q053.0', 'id': 2055L, 'title': u'A saves Felle'},
    {'status': u'ip', 'code': u'q054.0', 'id': 2378L, 'title': u'L cant enter castle no cash'},
    {'status': u'paused', 'code': u'q055.0', 'id': 2379L, 'title': u'Pizza sees L telescope'},
    {'status': u'ip', 'code': u'q056.0', 'id': 2377L, 'title': u'L fights Felle - L KO'},
    {'status': u'ip', 'code': u'q058.0', 'id': 2391L, 'title': u'Savnevise 1'},
    {'status': u'ip', 'code': u'q058.5', 'id': 2557L, 'title': u'Savnevise 2'},
    {'status': u'ip', 'code': u'q059.0', 'id': 1684L, 'title': u'Urine Sample'},
    {'status': u'ip', 'code': u'q060.0', 'id': 2338L, 'title': u'Dum og deilig'},
    {'status': u'wtg', 'code': u'q061.0', 'id': 2339L, 'title': u'Eg vil te Bergen 1'},
    {'status': u'wtg', 'code': u'q062.0', 'id': 2340L, 'title': u'Eg vil te Bergen 2'},
    {'status': u'ip', 'code': u'q065.0', 'id': 2359L, 'title': u'Pizza on tower'},
    {'status': u'rev', 'code': u'q067.0', 'id': 2096L, 'title': u'R is informed of mob arriving'},
    {'status': u'ip', 'code': u'q068.0', 'id': 2113L, 'title': u'KL buy ticket into castle'},
    {'status': u'rev', 'code': u'q071.0', 'id': 2091L, 'title': u'K L on torture target'},
    {'status': u'ip', 'code': u'q072.0', 'id': 2110L, 'title': u'Statue used as ram'},
    {'status': u'paused', 'code': u'q073.0', 'id': 2111L, 'title': u'R puts drill to A'},
    {'status': u'ip', 'code': u'q075.0', 'id': 2115L, 'title': u'Bergensers over bridge'},
    {'status': u'paused', 'code': u'q076.0', 'id': 2114L, 'title': u'KL hanging countdown'},
    {'status': u'paused', 'code': u'q077.0', 'id': 2100L, 'title': u'Bergensers in stairs'},
    {'status': u'hld', 'code': u'q085.0', 'id': 2101L, 'title': u'R sprays teh Bergensers'},
    {'status': u'paused', 'code': u'q086.0', 'id': 2116L, 'title': u'Explot- Grevl emerges'},
    {'status': u'ip', 'code': u'q087.0', 'id': 2117L, 'title': u'Grev steals serum'},
    {'status': u'ip', 'code': u'q089.0', 'id': 2523L, 'title': u'L throws serum Rasp is KOd'},
    {'status': u'ip', 'code': u'q091.0', 'id': 2524L, 'title': u'Amanda cures Bergensers'},
    {'status': u'fin', 'code': u'q093.0', 'id': 2109L, 'title': u'rat prison liberation'},
    {'status': u'ip', 'code': u'q095.0', 'id': 2105L, 'title': u'R kicks grevling runs off'},
    {'status': u'paused', 'code': u'q097.0', 'id': 2525L, 'title': u'down stairs into space ship'},
    {'status': u'rev', 'code': u'q098.0', 'id': 2334L, 'title': u'spaceship fight Ras turns to poop'},
    {'status': u'paused', 'code': u'q099.0', 'id': 2380L, 'title': u'KL alone in space'},
    {'status': u'hld', 'code': u'q100.0', 'id': 2526L, 'title': u'Felle turns off machine'},
    {'status': u'ip', 'code': u'q102.0', 'id': 2527L, 'title': u'Bergensers bridge see Sun'},
    {'status': u'paused', 'code': u'q104.0', 'id': 2528L, 'title': u'Int Lab shaking'},
    {'status': u'rev', 'code': u'q106.0', 'id': 2529L, 'title': u'Rocket landed Big reunion'},
    {'status': u'paused', 'code': u'q110.0', 'id': 2106L, 'title': u'Kanskje kommer KL part1'},
    {'status': u'paused', 'code': u'q111.0', 'id': 2107L, 'title': u'Kanskje kommer KL grevling part2'},
    {'status': u'ip', 'code': u'q112.0', 'id': 2108L, 'title': u'Kanskje kommer end shot part3'},
    {'status': u'fin', 'code': u'q666.0', 'id': 2516L, 'title': u'Cycles Rats'},
    {'status': u'fin', 'code': u'q667.0', 'id': 2517L, 'title': u'Cycles Bergensere'},
    {'status': u'fin', 'code': u'q668.0', 'id': 2564L, 'title': u'Plakat Tunellhjem'}]

# find debug statements w line breaks. Partly outdated, since we now use
#self.log.debug/self._log.debug, not self.__debug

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