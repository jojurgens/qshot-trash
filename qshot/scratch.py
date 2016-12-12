# -*- coding: utf-8-*-


# ARROWS ➟	➡	➢	➣	➤	➥	➦ ➜	➝	➞	➸	♐	➲	➳

"""
➟	➡	➢	➣	➤	➥	➦
➜	➝	➞	➸	♐	➲	➳
➹	➺	➻	➼	➽	←	↑
↘	↙	↚	↛	↜	↝	↞
↥	↦	↧	↨	➫	➬	➩
↪	↫	↬	↭	↮	↯	↰
↷	↸	↹	↺	↻	↼	↽
⇄	⇅	⇆	⇇	⇈	⇉	⇊
⇑	⇒	⇓	⇔	⇕	⇖	⇗
⇞	⇟	⇠	⇡	⇢	⇣	⇤
⇵	↱	↲	↳	↴	↵	↶
➧	➨	➚	➘	➙	➛
⏎	➴	➵	➶	➷	➸
→	↓	↔	↕	↖	↗
↟	↠	↡	↢	↣	↤
➪	➭	➮	➯	➱	↩
↾	↿	⇀	⇁	⇂	⇃
⇋	⇌	⇍	⇎	⇏	⇐
⇘	⇙	⇚	⇛	⇜	⇝
⇥	⇦	⇧	⇨	⇩	⇪
↗ ↘ ↖ ↙
⤴ ⤵ ↔ ↕ ➡ ↩ ↪
"""

import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as QCONFIG
import qshot.icons2 as qicons2


def HAHAHHAHAHAHAH(self, projectfile, publishevents):
	return
	self.infoPanel.setText('bang bong bing')
	import pprint
	metadata = publishevents[-1]['data']
	data = projectfile.DATA.copy()
	data.update(publishevents[-1].copy())
	data['screengrab'] = publishevents[-1]['data'].get('screengrab', '').replace('\\','/')
	html = """
<body style="color:rgb(222,222,222)">
<table>
    <tr><td><b>file_created</b>     </td><td>{file_created}</td></tr>
</table>
<img src="file:///{screengrab}">""".format(**data)
	print html
	self.infoPanel.setHtml(html)


##import qshot.qt.projexui.xmultitagedit as xmultitagedit
##class DelegateTagEditor(xmultitagedit.XMultiTagEdit)

def openFileComand2016(entity, force_external_app=False, rv=False):
	import os
	import subprocess
	from qshot import Path
	import qshot.projectpaths.fix_paths as fix_paths
	import qconfig.environment as qenv

	path = Path(entity['path'])

	if rv or str(entity['format']) == 'imseq':
		rv = qenv.get_rv()
		if str(entity['format']) == 'imseq':
			path = fix_paths.join_projectdir(entity['project'], entity['path_origin'])
		if Path(path).exists():
			if str(entity['format']) == 'imseq':
				path = Path(path).splitnum('%', join=True)
			print ('"%s" "%s"' % (rv, path))
			subprocess.Popen('"%s" "%s"' % (rv, path))
			return True, path
		else:
			return 'missing', path

	elif entity['format'] == 'movie':
		#path = fix_paths.join_projectdir(entity['project'], entity['path_origin'])
		if not path.exists():
			if not entity['path_origin']:
				return 'missing', path

			path = Path(fix_paths.join_projectdir(entity['project'], entity['path_origin']))
			if not path.exists():
				return 'missing', path

		for vlc in (r"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
		            r"S:\pipeline\programfiles\video\VideoLAN\vlc.exe"):
			if Path(vlc).exists():
				#--fullscreen
				cmd = '"%s" "%s" --loop' % (vlc, unicode(path).replace('/','\\'))
				#bat = Path().tempfile('qshot_vlc', '.bat').write(cmd)
				process = subprocess.Popen(cmd)
				print cmd
				#prinxt process.communicate()
				#bat.remove()
				return True, path

	elif force_external_app:
		os.startfile(path)
		return True, path

	return False, path

def setGalleryStatus(self, status):
	print status
	self.DICT = self.__dict__
	parent = self.parent()
	parent.DICT = parent.__dict__
	currentEntity = parent.currentEntity
	currentEntity['status'] = str(status)
	import qshot.sql.model as m
	record = m.Assetfile.find_one(m.Assetfile.id==parent.currentEntity['id'])
	record.status = status.code
	self.signal_setStatus.emit(status.code, 0)
	self._qshotWindow._STATUS_CHANGED.append([currentEntity['id'], status])


if 1:
	def CompleterDelegate_createEditor(self, parent, option, index):

##		widget = QtGui.QComboBox(parent)
##		self._editorShowing = True
##		widget.show()
##		coords = option.rect.getCoords()
##		widget.move(coords[0],coords[1])
##		#return widget
##		li = []
##		li.append("Zero")
##		li.append("One")
##		li.append("Two")
##		li.append("Three")
##		li.append("Four")
##		li.append("Five")
##		widget.addItems(li)
##		return widget


		import qshot.qt.widgets.completer as cmpl

		self.model = self.parent().model()
		self.index = index

		import qshot.qt.qthelpers as qth

		# oh god, this sucks so bad
		PARENT_TO_WINDOW = 0
		if PARENT_TO_WINDOW:
			window = parent.parent().APP_HACK.window
			self.widget = cmpl.CompleterWidget(window,
				                               option, index,
				                               nodes=self.listGetter(parent, option, index),
				                               default_value=index.data(),
			                                   auto_resize=True)

			#get, cell_coordinates relative to viewport, move widget
			coords = option.rect.getCoords()
			point = parent.mapToGlobal(QtCore.QPoint(coords[0], coords[1]))
			self.widget.move(window.mapFromGlobal(point))
		else:
			self.widget = cmpl.CompleterWidget(parent, option, index,
				                               nodes=self.listGetter(parent, option, index),
				                               default_value=index.data(),
			                                   auto_resize=True)

			#get, cell_coordinates relative to viewport, move widget
			coords = option.rect.getCoords()
			self.widget.move(coords[0],coords[1])

##			def LKLKLKLK(text):
##				self.widget.move(coords[0],coords[1])
##			self.widget.input.textChanged.connect(LKLKLKLK)

		self.widget.show()
		#self.widget.raise_()

		self.widget.itemSelected.connect(self.onItemSelected)
		self.widget.unknownEntered.connect(self.onUnknownEntered)

		# This tells the delegate's paint method to not draw anything while the
		# editor is showing
		self._editorShowing = True

		# Once the user clicks on a different cell, the view will know that
		# it should close the current editor
		self.parent().DELEGATE_WITH_EDITOR = [index.row(), index.column(), self]

		self.parent().isEditing = True # must be included in all createEditor methods
		return self.widget


	def tageditorCraete(self, index, parent, option):
		self.model = self.parent().model()
		self.index = index
		item = index.internalPointer()
		data = item._sourceData_

##		# Parent the editor to the view, not the editor widget, so that it can
##		# be bigger than the cell
##		view = parent.parent().parent()
		self.eeditor = self._editorClass(parent)
		self.eeditor.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		self.eeditor.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

		self.eeditor._uglyTabHack = False
		self.eeditor._autoResizeToContents = True
		self.eeditor._showSelectionBorder = True
##		self.eeditor.setFocusPolicy(Qt.StrongFocus)
		self.eeditor.setCompleterClass(completerClass=None, column='tagstr',
		                               entity_type=data['entity_type'],
		                               project_id=data['project_id'])
		self.eeditor.setCompleter()
		self.eeditor.setFocus()
###		#get, cell_coordinates relative to viewport, move widget
##		r = option.rect#.getCoords()
##		#self.eeditor.setGeometry(self.rect())
##		#self.eeditor.move(r.x(),r.y())
##		#self.eeditor._resizeToContents = True

		palette = self.eeditor.palette()
		palette.setBrush(QtGui.QPalette.Light,
		                 QtGui.QBrush(QtGui.QColor(50,50,50)))
		self.eeditor.setPalette(palette)


##		self.eeditor.resize(r.width()+100,
##	                        r.height()+100)
##		self.eeditor.setMinimumWidth(150)
##		self.eeditor.setMinimumHeight(60)
##		self.eeditor.setStyleSheet('border:solid 1px blue')


##		#vrect = view.visualRect(index)
##		vrect = QtCore.QRect(111,111,111,111)
####		vpoint = QtCore.QPoint(vrect.x(), vrect.y())
####		vpoint = view.mapToGlobal(vpoint)
##		#self.eeditor.move(vpoint)
##		#self.eeditor.move(300, 100)
##		self.eeditor.setGeometry(vrect)
		self.eeditor.show()

		self.parent().isEditing = True # must be included in all createEditor methods
		return self.eeditor

##		# tags completer
##		import qshot.api.cache as api_cache
##		tags = self.cachedData(item._sourceData_)

##		editItem = self.eeditor.createItem()
##		if editItem:
##			self.eeditor.setCurrentItem(editItem)
##			self.eeditor.editItem(editItem)


def qtrayGAGA(parent, button):
	import qshot.apps.qtray.launcher as launcher
	top = button.topLevelWidget()
	if not parent.launcher:
		launch = parent.launcher = launcher.QLaunch(top)#, moveStuffLala=False)
		launch.setAnchor(launch.Anchor.TopCenter)
		launch.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
		launch.setStyleSheet("background-color:rgb(55,55,55)")
		launch.gui.widget.setStyleSheet("background-color:rgb(35,35,35)")
	else:
		launch = parent.launcher
	if launch.isVisible():
		launch.hide()
		return

	launch.show()
	pos = button.pos()
	#pos = QtGui.QCursor().pos()
	pos = top.mapToGlobal(pos)
	print 'BUTT POS', pos
def setValueBlocked(widget, func, *args):
	widget.blockSignals(True)
	func(*args)
	widget.blockSignals(False)




def move_to_server(menu):
	pass

def rv_play(input_string):
	"""Play command executed inside Rv"""
	from rv import rvtypes, extra_commands, commands
	#import wing
	#wing.Ensure()
	#print input_string
	commands.addSource(input_string)
	commands.play()

THUMBS = {
    'count':0,
    'time': 0
}
def local_thumbnails(thumbnail, thumbOrigWidth):
	"""Very hacky testing copy thumbnails locally. Not at all in use"""
	from qshot import Path
	tm = time.time()
	source = thumbnail['path']
	if '%' in source:
		source = source % thumbOrigWidth
	if not source:
		return "C:/qvisten_pipeline/qshot/icons/gui/transparent.png"
	dest = Path(source.replace('S:/pipeline/qshot_storageX',
		                       'C:/qvisten_pipeline/qshot_storageX'))
	return dest
	if not dest.exists() or dest.older(source):
		try:
			Path(source).copy(dest)
			return "C:/qvisten_pipeline/qshot/icons/gui/transparent.png"
		except:
			return source
	THUMBS['count'] += 1
	THUMBS['time'] += time.time()-tm
	if THUMBS['count'] in(100,200,300,400,500,600,700,800,900,1000,
		                  1100,1200,1300,1400,1500,1600,1700,1800,1900):
		print THUMBS
	return dest

def rotate_shots(shots):
	import qshot.api._base as api
	import qshot.thumbnail_party as thumbnail_party
	shots = api.resolve('Shot', shots, joinedload=['versions','takes'])

	versions = []
	rotate = 180
	if shots[0].rotate not in (0, None):
		rotate = 0
	for s in shots:
		s.rotate = rotate
		for t in s.takes:
			t.rotate = rotate
			for v in t.versions:
				if v.step in ('shoot', 'resize'):
					v.rotate = rotate
					versions.append(v)
					try:
						from qshot import Path
						thumbfiles = Path(v.thumbnail['thumbnail_path']).parent.files()
						for f in thumbfiles:
							f.remove(errors='warn')
					except:
						pass

	thumbnail_party.refresh_thumbnails('Version', versions, rotate=rotate)
	shots[0].commit()


def show_multi_edit_gui(parent_menu):
	columnConfig = parent_menu.first.columnConfig

	class Dialog(QtGui.QDialog):
		goBaby = QtCore.Signal(dict)

		def __init__(self, parent):
			super(Dialog, self).__init__(parent)
			layout = QtGui.QVBoxLayout(self)
			self.setLayout(layout)

			if columnConfig.datatype=='int':
				self.inputField = QtGui.QSpinBox()
				self.inputField.setMinimum(-999999999)
				self.inputField.setMaximum(999999999)
			elif columnConfig.datatype=='float':
				self.inputField = QtGui.QDoubleSpinBox()
			elif columnConfig.datatype in ('str','tags'):
				if columnConfig.lineBreaks:
					self.inputField = QtGui.QPlainTextEdit()
					self.inputField.setMaximumHeight(50)
				else:
					self.inputField = QtGui.QLineEdit()
			elif columnConfig.datatype == 'date':
				self.inputField = QtGui.QDateEdit()

			self.butt = QtGui.QPushButton('Save')
			self.butt.clicked.connect(self.save)

			layout.addWidget(QtGui.QLabel('Edit selected            '))
			layout.addWidget(self.inputField)
			layout.addWidget(self.butt)

		def save(self, *x):
			import qshot.qt.qthelpers as qth
			self.goBaby.emit({'value': qth.getValue(self.inputField)})
			self.close()

	dialog = Dialog(parent_menu.parent())
	pos = QtGui.QCursor.pos()
	dialog.move(pos)
	dialog.setModal(True)
	dialog.show()

	def save(value):
		print 'SAVE', value
		entity_type = parent_menu.first.sourcedata['entity_type']
		entities = [(entity_type,x.sourcedata['id']) \
				    for x in parent_menu.selected]
		parent_menu.signal_command.emit('save_multiple_sep2014',
				                        {'entities':entities,
				                         'key':columnConfig.code,
				                         'value':value['value']})
	dialog.goBaby.connect(save)

import qshot
if qshot.QGRID1:
	import qshot.qgrid.config as QGRID_CONFIG2
else:
	import qshot.qgrid2.config as QGRID_CONFIG2
import qshot.config_tasks

STEP_PROGRESS = {
    'layout': 10,
    'block':  30,
    'anim':   50,
    'sim':    55,
    'focus':  55,
    'light':  70,
    'render': 85,
    'comp':	  90
}
""" ISSUES
first hld; rest wtg
"""
import qshot.config_tasks as config_tasks
def calculate_shot_status(shot):
	if not shot.get('tasks') or shot['tasks'] == 'deferred_load':
		return None, None, None
	sts = dict((t['step'],t['status']) for t in shot['tasks'])

	no_status = (None,-1,'fin','omt','hld','')
	if shot['project']['technique'] == 'Stop Motion':
		step_progress = {
		    'shoot': 60,
		    'cleanup': 70,
		    'comp':    85
		}
		for step in ('shoot','cleanup','comp'):
			if sts.get(step) not in no_status:
				return step, step_progress[step], sts[step]

	else:
		for step in ('layout','block','anim','sim','light','render','comp'):
			if sts.get(step) not in no_status:
				return step, STEP_PROGRESS[step], sts[step]
	return 'fin', 100, 'fin'



RELOAD_STATUS_PAINT = False
def StatusDelegate__paint(self, painter, option, index):
	cell = self.getData(index, True)

	if cell['isGroupingRow']:
		return self.paintGroupRow(painter, option, index, cell)

	self.paintBackground(painter, option, index, cell)
	r = option.rect
	x, y, w, h  = r.x(), r.y(), r.width(), r.height()

	DRAW_CENTERED = True

	# todo; Statuses on  Solan1 takes
	if QCONFIG.NEW_STYLE_STATUSES\
	   and cell.value \
	   and self.columnSingle.progressBar\
	   and not isinstance(cell.value, basestring)\
	   and cell.value.code not in ('rej', 'omt','hld'):
		draw_progress_bar(painter, cell, x, y+16, w, 2)

	painter.setPen(self.cachedColors('fontColor'))

	if cell['pixmap']:
		if w > 30:
			painter.drawPixmap(x+3, y+2, cell['pixmap'])
			painter.drawText(x + 20,
			                 y + 2,
			                 w - 6,
			                 h - 2,
			                 Qt.AlignLeft | Qt.AlignTop,
			                 cell.value_display)
		elif DRAW_CENTERED:
			# narrow column; draw icon centered
			painter.drawPixmap((w - cell['pixmap'].rect().width()) / 2 + x,
			                   y + 3,
			                   cell['pixmap'])
		else:
			painter.drawPixmap(x+2, y+2, cell['pixmap'])
	else:
		painter.drawText(x + 2,
		                 y + 2,
		                 w - 6,
		                 h - 2,
		                 Qt.AlignLeft | Qt.AlignTop,
		                 cell.value_display)



RELOAD_CURRENTSTEP_PAINT = False
def CurrentStepDelegate__paint(self, painter, option, index):
	cell = self.getData(index, True)

	if cell['isGroupingRow']:
		return self.paintGroupRow(painter, option, index, cell)

	step, progress, stepStatus = calculate_shot_status(cell._rowSourceData)
	if not step:
		self.paintBackground(painter, option, index, cell)
		return
	if step=='fin':
		cell.value = '666 fin'
		cell.value_display = 'Final'
	else:
		cell.value_display = step.capitalize()
		cell.value = config_tasks.STEPS3['Shot'].get(step).weight
	cell.value_sort = cell.value

	self.paintBackground(painter, option, index, cell)
	r = option.rect
	x, y, w, h  = r.x(), r.y(), r.width(), r.height()

	DRAW_CENTERED = True

	if step:
		draw_progress_bar(painter, step, progress, x, y+16, w, 2)

	# todo; Statuses on  Solan1 takes
##	if QCONFIG.NEW_STYLE_STATUSES:
##		if cell.value_display \
##		   and self.columnSingle.progressBar\
##		   and not isinstance(cell.value, basestring)\
##		   and cell.value.code not in ('rej', 'omt','hld'):
##			draw_progress_bar(painter, cell, x, y+16, w, 2)
##		else:
##			return

	painter.setPen(self.cachedColors('fontColor'))

	try:
		cell['pixmap'] = config_tasks.STEPS3['Shot'].get(step).icon.getQPixmap()
	except:
		cell['pixmap'] = None


	try:
		statusIcon = config_tasks.STATUSES.get(stepStatus).icon.getQPixmap()
	except:
		statusIcon = None

	if cell['pixmap']:
		if w > 30:
			painter.drawPixmap(x+3, y+2, cell['pixmap'])
			painter.drawText(x + 20,
						     y + 2,
						     w - 6,
						     h - 2,
						     Qt.AlignLeft | Qt.AlignTop,
						     cell.value_display)
		elif DRAW_CENTERED:
			# narrow column; draw icon centered
			painter.drawPixmap((w - cell['pixmap'].rect().width()) / 2 + x,
						       y + 3,
						       cell['pixmap'])
		else:
			painter.drawPixmap(x+2, y+2, cell['pixmap'])
	else:
		painter.drawText(x + 2,
				         y + 2,
				         w - 6,
				         h - 2,
				         Qt.AlignLeft | Qt.AlignTop,
				         cell.value_display)
	if statusIcon:
		#painter.drawPixmap(x+56, y+2, statusIcon)
		painter.drawPixmap(x+w-20, y+2, statusIcon)

def draw_progress_bar(painter, status, progress, x, y, w, h, rect=None):
##	if data.value is None or isinstance(data.value, basestring): # u'default_shot_status_-_1408790068'
##		return
##	#status = data.value.code
	if rect:
		y = rect.y() + rect.height() - 19
		h = 2
##	try:
##		progress = int((w/100.0) * (data.value.progress * 1))
##	except Exception as err:
##		progress = None
##		print 'paint error', status, repr(err)
	if progress:
		rect_dimensions = x, y, (w/100.0 * progress), h
		rect = QtCore.QRect(*rect_dimensions)
		if status in ('wtg', 'rdy'):
			color = QtGui.QColor(105,105,105) # grey
		elif status in ('layout', 'setup', 'block'):
			color =QtGui.QColor(196,211,246)	 # blue
			#color =QtGui.QColor(158,0,93)	 # lilla
		elif status == 'anim':
			color = QtGui.QColor(143,150,235)
		elif status in ('sim', 'fx'):
			color = QtGui.QColor(146,175,236)
		elif status == 'light':
			color =QtGui.QColor(255,235,159)
		elif status in ('render', 'vfx'):
			color =QtGui.QColor(255,178,106)
		elif status=='comp':
			color = QtGui.QColor(76,116,59) # green
			#color = QtGui.QColor(255,203,245) # light pink
		elif status=='fin':
			color = QtGui.QColor(120,120,120) # green
		else:
			color = QtGui.QColor(1,160,102) # green

		#color = QtGui.QColor(76, 128, 191) # very blue
		#color = QtGui.QColor(68, 121, 186)	 # blue

		#pen = QtGui.QPen(color)
		#pen.setColor(color)
		#pen.setWidth(22)
		painter.setPen(color.toRgb())
		painter.drawRect(rect) # ltrb
		painter.fillRect(rect, color)



		# dark line below
##		if h<43:
##			pen = QtGui.QPen(QtGui.QColor(57,57,57))
##			pen.setWidth(1)
##			painter.setPen(pen)
##			painter.drawLine(x,y,w+1066,y)

	#painter.drawLine(x, y, x+20, y)



def setHalfBitch(window, corner):
	#x,y = QtGui.QCursor().x()
	desktop = QtGui.QApplication.desktop()
	geometry = desktop.screenGeometry(window.gui.widget)
	availableGeometry = desktop.availableGeometry(window.gui.widget)
	window._unMaximisedSize = window.width(), window.height(), window.x(), window.y()

	window.resize(availableGeometry.width()/2, availableGeometry.height())
	if corner=='left':
		window.move(0, 0)
	else:
		window.move(availableGeometry.width()/2, 0)





def printTiming(app):
	import qshot.loggers, pprint
##	print 'LONGEST QUERIES:'
##	queries = sorted(qshot.loggers.TIMING_QUERY2)#, key=lambda x:x[0])
##	pprint.pprint(queries[-3:])
##
##	print '\nMAIN_TIMING:'
##	pprint.pprint(qshot.loggers.MAIN_TIMING)

	print '\nTIMING_DELEGATES:'
	TIMING_DELEGATES = qshot.loggers.TIMING_DELEGATES.copy()
	#[TIMING_DELEGATES.pop(k) for k in ('HtmlDelegate_timing','filmstrip',
	#                                   'filmstrip2','filmstrip_pixmaps','filmstrip_timing')]
	timing_base = TIMING_DELEGATES.pop('base')
	pprint.pprint(TIMING_DELEGATES)

	#---------------------------------------------------------------------------
	EAGER = False
	print 'Cell.setCellData(eager=%s)' % EAGER
	tm = time.time()
	view = app.page().CONTROLLER.VIEW
	items = view.getItems()
	cells = []
	for item in items:
		# force calculating all cells
		if item.DATA:
			cells.extend([item.getRowCell(k, eager=True) for k in item.DATA.columnNames])
	if EAGER:
		print 'Got %i cells eagerly: %s sec' % (len(cells), round(time.time()-tm, 3))

	cellTimes = {}
	for c in cells:
		if c._cellTime:
			key = (c.__class__.__name__, c.colName)
			cellTimes.setdefault(key, [0,0])
			cellTimes[key][0] += 1
			cellTimes[key][1] += c._cellTime
	cellTimes = [(k,v) for k,v in cellTimes.items()]
	cellTimes = sorted(cellTimes, key=lambda x: x[1][1])
	cellTimes.reverse()
	#pprint.pprint(cellTimes)
	for (classname, colname), (calls, timed) in cellTimes:
		if timed > 0.01:
			timed = round(timed, 3)
			print '{classname:>20} {colname:>20}: {calls:>6} {timed:>6}'.format(**locals())

	#---------------------------------------------------------------------------
	print 'TIMING_DELEGATES'
	timing_base_text = []
	print '----------------------------------------'
	print '                       time  calls   avg'
	for k in sorted(timing_base):
		if k not in ('FAEN I HELVETE', 'punkShit'):
			data = {'k': k.replace('BaseDelegate.',''),
				    'calls': timing_base[k][0],
				    'time':  round(timing_base[k][1], 3),
				    'avg': 0}
			if timing_base[k][0] and timing_base[k][1]:
				data['avg'] = round(timing_base[k][1] / timing_base[k][0], 3)
			print '{k:>20}  {time:>5} {calls:>6} {avg:>5}'.format(**data)

	#---------------------------------------------------------------------------

	print '\n_getColorsPissHack'
	import qshot.lib.prettytable as pt
	headers = ['col', 'time', 'calls', 'avg']
	table = pt.PrettyTable(headers)
	table.sortby = 'time'
	table.reversesort = True
	for k in headers:
		table.align[k] = 'r'

	skip = 0
	minimum = 0.049
	for colname, (calls,timed) in timing_base['FAEN I HELVETE'].items():
		if timed > minimum:
			table.add_row([colname, round(timed,3), calls, round(timed/calls,3)])
		else:
			skip += 1
	print table
	print 'Skipped %i entries with value below %s' % (skip, minimum)

	print '\nvanilla colors'

	import qshot.lib.prettytable as pt
	headers = ['col', 'time', 'calls', 'avg']
	table = pt.PrettyTable(headers)
	table.sortby = 'time'
	table.reversesort = True
	for k in headers:
		table.align[k] = 'r'

	skip = 0
	minimum = 0
	for colname, (calls,timed) in timing_base['punkShit'].items():
		if timed > minimum:
			table.add_row([colname, round(timed,3), calls, round(timed/calls,3)])
		else:
			skip += 1
	print table
	if skip:
		print 'Skipped %i entries with value below %s' % (skip, minimum)

	#---------------------------------------------------------------------------


"""
TIMING_DELEGATES:
{'HtmlDelegate': {'calls': 26299,
                  'doc-calls': 7514,
                  'doc-total': 1.9160029888153076,
                  'getWrapText': 0.4810023307800293,
                  'wrap-calls': 18785,
                  'wrap-total': 2.147001028060913},
 'HtmlDelegate_timing': True,
 'filmstrip': {'A': 0,
               'B': 0,
               'C': 0,
               'D': 0,
               'E': 0,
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
