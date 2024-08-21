import time
import datetime as dt
import pprint

if __name__=='__main__':
	while 1:

		import sys
		sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')
		import qshot
		from qshot import _api_request
		print('\nGetting hours for user %s...'
			  % (qshot.LoggedInUser.user.shortname))

		response = _api_request(
			'qclock/fleskesaldo',
			{
				"user_id": qshot.LoggedInUser.user.tb,
				"start": "1940-04-09",
				"end": str(dt.date.today())
			}
		)

		print('\nResponse:')
		pprint.pprint(response)
		import time
		print('Taking a nap...')
		time.sleep(5)
	sys.exit(1)



import qshot
from qshot.qt.QtCore import QThread, Signal
from qshot.lib.daniels_funky_wrapper import _api_request
from qshot import loggers
from qshot.core import credentials
CREDENTIALS = credentials.rest_credentials()

LOG = loggers.getLogger(__name__)

class RequestThread(QThread):
	_secondsSleep = 10
	sentRequest = Signal(str, object, object, float) # operation, response, params, time
	failRequest = Signal(str, object, object, object, float) # operation, exception, params, time

	def __init__(self, parent):
		super(RequestThread, self).__init__(parent)
		self._requests = []

	def add_request(self, what, params):
		if [what, params] in self._requests:
			LOG.nag("[rest thread] Request '%s' already in queue - %s" % (
				what, params)
			)
		else:
			LOG.debug("[rest thread] Add '%s' request (currently %s requests in queue) - %s" % (
				what, len(self._requests)+1, params)
			)
			if what=='refresh_user_flexi_hours':
				self._requests.insert(0, [what, params])
			else:
				self._requests.append([what, params])

	def sleep(self):
		LOG.nag("[rest thread] [rest thread] Sleeping for %s seconds" % self._secondsSleep)
		super(RequestThread, self).sleep(self._secondsSleep)

	def run(self):
		"""Run any 2_requests in queue and pop them. If no _requests remaining, sleep."""
		while True:
			self.doIt()
			time.sleep(self._secondsSleep)

	_showedLOcalHOstWarning = 0
	def doIt(self):
		if len(self._requests) > 0:
			tm = time.time()
			try:
				operation, params = self._requests[0]
				if operation in (
					'trigger-tidsbanken-sync', 'refresh_user_flexi_hours'
					) and 'localhost' in CREDENTIALS.api_url: # type: ignore
					if self.__class__._showedLOcalHOstWarning < 5:
						LOG.warn('Tidsbanken stuff disabled while running QApi on localhost')
					self.__class__._showedLOcalHOstWarning += 1
					self._requests.pop(0)
					return

				if operation=='trigger-tidsbanken-sync':
					qshot.RAISE_HELL('QApi: Disabled endpoint qsync/trigger-sync')
					return
					response = _api_request('qsync/trigger-sync')
					#qshot.report_message('trigger-tidsbanken-sync (thread)', payload_data=params)
				elif operation=='refresh_user_flexi_hours':
					LOG.debug(
						"[rest thread] Make request: 'qclock/fleskesaldo'", {
						"user_id": params['user_tb'],
						"start": "1940-04-09",
						"end": params['date'].strftime('%Y-%m-%d')
						})
					response = _api_request(
						'qclock/fleskesaldo',
						swallow_errors = True,
						#params = {
						#	"user_id": params['user_tb'],
						#	"start": "1940-04-09",
						#	"end": params['date'].strftime('%Y-%m-%d')
						#}
						user_id = params['user_tb'],
						start = "1940-04-09",
						end = params['date'].strftime('%Y-%m-%d')
					)
				self.sentRequest.emit(operation, response, params, time.time()-tm)
				self._requests.pop(0)
				LOG.nag("[rest thread] %i requests remaining in queue" % len(self._requests))

				"""
				if operation=='refresh_user_flexi_hours':
					qshot.report_message(
						'Got flex@hours for %s: %s'
						% (qshot.LoggedInUser.shortname, response['balance']),
						payload_data=response,
						level='debug'
					)
				"""
				LOG.debug('[rest thread] Got response: %s' % response)
			except Exception as err:
				#LOG.error('[rest thread] MISERABLE FAILURE: %s' % repr(err))
				qshot.report_exception(logger=LOG)
				try:
					self.failRequest.emit(operation, err, params, time.time()-tm)
				except:
					pass
		else:
			#self.sleep(self._secondsSleep) QThread.sleep doesnt work?
			time.sleep(self._secondsSleep)
