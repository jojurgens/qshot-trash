import sys
import logging

IS_QSHOT_CHECKOUT = 'qshot' in __file__
LOGLEVEL = 'INFO' if IS_QSHOT_CHECKOUT else 'DEBUG'

logging.basicConfig(
	stream=None if IS_QSHOT_CHECKOUT else sys.stdout, 
	level='DEBUG' if '-loglevel DEBUG' in ' '.join(sys.argv) else LOGLEVEL, 
	format="%(levelname)5s: %(name)12s - %(message)s  --  (%(filename)s, line %(lineno)s)")

from logging import Handler

LOG_MESSAGES = []
LOG_MESSAGE_COLUMNS = ('levelname', 'msg', 'filename', 'lineno', 'funcName', 'pathname')

class MegaLogHandler(Handler):
	level = logging.DEBUG
	def emit(self, record):
		data = [record.__dict__[k] for k in LOG_MESSAGE_COLUMNS]
		LOG_MESSAGES.append(data)

QDEAD_LOGGER = logging.getLogger('qdead')
QDEAD_LOGGER.setLevel(LOGLEVEL)
if not IS_QSHOT_CHECKOUT:
	QDEAD_LOGGER.addHandler(MegaLogHandler())