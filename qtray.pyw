import os
import subprocess
if __name__=='__main__':
	pyscript = os.path.dirname(__file__) + r'\qshot\apps\qtray\qtray.pyw'
	subprocess.Popen(r'C:\Python27\pythonw.exe %s' % pyscript)