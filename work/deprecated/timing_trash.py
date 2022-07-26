

##EXCLUDE = [
##    '.entity_page',
##    '.entity_tabs',
##    '.entity_grid',
##    '.main_pages',
##]

class _EntityPage_load_TM(object):
	pass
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
from qshot.qsix import range2



def showTimingInfoDialog(parent):
	from qshot.qt import QtGui,Qt,QtCore
	#from qshot.qgrid.delegates_filmstrip import MAIN_TIMING, TIMING_PIXMAPS
	#TIMING_PIXMAPS = MAIN_TIMING['filmstrip_pixmaps']
	TIMING_PIXMAPS = MAIN_TIMING['filmstrip_pixmaps']
	pixmaps = []
	for k in sorted(TIMING_PIXMAPS):
		tm = str(round(TIMING_PIXMAPS[k], 4)).rjust(5)
		pixmaps.append('%s - %s' % (tm, k))

	dialog = QtGui.QDialog(parent)
	lay = QtGui.QHBoxLayout()
	dialog.setLayout(lay)
	textWidgets = []
	for i in range2(4):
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
	fuckyou = __delegate_timing(MAIN_TIMING)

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

# Calling functions vs methods
# Ten million times:
#   Calling functions 3.804
#   Calling methods 4.882
"""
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
		#fikk = Puck()
		#return fikk.x()
		pass

	tm = time.time()
	tits = {}
	for i in range(1000000):
		tits[i] = a()
	print 'Calling functions', round(time.time()-tm, 5)

	tm = time.time()
	pack = Puck()
	tits = {}
	for i in range(1000000):
		tits[i] = pack.a()
	print 'Calling methods', round(time.time()-tm, 5)
"""



"""
MAIN_TIMING:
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
MAIN_TIMING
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