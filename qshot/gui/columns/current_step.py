import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates
import qshot.config_tasks as config_tasks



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

class CurrentStepColumn(qgrid_columns.Column):
	def __init__(self, *args, **kwargs):
		self._defaults = {
			'datatype': 'status',
			'name': 'current_step',
			'nicename': 'Current Step',
			'cellDelegateClass': CurrentStepDelegate,
			'cellContextMenu': CurrentContextMenu,
			'showMenuOnDoubleClick': True,
			'width': 25,
			'copyable': False,
			'progressBar': True
		}
		super(CurrentStepColumn, self).__init__(*args, **kwargs)

##	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
##
##		import qshot.scratch
##		try:
##			qshot.scratch.CurrentStepCell_setCellData(self)
##		except:
##			self.value = None
##			self.value_display = 'goddamn error 397387'
##
##
##class CurrentStepCell(qgrid_data.Cell):
##	_icons = qshot.config_tasks.STATUSES._icons
##
##	def setCellData(self):
##		tm = time.time()
##
##		self._cellTime = time.time()-tm


class CurrentStepDelegate(qgrid_delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(CurrentStepDelegate, self).__init__(*args, **kwargs)
		opac = 100
		self._progressColors = {
			'wtg':     QtGui.QColor(105,105,105, opac), # grey
		    'layout':  QtGui.QColor(196,211,246, opac), # blue
		    'anim':    QtGui.QColor(143,150,235, opac),
		    'sim_vfx': QtGui.QColor(143,150,235, opac),
		    'light':   QtGui.QColor(255,235,159, opac),
		    'render':  QtGui.QColor(255,178,106, opac),
		    'comp':    QtGui.QColor(76,116,59, opac), # green
		    'fin':     QtGui.QColor(120,120,120, opac), # green
		    'default': QtGui.QColor(1,160,102, opac) # green
		}

	def paint(self, painter, option, index, data=None):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		step, progress, stepStatus = calculate_shot_status(rowDataX)
		if not step:
			self.paintBackground(painter, option, index, colConfigX)
			return
		if step=='fin':
			cellDataX['value'] = '666 fin'
			cellDataX['display'] = 'Final'
		else:
			cellDataX['value'] = config_tasks.STEPS3['Shot'].get(step).weight
			cellDataX['display'] = step.capitalize()
		#cell.value_sort = cell.value

		self.paintBackground(painter, option, index, colConfigX)

		DRAW_CENTERED = True
		rect = option.rect
		x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()
		if step:
			self.drawProgressBar(painter, step, progress, x, y, w, h)

		painter.setPen(self.cachedColors('fontColor'))

		try:
			cellDataX['pixmap'] = config_tasks.STEPS3['Shot'].get(step).icon.getQPixmap()
		except:
			cellDataX['pixmap'] = None

		try:
			statusIcon = config_tasks.STATUSES.get(stepStatus).icon.getQPixmap()
		except:
			statusIcon = None

		if cellDataX['pixmap']:
			if w > 30:
				painter.drawPixmap(x+3, y+2, cellDataX['pixmap'])
				painter.drawText(x + 20,
					             y + 2,
					             w - 6,
					             h - 2,
					             Qt.AlignLeft | Qt.AlignTop,
					             cellDataX['display'])
			elif DRAW_CENTERED:
				# narrow column; draw icon centered
				painter.drawPixmap((w - cell['pixmap'].rect().width()) / 2 + x,
					               y + 3,
					               cellDataX['pixmap'])
			else:
				painter.drawPixmap(x+2, y+2, cellDataX['pixmap'])
		else:
			painter.drawText(x + 2,
				             y + 2,
				             w - 6,
				             h - 2,
				             Qt.AlignLeft | Qt.AlignTop,
				             cellDataX['display'])
		if statusIcon:
			#painter.drawPixmap(x+56, y+2, statusIcon)
			painter.drawPixmap(x+w-20, y+2, statusIcon)

	def drawProgressBar(self, painter, status, progress, x, y, w, h, rect=None):
	##	if data.value is None or isinstance(data.value, basestring): # u'default_shot_status_-_1408790068'
	##		return
	##	#status = data.value.code
		if rect:
			y = re2ct.y() + rect.height() - 19
			h = 2
	##	try:
	##		progress = int((w/100.0) * (data.value.progress * 1))
	##	except Exception as err:
	##		progress = None
	##		print 'paint error', status, repr(err)
		if progress:
			opac = 100
			rect_dimensions = x, y, (w/100.0 * progress), h
			rect = QtCore.QRect(*rect_dimensions)
			colors = self._progressColors
			if status in ('wtg', 'rdy'):
				color = colors['wtg'] # QtGui.QColor(105,105,105, opac) # grey
			elif status in ('layout', 'setup', 'block'):
				color = colors['layout'] # QtGui.QColor(196,211,246, opac)	 # blue
				#color =QtGui.QColor(158,0,93)	 # lilla
			elif status == 'anim':
				color = colors['anim'] # QtGui.QColor(143,150,235, opac)
			elif status in ('sim', 'fx'):
				color = colors['sim_vfx'] # QtGui.QColor(146,175,236, opac)
			elif status == 'light':
				color = colors['light'] # QtGui.QColor(255,235,159, opac)
			elif status in ('render', 'vfx'):
				color = colors['render'] # QtGui.QColor(255,178,106, opac)
			elif status=='comp':
				color = colors['comp'] # QtGui.QColor(76,116,59, opac) # green
			elif status=='fin':
				color = colors['fin'] # QtGui.QColor(120,120,120, opac) # green
			else:
				color = colors['default'] # QtGui.QColor(1,160,102, opac) # green

			# QtGui.QColor(76, 128, 191) # very blue
			# QtGui.QColor(68, 121, 186)	 # blue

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



class CurrentContextMenu(qshot.gui.menus.ViewContextMenu):
	# Huh_ Isnt this the same as StatusContextMenu
	set_status = QtCore.pyqtSignal(unicode, list, unicode)

	__debug = qshot.loggers.register_logger('CurrentContextMenu').debug

	def add_items_first(self):
		pass
	def add_items_last(self):
		pass

	def add_items(self):
		self.__debug('')
		statuses = config_tasks.get_statuses(self.data['entity_type'],
		                                           self.data['projectname'])

		for status in statuses:
			icon = status.icon
			if icon:
				icon = icon.getQIcon()
			self.makeAction(status.name,
			                lambda x, status_code=status.code: self.emit_set_status(status_code),
			                icon)
		self.addSeparator()

		qth.makeAction(self, 'Clear Status',
		               lambda x: self.emit_set_status(''))
	setup_menu = add_items

	def emit_set_status(self, status_code):
		self.__debug('emit_set_status %s' % (status_code))
		#self.set_status.emit(ids, status_code)
		ids = [e.sourcedata['id'] for e in self.selected]

		self.signal_command.emit('save_multiple', {'colname': 'status',
		                                           'ids': ids,
		                                           'value':status_code})


import qshot.config_tasks as config_tasks
def calculate_shot_status(shot):
	if not shot.get('_tasks') or shot['_tasks'] == 'deferred_load':
		return None, None, None

	sts = dict((t['step'],t['status']) for t in shot['_tasks'])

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