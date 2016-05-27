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
from qshot.qt import QtGui, QtCore, Qt, Qg, Qc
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
"""
def copyLink(widget, entities, setClipboard=True, **kwargs):
	#if not all([e['entity_type'] in ('Shot','Asset','Version')]
	if 'time_called' in kwargs:
		' .-.-.-. copyLink start', round(time.time()-kwargs['time_called'])
	tm = time.time()
	if not entities:
		entities = widget.currentPage().get_selected_entities()
	if not entities:
		return ''
	entity_type = set([x['entity_type'] for x in entities])
	if len(entity_type) > 1:
		QtGui.QMessageBox.warning(widget, 'Warning',
		                          'Can only copy one entity type at a time',
		                          QtGui.QMessageBox.Ok)
	entity_type = entity_type.pop()

	projectname = set([x.get('projectname') for x in entities])
	ids = map(str, [x['id'] for x in entities])
	codes = [x['code'] for x in entities]
	len_codes = len(','.join(codes))

	links = ','.join(codes)
	link_attr = 'code'
	if len(links) > 60 \
	   or entity_type not in ('Sequence','Shot','Take','Asset'):
		links = ','.join(ids)
		link_attr = 'id'

	# eg qshot://hakkebakke/Shot/code=q008.7_s042.0
	#    qshot://hakkebakke/Shot/id=24645,26002,24648,24649 ...
	url = 'qshot://%s/%s/%s=%s' % (list(projectname)[0], entity_type, link_attr, links)

	if setClipboard:
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(url)
		print ' .-.-.-. copyLink', round(time.time()-tm), 'done'

		urlText = url
		if len(url)>80:
			urlText = url[:80]+'...'
		message = ('<b>Copied URL for %i selected %s '
			       'to memory:</b><br>%s') \
			      % (len(entities), entity_type.lower()+'s', urlText)
		widget.show_info_popup(message, 3000)
	return url

def pasteLink(widget):
	text = QtGui.QApplication.clipboard().text()
	if text.startswith('qshot://'):
		widget.show_info_popup(('<b>Paste URL:</b><br>'+text), 2000)
		QtGui.QApplication.processEvents()

		projectname, entity_type, values = \
			text.strip().replace('qshot://','').split('/')
		widget.setPage(entity_type, projectname,
			           after_switch_args={'setUrl': values})
	else:
		widget.show_info_popup(('No Qshot URL in paste'), 2000)
"""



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





##if __name__=='__main__':
##	import qshot.sql.model as m
##	take = m.Take.query(m.Take).filter_by(code='q002.0_s004.0_Test_t1').first()
##	set_main_take(take)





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


##def find_takes(fancyfilters, text_search=''):
##	import qshot.api.query as api_query
##	query = api_query.Query Set('Take',
##		                       fancyfilters = fancyfilters,
##		                       joinedload = joinedload)
##
##	takes = query.extract()
##	for t in takes:
##		if not t['shotname']:
##			t['shotname'] = t['code'][:13]
##
##	#versions = add_master_version('Take', takes,
##	#                              kwargs.get('step', 'shoot'), inject=True)
##	return takes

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



