from __future__ import print_function
import os,sys, imp, time
import subprocess

# ------------------------------------------------------------------------------
# set sys.path
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot import Path
import qshot.qt._build_ui
PYRRC = r"C:\Python27\Lib\site-packages\PyQt4\pyrcc4.exe"

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)

	qshot.qt._build_ui.build(__file__)


	print('Build qrc...')
	files = [
		r"%s\ui\icons_gui\gui_qrc" % qshot.ROOT,
		r"%s\ui\icons\qrc" % qshot.ROOT]
	for f in files:
		#print('Building %s.qrc' % f)
		
		cmd = '{0} -o {1}.py {1}.qrc'.format(PYRRC, f)
		print(cmd)
		pr2 = subprocess.Popen(cmd)
		
		# wait for the processes to finish before replacing text in them
		print(pr2.communicate())
		
	for f in files:
		f = Path(f+'.py')
		text = f.read().replace('from PyQt4 import QtCore', 'from qshot.qt import QtCore')
		f.write(text)
		
	print('Done')
	time.sleep(2)