import time
import datetime as dt
import qshot
from qshot.qt.QtCore import QThread, Signal
from qshot import _api_request
from qshot import loggers
LOG = loggers.getLogger(__name__)

class RequestThread(QThread):
	_secondsSleep = 1
	sentRequest = Signal(str, object, object, float) # operation, response, params, time
	failRequest = Signal(object, object, float) # operation, params, time

	def __init__(self, parent):
		super(RequestThread, self).__init__(parent)
		self._requests = []

	def add_request(self, what, params):
		self._requests.append([what, params])

	def sleep(self):
		print("Sleeping for %s seconds" % self._secondsSleep)
		super(RequestThread, self).sleep(self._secondsSleep)

	def run(self):
		"""Run any _requests in queue and pop them. If no _requests remaining, sleep."""
		while True:
			self.doIt()
			time.sleep(self._secondsSleep)

	def doIt(self):
		print('requests thread', len(self._requests))
		if len(self._requests) > 0:
			tm = time.time()
			if 1:
				operation, params = self._requests[0]
				if operation=='trigger-tidsbanken-sync':
					response = _api_request('qsync/trigger-tidsbanken-sync')
					qshot.report_message('trigger-tidsbanken-sync (thread)', payload_data=params)
				elif operation=='refresh_user_flexi_hours':
					response = _api_request(
						'qclock/fleskesaldo',
						{
							"user_id": params['user_tb'],
							"start": "1940-04-09",
							"end": str(dt.date.today())
						}
					)

				self.sentRequest.emit(operation, response, params, time.time()-tm)
				self._requests.pop(0)
				print('Got response: %s' % response)
				LOG.debug('*Request thread* Got response: %s' % response)
##				except Exception as e:
##					self.failRequest.emit(e, operation, params, time.time()-tm)
##					qshot.report_exception()
		else:
			#self.sleep(self._secondsSleep) QThread.sleep doesnt work?
			time.sleep(self._secondsSleep)
