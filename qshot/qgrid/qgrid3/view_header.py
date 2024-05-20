"""
http://doc.qt.io/qt-4.8/qtreeview.html
http://doc.qt.io/qt-4.8/qtreeview-members.html

"""
from __future__ import print_function, absolute_import, division
from qshot.qsix import basestring, unicode, long, range2, map2, reload, cPickle


import os, time
import inspect

import qshot
from qshot import loggers
from qshot import constants as c
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.QtGui import QTreeView

import qshot.config as qshotConfig
from qshot.lib.dicts import sdict
import qshot.qt.darkscheme
# import qshot.qt.tank.debug as qtdb - Old Shitgun/Tank debug code
from . import menus
from . import delegates
from . import config as _qgrid_config
from . import config as _qgconf
from . import columns as qgrid_columns
from . import methods as qgrid_methods
from . import constants as qconst
from . config import LOGLEVELS

DOUBLE_HEADER = False
ENABLE = True

if 1:
	def paintSection(self, painter, rect, logicalIndex):
		"""Paint header - with icon if ``gridConfig['htmlHeaders']`` is True"""
		v = self.parent()
		model = self.parent().model()
		columnConfig = model.headerData(logicalIndex, None, 'columnConfig')
		if (_qgrid_config.HTML_HEADERS['default']
			or v.gridConfig['htmlHeaders']
			or columnConfig.htmlHeaders):
			# Paint icon in header. Original version of this method with some
			# alternative attempts can be found in d217f333ba1a64dfd25b6db98cd0dd5a7196439d
			# https://stackoverflow.com/questions/32035251/displaying-latex-in-pyqt-pyside-qtablewidget
			fuckHack = False
			headerConfig = (columnConfig.htmlHeaders
							or v.gridConfig['htmlHeaders']
							or _qgrid_config.HTML_HEADERS)
			try:
				self._underMouse = v.cellUnderMouse()
			except:
				fuckHack = True

			if fuckHack and logicalIndex in self._fuckHack:
				text, icon, columnConfig = self._fuckHack[logicalIndex]
			else:
				text = model.headerData(logicalIndex, Qt.DisplayRole)
				icon = model.headerData(logicalIndex, None, Qt.DecorationRole)
				self._fuckHack[logicalIndex] = text, icon, columnConfig

			if not rect.isValid():
				return

			#------------------------------ paint section (without the label) ----
			opt = QtGui.QStyleOptionHeader()
			self.initStyleOption(opt)

			opt.rect = rect
			opt.section = logicalIndex

			#---- mouse over highlight ----
			mouse_pos = self.mapFromGlobal(QtGui.QCursor.pos())
			if rect.contains(mouse_pos):
				opt.state |= QtGui.QStyle.State_MouseOver

			#---- paint ----
			painter.save()
			self.style().drawControl(QtGui.QStyle.CE_Header, opt, painter, self)

			doc = QtGui.QTextDocument(self)
			if _qgrid_config.HTML_HEADERS['fontSize']:
				font = doc.defaultFont()
				font.setPixelSize(_qgrid_config.HTML_HEADERS['fontSize'])
				doc.setDefaultFont(font)

			if DOUBLE_HEADER:
				if callable(columnConfig.htmlHeaders['wordwrap']):
					text = columnConfig.htmlHeaders['wordwrap'](text, rect)
					doc.setTextWidth(rect.width()+100)
				elif v.gridConfig['htmlHeaders']:
					doc.setTextWidth(rect.width())
				else:
					doc.setTextWidth(rect.width()+10)
			else:
				doc.setTextWidth(rect.width()+100)

			iconHtml = ''
			if icon:
				doc.addResource(
					QtGui.QTextDocument.ImageResource,
					icon.QUrl,
					icon.QPixmap
				)
				iconHtml = '<img src="file:///%s"> ' % icon.fslash

			highlight = ''
			if (
				self._underMouse
				and self._underMouse['index']
				and self._underMouse['index'].column() == logicalIndex
				and headerConfig.get('highlight')):
				highlight = 'color:orange;'


			html = '\n'.join([
				'<p style="',
				'    margin-left:2px; margin-right: 2px;',
				'    {highlight}',
				'     font-size:{size}pt;',
				'     font-family: {family}">',
				'{iconHtml}',
				'{html}',
				'</font> </p>'
				]).format(
					size = 9, #self._defaultFont.family(),
					family = self._defaultFont.family(),
					html = text.replace('\n', '<br>'),
					**locals()
				)

			doc.setHtml(html)

			painter.translate(rect.topLeft())
			doc.drawContents(painter, QtCore.QRectF(rect.translated(-rect.topLeft())))
			painter.restore()
			return True

	"""
	def paintSection(self, painter, rect, logicalIndex):
		""Paint header - with icon if ``gridConfig['htmlHeaders']`` is True""
		v = self.parent()
		if v.gridConfig['htmlHeaders']:
			# Paint icon in header. Original version of this method with some
			# alternative attempts can befound in d217f333ba1a64dfd25b6db98cd0dd5a7196439d
			# https://stackoverflow.com/questions/32035251/displaying-latex-in-pyqt-pyside-qtablewidget
			model = self.parent().model()
			text = model.headerData(logicalIndex, Qt.DisplayRole)
			icon = model.headerData(logicalIndex, None, Qt.DecorationRole)

			if not rect.isValid():
				return

			#------------------------------ paint section (without the label) ----
			opt = QtGui.QStyleOptionHeader()
			self.initStyleOption(opt)

			opt.rect = rect
			opt.section = logicalIndex
			opt.text = ""

			#---- mouse over highlight ----
			mouse_pos = self.mapFromGlobal(QtGui.QCursor.pos())
			if rect.contains(mouse_pos):
				opt.state |= QtGui.QStyle.State_MouseOver

			#---- paint ----
			painter.save()
			self.style().drawControl(QtGui.QStyle.CE_Header, opt, painter, self)

			doc = QtGui.QTextDocument(self)
			doc.setTextWidth(rect.width())

			if icon:
				doc.addResource(QtGui.QTextDocument.ImageResource,
								icon.QUrl, icon.QPixmap)
				html = '<img src="file:///{icon}"> {text}'.format(icon=icon.fslash, text=text)
			else:
				html = text.replace('\n', ' ')
			doc.setHtml(html)

			painter.translate(rect.topLeft())
			doc.drawContents(painter, QtCore.QRectF(rect.translated(-rect.topLeft())))
			painter.restore()
		else:
			super(_TreeViewHeader, self).paintSection(painter, rect, logicalIndex)
	"""
