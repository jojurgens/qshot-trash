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
import qshot._config as QCONFIG
import qshot.icons2 as qicons2

def on_hakkeTab_selectionChanged_hoho(mainTabPage, selected):
##	# goddamn hack - EntityTabs (and Notes) belong to main Asset page, so find
##	# corresponding asset rows and just load stuff for them
##	assets = dict((a['id'],a) for a in mainTabPage.ENTITY_LIST2)
##	matching_assets = []
##	for x in selected:
##		matching_assets = assets[x['asset_id']
	selected = dict((x.sourcedata['asset_id'],x.sourcedata) for x in selected)
	if selected:
		assets = [{'entity_type': 'Project',
		           'id': task['asset_id'],
		           'code': 't393u',
			       'project': task['project']}
			      for task in selected.values()]
		#assets = set(assets)
		mainTabPage._loadManager.loadSubtabs(assets, None)
	else:
		mainTabPage.sub_tabs.clear()

##import qshot.apps.qtray.launcher as launcher
##class QLaunch(launcher.QLaunch):
##	def __init__(self, *args, **kwargs):
##		super(QLaunch, self).__init__(*args, **kwargs)
##		self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
##
##		action = QtGui.QAction(self)
##		action.setShortcut('Esc')
##		action.triggered.connect(lambda *x: self.hide())
##		self.addAction(action)

##def _inject_versiondata(self, row, version):
##	if version:
##		for k, cell in row.items():
##			if k.startswith('Version>'):
##				k = k.split('>')[1]
##				cell.inject(version[k])

def _on_switch_tabs(self, tabnum):
	# haha such a hack
	from qshot.gui.pages.entity_page import LazyWidget
	if tabnum==0:
		if self.tab_details and self.tab_details.__dict__.get('DIRTY'):
			# How can we know it hasnt been built?
			self.tab_details.clear()
			if self.tab_details.DIRTY:
				self.GRID.reload(_caller='_on_switch_tabs')
				self.tab_details.DIRTY = False
	else:
		lazyWidget = self.page_layout.shitTab.currentWidget()
		lazyWidget.build()
	self.sub_tabs.clear()
##		what = tabWidget.TAB_NAME
##	if what=='entityForm':
##		if isinstance(self.tab_details, LazyWidget):
##			# Call build first, in case tab hasnt been built
##			self.tab_details = self.tab_details.build()
##	elif what=='taskApproval'
##		if isinstance(self.tab_hakketest, LazyWidget):
##			# Call build first, in case tab hasnt been built
##			self.tab_hakketest = self.tab_hakketest.build(load=True)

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
			elif columnConfig.datatype=='str':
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


def save_multiple_sep2014(page, entities, key, value, after_save_NEW_callback=None):
	if not all([e[0]==entities[0][0] for e in entities]):
		raise Exception('only one entity type at a time')
	from qshot.sql.save import set_multi_value
	changed_records = set_multi_value(entities[0][0],
		                              [e[1] for e in entities], key, value)
	page.GRID.inject_update_records(key, changed_records)
# dont pass entity dict yet
##	if not len(set([e['entity_type'] for e in entities]))==1:
##		raise Exception('only one entity type at a time')
##	from qshot.sql.save import set_multi_value
##	changed_records = set_multi_value(entities[0]['entity_type'],
##	                                  [e['id'] for e in entities],
##	                                  key, value)
##	page.GRID.inject_update_records(key, changed_records)



if __name__=='__main__':
	import qshot.sql.model as m
	take = m.Take.query(m.Take).filter_by(code='q002.0_s004.0_Test_t1').first()
	set_main_take(take)



def Assetfile_build_query(self):
	filters = self.get_filters('Assetfile_build_query')
	if self.current_entities: # self.config_page['is_subtab']
		entity_type = self.current_entities[0]['entity_type']
		if entity_type=='Assetfile':
			# show related images (other items belonging to the same entity as the selected one)
			link_type = self.current_entities[0]['link_type']
			link_id_column = link_type.lower()+'_id'
			ids = [e[link_id_column] for e in self.current_entities]
			conditions = [[link_id_column, 'is', ids]]
		else:
			ids = [e['id'] for e in self.current_entities]
			conditions = [[entity_type.lower()+'_id', 'is', ids]]
			if entity_type=='Project':
				conditions.append(['show_in_project_gallery', 'is', [True]])
			else:
				conditions.append(['link_type', 'is', [entity_type]])
	else:
		conditions =  [
			['projectname', 'is', [self.config_page['projectname']]]]
		# This is *probably* the project wide Gallery page
		if filters.get('link_type')=='Project':
			conditions.append(['show_in_project_gallery', 'is', [True]])
		elif 'link_type' in filters and filters['link_type']!='All':
			conditions.append(['link_type', 'is', [filters['link_type']]])


	if filters.get('type'):
		if filters['type']==[u'(none)']:
			conditions.append(['type', 'is', None])
		else:
			conditions.append(['type', 'is', filters['type']])

	if filters.get('date_added'):
		conditions.append(['created_at', '>=', filters['date_added']])

	if filters.get('shot_id') and filters['link_type']=='Shot':
		conditions.append(['shot_id', 'is', filters['shot_id']])

##		if filters.get('version'):
##			conditions.append(['version', 'is', filters['version']])

	if filters.get('status'):
		conditions.append(['status', 'is', filters['status']]) # todo (none)

	if filters.get('path'):
		conditions.append(['path_origin', 'contains', filters['path']])

	if filters.get('comment'):
		conditions.append(['comment', 'contains', filters['comment']])


	#self.__debug(str(conditions))

	conditions = {
		'conditions': {
		    'operator': 'and',
		    'conditions': conditions
		    },
		'show_latest_version': self.toolBar.show_latest_version.isChecked()
	}
	return conditions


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

	result_takes = api_find.fancyfind('Take', filters, load_id = load_id)

	for take in result_takes.data:
		#for s in t['shots']:
		take['_thumbnail'] = 'deferred'
		#take['version_latest'] = 'deferred_load'
		if take.get('shots'):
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
	self._on_data_loaded(result_takes.data,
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

	self.inject_column('version_latest', versions, load_id=load_id)

	# inject version thumbnails
	__tm_inject = time.time()
	thumbnails = []
	for take_id, v in versions.items():
		if v and v['_thumbnail']:
			thumbnails.append([take_id, 'thumbnail', v['_thumbnail']])
	self.inject2(thumbnails, load_id=load_id)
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


def find_takes(fancyfilters, text_search='', joinedload=None):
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
def StatusDelegate__paint(self, painter, option, index, data):
	data = data or index.internalPointer().itemData[index.column()]

	if data['isGroupingRow']:
		return self.paintGroupRow(painter, option, index, data)

	self.paintBackground(painter, option, index)
	r = option.rect
	x, y, w, h  = r.x(), r.y(), r.width(), r.height()

	DRAW_CENTERED = True

	# todo; Statuses on  Solan1 takes
	if QCONFIG.NEW_STYLE_STATUSES\
	   and data.value \
	   and self.columnSingle.progressBar\
	   and not isinstance(data.value, basestring)\
	   and data.value.code not in ('rej', 'omt','hld'):
		draw_progress_bar(painter, data, x, y+16, w, 2)

	painter.setPen(self._CACHED_COLORS['fontColor'])

	if data['pixmap']:
		if w > 30:
			painter.drawPixmap(x+3, y+2, data['pixmap'])
			painter.drawText(x + 20,
			                 y + 2,
			                 w - 6,
			                 h - 2,
			                 Qt.AlignLeft | Qt.AlignTop,
			                 data.value_display)
		elif DRAW_CENTERED:
			# narrow column; draw icon centered
			painter.drawPixmap((w - data['pixmap'].rect().width()) / 2 + x,
			                   y + 3,
			                   data['pixmap'])
		else:
			painter.drawPixmap(x+2, y+2, data['pixmap'])
	else:
		painter.drawText(x + 2,
		                 y + 2,
		                 w - 6,
		                 h - 2,
		                 Qt.AlignLeft | Qt.AlignTop,
		                 data.value_display)



RELOAD_CURRENTSTEP_PAINT = False
def CurrentStepDelegate__paint(self, painter, option, index, data):
	data = data or index.internalPointer().itemData[index.column()]

	if data['isGroupingRow']:
		return self.paintGroupRow(painter, option, index, data)

	step, progress, stepStatus = calculate_shot_status(data._rowSourceData)
	if not step:
		self.paintBackground(painter, option, index)
		return
	if step=='fin':
		data.value = '666 fin'
		data.value_display = 'Final'
	else:
		data.value_display = step.capitalize()
		data.value = config_tasks.STEPS3['Shot'].get(step).weight
	data.value_sort = data.value

	self.paintBackground(painter, option, index)
	r = option.rect
	x, y, w, h  = r.x(), r.y(), r.width(), r.height()

	DRAW_CENTERED = True

	if step:
		draw_progress_bar(painter, step, progress, x, y+16, w, 2)

	# todo; Statuses on  Solan1 takes
##	if QCONFIG.NEW_STYLE_STATUSES:
##		if data.value_display \
##		   and self.columnSingle.progressBar\
##		   and not isinstance(data.value, basestring)\
##		   and data.value.code not in ('rej', 'omt','hld'):
##			draw_progress_bar(painter, data, x, y+16, w, 2)
##		else:
##			return

	painter.setPen(self._CACHED_COLORS['fontColor'])

	try:
		data['pixmap'] = config_tasks.STEPS3['Shot'].get(step).icon.getQPixmap()
	except:
		data['pixmap'] = None


	try:
		statusIcon = config_tasks.STATUSES.get(stepStatus).icon.getQPixmap()
	except:
		statusIcon = None

	if data['pixmap']:
		if w > 30:
			painter.drawPixmap(x+3, y+2, data['pixmap'])
			painter.drawText(x + 20,
						     y + 2,
						     w - 6,
						     h - 2,
						     Qt.AlignLeft | Qt.AlignTop,
						     data.value_display)
		elif DRAW_CENTERED:
			# narrow column; draw icon centered
			painter.drawPixmap((w - data['pixmap'].rect().width()) / 2 + x,
						       y + 3,
						       data['pixmap'])
		else:
			painter.drawPixmap(x+2, y+2, data['pixmap'])
	else:
		painter.drawText(x + 2,
				         y + 2,
				         w - 6,
				         h - 2,
				         Qt.AlignLeft | Qt.AlignTop,
				         data.value_display)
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

import qshot.icons2 as qicons2

_iconpath = r'C:\qvisten_pipeline\qshot-dev\qshot\entities\note\ui'
_ICONS = {
    'type': {
        'sticky':  qicons2.Icon(_iconpath+'/sticky.png'),
        'comment': qicons2.Icon(_iconpath+'/info.png'),
        'todo':    qicons2.Icon(_iconpath+'/todo.png')
    },
    'status': {
        'unread': qicons2.shotgun.rdy,
        'read': qicons2.shotgun.fin,
        'ip': qicons2.shotgun.ip,
        'rev': qicons2.shotgun.rev,
        'apr': qicons2.shotgun.apr,
        'closed': qicons2.shotgun.omt
    }
}

def AllShitDelegate_paint(self, painter, option, index):
	#self.parent().setStyleSheet('border: 1px solid rgb({0},{0},{0});'.format(self.gridColor))
##	w = self.parent().topLevelWidget()
##	for c in self.parent().topLevelWidget().findChildren(Qg.QWidget):
##		name = str(c).split(' ')[0]+'> '
##		c.setToolTip(name+c.objectName())

	item = index.internalPointer()#.itemData[index.column()]
	if item.isGroupingRow: # This must be at beginning of all paint methods, if they call super
		return self.paintGroupRow(painter, option, index)

	cell = item.itemData[index.column()]
	rowdata = item._sourceData_
	kuk = cell.value_display

	self.paintBackground(painter, option, index)

	rect = option.rect
	x,y,w,r,b = rect.x(), rect.y(), rect.width(), rect.right(), rect.bottom()
	x += 3
	y += 3

	align = Qt.AlignLeft|Qt.AlignTop
	grey = 180
	if rowdata['closed']:
		grey = 150

	# STEP
	link_type = rowdata['linked_entity_type']
	step = rowdata['step']
	if not step and rowdata['author'] \
	   and rowdata['author'].lower() in ('unit','morten.s','janne'):
		# solan hack
		step = 'shoot'
	stepIcon = self._steps[link_type].get(step)
	if stepIcon:
		painter.drawPixmap(x,y, stepIcon)

	noteType = rowdata['type']
	if noteType not in ('todo',None,''):
		painter.drawPixmap(r-16,y, _ICONS['type'][noteType].getQPixmap())
		rightIconOffset = 15
	else:
		rightIconOffset = 0
	painter.save()

	if rowdata['closed']:
		painter.setPen(QtGui.QPen(Qg.QColor(grey,grey,grey)))

	# SUBJECT
	font = Qg.QFont()
	font.setWeight(75)
	font.setBold(True)
	painter.setFont(font)
	subject = rowdata['subject']
	if subject:
		subject = subject.capitalize()
	elif rowdata['step']:
		subject = rowdata['step'].capitalize()

	if rowdata['author']=='Raymond':
		rightTextOffset = 80
	else:
		rightTextOffset = 50

	if step=='shoot':
		# solan hack
		painter.drawText(x+20, y, w-rightTextOffset-rightIconOffset, 20, align, subject)
	else:
		painter.drawText(x+18, y, w-rightTextOffset-rightIconOffset, 20, align, subject)

	painter.restore()
	painter.save()

	# AUTHOR
	painter.setPen(QtGui.QPen(Qg.QColor(grey,grey,grey)))
	painter.drawText(r-rightTextOffset, y, rightTextOffset-2-rightIconOffset, 20, Qt.AlignRight|Qt.AlignTop, rowdata['author'])
	if not rowdata['closed']:
		painter.restore()

	painter.drawText(x, y+16, w, 16, align, rowdata['content'])

	if rowdata['closed']:
		painter.restore()


##def AllShitDelegate_paint(self, painter, option, index):
##	self._steps = {}
##
##	item = index.internalPointer()#.itemData[index.column()]
##	if item.isGroupingRow: # This must be at beginning of all paint methods, if they call super
##		return self.paintGroupRow(painter, option, index)
##
##	cell = item.itemData[index.column()]
##	rowdata = item._sourceData_
##	kuk = cell.value_display
##
##	self.paintBackground(painter, option, index)
##
##	rect = option.rect
##	x,y,w,r,b = rect.x(), rect.y(), rect.width(), rect.right(), rect.bottom()
##
##	align = Qt.AlignLeft|Qt.AlignTop
##
##	# STEP ICON
##	link_type = rowdata['linked_entity_type']
##	if link_type not in self._steps:
##		self._steps[link_type] = dict((x.code,x.icon.getQPixmap())
##	                    for x in config_tasks.get_steps3(link_type, ''))
##		stepIcon = self._steps[link_type].get(rowdata['step'])
##		if stepIcon:
##			painter.drawPixmap(x+2,y+2, stepIcon)
##
##	# NOTE TYPE ICON
##	noteType = rowdata['type']
##	if noteType not in ('todo','',None):
##		painter.drawPixmap(r-16,y, _ICONS['type'][noteType].getQPixmap())
##		#painter.drawPixmap(x,y+16, _ICONS['type'][noteType].getQPixmap())
##		rightTextOffset = 18
##	else:
##		rightTextOffset = 0
##
##	POS
##
##	# SUBJECT
##	painter.save()
##	font = Qg.QFont()
##	font.setWeight(75)
##	font.setBold(True)
##	painter.setFont(font)
##	painter.drawText(x+18, y, w-55-rightTextOffset, 20, align, rowdata['subject'])
##	painter.restore()
##	painter.save()
##
##	painter.drawText(x+18, y+30, w-85-rightTextOffset, 16, align, rowdata['content'])
##	painter.save()
##
##	painter.setPen(QtGui.QPen(Qg.QColor(180,180,180)))
##
##	import qshot.lib.helpers as h
##	age = h.time_ago(rowdata['created_at'])
##	#rowdata['created_at'].strftime('%b %d')
##	autor_date = '%s - %s' % (rowdata['author'], age)
##	#painter.drawText(r-80-rightTextOffset, y, 80, 40, Qt.AlignRight|Qt.AlignTop, autor_date)
##	painter.drawText(x+18, y+14, w, 15, align, autor_date)
##	painter.restore()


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



