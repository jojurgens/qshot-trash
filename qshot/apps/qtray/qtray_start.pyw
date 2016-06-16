import sys, os, subprocess

PYTHON = r"C:\Python27\pythonw.exe"
if os.path.exists(r"C:\Python27\qtray.exe"):
	PYTHON = r"C:\Python27\qtray.exe"
if not os.path.exists(PYTHON):
	PYTHON = r"C:\Python26\pythonw.exe"

def run():
	if os.getenv('USER', os.getenv('USERNAME'))=='jXo':#os.path.exists(r"C:\qvisten_pipeline\qshot-dev\qshot\apps\qtray\qtray.pyw"):
		subprocess.Popen('%s %s' % (PYTHON, r"C:\qvisten_pipeline\qshot-dev\qshot\apps\qtray\qtray.pyw"))
	elif os.path.exists(r"C:\qvisten_pipeline\qshot\qshot\apps\qtray\qtray.pyw"):
		subprocess.Popen('%s %s' % (PYTHON, r"C:\qvisten_pipeline\qshot\qshot\apps\qtray\qtray.pyw"))


if __name__=='__main__':
	run()