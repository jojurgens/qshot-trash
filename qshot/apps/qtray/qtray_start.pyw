import os, subprocess

if __name__=='__main__':
	subprocess.Popen(r'C:\Python27\pythonw.exe %s' % os.path.dirname(__file__)+'/qtray.pyw')
	if os.getenv('USERNAME') in ('jo', 'carl', 'raymond', 'martin', 'randi', 'frode'):
		if os.path.exists(r'C:\qvisten_pipeline\qshot_testing\qshot-3\qshot\apps\qtray\qtray.py'):
			subprocess.Popen(r'C:\Python27\pythonw.exe C:\qvisten_pipeline\qshot_testing\qshot-3\qshot\apps\qtray\qtray.py')