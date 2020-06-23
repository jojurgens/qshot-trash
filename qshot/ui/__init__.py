
import os,sys,imp, time
# ------------------------------------------------------------------------------
# set sys.path
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot import Path
PYRRC = r"C:\Python26_x64\Lib\site-packages\PyQt4\pyrcc4.exe"
if not os.path.exists(PYRRC):
	PYRRC = r"C:\Python27\Library\bin\pyrcc5.exe" # Anaconda install location

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)

	import qshot.qt._build_ui
	qshot.qt._build_ui.build(__file__)


##	import subprocess
##	print 'Build qrc...'
##	args = {'pyrrc': PYRRC, 'qshot_root': qshot.ROOT}
##	##cmd1 = (r'"{pyrrc}" '
##	##       r'-o "{qshot_root}\ui\icons\qrc.py" '
##	##       r'   "{qshot_root}\ui\icons\qrc.qrc"').format(**args)
##	##print cmd1
##	##pr1 = subprocess.Popen(cmd1)
##	##pr1.communicate()
##	##print '-'*100
##
##	cmd2 = (r'"{pyrrc}" '
##	       r'-o "{qshot_root}\ui\icons_gui\gui_qrc.py" '
##	       r'   "{qshot_root}\ui\icons_gui\gui.qrc"').format(**args)
##	print cmd2
##	pr2 = subprocess.Popen(cmd2)
##	# wait for the processes to finish before replacing text in them
##	pr2.communicate()
##
##	for f in (r"{qshot_root}\ui\icons\qrc.py".format(**args),
##	          r"{qshot_root}\ui\icons_gui\gui_qrc.py".format(**args)):
##		f = Path(f)
##		text = f.read().replace('from PyQt4 import QtCore', 'from qshot.qt import QtCore')
##		f.write(text)
##	print 'Done'
##	time.sleep(2)