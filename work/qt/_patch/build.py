from __future__ import print_function
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import os,sys,imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot

header = """import traceback
import qshot
from {QT_VERSION}.QtWidgets import *
import {QT_VERSION}.QtWidgets as _QtWidgets
from qshot.qt.tank.debug import monitor_qobject_lifetime

class QWidget(_QtWidgets.QWidget):
	def __init__(self, parent=None):
		super(_QtWidgets.QWidget, self).__init__(parent)
		monitor_qobject_lifetime(self)

		if parent is None:
			tb = traceback.extract_stack()[-2]
			if not tb[0].endswith('_ui.py'):
				print 'Orphan QWidget - called by {{2}} - {{0}}, line {{1}}'.format(*tb)
				self
		if 'QshotWindow' in str(parent):
			tb = traceback.extract_stack()[-2]
			if not tb[0].endswith('_ui.py'):
				parent
""".format(QT_VERSION=qshot.QT_VERSION)

class_ = """
class {x}(_QtWidgets.{x}):
	def __init__(self, *args):
		super(_QtWidgets.{x}, self).__init__(*args)"""

if __name__=='__main__':
	if qshot.QT_VERSION=='PyQt5':
		from PyQt5 import QtWidgets
	else:
		from PySide2 import QtWidgets

	entries = []
	for x in dir(QtWidgets):
		thing = getattr(QtWidgets, x)
		if x.startswith('Q') and callable(thing)\
		   and x not in ('QTreeView','QListView','QWidget'):
			entries.append(class_)
			#if x not in ('QAction','QMenu'):
			#	entries[-1] += "\t\tprint ' > INIT {x}'"
			if hasattr(thing, 'destroyed'):
				entries[-1] += '\n\t\tmonitor_qobject_lifetime(self)'
			entries[-1] = entries[-1].format(x=x)

	text = header
	text += '\n'.join(entries)
	from qshot import Path
	f = Path(qshot.ROOT+'\qt\_patch\%s_QWidgets.py' % qshot.QT_VERSION)
	f.write(text)
	print(f)