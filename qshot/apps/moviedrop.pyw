import os, sys, time, imp
from socket import gethostname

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
	APP = qshot.core.Application(id_2018=[qshot.__id2__, 'MovieDrop'])
	gui.ExportMovieWindow.launch(standalone=True, dark=True,  MEGA = APP)