import sys, os, subprocess

PYTHON = r"C:\Python27\pythonw.exe"
if os.path.exists(r"C:\Python27\qtray.exe"):
	PYTHON = r"C:\Python27\qtray.exe"
if not os.path.exists(PYTHON):
	PYTHON = r"C:\Python2'+'6\pythonw.exe"

if __name__=='__main__':
	subprocess.Popen('%s %s' % (PYTHON, os.path.dirname(__file__)+'/qtray.pyw'))