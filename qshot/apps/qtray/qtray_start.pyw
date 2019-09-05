import os, subprocess

if __name__=='__main__':
	subprocess.Popen(r'C:\Python27\pythonw.exe %s' % os.path.dirname(__file__)+'/qtray.pyw')
	USERNAME = os.getenv('USERNAME').lower()
	if any([USERNAME.startswith(x) for x in ('jo', 'carl', 'raymond', 'martin', 'randi',
	                                         'frode', 'henrik')]):
		if os.path.exists(r'C:\qvisten_pipeline\qshot_testing\qshot-3\qshot\apps\qtray\qtray.py'):
			subprocess.Popen(r'C:\Python27\pythonw.exe C:\qvisten_pipeline\qshot_testing\qshot-3\qshot\apps\qtray\qtray.py')