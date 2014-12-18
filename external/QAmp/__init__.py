if __name__=='__main__':

	import qshot.qt._build_ui
	qshot.qt._build_ui.build(__file__)
	from qshot import Path

	import subprocess
	print 'Build qrc...'
	pr1 = subprocess.Popen(
	    (r'"C:\Python26\Lib\site-packages\PyQt4\pyrcc4.exe" '
	     r'-o "C:\qvisten_pipeline\qshot-dev\qshot\ui\icons\qrc.py" '
	     r'"C:\qvisten_pipeline\qshot-dev\qshot\ui\icons\qrc.qrc"'))
	pr2 = subprocess.Popen(
	    (r'"C:\Python26\Lib\site-packages\PyQt4\pyrcc4.exe" '
	     r'-o "C:\qvisten_pipeline\qshot-dev\qshot\ui\icons_gui\gui_qrc.py" '
	     r'"C:\qvisten_pipeline\qshot-dev\qshot\ui\icons_gui\gui.qrc"'))
	# wait for the processes to finish before replacing text in them
	pr1.communicate()
	pr2.communicate()

	for f in (r"C:\qvisten_pipeline\qshot-dev\qshot\ui\icons\qrc.py",
	          r"C:\qvisten_pipeline\qshot-dev\qshot\ui\icons_gui\gui_qrc.py"):
		f = Path(f)
		text = f.read().replace('from PyQt4 import QtCore', 'from qshot.qt import QtCore')
		f.write(text)