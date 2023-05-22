import time
import qshot
from qshot.qt.QtCore import QThread, Signal
from qshot import _api_request
from qshot import loggers
LOG = loggers.getLogger(__name__)

class RequestThread(QThread):
	_secondsSleep = 10
	sentRequest = Signal(str, object, float)
	failRequest = Signal(object, object, float)

	def __init__(self, parent):
		super(RequestThread, self).__init__(parent)
		self._requests = []

	def add_request(self, request):
		self._requests.append(request)

	def sleep(self):
		print("Sleeping for %s seconds" % self._secondsSleep)
		super(RequestThread, self).sleep(self._secondsSleep)

	def run(self):
		"""Run any _requests in queue and pop them. If no _requests remaining, sleep."""
		while True:
			print('ballz', len(self._requests))
			if len(self._requests) > 0:
				try:
					request = self._requests[0]
					tm = time.time()
					response = _api_request('qsync/trigger-tidsbanken-sync')
					self.sentRequest.emit(response, request, time.time()-tm)
					self._requests.pop(0)
					LOG.debug('Got response: %s' % response)
					qshot.report_message('trigger-tidsbanken-sync (thread)', payload_data=request)
				except Exception as e:
					self.failRequest.emit(e, request, time.time()-tm)
					qshot.report_exception()
			else:
				#self.sleep(self._secondsSleep)
				time.sleep(self._secondsSleep)
