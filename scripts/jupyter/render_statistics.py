import os
notebook_path = ''
notebook_paths = [r"C:\Python27\Scripts\jupyter-notebook.exe",
                  r"C:\qvisten_pipeline\Python27-64-Jupyter\Scripts\jupyter-notebook.exe",
                  r"C:\Miniconda2\Scripts\jupyter-notebook.exe",
                  r"C:\Python27x64\Scripts\jupyter-notebook.exe"]
for p in notebook_paths:
	if os.path.exists(p):
		notebook_path = p
		break

if not os.path.exists(notebook_path):
	raw_input('IPython/Jupyter not installed')
else:
	drnm = os.path.dirname
	ipython_dir = os.path.normpath(drnm(drnm(drnm(__file__)))+'/qshot/apps/renderstats')
	os.chdir(ipython_dir)
	print "os.chdir(r'%s')" % ipython_dir
	print "os.startfile(r'%s')" % notebook_path
	os.startfile(notebook_path)

