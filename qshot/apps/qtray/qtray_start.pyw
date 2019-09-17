import os, subprocess

if __name__=='__main__':
	subprocess.Popen(r'C:\Python27\pythonw.exe %s' % os.path.dirname(__file__)+'/qtray.pyw')