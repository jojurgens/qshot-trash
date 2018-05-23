import os, sys, time
NOTEBOOK_PATH = "C:\Python27\Scripts\jupyter-notebook.exe"

if __name__=='__main__':
	if not os.path.exists(NOTEBOOK_PATH):
		print 'Jupyter not uinstalled. please wait...'
		time.sleep(1)
		os.system(r"C:\Python27\_deploy_jupyter.bat")
		
	ipython_dir = os.path.dirname(__file__)
	os.chdir(ipython_dir)
	print "os.chdir(r'%s')" % ipython_dir
	print "os.startfile(r'%s')" % NOTEBOOK_PATH
	os.startfile(NOTEBOOK_PATH)

