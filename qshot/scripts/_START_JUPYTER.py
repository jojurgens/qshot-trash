import os
if not os.path.exists("C:\Miniconda2\Scripts\jupyter-notebook.exe"):
	raw_input('IPython/Jupyter not installed')
else:
	if os.path.exists(r'C:\qvisten_pipeline\qshot-dev\qshot\scripts\ipython'):
		os.chdir(r'C:\qvisten_pipeline\qshot-dev\qshot\scripts\ipython')
	else:
		os.chdir(r'C:\qvisten_pipeline\qshot\qshot\scripts\ipython')
	os.startfile("C:\Miniconda2\Scripts\jupyter-notebook.exe")

