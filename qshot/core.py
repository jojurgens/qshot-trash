from lib.qpath.qpath import Path
from lib.qpath.qpath import FILETYPES_IMAGE, FILETYPES_MOVIE, FILETYPES_DOCUMENT
from config import FEATURE, COMMERCIAL


import qshot._config.status as status
status.get_statuses

import qshot._config.step as step
get_steps = step.get_steps3
get_steps_all = step.get_steps_all

import projectpaths.core as filesystem 
fs = filesystem

import apps.published.core as qload

#print '\n'.join([k for k in sorted(globals().keys()) if not k.startswith('__')])
#print fs.assetdir('elias','duppe')

import qt.core as qt
from qt import QtGui, QtCore, Qt

from __init__ import qshot as show_qshot_gui


import apps.published.core as qload
def show_qload_gui():
	gui = qload.gui()
	import _qshot_core
	if _qshot_core.MAYA:
		gui.show()
	else:
		gui.exec_()


if __name__=='__main__':
	import qshot
	qshot.qload()