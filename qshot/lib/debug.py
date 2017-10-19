import os, sys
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

##	if os.path.exists(r'C:\qvisten_pipeline\programfiles\WingIDE'):
##		if r'C:\qvisten_pipeline\programfiles\WingIDE' not in sys.path:
##			os.environ['WINGHOME']='C:\qvisten_pipeline\programfiles\WingIDE'
##			sys.path.insert(0,r'C:\qvisten_pipeline\programfiles\WingIDE')
##		import wingdbstub
##		wingdbstub.Ensure()
##	else:
	try:
		pth = r'C:/Program Files (x86)/Wing IDE 6.0'
		if not os.path.exists(pth):
			raise UserWarning('Wing IDE is not installed')
		#os.environ['WINGHOME'] = pth

		if not any(['Wing Ide' in x for x in sys.path]):
			sys.path.append(pth)
		print sys.path
		import wingdbstub
		wingdbstub.Ensure()
	except Exception as err:
		if not ignore_errors:
			raise(err)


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


def build_reload_button(parent):
	from qshot.qt import QtGui, QtCore, Qt
	import qshot.icons2 as qicons
	tip = ('Reload all scripts that have been changed since %s was started. '
           'Please note that this quite often will not work, and may cause '
           'errors that will require a restart')
	button = QtGui.QPushButton()
	button.setIcon(qicons.actions.refresh.getQIcon())
	button.setFlat(True)
	button.resize(30, 16)
	button.setToolTip(tip)
	button.setStatusTip(tip)
	button.clicked[bool].connect(reload_scripts)
	return button


def build_wing_button(parent):
	import qshot.qt.qtwidgets as qtw
	import qshot.icons2 as qicons
	tip = ('Reload all scripts that have been changed since the program was started. '
           'Please note that this quite often will not work, and may cause '
           'errors that will require a restart')
	icon = qicons.Icon(r"C:\qvisten_pipeline\qshot\qshot\apps\qtray\icons\wingIDE.png").QIcon
	button = qtw.FlatHoverButt2(parent, icon=icon,
	                           flat=True, fixedSize=(30, 16),
	                           tip = tip,
	                           clicked = wing)
	return button


def show_stacktrace(parent, err,
                    message2='',
                    raise_exception = True,
                    message = ''):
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
	                          showDetails = False,
	                          showOk=True, showYes=False, showCancel=False)
	win.show()
	if raise_exception:
		raise type(err), err, sys.exc_info()[2]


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



if __name__=='__main__':
	for f in list_pyfiles():
		text = f.read()
		has_log = False
		debug_lines = []
		for i, line in enumerate(f.lines()):
			starts = ['self.__debug','self.__info','self._debug','self.__log']
			linex = line.strip()
			if any([linex.startswith(x) for x in starts]):
				has_log = True
				if not linex.endswith(')'):
					debug_lines.append([i, linex])
		if debug_lines:
			print f
			for lineno, text in debug_lines:
				print lineno, text
			print '-'*100

