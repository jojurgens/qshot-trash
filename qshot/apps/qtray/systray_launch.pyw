import sys, os, subprocess

PYTHON = r"C:\Python26\pythonw.exe"
if os.path.exists(r"C:\Python26\qtray.exe"):
	PYTHON = r"C:\Python26\qtray.exe"

def run():
	if os.path.exists(r"C:\qvisten_pipeline\qshot-dev\qshot\apps\qtray\systray.pyw"):
		subprocess.Popen('%s %s' % (PYTHON, r"C:\qvisten_pipeline\qshot-dev\qshot\apps\qtray\systray.pyw"))
	if os.path.exists(r"C:\qvisten_pipeline\qshot\qshot\apps\qtray\systray.pyw"):
		subprocess.Popen('%s %s' % (PYTHON, r"C:\qvisten_pipeline\qshot\qshot\apps\qtray\systray.pyw"))


if __name__=='__main__':
	run()