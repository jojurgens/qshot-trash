"""
Reporting errors and logging messages to RollBar (other loggers may be added in the future)
"""

import qshot.core

class ErrorLogging(qshot.core.Application):
	__id__  = ['qshot','ErrorLogging']
	__name__ = 'ErrorLogging'
	
	def do_things(self):
		try:
			this_function_doesnt_exist_so_it_will_raise_an_exception()
		except Exception as err:
			data = self.report_exception()
		#import pprint
		#pprint.pprint(booger)

if __name__=='__main__':
	app = ErrorLogging()
	app.do_things()
	msg = app.report_message('Hello, how are you',
	                         extra_data = {'extra_data':123},
	                         payload_data = {'payload_data':123})
	print msg['uuid']
