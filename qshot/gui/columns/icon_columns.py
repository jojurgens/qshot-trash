# Collecting all columns that use icons. Not much in use yet
import time
import qshot
import qshot.config_tasks as config_tasks
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates


# from qgrid_entities
class StatusDelegate(qgrid_delegates.BaseDelegate):
	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		self.paintBackground(painter, option, index, colConfigX)
		r = option.rect
		x, y, w, h  = r.x(), r.y(), r.width(), r.height()

		DRAW_CENTERED = True
		##if colConfigX.cellProgressBar:
		##	colConfigX.cellProgressBar
	##
		### todo; Statuses on  Solan1 takes
		##if QCONFIG.NEW_STYLE_STATUSES\
		##   and cellDataX['display'] \
		##   and colConfigX.cellProgressBar\
		##   and cellDataX['cellDataX'].code not in ('rej', 'omt','hld'):
		##	draw_progress_bar(painter, cell, x, y+16, w, 2)

		painter.setPen(self.cachedColors('fontColor'))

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
				painter.drawPixmap((w - cellDataX['pixmap'].rect().width()) / 2 + x,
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


class IconColumn(qgrid_columns.Column):
	def __init__(self, *args, **kwargs):
		self._iconCache = {}
		super(IconColumn, self).__init__(*args, **kwargs)

class StatusColumn(IconColumn):

	def __init__(self, *args, **kwargs):
		self._defaults = self.defaults()
		super(StatusColumn, self).__init__(*args, **kwargs)

	def defaults(self):
		return {
			'datatype': '  int', # we'll be sorting by status weight
			'name':        'status',
			'nicename':    'Status',
			'width':       25,
			'copyable':    False,
			'cellProgressBar': True,
			'cellDelegateClass': StatusDelegate,
			'cellContextMenu': qshot.gui.menus.StatusContextMenu,
			'showMenuOnDoubleClick': True}


	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		status_code = rowDataX[self.code]
		if not status_code:
			return self._empty

		statuses = config_tasks.get_statuses(rowDataX['entity_type'],
		                                     rowDataX['projectname'])
		status = [st for st in statuses if st.code==status_code]
		if not status:
			entry = {'value': '',
			         'display': '',
			         'group': 'none',
			         'sort': 'zzzzz',
			         'pixmap': None,
			         'hello':   '142t1341tf'}
		else:
			#icon = self._iconCache
			entry = {'value':   status[0],
			         'display': status[0].name,
			         'group':   status[0].name,
			         'sort':    status[0].weight,
			         'pixmap':  status[0].icon.getQPixmap() if status[0].icon else None,
			         'hello':   '42651t14t14t3'}
		return entry


class ProjectColumn(IconColumn):
	_projectIcons = {}
	def __init__(self, *args, **kwargs):
		self._defaults = {
			'datatype': '  str',
			'name':        'projectname',
			'nicename':    'Project',
			'copyable':    True,
			'cellDelegateClass': StatusDelegate
		}
		super(ProjectColumn, self).__init__(*args, **kwargs)

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		projectname = rowDataX['projectname']
		if projectname not in self._projectIcons:
			import qshot.api.project as api_project
			icon = api_project.get_project_icon(projectname)
			if icon:
				icon = icon.QPixmap
				icon = icon.scaled(14, 14, Qt.IgnoreAspectRatio,Qt.SmoothTransformation)
				self._projectIcons[projectname] = icon
			else:
				self._projectIcons[projectname] = None
		else:
			icon = self._projectIcons[projectname]

		entry = {'value':   projectname,
	             'display': projectname.capitalize().replace('_',' '),
	             'group':   projectname,
	             'sort':    projectname,
	             'pixmap':  icon,
	             'hello':   'e0ejf0e'}
		return entry



class TaskLinkColumn(IconColumn):
	#"""Ugly hack to show name of asset/shot in Link column"""
	#
	#	            {'cellClass':task_cell.TaskLinkCell,
	#	             'cellDelegateClass': qgrid_entities.IconTextDelegate
	#	             }),

	def __init__(self, *args, **kwargs):
		self._defaults = {
			'datatype': '  str',
			'name':        'Link',
			'nicename':    'Link',
			'width':       25,
			'copyable':    False,
			'cellProgressBar': False,
			'cellDelegateClass': StatusDelegate,
			#'cellContextMenu': qshot.gui.menus.StatusContextMenu,
			#'showMenuOnDoubleClick': True,
		}
		super(TaskLinkColumn, self).__init__(*args, **kwargs)

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		code = rowDataX['code'].split(':')[0]
		code = code.split('_')
		if ':' in code[-1]:
			code[-1] = code[-1]
		code = '_'.join(code[:-1])

		if not code:
			entry = self._empty
		else:
			if rowDataX['link_type'] not in self._iconCache:
				steps = config_tasks.get_steps_all()
				step = steps.get(rowDataX['step'])
				if step:
					self._iconCache[rowDataX['link_type']] = step.icon.getQPixmap()
				else:
					self._iconCache[rowDataX['link_type']] = None

			entry = {
				'value':   code,
				'display': code,
				'group':   code,
				'sort':    code.lower(),
				'pixmap':  self._iconCache[rowDataX['link_type']],
				'hello':   '34y5yg15er2y4'}
		return entry


class ImageDelegate(qgrid_delegates.BaseDelegate):
	_transparent_png = qicons.gui.transparent

	def __init__(self, parent, height=666, imageSize=64, sizes=None, **kwargs):
		BaseDelegate.__init__(self, parent, **kwargs)
		self.imageSize = imageSize
		self.sizes = sizes
		self.HEIGHT = height
		self.width = 64
		self.height = height
		self.PIXMAPS = {}
	"""
		if BACKGROUND_IMAGE_LOAD:
			self.PICFUCK = QtGui.QPixmap(r"D:\sync\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\gui\transparent.png")

			self.pixThread = PixThread(self)
			self.pixThread.loadedImage.connect(
				lambda path, pixmap: self.onImageLoaded(path, pixmap))
			self.pixThread.start()
	if BACKGROUND_IMAGE_LOAD:
		def onImageLoaded(self, path, pixmap):
			#prinxt 'onImageLoaded', path, pixmap
			self.PIXMAPS[path] = pixmap
			self.parent().model().layoutChanged.emit()
			pass
	"""


	def setImageSize(self, size, width):
		self.imageSize = size
		self.columnWidth = width


	def paint(self, painter, option, index, pth=None):
		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		self.paintBackground(painter, option, index, colConfigX)

		if not pth:
			pth = cellDataX['value'] or self._transparent_png

##		# alternate image to show when mouse is over row
##		if (cellDataX['value'] is self.underCursor['data']) and self.columnSingle['hoverImage']:
##			pth = colConfigX.hoverImage

		if colConfigX.datatype in ('icon', 'bool'):
			self._paintIcon(cellDataX['value'], option, painter)
		else:
			self._paintImage(painter, option, index, cell, pth)

	def _paintImage(self, painter, option, index, cell, pth=''):
		# fastgrid----------------------------------------------------------------------
		try:
			_paintImage(self, painter, option, index, cell, pth)
		except:
			self.paintText(painter, option, index, cell, None, '#-21')
		# /end fastgrid-----------------------------------------------------------------



	def _paintImage(self, painter, option, index, cell, pth=''):
		if not pth:
			if isinstance(cell.value, basestring):
				pth = cell.value
			else:
				pth = cell.value['thumbnail_path']

		if '%' in pth: # elif sizes
			# Using multiple resolutions. The View will have decided the best
			# one for current column width
			pth = pth % self._delegatesSharedConfig['thumbSize']

		# load all at once
		if pth not in self.PIXMAPS:
			self.PIXMAPS[pth] = QtGui.QPixmap(pth)

		rect = QtCore.QRect(option.rect.left(),
				            option.rect.top(),
				            self._delegatesSharedConfig['thumbnailWidth'],
				            self._delegatesSharedConfig['rowHeight'])
		painter.save()
		painter.drawPixmap(rect, self.PIXMAPS[pth])
		pen = QtGui.QPen(Qt.transparent)
		pen.setWidth(44)
		painter.setPen(pen)
		painter.drawRect(rect)
		painter.restore()

		if qshot.DEV:
			self.count_calls += 1
			cell['tooltip'] = '%i - rect.left/top: %s/%s - w/h: %i/%i<br>%s' \
				% (self.count_calls, option.rect.left(), option.rect.top(),
				   self._delegatesSharedConfig['thumbnailWidth'],
				   self._delegatesSharedConfig['rowHeight'], pth)

		self.drawGrid(painter, option, index, cell._columnConfig)

##		QPaintDevice: Cannot destroy paint device that is being painted
##		Process terminated with an exit code of -1073741819


	def _paintIcon(self, pixmap, option, painter):# 2.6.5 gridCheckBox
		if DELEGATE_TIMING:
			tm = time.time()
		if isinstance(pixmap, basestring):
			pixmap = QtGui.QPixmap(pixmap)

		# Aligned center
		##left = (option.rect.width() - pixmap.rect().width()) / 2 + option.rect.x()
		##top  = (option.rect.height() - pixmap.rect().height()) / 2 + option.rect.y()

		# Aligned top/middle
		left = ((option.rect.width() - pixmap.rect().width())
				/ 2 + option.rect.x() + self.columnSingle.get('offsetLeft', 3))
		top = option.rect.y() + self.columnSingle.get('offsetTop', 3)
		painter.drawPixmap(left, top, pixmap)
		if DELEGATE_TIMING:
			DELEGATE_TIMING['paintIcon'][1] += time.time()-tm
			DELEGATE_TIMING['paintIcon'][0] += 1


	def sizeHint(self, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		if itemX.isGroupingRow: # This must be at beginning of all sizeHint methods
			return self.sizeHint_groupRow(option, index)

		if colConfigX.datatype=='icon':
			pixmap = QtGui.QPixmap(cellDataX['value'])
			height = pixmap.rect().height() + 5
			if self.delegateConfig['maximumRowHeight'] \
			   and height > self.delegateConfig['maximumRowHeight']:
				height = self.delegateConfig['maximumRowHeight']
			return QtCore.QSize(pixmap.rect().width() + 5, height)
		return QtCore.QSize(1, self.delegateConfig['minimumRowHeight'])

	def flags(self, index):
		return Qt.ItemIsEnabled | Qt.ItemIsSelectable





# from qgrid_entities
class IconTextDelegate(qgrid_delegates.BaseDelegate):
	def paint(self, painter, option, index):
		'''Paints an icon on the left of the text'''
##		if rowDataX.get('entity_type')=='Task'\
##		   and rowDataX.get('link_type')=='Shot':
##			font = painter.font()
##			font.setUnderline(True)
##			painter.setFont(font)
		StatusColumn.dataSetter # IDE link
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		painter.save()
		self.paintBackground(painter, option, index, colConfigX)

		if cellDataX.get('pixmap'):
			painter.drawPixmap((option.rect.left() + 2),
						       option.rect.y()+2, cell['pixmap'])

		if rowDataX.get('entity_type')=='Note'\
		   and rowDataX.get('closed'):
			# closed notes textColor hack
			fontColor = QtGui.QColor(188,188,188)
		else:
			fontColor, bacgr = self.getColors2019(painter, option, index, colConfigX)
			#fontColor = QtGui.QColor(*COLORS['text'][1])
		painter.setPen(fontColor.toRgb())

		r = option.rect
		value = cellDataX['display']
		if colConfigX.code=='project_entity':
			d = rowDataX
			painter.drawText(r.x() + 22,
						     r.y() + 2,
						     r.width() - 6,
						     r.height() - 2,
						     Qt.AlignLeft | Qt.AlignTop,
						     d['link_code'] or '')
			fontColor = QtGui.QColor(155,155,155)
			painter.setPen(fontColor.toRgb())
			painter.drawText(r.x() + 2,
						     r.y() + 22,
						     r.width() - 6,
						     r.height() - 2,
						     Qt.AlignLeft | Qt.AlignTop,
						     '(%s)' % d['projectname'])
		else:
			if r.height()<30 and cell['_columnConfig']['code'] in ('start_date','due_date'):
				# cheap hack - dont draw both lines pof text when row height is < 30
				value = value.split('\n')[0]
			if r.width() > 49:#hack
				painter.drawText(r.x() + 22,
								 r.y() + 2,
								 r.width() - 6,
								 r.height() - 2,
								 Qt.AlignLeft | Qt.AlignTop,
								 value)
			elif r.height() > 30 and r.width() > 30:
				painter.drawText(r.x() + 2,
								 r.y() + 20,
								 r.width() - 6,
								 r.height() - 2,
								 Qt.AlignLeft | Qt.AlignTop,
								 value)
		painter.restore()
		self.drawGrid(painter, option, index, colConfigX)



class VersionMasterDelegate(qgrid_delegates.CheckBoxDelegate):
	_icons = {}

	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		step = (rowDataX['step'] \
				if rowDataX['master'] else 'none')
		if step not in self._icons:
			self._icons[step] = self._get_master_icon(step)
		cellDataX['display'] = self._icons[step]

		# DONT Call CheckboxDelegate.paint, call that class' parent's paint method
		qgrid_delegates.ImageDelegate.paint(self, painter, option, index,
				                            self._icons[step] )


	def _get_master_icon(self, step):
		#if step in ('layout','block','anim'):
		#	icon = qicons.gui.checkbox_12_grey
		if step in ('','none',None):
			icon = qicons.gui.transparent
		elif step in ('light','render'):
			icon = qicons.gui.checkbox_12_blue
		elif step == 'comp':
			icon = qicons.gui.checkbox_12_green
		else:
			icon = qicons.gui.checkbox_12_grey
		return icon



class ProjectDelegate(qgrid_delegates.BaseDelegate):
	def paint(self, painter, option, index):
		'''Paints an icon on the left``'''
		r = option.rect
		painter.drawText(r.x() + 22,
				         r.y() + 2,
				         r.width() - 6,
				         r.height() - 2,
				         Qt.AlignLeft | Qt.AlignTop,
				         'ProjectDelegate')


		item, cell = self.getData(index)
		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		painter.save() # fastgrid
		self.paintBackground(painter, option, index, cell._columnConfig)

		if cell.get('pixmap'):
			painter.drawPixmap((option.rect.left() + 2),
						       option.rect.y()+2, cell['pixmap'])

		painter.setPen(self.cachedColors('fontColor'))

		if r.width() > 50:
			painter.drawText(r.x() + 22,
						     r.y() + 2,
						     r.width() - 6,
						     r.height() - 2,
						     Qt.AlignLeft | Qt.AlignTop,
						     cell['value_display'])
		elif r.height() > 30 and r.width() > 30:
			painter.drawText(r.x() + 2,
						     r.y() + 20,
						     r.width() - 6,
						     r.height() - 2,
						     Qt.AlignLeft | Qt.AlignTop,
						     cell['value_display'])
		painter.restore()
		self.drawGrid(painter, option, index, cell._columnConfig)


class CurrentStepDelegate(qgrid_delegates.BaseDelegate):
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



class NoteIconCell:#(qshot.qgrid.data.Cell): # from TaskCodeCell
	def set_data(self):
		tm = time.time()

		code = self._columnConfig.code
		data = self._rowSourceData.get(code)
		self.value = self.value_sort = self.value_display = data or ''
		img = None
		if code=='status' and self._rowSourceData['closed']:
			img = _ICONS['status']['closed']
		elif self.value:
			if code=='status' and self.value != 'todo':
				pass # no status on sticky and comment (for now)
			img = _ICONS[code].get(self.value)
		if img:
			self.pixmap = self.PIXMAP(img)

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

	def PIXMAP(self, icon):
		if str(icon) not in self._pixmaps:
			self._pixmaps[str(icon)] = icon.getQPixmap()
		return self._pixmaps[str(icon)]