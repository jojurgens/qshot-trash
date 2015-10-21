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
from qshot.qt import QtGui, QtCore, Qt, Qg, Qc
import qshot.config as QCONFIG
import qshot.icons2 as qicons2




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
	dest = Path(source.replace('S:/pipeline/qshot_storage',
		                       'C:/qvisten_pipeline/qshot_storage'))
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
	import qshot.api.thumbnail2 as api_thumbnail2
	reload(api_thumbnail2)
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
	import qshot.thumbnail.thumbnail_25 as thumbnail_25
	thumbnail_25.refresh_thumbnails('Version', versions, rotate=rotate)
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





##if __name__=='__main__':
##	import qshot.sql.model as m
##	take = m.Take.query(m.Take).filter_by(code='q002.0_s004.0_Test_t1').first()
##	set_main_take(take)


def load_takes(self, projectname, filters, step, load_id):
	tm = time.time()
	import qshot.api as api
	import qshot.api.find as api_find
	SHIT = {}
	if isinstance(filters, dict) and 'fancyfilters' in filters:
		# hmm, ShotDetails fancyfilters are wrongly formatted
		filters['fancyfilters'].append(['status','is_not', 'planned'])
	if QCONFIG.debug['reload_take_find']:
		reload(api)

##	result_takes = api.find('Take', filters,
##	                        load_id = load_id,
##	                        return_new = True)

	result_takes = api_find.fancyfind('Take', filters,
	                                  load_id=load_id, caller='load_takes')

	for take in result_takes.data:
		take['_thumbnail'] = 'deferred'
		if 'shots' in take:
			# todo: EntityList doesnt load linked shots and such yet
			shoot_task = [t for t in take['shots'][0]['tasks'] \
						  if t['step'] == 'shoot']
			if shoot_task:
				take['Shoot Status'] = shoot_task[0]['status']
				for k in ('id seqname title tagstr '
						  'shoot_week comp_week location cut_duration '
						  'sm_camera sm_moco sm_mattepaint sm_vfx '
						  'vfx_chromakey vfx_mattepainting vfx_setextension '
						  'vfx_rigremoval vfx_tracking vfx_cg vfx_roto '
						  'vfx_prep vfx_comp').split(' '):
					take['Shot>'+k] = take['shots'][0][k]

	__tm_load_shot = time.time()
	self._afterLoad(result_takes.data,
	                emit_selection_changed=False,
	                caller='TATATATTATATA.load_takes')
	__tm_load_shot = time.time()-tm

	from qshot.sql.model import Version
	columns = ['Version.id', 'Version.code', 'Version.projectname', 'Version.project_id',
		       'Version.step', 'Version.status', 'Version.newest', 'Version.take_id',
		       'Version.oldest', 'Version.days', 'Version.path_base', 'Version._thumbnail',
		       'Version.missing_frameranges', 'Version.size', 'Version.length']

	# todo 2.4 - fetching both shoot and denoise here
	result_versions = api_find.fancyfind('Version',
		                            fancyfilters = [['take_id', 'is',  [x['id'] for x in result_takes.data]],
	                                                ['step', 'is', ['shoot','denoise']]],
		                            load_id = load_id,
		                            column_names = columns)

	versions = {}
	for v in result_versions.data:
		versions.setdefault(v['take_id'], [])
		versions[v['take_id']].append(v)
	for take_id, take_versions in versions.items():
		take_versions = sorted(take_versions, key=lambda x: x['newest'])
		versions[take_id] = take_versions[-1]

	self.parent.inject_column('version_latest', versions, load_id=load_id)

	# inject version thumbnails
	__tm_inject = time.time()
	thumbnails = []
	for take_id, v in versions.items():
		if v and v['_thumbnail']:
			thumbnails.append([take_id, 'thumbnail', v['_thumbnail']])
	self.parent.inject2(thumbnails, load_id=load_id)
	__tm_inject = time.time()-__tm_inject

##	__tm_processEvents = time.time()
##	QtGui.QApplication.processEvents()
##	__tm_processEvents = time.time()-__tm_processEvents


##	SHIT = {
##	    'query take':      round(result_takes._timing['execute'],3),
##	    'query_versions':  round(result_versions._timing['execute'],3),
		#'count versions':  result_versions['count'],
		#'count takes':     result_takes['count'],
##	    'load_grid':       round(__tm_load_shot,3),
##	    'inject_versions': round(__tm_inject,3),
##	}


##	# get versions
##	result_versions_old = api.find('Version',
##	                           fancyfilters = ['take_id', 'is',  [x['id'] for x in data]],
##	                           load_id = load_id,
##	                           order_by='newest',
##	                           return_new = True)
##	SHIT['query_versions_old'] = round(result_versions_old['time'],3)
##	print '\n',load_id
##	for k in sorted(SHIT.keys()):
##		print k.ljust(20,'.')+str(SHIT[k])



##def makeAction(parent, label, callback=None, icon='', tooltip='', enabled=True,
##               checkable=False, checked=False):
##	action = QtGui.QAction(parent)
##
##	action.setText(label)
##
##	if callback:
##		action.triggered[bool].connect(callback)
##
##	if icon:
##		qicon = QtGui.QIcon()
##		qicon.addPixmap(QtGui.QPixmap(icon), QtGui.QIcon.Normal, QtGui.QIcon.Off)
##		action.setIcon(qicon)
##
##	if tooltip:
##		action.setToolTip(tooltip)
##		action.setStatusTip(tooltip)
##
##	if not enabled:
##		action.setDisabled(True)
##
##	#if checkable or checked:
##	action.setCheckable(checkable)
##	if checked:
##		action.setChecked(True)
##
##	parent.addAction(action)


def find_takes(fancyfilters, text_search=''):
	import qshot.api.query as api_query
	query = api_query.QuerySet('Take',
		                       fancyfilters = fancyfilters,
		                       joinedload = joinedload)

	takes = query.extract()
	for t in takes:
		if not t['shotname']:
			t['shotname'] = t['code'][:13]

	#versions = add_master_version('Take', takes,
	#                              kwargs.get('step', 'shoot'), inject=True)
	return takes


import qshot.qgrid.config as QGRID_CONFIG2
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
def StatusDelegate__paint(self, painter, option, index, cell):
	rowNum, colNum, item, cell, displayValue = self.getData(index)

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

	painter.setPen(self._CACHED_COLORS['fontColor'])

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
def CurrentStepDelegate__paint(self, painter, option, index, cell):
	rowNum, colNum, item, cell, displayValue = self.getData(index)

	if cell['isGroupingRow']:
		return self.paintGroupRow(painter, option, index, cell)

	step, progress, stepStatus = calculate_shot_status(cell._rowSourceData)
	if not step:
		self.paintBackground(painter, option, index)
		return
	if step=='fin':
		cell.value = '666 fin'
		cell.value_display = 'Final'
	else:
		cell.value_display = step.capitalize()
		cell.value = config_tasks.STEPS3['Shot'].get(step).weight
	cell.value_sort = cell.value

	self.paintBackground(painter, option, index)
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

	painter.setPen(self._CACHED_COLORS['fontColor'])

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



