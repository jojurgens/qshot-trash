import os, sys, time, imp
from socket import gethostname

if __name__=='__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	del _here, _x, _imp

import qshot
import qshot.core
from qshot.qt import QtCore, QtGui
from moviedrop import gui


class SwallowStdOut:
	def write(self, string):
		pass
	def close(self):
		pass
	def flush(self):
		pass



if __name__=='__main__':
	APP = qshot.core.DemoApplication(id_2018=[qshot.__id2__, 'MovieDrop'])
	gui.ExportMovieWindow.launch(standalone=True, dark=True,  MEGA = APP)