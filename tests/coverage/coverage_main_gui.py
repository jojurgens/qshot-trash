from __future__ import print_function
import os, sys
from coverage import Coverage
HERE = os

COV_DIR = os.path.dirname(__file__)
ROOT_DIR = os.path.dirname(os.path.dirname(COV_DIR))
OUT_DIR = (COV_DIR+'/main_gui')

def main():
	import _qshot_bootstrap
	_qapp, _SPLASHSCREEN = _qshot_bootstrap.show_qshot_splashscreen()

	import qshot.gui.manage as manage
	app, gui = manage.launch(None, _SPLASHSCREEN)
	_qapp.exec_()

if __name__=='__main__':
	os.chdir(ROOT_DIR)
	sys.path.append(ROOT_DIR)

	if not os.path.exists(OUT_DIR):
		os.mkdir(OUT_DIR)
	cover = Coverage(config_file=COV_DIR+'/coverage.ini')
	cover.start()

	main()

	print('Writing coverage report. Please wait...')
	cover.stop()
	cover.html_report(directory=OUT_DIR,
                      omit=r'C:\qvisten_pipeline\qshot-dev\external*')
	os.startfile(OUT_DIR + '/index.html')