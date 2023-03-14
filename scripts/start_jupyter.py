from __future__ import print_function
import os, sys
from qshot.qsix import raw_input
NOTEBOOK_PATHS = [r"C:\Python27\Scripts\jupyter-notebook.exe",]

if __name__=='__main__':
	for p in NOTEBOOK_PATHS:
		if os.path.exists(p):
			notebook_path = p
			break

	if not os.path.exists(notebook_path):
		print(sys.executable)
		raw_input('Jupyter is not installed')
	else:
		ipython_dir = os.path.dirname(__file__) + '/jupyter'
		os.chdir(ipython_dir)
		print("os.chdir(r'%s')" % ipython_dir)
		print("os.startfile(r'%s')" % notebook_path)
		os.startfile(notebook_path)

