import PyQt5.QtWidgets

header = """from PyQt5.QtWidgets import *
import PyQt5.QtWidgets as _QtWidgets
from qshot.qt.tank.debug import monitor_qobject_lifetime
"""
class_ = """
class {x}(_QtWidgets.{x}):
	def __init__(self, *args):
		super(_QtWidgets.{x}, self).__init__(*args)"""

if __name__=='__main__':
	entries = []
	for x in dir(PyQt5.QtWidgets):
		thing = getattr(PyQt5.QtWidgets, x)
		if x.startswith('Q') and callable(thing)\
		   and x not in ('QTreeView','QListView'):
			entries.append(class_)
			#if x not in ('QAction','QMenu'):
			#	entries[-1] += "\t\tprint ' > INIT {x}'"
			if hasattr(thing, 'destroyed'):
				entries[-1] += '\n\t\tmonitor_qobject_lifetime(self)'
			entries[-1] = entries[-1].format(x=x)

	text = header
	text += '\n'.join(entries)
	from qshot import Path
	f = Path(r'C:\qvisten_pipeline\qshot-dev\qshot\qt\_qt5_monkeypatch.py')
	f.write(text)