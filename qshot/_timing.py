import time
import traceback
import pprint

# timing QGRID_STORE constants, not in much use yet
QGRID_STORE = 'qgrid_store'
QGRID_DATA = 'qgrid_data'

OPTIONS = {
    QGRID_DATA:                   False,
    QGRID_STORE:                  False,
    'tx_delegates':               False,
    'tx_delegates-getColor':      False,
    'tx-task_summary':            False,
    'tx-tasksummary-getColor':    False,
    'tx_qgrid.data-print_every':  10000,

    # Renamed timing options. The following haven't been implemented yet
    'time_entity_grid_load':      False,
    'print_entity_grid_load':     False,
    'time_task_sidebar':          False,
    'FilmStripDelegate-newTiming': False,
    'FilmStripDelegate-newTiming-print_every': 1000,
}


TIMING_QUERY = []
TIMING_QUERY2 = []
TIMING_LOAD = []

MAIN_TIMING = {
    'startup': [],
    'build': [],
    'build_sidebar': {},
    'build_taskfilters': {},
    'query': [],
    'load': {},
    'cells': {},

    'taskSideBar': {
        #'load': {'all': [0,0], 'load':[0,0]},
        #'query': {'all': [0,0], 'load':[0,0]},
        #'load_total': {'all': [0,0], 'load':[0,0]},
        },

    'qgrid.data.setData': [0,0],
    QGRID_DATA: {
        ' ': [0,0],
        'Row.getRowDataX': [0,0],
        'Row.dataGetter': [0,0],
        },
    'menu': {
        'init': 0,
        'build': 0,
        'calls': 0
        },
    'subTabs': {},

    QGRID_STORE: {
        'RowStore.createItems 1': [0,0],
        'RowStore.createItems 2':  [0,0],
        '_FlatGroupList.getGroupValue': [0,0],
        'GroupDefinition': [0, 0],
        '_FlatGroupList._createGroupEntry': [0,0],

        'GroupingStore 1x _createGroupItem total': [0,0],
        'GroupingStore 1a _createGroupItem > setParent': [0,0],
        'GroupingStore 1b _createGroupItem > init RowStore': [0,0],
        'GroupingStore 2d _doCreateGroupItem total': [0,0],
        'GroupingStore 2a _doCreateGroupItem > fuckshit': [0,0],
        'GroupingStore 2b _doCreateGroupItem > init GroupingRow': [0,0],
        'GroupingStore 2c _doCreateGroupItem > init GroupItem': [0,0],
        'GroupingStore sort': [0,0],
        'getGroupValue > getRowData': [0,0],

        'RowStore.sort > getRowData': [0,0],
        },

    'tx_delegates': {#'getColorPerColumn': {},
                     '__init__': [0, 0],
                     'drawGrid': [0, 0],
                     'view.paintEvent': [0, 0],
                     'BaseDelegate.paint': [0, 0],
                     'BaseDelegate.paint - option.state': [0,0],
                     'BaseDelegate.drawGrid': [0, 0],
                     'BaseDelegate.getData': [0, 0],
                     'BaseDelegate.getData attrs': {},
                     'BaseDelegate.paintText': [0, 0],
                     'BaseDelegate.paintBackground': [0, 0],
                     'BaseDelegate.getColors-total': [0, 0],
                     'BaseDelegate.getColors': [0, 0],
                     'BaseDelegate.getColors-pissHack': [0, 0],
                     'checkBoxDelegatePaint': [0,0],
                     'paintIcon': [0,0]},

    'tx_delegates-getColor': {
        'highlightSelectedRow': [0,0],
        'HtmlBoxDelegate-QColor-hover': [0,0],
        'HtmlBoxDelegate-QColor-default': [0,0],
        'hover': [0,0],
        'backgroundColor': [0,0],
        'default backgroundColor': [0,0],
        'option.state': [0,0],
        'ASSTOOL_TEST': [0,0],
        'mouseHovering': [0,0]
        },

    'tx-task_summary': {
        'paint_total': 0,
        'paint_days_remaining': 0,
        'paint_dates': 0,
        'paint-1a getCellData':0,
        'paint-1b setCellData': 0,
        'paint-1b':0,
        'paint-1c':0,
        'paint-2 paintBackground':0,
        'paint-3 dates':0,
        'paint-3b statusIcon': 0,
        'paint-4':0,
        'paint-5':0,
        'paint-6 username':0,
        'paint-7':0,
        'paint-8 grid':0,
        'paint-9 notesIcon':0,
    },

    'tx-tasksummary-getColor': {
        'highlightSelectedRow': [0,0],
        'HtmlBoxDelegate-QColor-hover': [0,0],
        'HtmlBoxDelegate-QColor-default': [0,0],
        'hover': [0,0],
        'backgroundColor': [0,0],
        'default backgroundColor': [0,0],
        'option.state': [0,0],
        'ASSTOOL_TEST': [0,0],
        'mouseHovering': [0,0]
        },

    'HtmlDelegate_timing': True,

    'FilmStripDelegate-newTiming': {
        '_timing': {},
        'tt_PAINT_TOTAL': [0,0],
        't_PAINT_FILMSTRIP': [0,0],
        '_paintFilmStrip-B': [0,0],
        '_paintFilmStrip-C': [0,0],
        '_paintFilmStrip-D': [0,0],
        '_paintFilmStrip-E': [0,0],
        '_paintFilmStrip-F': [0,0],
        'tt_PixmapThread': [0,0],
        'tt_getPixmap': [0,0],
        'tt_scalePixmap': [0,0],
        'tt_scaleThumbnail': [0,0],
        'tt_getData': [0,0],
        'tt_setRect': [0,0]
    },

    'HtmlDelegate': {
        'calls': 0,
        'doc-total': 0,
        'doc-calls': 0,
        'wrap-total': 0,
        'wrap-calls': 0,
        'getWrapText': 0,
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
	#print(message)
	return time.time()

def print_timing(what, page_type, text, tm, bugfix='',
                 time_build=None, time_load=None, print_=True):
	if bugfix:
		raise Exception('no idea what this is')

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



def _timing_message(category, subcategory, text, tm, print_=False):
	# Only used by shot_sidebar, sidebar_taskfilters
	time_passed = time.time()-tm
	MAIN_TIMING[category].setdefault(subcategory, {'total': 0.0, 'steps': []})
	timing_data = MAIN_TIMING[category][subcategory]
	timing_data['total'] += time_passed
	timing_data['steps'].append([text, time_passed])

	message = ('[TIMING 2]: {category}: {tm:>5} sec ({total} total): '
		       '{subcategory}: {text} # 8782387').format(tm = round(time_passed,3),
	                                                     total = round(timing_data['total'], 3),
	                                                     category = category,
	                                                     subcategory = subcategory,
	                                                     text = text)
	if print_:
		print message
	return time.time(), message


class _EntityPage_load_TM(object):
	def __init__(self):
		self.tm = self.total = time.time()
		self.load = self.build = 0

	def prnt(self, what, page_type, text, bugfix='',
		     time_build=None, time_load=None):

		if bugfix:
			raise Exception('BUGFIX %s'%bugfix)
		args = locals().copy()
		del(args['self'])

		time_passed = time.time()-self.tm
		MAIN_TIMING['load'].setdefault(what, 0.0)
		MAIN_TIMING['load'][what] = MAIN_TIMING['load'][what] + time_passed

		if time_build:
			self.build += time_passed
		if time_load:
			self.load += time_passed

		timed1 = '{0:>5}'.format(round(time.time()-self.tm,3))
		message = '    '+page_type+' load:  %s - %s' % (timed1, text)
		if OPTIONS['print_entity_grid_load']:
			print traceback.extract_stack()[-2][1], message
		TIMING_LOAD.append(message)

		self.tm = time.time()
		self.message = message
		return message

def printTiming2016(do_print=True, clear=False):
	# called by printTiming button in header
	import qshot.loggers, pprint
	for name, enabled in OPTIONS.items():
		if enabled:
			##if name not in MAIN_TIMING:
			##	print 'Cant find timing data for', name
			##else:
			if name in MAIN_TIMING:
				_print_table(name, MAIN_TIMING[name], do_print=do_print)
				if clear:
					for k in MAIN_TIMING[name].keys():
						MAIN_TIMING[name][k] = [0, 0]

"""
####	print 'LONGEST QUERIES:'
####	queries = sorted(qshot.loggers.TIMING_QUERY2)#, key=lambda x:x[0])
####	pprint.pprint(queries[-3:])
####
##	print '\nMAIN_TIMING:'
##	pprint.pprint(qshot.loggers.MAIN_TIMING)
##
##	print '\nTIMING_DELEGATES:'
	result = {}
	if OPTIONS['time_qgrid_delegates'] or OPTIONS['task_summary']:
		TIMING_DELEGATES = qshot.loggers.TIMING_DELEGATES.copy()
		[TIMING_DELEGATES.pop(k, None) for k in ('HtmlDelegate_timing','filmstrip',
				                           'filmstrip2','filmstrip_pixmaps',
				                           'filmstrip_timing')]
		timing_base = TIMING_DELEGATES.pop('delegates').copy()
	#pprint.pprint(TIMING_DELEGATES)

##	#---------------------------------------------------------------------------
	# Eager set cells
	#cellTimes = _print_cell_setdata(app)
	#pprint.pprint(qshot.loggers.MAIN_TIMING['FilmStripCell'])
##
##	time_per_cell = {}
##	for k, v in qshot.loggers.MAIN_TIMING['cells'].items():
##		#k = k.split('.')[-1][:-2]
##		time_per_cell[k] = v
##	_print_table('CELLS', time_per_cell)
	if OPTIONS[QGRID_DATA]:
		qgrid_data = qshot.loggers.MAIN_TIMING[QGRID_DATA]
		result['qgrid_data'] = _print_table(QGRID_DATA, qgrid_data, do_print=do_print)
##	_print_table('qgrid.data all cells init', qshot.loggers.MAIN_TIMING[QGRID_DATA]['all cells init'])
##
##	pprint.pprint(cellTimes)
	#---------------------------------------------------------------------------

	if OPTIONS['time_qgrid_delegates'] or OPTIONS['task_summary']:
		colors = timing_base.pop('getColors')
		if OPTIONS['time_qgrid_delegates']:
			result['delegates_colors'] = _print_table('delegates colors', colors, do_print=do_print)
			result['delegates_timing'] = _print_table('delegates timing', timing_base, do_print=do_print)
		#_print_table('vanilla colors, per column', timing_base['getColorPerColumn'])
		if OPTIONS['task_summary']:
			result['task_summary'] = _print_table('task_summary colors', TIMING_DELEGATES['task_summary'],
						                          show_calls=False, do_print=do_print)

	if OPTIONS['time_task_sidebar']:
		result['task_sidebar'] = _print_table('task_sidebar', MAIN_TIMING['taskSideBar'],
				                              show_calls=True, do_print=do_print)

	return result
"""

def _print_table(label, data, show_calls=True, minimum=0.049, do_print=True):
	"""
	Prints new style timing info - both call count and time spent.

	For example: ::

	  +-------------------+-------+-------+--------+
	  |               col |  time | calls |    avg |
	  +-------------------+-------+-------+--------+
	  |    tt_PAINT_TOTAL |  0.34 |   600 | 0.0006 |
	  |    tt_scalePixmap | 0.324 |   732 | 0.0004 |
	  | tt_scaleThumbnail |  0.32 |   732 | 0.0004 |
	  |        tt_getData | 0.033 |   848 |    0.0 |
	  |      tt_getPixmap | 0.012 |   732 |    0.0 |
	  |        tt_setRect | 0.007 |   732 |    0.0 |
	  +-------------------+-------+-------+--------+
	"""
	import qshot.lib.prettytable as pt
	headers = ['col', 'time', 'calls', 'avg']
	table = pt.PrettyTable(headers)
	table.sortby = 'time'
	table.reversesort = True
	for k in headers:
		table.align[k] = 'r'

	skip = 0
	minimum = 0
	table_has_rows = False
	for colname, x in data.items():
		if isinstance(x, list) and len(x)==2:
			if colname=='all cells init':
				continue
			if show_calls:
				(calls,timed) = x
			else:
				(calls,timed) = -1, x
			if timed > minimum:
				avg = ''
				if show_calls and timed and calls:
					avg = round((timed) / float(calls),4)
				table.add_row([colname, round(timed,3), calls, avg])
				table_has_rows = True
			else:
				skip += 1
		elif isinstance(x, (int,float, long)):
			# Old style, only one value instead of [calls, time]
			timed = x
			if timed > minimum:
				table.add_row([colname, round(timed,3), '', ''])
				table_has_rows = True
			else:
				skip += 1

	if do_print and table_has_rows:
		print '=' * 100
		print '\n' + label
		print table
		#if  skip:
		#	print 'Skipped %i entries with value below %s' % (skip, minimum)
	return table
	#---------------------------------------------------------------------------


def __prettyprint_formattted(data):
	data = pprint.pformat(data).split('\n')
	data = ' >   ' + '\n >   '.join(data)
	print data

def __delegate_timing(data):
	import pprint
	data  = data.copy()
	del(data['filmstrip2'])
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

MODEL_TIMING = {
    'count': 0,
	'print': True,
	'print_simple': True,
	'print_every_n': 5000,
    'RootItem.child': [0,0],
    'RootItem.parent': [0,0],
    'TreeItem.child': [0,0],
    'TreeItem.parent': [0,0],
    'GroupItem.child': [0,0],
    'GroupItem.parent': [0,0],
    'TreeModel.data': [0,0],
    'TreeModel.getItem': [0,0],
    'TreeModel.index': [0,0],
    'TreeModel.createIndex': [0,0],
    'TreeModel.parent': [0,0],
    'TreeModel.rowCount': [0,0],
    'TreeModel.columnCount': [0,0],
    'TreeModel.setupModelData': [0,0],
}

def model_timing(func):
	def print_line(timing, count, what):
		print what.ljust(23, '.') + str(count).rjust(8),'/', round(timing, 4)
	def do_print():
		if MODEL_TIMING['print'] and MODEL_TIMING['count'] % 5000 == 0:
			MODEL_TIMING['count'] = 0
			if not MODEL_TIMING['print_simple']:
				print '-'*80
				print 'MODEL_TIMING:'
			prints = [(v[1],v[0],k) for k,v in MODEL_TIMING.items()
			          if k not in ('count', 'print', 'print_every_n', 'print_simple') and v[1]]
			for timing, count, what in sorted(prints):
				print_line(timing, count, what)

	def wrapper(*args, **kw):
		name = args[0].__class__.__name__ + '.' + func.func_name
		tm = time.time()
		# execute the method/function
		res = func(*args, **kw)

		# add timing data
		MODEL_TIMING['count'] += 1
		MODEL_TIMING[name][0] += 1
		MODEL_TIMING[name][1] += time.time()-tm

		# maybe print timing
		if MODEL_TIMING['count'] % MODEL_TIMING['print_every_n'] == 0:
			do_print()

		return res

	return wrapper