from .test_click import *
from .test_pages import *

DIALOG_SLEEP = 0.5
MENU_SLEEP = 0.1

def run(window, what, state=True):
	if what=='stopRunningTests':
		return run(window, '', False)

	import qshot
	#from . import test_click
	from . import test_pages

	what = what.lower()

	window.gui.testRunningWIdget.setVisible(state)
	window.gui.testInfoLabel.setText('')
	window.gui.clickalotLabel.setText("Running Tests")

	if state:
		if 'allpage' in what:
			def cb(text):
				window.gui.testInfoLabel.setText(text)
			qshot.qt._RUNNING_QTEST = 'page'
			test_pages.runAllPageTests(window, callback=cb)
			window.showInfo('Finished page tests')

		elif 'page' in what:
			qshot.qt._RUNNING_QTEST = 'singlePage'
			test_pages.doPageTest(window.currentPage())

		elif 'edit' in what: # old and broken
			qshot.qt._RUNNING_QTEST = 'edit'
			window.gui.clickalotLabel.setText('Running Edit Tests')
			test_click.editColumnTest(window)

		elif 'click' in what: # hidden from user
			qshot.qt._RUNNING_QTEST = 'click'
			window.gui.clickalotLabel.setText("Sir Click'a Lot")
			test_click.clickGridTest(window, 9999999)

		elif 'gallery' in what: # hidden from user
			qshot.qt._RUNNING_QTEST = 'click'
			window.gui.clickalotLabel.setText("Gallery Test")
			test_click.runGalleryTest(window)


		# Call this method again to remove test gui
		return run(window, '', False)
	elif hasattr(qshot.qt, '_RUNNING_QTEST'):
		del qshot.qt._RUNNING_QTEST
