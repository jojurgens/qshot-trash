if __name__=='__main__':
	import os,sys,time,imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)

	import qshot.qt._build_ui
	qshot.qt._build_ui.build(__file__)


	import subprocess
	pr = subprocess.Popen(
	    (r'"C:\Python26\Lib\site-packages\PyQt4\pyrcc4.exe" '
	     r'-o ""N:\knutsen\qt-labs-graphics-dojo\webmonster\webmonster_rc.py"" '
	     r'""N:\knutsen\qt-labs-graphics-dojo\webmonster\webmonster.qrc""'))


	time.sleep(2)