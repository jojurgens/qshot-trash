# -*- coding: utf-8-*-
import time
import qshot
from qshot.qt import QtCore,QtGui,Qt
import qshot.lib.helpers as h
import qshot.icons2 as qicons
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.config_tasks as config_tasks
if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data
else:
	import qshot.qgrid2.data as qgrid_data

_ICONS = qicons.noteIcons()
_iconpath = r'C:\qvisten_pipeline\qshot\qshot\entities\note\ui'
_ICONS2 = {
    'type': [
        ('sticky',  'Sticky', qicons.Icon(_iconpath+'/sticky.png')),
        ('comment', 'Info',   qicons.Icon(_iconpath+'/info.png')),
        ('todo',    'ToDo',   qicons.Icon(_iconpath+'/todo.png'))
    ],
    'status': [
        #('unread', 'Unread',      qicons.shotgun.rdy),
        ('ready',   'Ready',        qicons.shotgun.rdy),
        ('ip',     'In Progress', qicons.shotgun.ip),
        ('rev',    'To Approval', qicons.shotgun.rev),
        ('apr',    'Approved',    qicons.shotgun.apr),
        ('apr',    'Rejected',    qicons.shotgun.rej),
        ('closed', 'Closed',      qicons.shotgun.omt)
    ]
}

class DateCell(qgrid_data.Cell): # from TaskCodeCell

	def setCellData(self):
		tm = time.time()
		self.value_display = ''
		if self.value:
			d = self.value
			self.value_display = '%s\n%s' % (d.strftime('%b %d'), h.time_ago(d))

		self._cellTime = time.time()-tm


class AuthorDateSummary(qgrid_data.Cell):

	def setCellData(self):
		tm = time.time()

		author = self._rowSourceData['author'] or ''
		datestr = ''
		d = self._rowSourceData['created_at']
		if d:
			try:
				datestr = '<font color=grey>%s\n%s</font>'\
				    % (d.strftime('%b %d'), h.time_ago(d))
			except:
				pass
		#self.value = d.strftime('%b %d')
		self.value_display = '%s<br>%s' % (author, datestr.replace('\n','<br>'))
		self.value_sort = datestr
		self._cellTime = time.time()-tm


class ReplyCell(qgrid_data.Cell): # from TaskCodeCell

	def setCellData(self):
		tm = time.time()
		self.value_display = ['',str(self.value)+' '][self.value not in (None,0)]
		self._cellTime = time.time()-tm


class NoteIconCell(qgrid_data.Cell): # from TaskCodeCell
	_icons = _ICONS
##	def __init__(self, *args, **kwargs):
##		if not self._icons:
##			self.__class__._icons = qicons.noteIcons()

	def setCellData(self):
		tm = time.time()

		code = self._columnConfig.code
		data = self._rowSourceData.get(code)
		self.value =  self.value_sort = self.value_display = data or ''
		img = None
		if code=='status' and self._rowSourceData['closed']:
			img = self._icons['status']['closed']
		elif self.value:
			if code=='status' and self.value != 'todo':
				pass # no status on sticky and comment (for now)
			img = self._icons[code].get(self.value)
		if img:
			self.pixmap = self.cachedPixmap(img)



#-------------------------------------------------------------------------------
class EntityCell(qgrid_data.Cell): # move up class
	_icons = _ICONS

	def setCellData(self):
		tm = time.time()

		link_code =  self._rowSourceData['link_code']
		link_type = self._rowSourceData['linked_entity_type']
		data = self._rowSourceData.get(self._columnConfig.code)
		self.value = '%s/%s' % (link_code, link_type)
		self.value_sort = link_code#'%s/%s' % (link_code, link_type)
		self.value_display = link_code

		img = self._icons['entity_types'].get(link_type)
		if img:
			self.pixmap = self.cachedPixmap(img)
		else:
			self.pixmap = ''

		self._cellTime = time.time()-tm



class ProjectEntityCell(EntityCell):
	def setCellData(self):
		tm = time.time()
		super(ProjectEntityCell, self).setCellData()
		d = self._rowSourceData
		#link_cod = d['link_code'] or ''
		self.value_display = '{link_code}\n({projectname})'.format(**d)
		self.value_sort = '{projectname} {link_code})'.format(**d)
		self._cellTime = time.time()-tm


class ProjectEntityCell(EntityCell):
	def setCellData(self):
		super(ProjectEntityCell, self).setCellData()
		tm = time.time()
		d = self._rowSourceData
		#link_cod = d['link_code'] or ''
		self.value_display = u'{link_code}\n({projectname})'.format(**d)
		self.value_sort = u'{projectname} {link_code})'.format(**d)
		self._cellTime = time.time()-tm

class AllShitCell(NoteIconCell):
	pass


class AllShitDelegate(qgrid_entities.IconTextDelegate):
	gridColor = 50
	_icons = _ICONS
	def __init__(self, *args, **kwargs):
		super(AllShitDelegate, self).__init__(*args, **kwargs)
		if not self._icons:
			self.__class__._icons = qicons.noteIcons()
		self.delegateConfig['showColumnBorders'] = True
		self._steps = {}
		for etype in ('Shot','Sequence','Asset'):
			self._steps[etype] = dict((x.code,x.icon.getQPixmap())
			                          for x in config_tasks.get_steps3(etype, ''))

	def paint(self, painter, option, index):
		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
		item, cell = self.getData(index)
		if item.isGroupingRow: # This must be at beginning of all paint methods, if they call super
			return self.paintGroupRow(painter, option, index)

		rowdata = item.itemRowSourceData

		self.paintBackground(painter, option, index, cell)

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
		if link_type:
			stepIcon = self._steps[link_type].get(step)
			if stepIcon:
				painter.drawPixmap(x,y, stepIcon)

		noteType = rowdata['type']
		if noteType not in ('todo',None,''):
			painter.drawPixmap(r-16,y, self._icons['type'][noteType].QPixmap)#.getQPixmap()
			rightIconOffset = 15
		else:
			rightIconOffset = 0
		painter.save()

		if rowdata['closed']:
			painter.setPen(QtGui.QPen(QtGui.QColor(grey,grey,grey)))

		# SUBJECT
		font = QtGui.QFont()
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
		painter.setPen(QtGui.QPen(QtGui.QColor(grey,grey,grey)))
		painter.drawText(r-rightTextOffset, y, rightTextOffset-2-rightIconOffset, 20, Qt.AlignRight|Qt.AlignTop, rowdata['author'])
		if not rowdata['closed']:
			painter.restore()

		painter.drawText(x, y+16, w, 16, align, rowdata['content'])

		if rowdata['closed']:
			painter.restore()

	def sizeHint(self, option, index):
		#requiredHeight = 35 * self.parent().model().rowCount() - 2
		#if self.parent().height() < requiredHeight:
		#	return QtCore.QSize(1, 18)
		return QtCore.QSize(1, 38)

	def drawGrid(self, painter, option, index, drawTopGridLine=False):
		if QtGui.qt5:
			return
		painter.save()
		data = index.model().data(index, Qt.UserRole)
		painter.setBrush(Qt.NoBrush)
		painter.setPen(QtGui.QColor(self.gridColor,self.gridColor,self.gridColor))

		# draw the lines
		lines = []
		rect = option.rect
		x,y,r,b = rect.x(),rect.y(),rect.right(),rect.bottom()
		#lines.append(QtCore.QLine(x, y, x, b))
		lines.append(QtCore.QLine(x, b, r, b))
		#lines.append(QtCore.QLine(x, y, r, y))
		#lines.append(QtCore.QLine(r, y, r, b))

		painter.drawLines(lines)
		painter.restore()




##_iconpath = os.path.dirname(os.path.dirname(__file__))+'/ui'
##_ICONS = {
##    'type': {
##        'sticky':  qicons.Icon(_iconpath+'/sticky.png'),
##        'comment': qicons.Icon(_iconpath+'/info.png'),
##        'todo':    qicons.Icon(_iconpath+'/todo.png')
##    },
##    'status': {
##        'unread': qicons.shotgun.rdy,
##        'read': qicons.shotgun.fin,
##        'ip': qicons.shotgun.ip,
##        'rev': qicons.shotgun.rev,
##        'apr': qicons.shotgun.apr,
##        'closed': qicons.shotgun.omt
##    }
##}



