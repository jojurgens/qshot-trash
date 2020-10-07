if __name__=='__main__':
	import os,sys,imp, time
	# ------------------------------------------------------------------------------
	# set sys.path
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	# ------------------------------------------------------------------------------

	from qshot import Path
	PYRRC = "C:\Python27\Lib\site-packages\PyQt4\pyrcc4.exe"
	if not os.path.exists(PYRRC):
		PYRRC = r"C:\Python27\Library\bin\pyrcc4.exe" # Anaconda install location

		x = os.path.dirname(__file__)
		while os.path.basename(x) != 'qshot':
			x = os.path.dirname(x)
		startup = imp.load_module('startup', *imp.find_module('startup', [x]))
		startup.startup()
		del(imp, startup)

		import qshot.qt._build_ui
		qshot.qt._build_ui.build(__file__)