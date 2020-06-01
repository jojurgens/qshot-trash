#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Copyright © 2011 by Vinay Sajip. All rights reserved. See accompanying LICENSE.txt for details.
"""
A program to view logs sent via TCP and UDP sockets.
"""
from _qt import QtCore, QtGui, Qt
from ui import Ui_MainWindow

import about
import bisect
import collections
import colprefs
try:
	import json
except ImportError:
	import simplejson as json
import listeners
import logging
from logging.handlers import DEFAULT_TCP_LOGGING_PORT, DEFAULT_UDP_LOGGING_PORT
import optparse
import os
try:
	import cPickle as pickle
except ImportError:
	import pickle
import re
import sys
import textinfo
import threading
from urllib import quote, unquote
try:
	import zmq
except ImportError:
	print( sys.exc_info()[1])
	zmq = None

invindex = QtCore.QModelIndex()
try:
	from  _qshot_bootstrap import QT_VERSION
except:
	QT_VERSION = 'PyQt4'

LOGVIEW_LOG = os.getenv('LOGVIEW_LOG') == '1'
if LOGVIEW_LOG:
	logging.getLogger('logview').setLevel(logging.DEBUG)
else:
	logging.getLogger('logview').setLevel(666)

MessageRole = Qt.UserRole

class TreeNode(object):
	def __init__(self, parent, name):
		self.parent = parent
		self.name = name
		self.children = []

	@property
	def path(self):
		result = [self.name]
		parent = self.parent
		if parent and parent.parent:
			result.insert(0, parent.path)
		return '.'.join(result)

	@property
	def row(self):
		result = 0
		parent = self.parent
		if parent: # ValueError: <logview.TreeNode object at 0x04540730> is not in list
			result = parent.children.index(self)
		return result

class LogListModel(QtCore.QAbstractItemModel):
	_log = logging.getLogger('logview.LogListModel')

	def __init__(self, parent):
		super(LogListModel, self).__init__(parent)
		self._root = TreeNode(None, '')
		self._registry = {
			'': self._root,
		}

	def columnCount(self, parent):
		return 1

	def index(self, row, column, parent):
		try:
			if not parent.isValid():
				## self._log.debug('creating root index')
				result = self.createIndex(row, column, self._root)
			else:
				node = parent.internalPointer()
				## self._log.debug('creating index for %r', node.path)
				result = self.createIndex(row, column, node.children[row])
		except IndexError:
			result = invindex
		return result

	def parent(self, index):
		result = invindex
		if index.isValid():
			node = index.internalPointer()
			if node.parent is not None:
				result = self.createIndex(node.parent.row, 0, node.parent)
		return result

	def rowCount(self, parent):
		if not parent.isValid():
			result = 1
		else:
			node = parent.internalPointer()
			result = len(node.children)
		return result

	def data(self, index, role=Qt.DisplayRole):
		result = None
		if index.isValid():
			node = index.internalPointer()
			if role == Qt.DisplayRole:
				try:
					result = node.name
					if not node.parent:
						result = 'Root logger'
				except Exception:
					pass
			elif role == Qt.ToolTipRole:
				result = node.path
		return result

	def headerData(self, section, orientation, role):
		result = None
		if orientation == Qt.Horizontal and role == Qt.DisplayRole:
			result = 'Logger name'
		return result

	def getLogger(self, name):
		if name in self._registry:
			result = self._registry[name]
		else:
			parts = name.rsplit('.', 1)
			nodename = parts[-1]
			if len(parts) == 1:
				parent = self._root
			else:
				parent = self.getLogger(parts[0])
			pindex = self.createIndex(0, 0, parent)
			names = [c.name for c in parent.children]
			pos = bisect.bisect(names, nodename)
			result = TreeNode(parent, nodename)
			self._registry[name] = result
			self.beginInsertRows(pindex, pos, pos)
			parent.children.insert(pos, result)
			self.endInsertRows()
			if LOGVIEW_LOG:
				self._log.info(name)
		return result

	def clear(self):
		self.beginResetModel()
		self._registry = {}
		self._root.children = []
		self.endResetModel()

class Column(object):
	def __init__(self, name, title, visible=True):
		self.name = name
		self.title = title
		self.visible = visible

class LogRecordModel(QtCore.QAbstractTableModel):
	_log = logging.getLogger('logview.LogRecordModel')
	foreground_map = {
		logging.ERROR: QtGui.QColor(255, 0, 0),
		logging.CRITICAL: QtGui.QColor(255, 255, 255),
	}

	background_map = { # overridden in logview3
		logging.DEBUG: QtGui.QColor(192, 255, 255),
		logging.WARNING: QtGui.QColor(255, 255, 192),
		#logging.ERROR: QtGui.QColor(255, 192, 192),
		logging.CRITICAL: QtGui.QColor(255, 0, 0),
	}

	style_map = {
		logging.ERROR: 'bold',
		logging.CRITICAL: 'bold',
	}

	def __init__(self, parent, records, columns, capacity=0):
		super(LogRecordModel, self).__init__(parent)
		self._records = records
		self._columns = columns
		self.font = parent.font()
		self._capacity = capacity

	def columnCount(self, index):
		if index.isValid():
			result = 0
		else:
			visible = [col for col in self._columns if col.visible]
			result = len(visible)
		return result

	def rowCount(self, index):
		if self._records is None or index.isValid():
			result = 0
		else:
			result = len(self._records)
		return result

	# Original method. Overridden in logview3
	def data(self, index, role=Qt.DisplayRole):
		result = None
		if index.isValid():
			record = self._records[index.row()]
			if role == Qt.DisplayRole:
				try:
					viscols = [c for c in self._columns if c.visible]
					col = viscols[index.column()]
					v = getattr(record, col.name)
					result = v
				except Exception:
					self._log.exception('Error')
			elif role == Qt.BackgroundColorRole:
				result = self.background_map.get(record.levelno)
			elif role == Qt.TextColorRole:
				result = self.foreground_map.get(record.levelno)
			elif role == Qt.FontRole:
				QFont = QtGui.QFont
				result = None
				style = self.style_map.get(record.levelno)
				if style:
					result = QFont(self.font)
					if 'bold' in style:
						result.setWeight(QFont.Bold)
					if 'italic' in style:
						result.setStyle(QFont.StyleItalic)
			elif role == MessageRole: # special role used for searching
				result = record.message
		return result

	def headerData(self, section, orientation, role):
		result = None
		if orientation == Qt.Horizontal and role == Qt.DisplayRole:
			try:
				visible = [col.title for col in self._columns if col.visible]
				result = visible[section]
			except IndexError:
				pass
		return result

	def add_record(self, record):
		#self._log.debug('')
		pos = len(self._records)
		if self._capacity and pos >= self._capacity:
			self.beginRemoveRows(invindex, 0, 0)
			self._records.popleft()
			self.endRemoveRows()
			pos -= 1
		self.beginInsertRows(invindex, pos, pos)
		self._records.append(record)
		self.endInsertRows()

	def clear(self):
		self._log.debug('')
		self.beginResetModel()
		if hasattr(self._records, 'clear'):
			self._records.clear()
		else:
			del self._records[:]
		self.endResetModel()
		#if QT_VERSION in ('PySide2', 'PyQt5'):
		#	super(LogRecordModel, self).clear()
		#else:
		#	self.reset()

	def get_record(self, pos):
		return self._records[pos]

ATTRS = [
    'asctime',
    'name',
    'levelname',
    'message',
    'pathname',
    'lineno',
    'funcName',
    'exc_text',
    'module',
]

def attrcmp(k1, k2):
	if k1 not in ATTRS and k2 not in ATTRS:
		result = cmp(k1, k2)
	elif k2 not in ATTRS:
		result = -1
	elif k1 not in ATTRS:
		result = 1
	else:
		result = cmp(ATTRS.index(k1), ATTRS.index(k2))
	return result

class PropertySheetModel(QtCore.QAbstractTableModel):
	_log = logging.getLogger('logview.MyPropertySheetModel')

	def __init__(self, parent, record=None):
		super(PropertySheetModel, self).__init__(parent)
		self.record = record

	def _get_record(self):
		return self._record

	def _set_record(self, value):
		self.beginResetModel()
		self._record = value
		if value is None:
			self._keys = []
		else:
			self._keys = sorted(vars(value), cmp=attrcmp)
		self.endResetModel()
	record = property(_get_record, _set_record)

	def columnCount(self, index):
		return 3

	def rowCount(self, index):
		return len(self._keys)

	def headerData(self, section, orientation, role):
		result = None
		if orientation == Qt.Horizontal and role == Qt.DisplayRole:
			try:
				result = ('Name', 'Value', '')[section]
			except IndexError:
				pass
		return result

	def data(self, index, role=Qt.DisplayRole):
		result = None
		if index.isValid():
			row = index.row()
			col = index.column()
			if role == Qt.DisplayRole:
				try:
					key = self._keys[row]
					if col == 0:
						v = key
					elif col == 1:
						v = getattr(self._record, key)
					else:
						v = getattr(self._record, key)
						if '\n' in str(v):
							v = '...'
						else:
							v = ''
					result = v
				except Exception:
					self._log.exception('Error getting LogRecord attribute')
			elif role == Qt.ToolTipRole and col == 1:
				try:
					key = self._keys[row]
					if key == 'exc_text':
						result = getattr(self._record, key)
				except Exception:
					self._log.exception('Error getting exception text')
			elif role == Qt.TextAlignmentRole:
				if col == 2:
					result = Qt.AlignHCenter
				else:
					result = Qt.AlignLeft
		return result

class FilterRecordModel(QtGui.QSortFilterProxyModel):
	def __init__(self, parent):
		super(FilterRecordModel, self).__init__(parent)
		self.loggerList = parent.loggerList
		self.wanted = set([logging.DEBUG, logging.INFO, logging.WARNING,
				           logging.ERROR, logging.CRITICAL])

	def filterAcceptsRow(self, row, pindex):
		result = True
		record = self.sourceModel().get_record(row)
		if record.levelno not in self.wanted:
			result = False
		else:
			tindex = self.loggerList.currentIndex()
			if tindex.isValid():
				path = tindex.internalPointer().path
				if path:
					if record.name == path:
						result = True
					elif record.name.startswith(path + '.'):
						result = True
					else:
						result = False
		return result

def get_addr(s, default_port):
	if ':' not in s:
		result = s, default_port
	else:
		h, p = s.split(':')
		result = h, int(p)
	return result


class MainWindow(QtGui.QMainWindow, Ui_MainWindow):
	_log = logging.getLogger('logview.MainWindow')
	# jj
	_classes = {
	    'LogRecordModel': LogRecordModel,
	    'LogListModel': LogListModel,
	    'FilterRecordModel': FilterRecordModel,
	    'PropertySheetModel': PropertySheetModel}

	DEFAULT_COLUMNS = [
		Column('asctime', 'Creation time'),
		Column('name', 'Logger name'),
		Column('levelname', 'Level'),
		Column('message', 'Message'),
		Column('funcName', 'Function', False),
		Column('pathname', 'Path name', False),
		Column('filename', 'File name', False),
		Column('lineno', 'Line no.', False),
		Column('module', 'Module', False),
		Column('process', 'Process ID', False),
		Column('processName', 'Process name', False),
		Column('thread', 'Thread ID', False),
		Column('threadName', 'Thread name', False),
	]

	def __init__(self, options=None):
		self._log.debug('')
		super(MainWindow, self).__init__()
		self.settings = QtCore.QSettings()
		self.options = options

		self._sindex = 0
		self.expand_tree = True
		self.moved_to_bottom = None
		self.split_sizes = {}
		self.setupUi(self)
		self.start_listeners()

	def start_listeners(self):
		self._log.debug('')
		options = self.options
		if options:
			self.tcp_addr = get_addr(options.tcphost, DEFAULT_TCP_LOGGING_PORT)
		s = listeners.LoggingTCPServer(self.tcp_addr, self.on_record, 0.5)
		self.tcp_server = s
		self.tcp_thread = t = threading.Thread(target=s.serve_until_stopped)
		self._lock = threading.RLock()
		t.setDaemon(True)
		t.start()

		if options:
			self.udp_addr = get_addr(options.udphost, DEFAULT_UDP_LOGGING_PORT)
		s = listeners.LoggingUDPServer(self.udp_addr, self.on_record, 0.5)
		self.udp_server = s
		self.udp_thread = t = threading.Thread(target=s.serve_until_stopped)
		t.setDaemon(True)
		t.start()

		if zmq:
			if options:
				self.zmq_addr = options.zmqhost
			s = listeners.LoggingZMQServer('tcp://%s' % self.zmq_addr,
						                   self.on_record, 0.5)
			self.zmq_server = s
			self.zmq_thread = t = threading.Thread(target=s.serve_until_stopped)
			t.setDaemon(True)
			t.start()

	def setupUi(self, w):
		super(MainWindow, self).setupUi(w)
		self.load_settings()

		if not sys.platform.startswith('darwin'):
			self.setWindowIcon(QtGui.QIcon('logview.ico'))

		self.action_About.triggered.connect(self.on_help_about)
		split = self.cSplit
		split.setStretchFactor(0, 2)
		split.setStretchFactor(1, 5)
		split = self.mSplit
		split.setStretchFactor(0, 5)
		split.setStretchFactor(1, 3)
		self.records = collections.deque()

		class_ = self._classes['LogListModel']
		self.logListModel = class_(self)
		self.loggerList.setModel(self.logListModel)

		if not self.options:
			capacity = 0
		else:
			capacity = self.options.capacity

		class_ = self._classes['LogRecordModel']
		self.recordModel = class_(self, self.records, self.columns, capacity)
		if self.background_map:
			self.recordModel.background_map = self.background_map
		if self.foreground_map:
			self.recordModel.foreground_map = self.foreground_map
		if self.style_map:
			self.recordModel.style_map = self.style_map

		class_ = self._classes['FilterRecordModel']
		self.filterRecordModel = class_(self)
		self.filterRecordModel.setSourceModel(self.recordModel)
		self.logRecordTable.setModel(self.filterRecordModel)

		class_ = self._classes['PropertySheetModel']
		self.propertySheetModel = class_(self)
		self.propertyTable.setModel(self.propertySheetModel)

		h = self.stretch_last(self.logRecordTable)

		h.setMovable(True) # Qt5: setSectionsMovable
		h = self.propertyTable.horizontalHeader()
		h.setResizeMode(1, QtGui.QHeaderView.Stretch) # Qt5: setSectionResizeMode
		h.setResizeMode(2, QtGui.QHeaderView.Fixed)   # Qt5: setSectionResizeMode
		h.resizeSection(2, 30)
		h.resizeSection(0, 120)

		self.tbtree.hide() # not sure what this is... jj

		self.logRecordTable.selectionModel().selectionChanged.connect(self.on_master_selection_changed)
		self.logRecTableScrollbar = self.logRecordTable.verticalScrollBar()
		self.logRecTableScrollbar.rangeChanged.connect(self.on_master_range)
		self.logRecTableScrollbar.sliderMoved.connect(self.on_master_slide)
		self.logRecordTable.wheelScrolled.connect(self.on_master_slide)

		self.recordModel.modelReset.connect(self.on_lmodel_reset)
		self.recordModel.rowsInserted.connect(self.on_master_data_change)
		self.logListModel.rowsInserted.connect(self.on_tree_rows_inserted)
		self.loggerList.selectionModel().selectionChanged.connect(self.on_tree_selection_changed)

		self.propertyTable.clicked.connect(self.on_detail_click)
		self.wantDebug.stateChanged.connect(self.on_want_changed)
		self.wantInfo.stateChanged.connect(self.on_want_changed)
		self.wantWarning.stateChanged.connect(self.on_want_changed)
		self.wantError.stateChanged.connect(self.on_want_changed)
		self.wantCritical.stateChanged.connect(self.on_want_changed)
		self.wantAll.stateChanged.connect(self.on_want_changed)

		self.clearAll.clicked.connect(self.on_clear)
		self.colprefs.clicked.connect(self.on_columns)

		self.match.textEdited.connect(self.on_text_changed)
		self.match.returnPressed.connect(self.on_search)
		self.search.clicked.connect(self.on_search)
		try:
			self.cSplit.doubleClicked.connect(self.on_csplit_dclick)
			self.mSplit.doubleClicked.connect(self.on_msplit_dclick)
		except Exception as err:
			print('self.cSplit.doubleClicked - %s' % repr(err))

		self.validate()

	def enable_control(self, button, reason):
		button.setToolTip(reason or '')
		button.setEnabled(reason is None)

	@property
	def match_text(self):
		return self.match.text().strip()

	def validate(self):
		reason = None
		if not self.match_text:
			reason = 'Nothing to search for'
		elif not self.records:
			reason = 'Nothing to search in'
		self.enable_control(self.search, reason)
		reason = None
		if not self.records:
			reason = 'Nothing to clear'
		self.enable_control(self.clearAll, reason)

	def show_status_message(self, s):
		self.statusbar.showMessage(s, 2000)

	def load_colors(self, mapping, key):
		settings = self.settings
		settings.beginGroup(key)
		for k in settings.childKeys():
			v = settings.value(k)
			v = [int(i) for i in v.split(',')]
			v = QtGui.QColor(*v)
			k = getattr(logging, k)
			mapping[k] = v
		settings.endGroup()

	def load_strings(self, mapping, key):
		settings = self.settings
		settings.beginGroup(key)
		for k in settings.childKeys():
			v = settings.value(k)
			k = getattr(logging, k)
			mapping[k] = v
		settings.endGroup()

	def load_columns(self, cols, key):
		settings = self.settings
		settings.beginGroup(key)
		ncols = settings.beginReadArray('columns')
		for i in range(ncols):
			settings.setArrayIndex(i)
			info = settings.value('info')
			name, title, vis = info.split(',')
			title = unquote(title)
			vis = bool(vis != '0')
			cols.append(Column(name, title, vis))
		settings.endArray()
		settings.endGroup()

	def load_networks(self):
		settings = self.settings
		settings.beginGroup('network')
		s = settings.value('tcphost', '0.0.0.0')
		self.tcp_addr = get_addr(s, DEFAULT_TCP_LOGGING_PORT)
		s = settings.value('udphost', '0.0.0.0')
		self.udp_addr = get_addr(s, DEFAULT_UDP_LOGGING_PORT)
		if zmq:
			self.zmq_addr = settings.value('zmqhost', 'localhost:9024')
		settings.endGroup()

	def load_settings(self):
		settings = self.settings
		settings.beginGroup('mainwindow')
		pos = settings.value('pos')
		size = settings.value('size')
		if pos:
			self.move(pos)
		if size:
			self.resize(size)
		settings.endGroup()
		columns = []
		self.load_columns(columns, 'records')
		if not columns:
			columns = self.DEFAULT_COLUMNS
		self.columns = columns
		self.background_map = d = {}
		self.load_colors(d, 'records/background')
		self.foreground_map = d = {}
		self.load_colors(d, 'records/foreground')
		self.style_map = d = {}
		self.load_strings(d, 'records/style')
		settings.beginGroup('records')
		v = settings.value('stick_to_bottom', '1')
		self.stick_to_bottom = bool(int(v))
		settings.endGroup()
		self.load_networks()

	def save_colors(self, mapping, key):
		settings = self.settings
		settings.beginGroup(key)
		for k in mapping:
			v = ','.join([str(i) for i in mapping[k].getRgb()])
			settings.setValue(logging.getLevelName(k), v)
		settings.endGroup()

	def save_strings(self, mapping, key):
		settings = self.settings
		settings.beginGroup(key)
		for k in mapping:
			settings.setValue(logging.getLevelName(k), mapping[k])
		settings.endGroup()

	def save_columns(self, cols, key):
		settings = self.settings
		settings.beginGroup(key)
		settings.beginWriteArray('columns')
		for i, col in enumerate(cols):
			settings.setArrayIndex(i)
			v = ','.join([col.name, quote(col.title), str(int(col.visible))])
			settings.setValue('info', v)
		settings.endArray()
		settings.endGroup()

	def save_network(self):
		settings = self.settings
		settings.beginGroup('network')
		settings.setValue('tcphost', '%s:%d' % self.tcp_addr)
		settings.setValue('udphost', '%s:%d' % self.udp_addr)
		if zmq:
			settings.setValue('zmqhost', self.zmq_addr)
		settings.endGroup()

	def save_settings(self):
		settings = self.settings
		settings.beginGroup('mainwindow')
		settings.setValue('pos', self.pos())
		settings.setValue('size', self.size())
		settings.endGroup()
		self.save_columns(self.columns, 'records')
		self.save_colors(self.recordModel.background_map, 'records/background')
		self.save_colors(self.recordModel.foreground_map, 'records/foreground')
		self.save_strings(self.recordModel.style_map, 'records/style')
		settings.beginGroup('records')
		settings.setValue('stick_to_bottom', int(self.stick_to_bottom))
		settings.endGroup()
		self.save_network()

	def closeEvent(self, event):
		self.tcp_server.stop()
		self.tcp_thread.join()
		self.udp_server.stop()
		self.udp_thread.join()
		if zmq:
			self.zmq_server.stop()
			self.zmq_thread.join()
		self.save_settings()
		event.accept()

	def on_search(self, checked=False):
		model = self.filterRecordModel
		start = model.index(self._sindex, 0, invindex)
		s = self.match_text
		if self.useRegexp.isChecked():
			flags = Qt.MatchRegExp
			if not s.startswith('.*'):
				s = '.*%s' % s
			if not s.endswith('.*'):
				s = '%s.*' % s
		else:
			flags = Qt.MatchContains
		hits = model.match(start, MessageRole, s, 1, Qt.MatchWrap | flags)
		if not hits:
			self.show_status_message("No matches found for '%s'." % self.match_text)
		else:
			result = hits[0]
			self.set_search_start(result)
			self.logRecordTable.scrollTo(result)
			self.logRecordTable.setCurrentIndex(result)

	def set_search_start(self, index):
		rc = self.filterRecordModel.rowCount(invindex)
		if rc == 0:
			self._sindex = 0
		else:
			self._sindex = (1 + index.row()) % rc

	def reset_master(self):
		self.logRecordTable.setCurrentIndex(invindex)
		self._sindex = 0
		#self.recordModel.clear()

	def on_text_changed(self, s):
		self._log.debug('')
		self.validate()

	def on_help_about(self, checked=False):
		dlg = about.AboutDialog(self)
		dlg.show()

	def process_record(self, record):
		self._log.debug('')
		self.recordModel.add_record(record)
		tmodel = self.logListModel
		tmodel.getLogger(record.name)
		self.validate()

	def on_record(self, record):
		self._lock.acquire()
		try:
			self.process_record(record)
		finally:
			self._lock.release()

	def on_master_selection_changed(self, sel, desel):
		self._log.debug('')
		self.update_detail()

	def on_master_data_change(self, index, first, last):
		view = self.logRecordTable
		for i in range(self.recordModel.columnCount(invindex)):
			view.resizeColumnToContents(i)
		self.stretch_last(self.logRecordTable)

	def stretch_last(self, view):
		h = view.horizontalHeader()
		h.setStretchLastSection(True)
		return h

	def on_lmodel_reset(self):
		self._log.debug('')
		self.stretch_last(self.logRecordTable)
		self.update_detail()
		self.moved_to_bottom = None

	def update_detail(self):
		self._log.debug('')
		index = self.logRecordTable.currentIndex()
		self.set_search_start(index)
		sindex = self.filterRecordModel.mapToSource(index)
		if sindex.isValid():
			record = self.recordModel.get_record(sindex.row())
		else:
			record = None
		self.propertySheetModel.record = record

	def on_tree_selection_changed(self, sel, desel):
		self.reset_master()

	def on_tree_rows_inserted(self, pindex, start, end):
		if self.expand_tree:
			loggerList = self.loggerList
			tmodel = self.logListModel
			loggerList.expand(pindex)
			name = tmodel.data(pindex)
			node = pindex.internalPointer()
			while start <= end:
				index = tmodel.index(start, 0, pindex)
				assert index.isValid()
				loggerList.expand(index)
				start += 1
			#self._log.debug('Expanded: %s (%s)', name, node.path)

	def on_want_changed(self, state):
		self._log.debug('')
		sender = self.sender()
		if sender is self.wantAll:
			buttons = (self.wantDebug, self.wantInfo, self.wantWarning,
					   self.wantError, self.wantCritical)
			if state:
				state = Qt.Checked
			else:
				state = Qt.Unchecked
			for button in buttons:
				button.blockSignals(True)
				button.setCheckState(state)
				button.blockSignals(False)
		wanted = set()
		if self.wantDebug.isChecked():
			wanted.add(logging.DEBUG)
		if self.wantInfo.isChecked():
			wanted.add(logging.INFO)
		if self.wantWarning.isChecked():
			wanted.add(logging.WARNING)
		if self.wantError.isChecked():
			wanted.add(logging.ERROR)
		if self.wantCritical.isChecked():
			wanted.add(logging.CRITICAL)
		self.filterRecordModel.wanted = wanted
		self.reset_master()

	def on_clear(self, checked=False):
		self._log.debug('')
		QMessageBox = QtGui.QMessageBox
		dlg = QMessageBox(QMessageBox.Question, 'Clear All Records?',
				          'Are you sure you want to clear all %d collected records?' % len(self.records),
				          QMessageBox.Yes | QMessageBox.No)
		dlg.setInformativeText('This action cannot be undone.')
		rc = dlg.exec_()
		if rc == QMessageBox.Yes:
			self._lock.acquire()
			try:
				self.recordModel.clear()
				self.logListModel.clear()
				self.propertySheetModel.clear()
			finally:
				self._lock.release()
				self.validate()

	def on_columns(self, checked=False):
		self._log.debug('')
		dlg = colprefs.ColPrefsDialog(self, self.columns)
		rc = dlg.exec_()
		if rc:
			self._lock.acquire()
			try:
				self.columns[:] = dlg.columns
				self.recordModel.clear()
			finally:
				self._lock.release()

	def on_detail_click(self, index):
		self._log.debug('')
		model = self.propertySheetModel
		col1 = model.data(model.index(index.row(), 0))
		col2 = model.data(model.index(index.row(), 1))
		if '\n' in col2 and index.column() == 2:
			dlg = textinfo.TextInfoDialog(self, col2)
			dlg.exec_()

	def on_master_range(self, min, max):
		self._log.debug('')
		if self.stick_to_bottom and self.moved_to_bottom is not False:
			self.logRecTableScrollbar.setValue(max)

	def on_master_slide(self, scrollvalue=None):
		self._log.debug('')
		if scrollvalue is None:
			scrollvalue = self.logRecTableScrollbar.value()
		self.moved_to_bottom = (scrollvalue == self.logRecTableScrollbar.maximum())

	def left_collapse(self, splitter):
		sizes = splitter.sizes()
		name = splitter.objectName()
		d = self.split_sizes
		saved_size = d.get(name, 0)
		if sizes[0] == 0 and saved_size > 0:
			sizes[0] = saved_size
			sizes[1] -= sizes[0]
			d[name] = 0
		else:
			d[name] = sizes[0]
			sizes[1] += sizes[0]
			sizes[0] = 0
		splitter.setSizes(sizes)

	def right_collapse(self, splitter):
		sizes = splitter.sizes()
		name = splitter.objectName()
		d = self.split_sizes
		saved_size = d.get(name, 0)
		if sizes[-1] == 0 and saved_size > 0:
			sizes[-1] = saved_size
			sizes[-2] -= sizes[-1]
			d[name] = 0
		else:
			d[name] = sizes[-1]
			sizes[-2] += sizes[-1]
			sizes[-1] = 0
		splitter.setSizes(sizes)

	def on_csplit_dclick(self, index, buttons):
		if buttons & Qt.LeftButton:
			self.left_collapse(self.cSplit)
		else:
			self.right_collapse(self.cSplit)

	def on_msplit_dclick(self, index, buttons):
		if buttons & Qt.LeftButton:
			self.left_collapse(self.mSplit)
		else:
			self.right_collapse(self.mSplit)

def _clear_model(model):
	# https://doc.qt.io/qt-5/qabstractitemmodel-obsolete.html#reset
	if QT_VERSION in ('PySide2', 'PyQt5'):
		model.clear()
	else:
		model.reset()

def main():
	parser = optparse.OptionParser()
	parser.add_option('-c', '--capacity', default=0, type='int', dest='capacity',
		              help='Maximum number of messages to hold')
	parser.add_option('-t', '--tcp', default='0.0.0.0', dest='tcphost',
		              help='Where to listen for TCP traffic (host[:port])')
	parser.add_option('-u', '--udp', default='0.0.0.0', dest='udphost',
		              help='Where to listen for UDP traffic (host[:port])')
	parser.add_option('-z', '--zmq', default='localhost:9024', dest='zmqhost',
		              help='Where to listen for UDP traffic (host[:port])')

	# On a packaged OS X system, a '-psn' argument is passed which we
	# don't care about
	args = [arg for arg in sys.argv[1:] if not arg.startswith('-psn')]
	options, args = parser.parse_args(args)

	app = QtGui.QApplication(sys.argv)
	QCoreApplication = QtCore.QCoreApplication
	QCoreApplication.setApplicationName('LogView')
	QCoreApplication.setApplicationVersion('0.1')
	QCoreApplication.setOrganizationName('Vinay Sajip')
	QCoreApplication.setOrganizationDomain('www.red-dove.com')

	main = MainWindow(options)
	main.show()
	# On OS X, this call is needed to bring the application window to the
	# front.
	if sys.platform.startswith('darwin'):
		main.raise_()
	app.exec_()

if __name__ == '__main__':
	root = logging.getLogger()
	h = logging.FileHandler('logview.log', 'w')
	root.addHandler(h)
	root.setLevel(logging.DEBUG)
	main()
