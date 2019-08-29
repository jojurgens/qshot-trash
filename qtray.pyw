import os
if os.getenv('USERNAME') in ('jo', 'carl', 'raymond', 'martin', 'randi'):
	try:
		import subprocess
		subprocess.Popen(r'C:\Python27\pythonw.exe C:\qvisten_pipeline\qshot-dev\qshot\apps\qtray\qtray.pyw')
	except:
		pass
	import subprocess
	subprocess.Popen(r'C:\Python27\pythonw.exe C:\qvisten_pipeline\qshot\qshot\apps\qtray\qtray.pyw')
else:
	import qshot.apps.qtray.qtray as qtray
	qtray.main()

