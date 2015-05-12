import sys, os, subprocess, imp
QTRAY_DIR = os.path.dirname(__file__)
PYTHON_QTRAY   = r"C:\Python26\pythonw.exe"
if os.path.exists(r"C:\Python26\qtray.exe"):
	PYTHON_QTRAY = r"C:\Python26\qtray.exe"

def run():
	subprocess.Popen('%s %s\\qtray.pyw' % (PYTHON_QTRAY, QTRAY_DIR))

if __name__=='__main__':
	run()