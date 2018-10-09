"""
RollBar is an online error logging eror tracking tool, that Qvisten currently
has a subscription to. We can use this to log errors and messages from any program.

Support for other loggers may be added in the future
"""
import sys
import qshot.core
from qshot.lib.error_reporting import ErrorLogger



##if __name__=='__main__':
##	logger = ErrorLogger('Test')
##	logger.report_message('Hey there, Boogie Bear', level='info')

class QshotAppExample(qshot.core.Application):
	id_2018  = ['qshot','QshotAppExample']

	def do_things(self):
		try:
			this_function_doesnt_exist_so_it_will_raise_an_exception()
		except Exception as err:
			data = self.report_exception()

if __name__=='__main__':
	app = QshotAppExample()
	app.do_things()
	msg = app.report_message('Hello, how are you',
	                         extra_data = {'extra_data':123},
	                         payload_data = {'payload_data':123})
	print msg

