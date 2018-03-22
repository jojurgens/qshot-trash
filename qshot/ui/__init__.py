
import os,sys,imp, time
# ------------------------------------------------------------------------------
# set sys.path
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot import Path
PYRCC4 = "C:\Python27\Lib\site-packages\PyQt4\pyrcc4.exe"
PYRCC4 = "C:\Python26_x64\Lib\site-packages\PyQt4\pyrcc4.exe"

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)

	import qshot.qt._build_ui
	qshot.qt._build_ui.build(__file__)
	qshot.qt._build_ui.build(Path(__file__).parent / 'sm')


	import subprocess
	print 'Build qrc...'
	pr1 = subprocess.Popen(
	    (PYRCC4 + r' -o "C:\qvisten_pipeline\qshot-dev\qshot\ui\icons\qrc.py" '
	     r'"C:\qvisten_pipeline\qshot-dev\qshot\ui\icons\qrc.qrc"'))
	pr2 = subprocess.Popen(
	    (PYRCC4 + r' -o "C:\qvisten_pipeline\qshot-dev\qshot\ui\icons_gui\gui_qrc.py" '
	     r'"C:\qvisten_pipeline\qshot-dev\qshot\ui\icons_gui\gui.qrc"'))
	# wait for the processes to finish before replacing text in them
	pr1.communicate()
	pr2.communicate()

	for f in (r"C:\qvisten_pipeline\qshot-dev\qshot\ui\icons\qrc.py",
	          r"C:\qvisten_pipeline\qshot-dev\qshot\ui\icons_gui\gui_qrc.py"):
		f = Path(f)
		text = f.read().replace('from PyQt4 import QtCore', 'from qshot.qt import QtCore')
		f.write(text)

	time.sleep(2)