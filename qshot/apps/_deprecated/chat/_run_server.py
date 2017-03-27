import subprocess,sys,os
if os.path.exists(r"C:\Python27\qserver.exe"):
	subprocess.Popen(r"C:\Python27\qserver.exe C:\qvisten_pipeline\qshot-dev\qshot\apps\chat\server.py")
else:
	subprocess.Popen(r"C:\Python27\pythonw.exe C:\qvisten_pipeline\qshot-dev\qshot\apps\chat\server.py")
sys.exit(0)