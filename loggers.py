import sys, os
#import qshot.config
import logging, logging.handlers

LOGGING = False
LOCALS = False
LOG_TO_STDOUT = False

DEFAULT = False
THREADS = True
annoying_logging = {
    'qgrid': False,
    'Accordion.mouseMove': False,
    'view_mouseMoveEvent': DEFAULT,
    'Model.data': DEFAULT,
    'Model.flags': DEFAULT,
    'Model.headerData': DEFAULT,
    'Model.index': DEFAULT,
    'Model.parent': DEFAULT,
    'Model.rowCount': DEFAULT,
    'Model.columnCount': DEFAULT,
    'Model.getItem': DEFAULT,
    'Model.columnCount': DEFAULT,
    'Model.setupModelData_addRow': DEFAULT,
    'Model.sort': True,
    'Model.group': True,
    'TreeView.onColumnResized': DEFAULT,
    'TreeView.thumbnail_resize': DEFAULT,
    'Version.column': DEFAULT,
    'qtlib.widgets.CheckBoxCombo': False
##    'qshot.threads.ImseqThread': THREADS,
##    'qshot.threads.ThumbnailThread': THREADS,
##    'qshot.threads.Imseq_SolanTakes_Thread': THREADS
}

def Logger__log(self, level, msg, args, exc_info=None, extra=None):
	"""
	Low-level logging routine which creates a LogRecord and then calls
	all the handlers of this logger to handle the record.
	"""
	#if 'maya' in sys.executable or 'hiero' in sys.executable.lower():
	#	return

	if logging._srcfile:
		#IronPython doesn't track Python frames, so findCaller throws an
		#exception. We trap it here so that IronPython can use logging.
		try:
			fn, lno, func = self.findCaller()
		except ValueError:
			fn, lno, func = "(unknown file)", 0, "(unknown function)"
	else:
		fn, lno, func = "(unknown file)", 0, "(unknown function)"
	if exc_info:
		if type(exc_info) != types.TupleType:
			exc_info = sys.exc_info()

	locals_ = sys._getframe(2).f_locals
	if 'self' in locals_:
		frame_locals = loc(locals_)
		#if frame_locals == '{}':
		#	frame_locals = ''
		func = '%s.%s' % (locals_['self'].__class__.__name__, func)


	#extra = extra or {'args': frame_locals}
	if 'qgrid' in fn and not annoying_logging['qgrid']:
		return
	if not annoying_logging['Accordion.mouseMove'] \
	   and fn in ('AccordionItem.leaveEvent','AccordionItem.enterEvent'):
		return
	record = self.makeRecord(self.name, level, fn, lno, msg, args, exc_info, func, extra)
	try:
		record.LOCALS = loc(locals_)
	except Exception as err:
		# incompatibility with other loggers
		return
	self.handle(record)

class FakeLogger(object):
	def debug(self, x): pass
	def critical(self, x): pass
	def error(self, x): pass
	def info(self, x): pass
	def warn(self, x): pass

_fake_logger = FakeLogger()
def register_logger(name):
	if LOGGING:
		return logging.getLogger(name)
	else:
		return _fake_logger

# ------------------------------------------------------------------------------

logging.Logger._log = Logger__log
rootLogger = logging.getLogger('')

##if (LOGGING and ('jj' in __file__ \
##                 or os.getenv('USER', os.getenv('USERNAME')) in ('jo','joju')\
##                 or 'c:' in __file__.lower())):# and 'maya' not in sys.executable:
##	print 'START LOGGING'
##	rootLogger.setLevel(logging.DEBUG)
##	if LOG_TO_STDOUT:
##		ch = logging.StreamHandler(sys.stdout)
##		ch.setLevel(logging.DEBUG)
##		formatter = logging.Formatter('%(asctime)s - %(name)s - %(lineno)s : %(funcName)s - %(message)s')
##		ch.setFormatter(formatter)
##		rootLogger.addHandler(ch)
##
##	socketHandler = logging.handlers.SocketHandler('localhost', 9020)
##	rootLogger.addHandler(socketHandler)
##
##	LOGGING = True
##elif 'maya' in sys.executable:
##	rootLogger.setLevel(logging.ERROR)
##else:
rootLogger.setLevel(logging.INFO)




def loc(locals_):
	if not LOCALS:
		return ''
	try:
		loc = locals_.copy()
		for k, v in loc.items():
			if isinstance(v, (list, tuple, dict)):
				1
			if isinstance(v, (list, tuple, dict)) and len(v)>5:
				typ = str(type(v)).split("'")[1]
				loc[k] = '%s(<len: %s>)' % (typ, len(v))

		loc.pop('self', None)
		try:
			loc.update(loc.pop('kwargs', {}))
		except:
			# wtf, check this - ShotPage.__init__
			pass
		loc.update(loc.pop('swallow', {}))

		argstring = []
		for k, v in loc.items():
			if isinstance(v, basestring):
				argstring.append("%s='%s'" % (k, v))
			else:
				argstring.append("%s=%s" % (k, v))

		return ', '.join(argstring)
	except Exception as err:
		return str(err)


def get_logname(path):
	path = path.replace('\\','/').split('/qshot/')[-1]
	path = path.split('.py')[0]
	return 'qshot.'+path.replace('/','.')

##def info(obj, locals_=None):
##	code_object = sys._getframe(1).f_code
##	funcname = code_object.co_name
##	text = funcname
##	if obj:
##		text = '%s.%s' % (obj.__class__.__name__, funcname)
##	if locals_:
##		text = '%s(%s)' % (text, loc(locals_))
##	return text