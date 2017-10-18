import time
import traceback
import pprint


OPTIONS = {
    'time_entity_grid_load':      False,
    'print_entity_grid_load':     False,
    'time_task_sidebar':          False ,

    'qgrid.data':                 False,

    'task_summary':               False,
    'time_qgrid_delegates':       False,
    'filmstrip_timing':           True,
    'FilmStrip._getData':         False,
    'filmstripNEW':               True,

}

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
    'qgrid.data': {
        'Row init': [0,0],
        'init Cell': [0,0],
        'replacePlaceHolderCell calls': [0,0],
        'Data.setRowData TUPLE': [-1,0],
        'Data.setRowData TUPLE 2': [-1,0],
        'Data.setRowData TUPLE 3': [-1,0],
        'Data.setRowData TUPLE 4': [-1,0],
        'Data.setRowData TUPLE 5': [-1,0],
        'Data.setRowData': [0,0],
        'Data.setRowData STUPID': [-1,0],
        'Row.rowGet'+'Cell': [-1,0],
        'row lazy cell count': [0, 0],
        'initial cellCount': [0,0],
        'delayed cellCount': [0,0],
        'row total': [0,0],
        'Cell.setCellData': [0,0],
        'replacePlaceHolderCell': [0,0],
        'all cells init': {}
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
    #'filmstrip_timing': True,
    'HtmlDelegate_timing': True,

    'delegates': {#'getColorPissPerColumn': {},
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
                  'paintIcon': [0,0],

                  'getColors': {
                      'highlightSelectedRow': [0,0],
                      'HtmlBoxDelegate-QColor-hover': [0,0],
                      'HtmlBoxDelegate-QColor-default': [0,0],
                      'hover': [0,0],
                      'backgroundColor': [0,0],
                      'default backgroundColor': [0,0],
                      'option.state': [0,0],
                      'ASSTOOL_TEST': [0,0],
                      'mouseHovering': [0,0]
                      }},
    'filmstripNEW': {
        'tt_PAINT_TOTAL': [0,0],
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
        },
    'filmstrip': {
        'calls_paintFilmStrip': 0,
        'total': 0,
        'get_thumbnail_size': 0,
        'init_pixmap': 0,
        'init_pixmap_count': 0,
        #'index>item>data': 0,
        '_paintFilmStrip-A': 0,
        '_paintFilmStrip-B': 0,
        '_paintFilmStrip-C': 0,
        #'_paintFilmStrip-D': 0,
        #'_paintFilmStrip-E': 0,
        'drawPixmap': 0,
        'pixmap_width': 0,
        'scale': 0},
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



def print_timing2(category, subcategory, text, tm, print_=False):
	time_passed = time.time()-tm
	MAIN_TIMING[category].setdefault(subcategory, {'total': 0.0, 'steps': []})
	timing_data = MAIN_TIMING[category][subcategory]
	timing_data['total'] += time_passed
	timing_data['steps'].append([text, time_passed])

	message = ('{category}: {tm:>5} sec ({total} total): '
		       '{subcategory}: {text}').format(tm = round(time_passed,3),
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

##		if time_build:
##			assert time_build == self.build
##			tm, time_build, message = loggers.print_timing(**args)
##			# time.time(), time_build, message
##			return tm, time_build, message
##		elif time_load:
##			assert time_load == self.load
##			tm, time_load, message = loggers.print_timing(**args)# return time.time(), time_load, message
##			return tm, time_load, message
##		else:
##			tm, x, message = loggers.print_timing(**args)# return time.time(), time_load, message
##			return tm, 0, message



# 2.6.5 GridLoader._loadProgressively
"""
if LOAD_LOGGING:
	print '-'*80
	print 'loadProgressive   instaTasks', self._instaLoadTasks()
	print 'loadProgressive instaVersion', self._instaLoadVersions(entity_list)
	print 'loadProgressive         load', time_load
	print 'loadProgressive        build', time_build
	print 'loadProgressive    afterLoad', tm_afterLoad
	print 'loadProgressive assets/shots', time.time() - tm_shots_assets
	print 'loadProgressive   thumbnails', CONFIG.LOAD_SETTINGS['extract_thumbs']
	print 'loadProgressive '+entity_type+' TOTAL', time.time()-TM
"""







EAGER = True

def printTiming2016(app, do_print=True):
	# called by printTiming button in header
	import qshot.loggers, pprint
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
		[TIMING_DELEGATES.pop(k) for k in ('HtmlDelegate_timing','filmstrip',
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
	if OPTIONS['qgrid.data']:
		qgrid_data = qshot.loggers.MAIN_TIMING['qgrid.data']
		result['qgrid_data'] = _print_table('qgrid.data', qgrid_data, do_print=do_print)
##	_print_table('qgrid.data all cells init', qshot.loggers.MAIN_TIMING['qgrid.data']['all cells init'])
##
##	pprint.pprint(cellTimes)
	#---------------------------------------------------------------------------

	if OPTIONS['time_qgrid_delegates'] or OPTIONS['task_summary']:
		colors = timing_base.pop('getColors')
		if OPTIONS['time_qgrid_delegates']:
			result['delegates_colors'] = _print_table('delegates colors', colors, do_print=do_print)
			result['delegates_timing'] = _print_table('delegates timing', timing_base, do_print=do_print)
		#_print_table('vanilla colors, per column', timing_base['getColorPissPerColumn'])
		if OPTIONS['task_summary']:
			result['task_summary'] = _print_table('task_summary colors', TIMING_DELEGATES['task_summary'],
						                          show_calls=False, do_print=do_print)

	if OPTIONS['time_task_sidebar']:
		result['task_sidebar'] = _print_table('task_sidebar', MAIN_TIMING['taskSideBar'],
				                              show_calls=True, do_print=do_print)

	return result


def _print_cell_setdata(app):
	print 'Cell.setCellData(eager=%s)' % EAGER
	tm = time.time()
	controller = app.page().CONTROLLER
	view = controller.VIEW
	items = controller.VIEW.getItems()
	cells = []
	columns = [x.code for x in controller.COLUMNS.getVisible()]
	for item in items:
		# force calculating all cells init
		if item.DATA:
			rowCells = [item.getRowCell(k, eager=EAGER) for k in columns]
			cells.extend([c for c in rowCells if c])
	if EAGER:
		print 'Got %i cells eagerly: %s sec' % (len(cells), round(time.time()-tm, 3))

	cellTimes = {}
	for c in cells:
		if c ._cellTime:
			key = (c.__class__.__name__, c.colName)
			cellTimes.setdefault(key, [0,0])
			cellTimes[key][0] += 1
			cellTimes[key][1] += c._cellTime
	cellTimes = [(k,v) for k,v in cellTimes.items()]

	for (classname, colname), (calls, timed) in cellTimes:
		if timed > 0.01:
			timed = round(timed, 3)
			print '{classname:>20} {colname:>20}: {calls:>6} {timed:>6}'.format(**locals())


def _print_table(label, data, show_calls=True, minimum=0.049, do_print=True):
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
			# old style, only one value insdtead of [calls, time]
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

def _qgrid_celltime(self):
	wtf = {}
	fail = []
	timing = dict((k, [0,0, None])
		          for k in self.DATA.columnNames
		          if not k.startswith('_'))
	for i, row in enumerate(self.DATA.rows):
		for k, cell in row.__dict__.items():
			if isinstance(cell, _qgrid_data.Cell):
				if cell._cellTime is not None:
					timing[cell.colName][0] += cell._cellTime
					timing[cell.colName][1] += 1
					timing[cell.colName][2] = cell.__class__.__name__
			elif not isinstance(cell, (basestring,int,float,bool)):
				wtf.setdefault(k, 0)
				wtf[k] += 1
	timing = sorted([(v, k) for k,v in timing.items() if v])
	timing.reverse()
	for v,k in timing:
		if v[1] > 0.01:
			print '{0:>20} {1:.2f} {2} - {3}'.format(k,v[0],v[1],v[2])
	#print wtf
	if fail:
		print 'fail:', ' '.join(sorted(set(fail)))

"""
TIMING_DELEGATES:
{'HtmlDelegate': {'calls': 26299,
                  'doc-calls': 7514,
                  'doc-total': 1.9160029888153076,
                  'getWrapText': 0.4810023307800293,
                  'wrap-calls': 18785,
                  'wrap-total': 2.147001028060913},
 'HtmlDelegate_timing': True,
 'filmstrip': {'_paintFilmStrip-A': 0,
               '_paintFilmStrip-B': 0,
               '_paintFilmStrip-C': 0,
               '_paintFilmStrip-D': 0,
               '_paintFilmStrip-E': 0,
               'calls_paintFilmStrip': 0,
               'drawPixmap': 0,
               'get_thumbnail_size': 0,
               'init_pixmap': 0,
               'init_pixmap_count': 0,
               'pixmap_width': 0,
               'scale': 0,
               'total': 0},
 'filmstrip2': {'index>item>data': [], 'index>item>data2': []},
 'filmstrip_pixmaps': {'init_pixmap': 0,
                       'init_pixmap_count': 0,
                       'scale_1': 0,
                       'scale_2': 0,
                       'scale_count': 0},
 'filmstrip_timing': False,
 'task_summary': {'paint-1a': 0.6329958438873291,
                  'paint-1b': 0,
                  'paint-1b setCellData': 0.38100361824035645,
                  'paint-1c': 0.003000020980834961,
                  'paint-2 paintBackground': 3.602006196975708,
                  'paint-3': 0.29999780654907227,
                  'paint-4': 0.21500182151794434,
                  'paint-5': 0.28499674797058105,
                  'paint-6': 0.6969993114471436,
                  'paint-7': 0.06800270080566406,
                  'paint-8 grid': 0.9830019474029541,
                  'paint-9 notesIcon': 0.0409998893737793,
                  'paint_dates': 0,
                  'paint_days_remaining': 0.43000149726867676,
                  'paint_total': 7.570005655288696}}
Cell.setCellData(eager=True)
Got 78570 cells eagerly: 0.266 sec
       FilmStripCell            thumbnail:    519  0.525
          StatusCell               status:     46  0.046
     FrameNumberCell              edit_in:     39  0.039
     TaskSummaryCell       task:editorial:     37  0.037
     FrameNumberCell               cut_in:     35  0.035
     FrameNumberCell             edit_out:     30   0.03
     TaskSummaryCell          task:layout:     29  0.029
     TaskSummaryCell            task:anim:     28  0.028
     TaskSummaryCell      task:cache_anim:     26  0.028
     TaskSummaryCell             task:vfx:     26  0.026
     FrameNumberCell              cut_out:     26  0.026
     TaskSummaryCell           task:light:     24  0.024
     TaskSummaryCell           task:block:     20   0.02
     TaskSummaryCell            task:comp:     20   0.02
     TaskSummaryCell          task:render:     19  0.019
     TaskSummaryCell           task:water:     15  0.015
                Cell           created_at:     12  0.012
TIMING_DELEGATES
----------------------------------------
                       time  calls   avg
           getColors  5.763 172861   0.0
  getColors-pissHack  2.359 172861   0.0
     getColors-total  9.521 172938   0.0
               paint  30.601 127777   0.0
     paintBackground    0.0      0     0
           paintText  7.426 101478   0.0
            __init__  0.022      0     0
            drawGrid  6.923 183702   0.0

_getColorsPissHack
+-----------------+-------+-------+-----+
|             col |  time | calls | avg |
+-----------------+-------+-------+-----+
|       task:comp | 0.109 |  3757 | 0.0 |
|  task:editorial | 0.099 |  3757 | 0.0 |
|      task:block | 0.092 |  3757 | 0.0 |
|      task:light | 0.086 |  3757 | 0.0 |
|        task:vfx | 0.085 |  3757 | 0.0 |
|     task:layout | 0.083 |  3757 | 0.0 |
|      task:water | 0.082 |  3757 | 0.0 |
|     task:render | 0.081 |  3757 | 0.0 |
| task:cache_anim | 0.071 |  3757 | 0.0 |
|       task:anim | 0.058 |  3757 | 0.0 |
|     sec_per_day | 0.054 |  3757 | 0.0 |
|           audio | 0.053 |  3757 | 0.0 |
|              id |  0.05 |  3757 | 0.0 |
|             set | 0.049 |  3774 | 0.0 |
+-----------------+-------+-------+-----+
Skipped 32 entries with value below 0.049
"""

def showTimingInfoDialog(parent):
	from qshot.qt import QtGui,Qt,QtCore
	#from qshot.qgrid.delegates_filmstrip import MAIN_TIMING, TIMING_PIXMAPS
	#TIMING_PIXMAPS = TIMING_DELEGATES['filmstrip_pixmaps']
	TIMING_PIXMAPS = TIMING_DELEGATES['filmstrip_pixmaps']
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
	fuckyou = __delegate_timing(TIMING_DELEGATES)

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

if __name__=='__main__':
	class Puck(object):
		def x(self):
			self.a()
			return self
		def a(self):
			self.b()
		def b(self):
			self.c()
		def c(self):
			pass
	def a():
		return b()
	def b():
		return c()
	def c():
		fikk = Puck()
		return fikk.x()

	tm = time.time()
	tits = {}
	for i in range(100000):
		tits[i] = a()
	print round(time.time()-tm, 5)