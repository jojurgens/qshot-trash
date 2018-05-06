import os
os.environ['LOGME'] = '1'
import _qshot_bootstrap
_qshot_bootstrap.LOGGING = True
QtGui.DARKSCHEME = False
from logview3 import * # linux fail (pyw)

	

def applyDarkScheme(window, qapp):
	import qshot.qt.darkscheme as scheme
	scheme.applyScheme(window)
	import qshot.configg.colors.dark as darkcss
	css = darkcss.default_stylesheet(plastique=True)
	css += """
		QComboBox,QPushButton,QAbstractSpinBox,QLineEdit,QTextEdit,QPlainTextEdit,QAbstractView,QTreeView
		{
		    color: rgb(22, 22, 22);
		}

		QComboBox:hover,QPushButton:hover,QAbstractSpinBox:hover,QLineEdit:hover,QTextEdit:hover,QPlainTextEdit:hover,QAbstractView:hover,QTreeView:hover
		{
		    border: 1px solid #3daee9;
		}
		"""
	from qshot import Path
	toolkit_std_dark = Path(qshot.ROOT+r"\qt\tank\toolkit_std_dark.css").read()
	qapp.setStyleSheet(toolkit_std_dark)
if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = MainWindow()
	widget.show()
	# allow the system some time to start listening
	import time
	time.sleep(1)
	
	from qshot.loggers import register_logger
	log = register_logger('LogView')
	for func in ('nag2','nag','debug','info','important','warn','error','critical'):
		getattr(log, func)(func)
	
	def very_long_function_name_HJGKIYIILUGHGhgkjhgdsklfnwekashdg3uifqwflulugiluleafhiseualfaiuiheuhirflerwigeurglieurfbaslkdjfslajdfbksjdhfsjkfhglkjsdhflkgjsdhflgjksdhfljkgsdlfhglsdjkfhglsdjkfkgldsfjvsdkfadklsjfkllsdjgldskhfksjdkfsk30949wfwo0349fwpu3rf3pjskfjnvskldfjljguhweliwulriuhglewueurlqweuhrfueuskd():
		log.info('hey man')
		
	very_long_function_name_HJGKIYIILUGHGhgkjhgdsklfnwekashdg3uifqwflulugiluleafhiseualfaiuiheuhirflerwigeurglieurfbaslkdjfslajdfbksjdhfsjkfhglkjsdhflkgjsdhflgjksdhfljkgsdlfhglsdjkfhglsdjkfkgldsfjvsdkfadklsjfkllsdjgldskhfksjdkfsk30949wfwo0349fwpu3rf3pjskfjnvskldfjljguhweliwulriuhglewueurlqweuhrfueuskd()
	
	log.info('Very long message: HJGKIYIILUGHGhgkjhgdsklfnwekashdg3uifqwflulugiluleafhiseualfaiuiheuhirflerwigeurglieurfbaslkdjfslajdfbksjdhfsjkfhglkjsdhflkgjsdhflgjksdhfljkgsdlfhglsdjkfhglsdjkfkgldsfjvsdkfadklsjfkllsdjgldskhfksjdkfsk30949wfwo0349fwpu3rf3pjskfjnvskldfjljguhweliwulriuhglewueurlqweuhrfueuskd')
	
	##try:
	##	foo(bar=True)
	##except Exception as err:
	##	log.exception(err)
	app.exec_()