import os
os.environ['LOGME'] = '1'
import _qshot_bootstrap
_qshot_bootstrap.LOGGING = True
from logview3 import * # linux fail (pyw)

	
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