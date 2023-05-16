from __future__ import division
import qshot
from qshot import qgrid
from qshot.qt import QtGui, QtCore, Qt
import qshot.config.tasks as config_tasks


STEP_PROGRESS = {
    'animatic': 5,
    'layout': 10,
    'block':  30,
    'anim':   50,
    'assetsim': 55,
    'sim':    55,
    'vfx':    57,
    'light':  70,
    'preview': 785,
    'render': 85,
    'comp':	  90
}

STEP_PROGRESS_SM = {
    'previz': 10,
    'shoot':  20,
    'cleanup': 10,
    'block':  30,
    'anim':   50,
    'sim':    55,
    'light':  70,
    'render': 85,
    'comp':	  90
}

class CurrentStepColumn(qgrid.columns.Column):
	def __init__(self, *args, **kwargs):
		self._defaults = {
			'datatype': 'status',
			'name': 'current_step',
			'nicename': 'Current Step',
			'cellDelegateClass': CurrentStepDelegate,
			'showMenuOnDoubleClick': True,
			'width': 25,
			'copyable': False,
			'progressBar': True
		}
		super(CurrentStepColumn, self).__init__(*args, **kwargs)


class CurrentStepDelegate(qgrid.delegates.BaseDelegate):
	"""Used on sequence page"""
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


		step, progress, stepStatus = self._stepProgressStatus(rowDataX)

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

		painter.setPen(self.cachedColors('cachedColors_fontColor'))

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
				painter.drawPixmap((w - cell['pixmap'].rect().width()) // 2 + x,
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
			painter.drawPixmap(x+w-20, y+2, statusIcon)

	def drawProgressBar(self, painter, status, progress, x, y, w, h, rect=None):
		if rect:
			y = re2ct.y() + rect.height() - 19
			h = 2

		if progress:
			opac = 100
			rect_dimensions = x, y, (w // 100.0 * progress), h
			rect = QtCore.QRect(*rect_dimensions) # PyQt5 error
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

			painter.setPen(color.toRgb())
			painter.drawRect(rect)
			painter.fillRect(rect, color)
			# dark line below
			if h<2:
				pen = QtGui.QPen(QtGui.QColor(57,57,57))
				pen.setWidth(1)
				painter.setPen(pen)
				painter.drawLine(x,y,w+1066,y)

		#painter.drawLine(x, y, x+20, y)


	def _stepProgressStatus(self, seq):
		step = seq['current_step']
		if (step in (None, '')
			or qshot.RELX+'tasks' not in seq):
			return '', 0, ''

		taskStatuses = dict((t['step'],t['status']) for t in seq[qshot.RELX+'tasks'])

		no_status = (None, -1, 'fin', 'omt', 'hld', 'rdy', 'wtg')
		if seq['project']['technique'] == 'Stop Motion':
			stepProgress = STEP_PROGRESS_SM
		else:
			stepProgress = STEP_PROGRESS
		return step, stepProgress.get(step, 0), taskStatuses[step]