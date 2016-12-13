"""
Set up logging for Qshot. By default, evey log statement is sent over
TCP/IP, to be displayed in the LogWindow gui.

By default, LOGGING is set to False, in which case we just use an empty lambda
in place of log.debug, log.warn, etc. This saves us several function calls on
each call to the logging system.
"""
import time, sys, os, socket, types
import qshot


# TODO 2015-06-11: Refactor this so that we just use loglevel?
if 'maya' in sys.executable.lower():
	import pymel.all as p
	LOGGING = p.optionVar.get('qscripts_logging', False)
elif 'nuke' in sys.executable.lower():
	LOGGING = True
else:
	LOGGING = qshot.LOG_TO_FILE# or qshot.USERNAME in ('jo','joju')

##if qshot.QT_VERSION=='PyQt5':
##	LOGGING = False # Getting weird QApplication AttributeEror

# The following probably doesnt work:
# If ALWAYS_CREATE_LOGGERS is True, we always create the loggers, so that we
# can start actual logging while a process is running
ALWAYS_CREATE_LOGGERS = False

LOCALS = False
LOG_TO_STDOUT = False
LOGLEVEL = 9 # logger.DEBUG
LOADLOG = lambda *x: x
LOADLOG2 = lambda *x: x
_timelog = lambda *x: x
_startup = lambda *x: x

##logging.CRITICAL: 50
##logging.ERROR: 40
##logging.WARNING: 30
##logging.INFO: 20
##logging.DEBUG: 10
CUSTOM_LEVELS = {'debugv': 9,
                 'nag': 8,
                 'insane': 1}

MAIN_TIMING = {
    'startup': [],
    'build': [],
    'query': [],
    'load': {},
    'FilmStripCell': {
        'count': 0,
        'calls': 0,
        'all': 0,
        'extract': 0,
        'print': False
    },
    'cells': {},

    'qgrid.data': {
        'Row init': [0,0],
        'init Cell': [0,0],
        'Data.setRowData TUPLE': [-1,0],
        'Data.setRowData TUPLE 2': [-1,0],
        'Data.setRowData': [0,0],
        'Data.setRowData STUPID': [-1,0],
        'row lazy cell count': [0, 0],
        'initial cellCount': [0,0],
        'delayed cellCount': [0,0],
        'row total': [0,0],
        'setCellData': [0,0],
        'replacePlaceHolderCell': [0,0],
    },
    'menu': {
	    'init': 0,
	    'build': 0,
	    'calls': 0
	},
    'subTabs': {}
}

TIMING_QUERY = []
TIMING_QUERY2 = []
TIMING_LOAD = []

TIMING_DELEGATES = {
    'filmstrip_timing': False,
    'HtmlDelegate_timing': True,

    'HtmlDelegate': {
        'calls': 0,
        'doc-total': 0,
        'doc-calls': 0,
        'wrap-total': 0,
        'wrap-calls': 0,
        'getWrapText': 0,
    },
    'filmstrip': {
        'calls_paintFilmStrip': 0,
        'total': 0,
        'get_thumbnail_size': 0,
        'init_pixmap': 0,
        'init_pixmap_count': 0,
        #'index>item>data': 0,
        'A': 0,
        'B': 0,
        'C': 0,
        'D': 0,
        'E': 0,
        'drawPixmap': 0,
        'pixmap_width': 0,
        'scale': 0},
    'filmstrip2': {
        'index>item>data': [],
        'index>item>data2': []
    },
    'filmstrip_pixmaps': {
        'init_pixmap': 0,
        'init_pixmap_count': 0,
        'scale_1': 0,
        'scale_2': 0,
        'scale_count': 0
        },
    'task_summary': {
        'paint_total': 0,
        'paint_days_remaining': 0,
        'paint_dates': 0,
        'paint-1a':0,
        'paint-1b setCellData': 0,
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

def _log_time(x):
	pass
def _log_startup(x):
	pass

def _time_load(text, tm, print_=False):
	now = time.time()
	tm = now-tm
	if tm > 0.001:
		MAIN_TIMING['startup'].append((text, round(tm, 4)))
	if print_:
		print text, round(tm, 4)
	return now

def timing(what, text, tm): # 2.4 only
	tm = time.time()-tm
	MAIN_TIMING.setdefault(what, [])
	MAIN_TIMING[what].append((text, tm))
	message = ' --- {0:>5}: {1:<10} - {2} s'.format(round(tm, 3), what, text)
	_log_time(message)
	return time.time()

def print_timing(what, page_type, text, tm, bugfix='',
                 time_build=None, time_load=None, print_=False):
	if bugfix:
		bugfix

	time_passed = time.time()-tm
	MAIN_TIMING['load'].setdefault(what, 0.0)
	MAIN_TIMING['load'][what] = MAIN_TIMING['load'][what] + time_passed
	time_passed = round(time_passed)

	if time_build is not None:
		time_build += time_passed
	if time_load is not None:
		time_load += time_passed

	timed1 = '{0:>5}'.format(round(time.time()-tm,3))
	message = '    '+page_type+' load:  %s - %s' % (timed1, text)
	if print_:
		print message
##	if CONFIG.debug['print_query_timing']:
##		print message
	TIMING_LOAD.append(message)

	if time_build:
		return time.time(), time_build, message
	elif time_load:
		return time.time(), time_load, message
	else:
		return time.time(), 0, message

DEFAULT = False
THREADS = True

# Disable various Qshot logging
annoying_logging = {
    'Sidebar': False,
    'Sidebar-LogALot': True,
    'qgrid': False,
    'sidebar': False,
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
    'Version.cell': DEFAULT,
    'qt.widgets.CheckBoxCombo': False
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
	if not LOGGING:
		return
	#if 'maya' in sys.executable or 'hiero' in sys.executable.lower():
	#	return
	if self.name=='startup':
		if msg.endswith(' 0.0'):
			return
		MAIN_TIMING['startup'].append(msg)

	import logging, logging.handlers
	if INCLUDE:
		if not any([x in self.name for x in EXCLUDE]):
			return
	if any([x in self.name for x in EXCLUDE]):
		return

# test if we need this:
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
		import types
		if type(exc_info) != types.TupleType:
			exc_info = sys.exc_info()

	locals_ = sys._getframe(2).f_locals
	if 'self' in locals_:
		#frame_locals = loc(locals_)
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

	record = self.makeRecord(self.name, level, fn, lno, msg, args, exc_info, func, extra)
	if LOCALS:
		try:
			record.LOCALS = loc(locals_)
		except Exception as err:
			# incompatibility with other loggers
			return
	self.handle(record)
	return 123



class FakeLogger(object):
	def debug(self, x):
		pass
	def critical(self, x): pass
	def error(self, x): pass
	def info(self, x): pass
	def warn(self, x): pass
_fake_logger = FakeLogger()

def register_logger(name):
	import logging
	if LOGGING or ALWAYS_CREATE_LOGGERS:
		return logging.getLogger(name)
	else:
		return _fake_logger

# ------------------------------------------------------------------------------

def setup(force=False, log_to_stdout=LOG_TO_STDOUT):
	import logging, logging.handlers
	global LOADLOG, LOADLOG2, _timelog, _startup, sideBarLog, sideBarLog2

	if qshot.LOG_TO_FILE:
		_setup_log_to_file()

	logging.Logger._log = Logger__log
	rootLogger = logging.getLogger('')
	sideBarLog = register_logger('SideBar')
	sideBarLog2 = register_logger('SideBar')

	logging.addLevelName(CUSTOM_LEVELS['debugv'], "DEBUGV")
	def debugv(self, message, *args, **kws):
		# Yes, logger takes its '*args' as 'args'.
		if self.isEnabledFor(CUSTOM_LEVELS['debugv']):
			self._log(CUSTOM_LEVELS['debugv'], message, args, **kws)
	logging.Logger.debugv = debugv

	LOADLOG = register_logger('loading').info
	LOADLOG2 = register_logger('loading').debug
	_timelog = register_logger('timer').debug
	_startup = register_logger('startup').debug

	rootLogger.setLevel(logging.DEBUG)
	if log_to_stdout:
		handler = logging.StreamHandler(sys.stdout)
		formatter = logging.Formatter('PRINTFUCK %(asctime)s - %(name)s - %(lineno)s : %(funcName)s - %(message)s')
		#handler.setLevel(logging.DEBUG)
	else:
		handler = logging.handlers.SocketHandler('localhost', 9020)

	formatter = logging.Formatter('%(asctime)s - %(name)s - %(lineno)s : %(funcName)s - %(message)s')
	handler.setFormatter(formatter)
	rootLogger.addHandler(handler)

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
##	root = qshot.ROOT_PACKAGE.replace('\\','/')
##	path2 = path.replace('\\','/').replace(root,'')
	path2 = path.replace('\\','/').split('/qshot/')[-1]
	path2 = path2.split('/qscripts/')[-1]
	path2 = path2.split('/site-packages/')[-1]
	path2 = path2.split('.py')[0]
	for thing in ('qscripts','qshot','qload','qrender','qpublish'):
		if thing in path2:
			path2 = path2.split('/%s/' % thing)[-1]
			print '.'+thing+path2.replace('/','.')
	return path2.replace('/','.')

def setLevel(level):
	import logging
	rootLogger = logging.getLogger()
	rootLogger.level
	rootLogger.setLevel(level)

	#LOG = register_logger('qshot.loggers')
	#LOG.debug('log level 10 - DEBUG')
	#LOG.info('log level 20 - INFO')
	#LOG.warn('log level 30 - WARN')
	#LOG.error('log level 40 - ERROR')
	#LOG.critical('log level 50 - CRITICAL')


def _make_sidebar_loggers(name): # qshot only
	NAG     = annoying_logging['Sidebar']
	LOGALOT = annoying_logging['Sidebar-LogALot']
	logger = register_logger(name)
	return (logger.info,
	        logger.debug,
	        logger.debug if NAG else lambda *x: x,
	        logger.critical if LOGALOT else lambda *x: x)

if LOGGING or ALWAYS_CREATE_LOGGERS:
	setup()

def showTimingInfo(parent):
	from qshot.qt import QtGui,Qt,QtCore
	from qshot.qgrid.delegates_filmstrip import MAIN_TIMING, TIMING_PIXMAPS

	pixmaps = []
	for k in sorted(TIMING_PIXMAPS):
		tm = str(round(TIMING_PIXMAPS[k], 4)).rjust(5)
		pixmaps.append('%s - %s' % (tm, k))

	dialog = QtGui.QDialog(parent)
	lay = QtGui.QHBoxLayout()
	dialog.setLayout(lay)
	textWidgets = []
	for i in range(4):
		text = QtGui.QPlainTextEdit()
		text.setTabStopWidth(4)
		text.setFrameShape(QtGui.QFrame.NoFrame)
		text.setReadOnly(True)
		text.setStyleSheet('font: 9pt "courier";')
		lay.addWidget(text)
		textWidgets.append(text)

	dialog.resize(1800, 900)
	import copy
	timing = copy.deepcopy(MAIN_TIMING)
	fuckyou = _delegate_timing(TIMING_DELEGATES)

	timing_query = copy.deepcopy(TIMING_QUERY2)
	for i, entry in enumerate(timing_query):
		details = []
		for k in ('connect', 'start', 'execute', 'fetchall', 'close'):
			if k in entry[2]:
				try:
					#if isinstance(entry[2], dict):
					v = entry[2][k]
					if v >= 0.001:
						details.append('{0:}:{1}'.format(k, round(v,3)))
				except:
					pass
##		timing_query[i] = '\n%s - %s\n%s' % (round(entry[0],3),
##	                                         entry[1].strip(),
##	                                         '\n'.join(details))
		timing_query[i] = '%s - %s' % (round(entry[0],3),
	                                         entry[1].strip())

	textWidgets[0].setPlainText(fuckyou)
	textWidgets[1].setPlainText('\n'.join(TIMING_LOAD))
	textWidgets[2].setPlainText('\n'.join(timing_query))
	textWidgets[3].setPlainText('\n'.join(pixmaps))

	textWidgets[0].setMinimumWidth(600)
	textWidgets[3].setMaximumWidth(150)

	dialog.show()
	return dialog

def _delegate_timing(data):
	import pprint
	data  = data.copy()
	del(data['filmstrip2'], data['filmstrip_timing'])
	lines = []
	for category, entries in data.items():
		if isinstance(entries, dict):
			for k,v in entries.items():
				if isinstance(v, float):
					entries[k] = round(v, 3)
		elif isinstance(entries, list):
			for i, entry in enumerate(entries):
				if isinstance(entry, tuple):
					entry = entries[i] = list(entry)
				if isinstance(entry, list) and isinstance(entry[1], float):
					entry[1] = round(entry[1], 3)

	fuckyou = pprint.pformat(data)
	fuckyou = fuckyou.replace("',", ":")\
                    .replace("['", "")\
                    .replace("['", "")\
                    .replace("[u'", '')\
                    .replace("['", ' ')\
                    .replace("[':", ':')\
                    .replace("[", ' ')\
                    .replace("{", " ")\
                    .replace("'", " ")\
                    .replace(" :", ": ")\
                    .replace("],", "")\
                    .replace("]", "")\
                    .replace("[", "")\
                    .replace("}", "")
	return fuckyou
##if __name__=='__main__':
##	logger = register_logger('debug')
##	logger.debug('hello')
##	logger.debugv('debugv1 a')
##	rootLogger.setLevel(1)
##	logger.debugv('debugv1 b')
