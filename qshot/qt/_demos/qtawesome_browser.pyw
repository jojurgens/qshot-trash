import os, sys, imp

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)


from qshot.qt.QtGui import QApplication
from qshot.qt.qtawesome.icon_browser import run

if __name__=='__main__':
	run(True)