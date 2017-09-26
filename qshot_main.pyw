import os, sys, time

tm = time.time()

def swallow_stdout():
	"""
	Disable stdout (printing). This is reccomended when running with Pythonw,
	as printing can sometimes cause 'Bad File Descriptor' errors.
	"""
	class SwallowStdOut:
		def write(self, string):
			string #breakpoint
		def close(self):
			pass
		def flush(self):
			pass
	sys._original_sys_stdout = sys.stdout
	sys.stdout = SwallowStdOut()
	sys.stderr = SwallowStdOut()

if 'pythonw' in sys.executable:
	swallow_stdout()
	import warnings
	warnings.filterwarnings("ignore")
	
import _qshot_bootstrap as bootstrap
print 'import _qshot_bootstrap',round(time.time()-tm, 3)
	
	
if __name__=='__main__':	
	tm = time.time()	
	qapp, splashscreen = bootstrap._show_splashscreen()
	print 'init qt', round(time.time()-tm, 3)	
	import qshot.gui.manage
	app, gui = qshot.gui.manage.launch(parent=None, splashscreen=splashscreen)
	sys.exit(app.exec_())