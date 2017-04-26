import os
notebook_path = ''
notebook_paths = [r"C:\qvisten_pipeline\Miniconda64\Scripts\jupyter-notebook.exe",
                  r"C:\Python27\Miniconda2\Scripts\jupyter-notebook.exe",
                  r"C:\Miniconda2\Scripts\jupyter-notebook.exe",
                  r"C:\Python27x64\Scripts\jupyter-notebook.exe",
                  r"C:\Python27\Scripts\jupyter-notebook.exe"]
for p in notebook_paths:
	if os.path.exists(p):
		notebook_path = p
		break

if not os.path.exists(notebook_path):
	raw_input('IPython/Jupyter not installed')
else:
	ipython_dir = os.path.dirname(__file__) + '/ipython'
	os.chdir(ipython_dir)
	os.startfile(notebook_path)

