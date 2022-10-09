import sys
import logging

LOGLEVEL = 'INFO'
logging.basicConfig(stream=sys.stdout if 'qshot' not in __file__ else None,
					level='DEBUG' if '-loglevel DEBUG' in ' '.join(sys.argv) else LOGLEVEL,
					format="%(levelname)5s: %(name)12s - %(message)s  --  (%(filename)s, line %(lineno)s)")


##	def handle(self, record):
##		messages.append((record.levelname, record.message, record.filename, record.lineno))

QDEAD_LOGGER = logging.getLogger('qdead')
QDEAD_LOGGER.setLevel(LOGLEVEL)
LOG_MESSAGES = []
LOG_MESSAGE_COLUMNS = ('levelname', 'msg', 'filename', 'lineno', 'funcName', 'pathname')

if 'qshot' not in __file__:
	from logging import Handler

	class MegaLogHandler(Handler):
		level = logging.DEBUG
		def emit(self, record):
			data = [record.__dict__[k] for k in LOG_MESSAGE_COLUMNS]
			LOG_MESSAGES.append(data)
	QDEAD_LOGGER.addHandler(MegaLogHandler())