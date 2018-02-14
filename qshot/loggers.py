import time, sys, os, socket, types
#import qshot.config
import qshot
import qshot.config as CONFIG
LOG_HACK_2017 = os.getenv('QSHOT_LOGGING','') == '1'
LOGGING = qshot.LOG_TO_FILE or LOG_HACK_2017 or qshot.USERNAME=='joX'

LOCALS = False
LOG_TO_STDOUT = False

LOADLOG = lambda *x: x
LOADLOG2 = lambda *x: x
_timelog = lambda *x: x
_startup = lambda *x: x

import logging
_LEVELS = {
    'CRITICAL': logging.CRITICAL, # 50
    'ERROR':    logging.ERROR, # 40
    'WARNING':  logging.WARNING, # 30
    'INFO':     logging.INFO, # 20
    'IMPORTANT':logging.INFO + 5, # 15
    'DEBUG':    logging.DEBUG, # 10
    'NAG':      5,
    'NAG2':     4
    }
LOGLEVEL = _LEVELS['DEBUG']

CUSTOM_LEVELS = {'debugv': 9,
                 'nag': 8,
                 'insane': 1}

logging.addLevelName(_LEVELS['NAG'], "NAG")
logging.addLevelName(_LEVELS['NAG2'], "NAG2")
logging.addLevelName(_LEVELS['IMPORTANT'], "IMPORTANT")

def important(self, message, *args, **kws):
	if self.isEnabledFor(_LEVELS['IMPORTANT']):
		self._log(_LEVELS['IMPORTANT'], message, args, **kws)

def nag(self, message, *args, **kws):
	if self.isEnabledFor(_LEVELS['NAG']):
		self._log(_LEVELS['NAG'], message, args, **kws)

def nag2(self, message, *args, **kws):
	if self.isEnabledFor(_LEVELS['NAG2']):
		self._log(_LEVELS['NAG'], message, args, **kws)

logging.Logger.nag = nag
logging.Logger.nag2 = nag2
logging.Logger.important = important

TIMING_BUILD = []
TIMING_QUERY = []
TIMING_LOAD = []
TIMING_DELEGATES = {
    'task_summary': {
        'paint_total': 0,
        'paint_days_remaining': 0,
        'paint_dates': 0,
        'paint-1a':0,
        'paint-1b':0,
        'paint-1c':0,
        'paint-2 paintBackground':0,
        'paint-3':0,
        'paint-4':0,
        'paint-5':0,
        'paint-6':0,
        'paint-7':0,
        'paint-8 grid':0,
        'paint-9 notesIcon':0,
    }
}

INCLUDE = []
EXCLUDE = []
##EXCLUDE = [
##    '.entity_page',
##    '.entity_tabs',
##    '.entity_grid',
##    '.main_pages',
##]

print_calls = {
    'startup': False,
    'api.query/args': False,
    'sql.find.find_shots - query': False
}


def time_build(*x):
	pass # 2.4 compatibility

def _log_time(x):
	pass
def _log_startup(x):
	pass

def _time_load(text, tm):
	now = time.time()
	tm = now-tm
	if tm > 0.001:
		TIMING['startup'].append((text, round(tm, 4)))
	#print text, round(tm, 4)
	return now

def timing(what, text, tm): # 2.4 only
	tm = time.time()-tm
	TIMING.setdefault(what, [])
	TIMING[what].append((text, tm))
	message = ' --- {0:>5}: {1:<10} - {2} s'.format(round(tm, 3), what, text)
	print message
	_log_time(message)
	return time.time()

def print_timing(what, page_type, text, tm, bugfix='', time_build=None, time_load=None):
	if bugfix:
		bugfix

	time_passed = time.time()-tm
	TIMING['load'].setdefault(what, [])
	TIMING['load'][what].append([page_type, text, time_passed])

	time_passed = round(time_passed, 3)
	if time_build is not None:
		time_build += time_passed
	if time_load is not None:
		time_load += time_passed

	timed1 = '{0:>5}'.format(round(time.time()-tm,3))
	timed2 = '{0:>5}'.format(round(time.time() - CONFIG.debug['load_time_total'],3))
	#self.__info('%s / %s - %s' % (timed1, timed2, text))
	message = page_type+' load - time this/total:  %s / %s - %s' % (timed1, timed2, text)
	if CONFIG.debug['print_query_timing']:
		print message
	TIMING_LOAD.append(message)

	if time_build:
		return time.time(), time_build, message
	elif time_load:
		return time.time(), time_load, message
	else:
		return time.time(), 0, message
DEFAULT = False
THREADS = True

annoying_logging = {
    'qgrid': False,
    'Accordion.mouseMove': False,
    'view_mouseMoveEvent': DEFAULT,
    'View.getSelected': DEFAULT,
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
    'Model.sort': DEFAULT,
    'Model.group': DEFAULT,
    'TreeView.onColumnResized': DEFAULT,
    'TreeView.thumbnail_resize': DEFAULT,
    'Version.column': DEFAULT,
    'qt.widgets.CheckBoxCombo': False,
    'SideBar': False
}

def nada(*x):
	pass

def make_logger(name, level=1):
	if level <= LOGLEVEL:
		return register_logger(name).debug
	else:
		return nada

def Logger__log(self, level, msg, args, exc_info=None, extra=None):
	"""
	Low-level logging routine which creates a LogRecord and then calls
	all the handlers of this logger to handle the record.
	"""
	#if 'maya' in sys.executable or 'hiero' in sys.executable.lower():
	#	return
	import logging, logging.handlers
	if INCLUDE:
		if not any([x in self.name for x in EXCLUDE]):
			return
	if any([x in self.name for x in EXCLUDE]):
		return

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

	if qshot.LOG_TO_FILE:
		prefix = '- [%s, %i] - %s' % (fn.split('qshot')[-1][1:], lno, func)
		if not msg:
			msg = prefix
		else:
			try:
				msg = '%s - %s' % (prefix, str(msg))
			except:
				msg = 'LOGGING ERROR'
	if LOG_HACK_2017:# and level=='info':
		try:
			print msg
		except:
			pass

	record = self.makeRecord(self.name, level, fn, lno, msg, args, exc_info, func, extra)
	if LOCALS:
		try:
			record.LOCALS = loc(locals_)
		except Exception as err:
			# incompatibility with other loggers
			return
	self.handle(record)

class FakeLogger(object):
	def debug(self, x):
		pass
	def critical(self, x): pass
	def error(self, x): pass
	def info(self, x): pass
	def important(self, x): pass
	def warn(self, x): pass
	def warning(self, x): pass
	def nag(self, x): pass
	def nag2(self, x): pass
_fake_logger = FakeLogger()

def register_logger(name):
	if LOGGING:
		return logging.getLogger(name)
	else:
		return _fake_logger

# ------------------------------------------------------------------------------
if LOGGING:
	import logging, logging.handlers
	logging.Logger._log = Logger__log
	rootLogger = logging.getLogger('')

def start(log_to_stdout=LOG_TO_STDOUT):
	import logging, logging.handlers
	global LOGGING
	LOGGING = True
	if qshot.LOG_TO_FILE:
		_setup_log_to_file()
	logging.Logger._log = Logger__log
	rootLogger = logging.getLogger('')

	rootLogger.setLevel(LOGLEVEL)

	if log_to_stdout:
		ch = logging.StreamHandler(sys.stdout)
		ch.setLevel(LOGLEVEL)
		formatter = logging.Formatter('%(asctime)s - %(name)s - %(lineno)s : %(funcName)s - %(message)s')
		ch.setFormatter(formatter)
		rootLogger.addHandler(ch)

	socketHandler = logging.handlers.SocketHandler('localhost', 9020)
	rootLogger.addHandler(socketHandler)

def _setup_log_to_file():
	logdir = r'C:\qvisten_pipeline\qshot_logs'
	if not os.path.exists(logdir):
		try:
			os.mkdir(logdir)
		except:
			qshot.LOG_TO_FILE = False
			return

	logfile =  ('%s/qshot_%s_%s_%s_%s.txt' \
		        % (logdir, qshot.__version__,
	               socket.gethostname(),
		           os.environ.get('USER', os.environ.get('USERNAME')),
		           time.strftime("%Y-%m-%d %I-%M%p")))

	logging.basicConfig(filename=logfile,
	                    level=0,
	                    #format = '%(levelname)s %(asctime)s - %(name)s - %(lineno)s : %(funcName)s - %(message)s')
	                    format='%(asctime)s %(message)s')

def stop():
	global LOGGING
	LOGGING = False
	if 'maya' in sys.executable:
		rootLogger.setLevel(logging.ERROR)
	else:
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


if LOGGING:
	start()
