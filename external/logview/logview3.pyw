import os, sys, time
import logging
sys.path.insert(0, __file__.split('external')[0])

try:
	import _qshot_bootstrap
except:
	sys.path.append(__file__.split('external')[0])
	import _qshot_bootstrap

from _qt import QtCore, QtGui, Qt
sys.path.insert(0, os.path.dirname(__file__))
import qshot

for pth in (qshot._QVISTEN_PYTHON,
            os.path.join(qshot._QVISTEN_PYTHON, 'pyqode.qt'),
            os.path.join(qshot._QVISTEN_PYTHON, 'pyqode.core')):
	if pth not in sys.path:
		sys.path.append(pth)

import qtpy
import logview
import ui_mainwindow as ui

try:
	import qshot.loggers
except:
	sys.append(__file__.split('external')[0])
	import qshot.loggers
if not hasattr(logging,'NAG'):
	logging.NAG = qshot.loggers._LEVELS['NAG']
	logging.NAG2 = qshot.loggers._LEVELS['NAG2']
	logging.IMPORTANT = qshot.loggers._LEVELS['IMPORTANT']

import qshot.qt


DEFAULT_COLUMNS = [
    logview.Column('pathname', 'Path name', False),
    logview.Column('filename', 'File name', False),
    logview.Column('name', 'Logger name'),
    logview.Column('lineno', 'Line no.', True),
    logview.Column('funcName', 'Function', True),
    logview.Column('time_passed', 'Time Passed', False),
    logview.Column('message', 'Message'),
    logview.Column('LOCALS', 'Locals', False), # jj column
    logview.Column('module', 'Module', False),
    logview.Column('asctime', 'Creation time', False),
    logview.Column('process', 'Process ID', False),
    ##logview.Column('processName', 'Process name', False),
    ##logview.Column('thread', 'Thread ID', False),
    ##logview.Column('threadName', 'Thread name', False),
    logview.Column('levelname', 'Level', False),
]
RESIZE_COLUMNS_TO_CONTENT = False

class MyLogRecordModel(logview.LogRecordModel):
	if QtGui.DARKSCHEME:

		def clr(*rgb):
			from qshot.qt.color import Color2
			if len(rgb)==1:
				color = Color2(rgb)
			else:
				color = Color2(rgb)
			color = color.hsvChange(0, 0, -100)
			return color.QColor

		def clr2(*rgb):
			if len(rgb)==1:
				color = QtGui.QColor(rgb[0],rgb[0],rgb[0])
			else:
				color = QtGui.QColor(*rgb)
			return color

		foreground_map = {
			logging.NAG: QtGui.QColor(190, 190, 190),
			logging.NAG2: QtGui.QColor(180, 180, 180),
			logging.DEBUG: QtGui.QColor(240, 240, 240),
			logging.INFO: QtGui.QColor(240, 240, 240),
			#logging.IMPORTANT: clr(255, 255, 255),
			logging.WARNING: clr(255, 0, 0),
			logging.ERROR: clr(255, 0, 0),
			logging.CRITICAL: clr(255, 255, 255),
		}
		"""Row text colors"""

		background_map = {
			logging.CRITICAL: clr(255, 0, 0),
			logging.ERROR: clr(255, 192, 192),
			logging.WARNING: clr(255, 255, 192),
			logging.INFO: clr(199, 231, 249),
			logging.IMPORTANT: clr(174, 228, 174),
			#logging.DEBUG: clr(199, 231, 249),
			logging.DEBUG: clr2(55),
			logging.NAG: clr2(50),
			logging.NAG2: clr2(45),
		}
	else:
		foreground_map = {
			logging.NAG: QtGui.QColor(100, 100, 100),
			logging.NAG2: QtGui.QColor(180, 180, 180),
			#logging.IMPORTANT: QtGui.QColor(255, 255, 255),
			logging.WARNING: QtGui.QColor(255, 0, 0),
			logging.ERROR: QtGui.QColor(255, 0, 0),
			logging.CRITICAL: QtGui.QColor(255, 255, 255),
		}
		"""Row text colors"""

		background_map = {
			logging.CRITICAL: QtGui.QColor(255, 0, 0),
			logging.ERROR: QtGui.QColor(255, 192, 192),
			logging.WARNING: QtGui.QColor(255, 255, 192),
			logging.INFO: QtGui.QColor(199, 231, 249),
			logging.IMPORTANT: QtGui.QColor('#aee4ae'),
			#logging.DEBUG: QtGui.QColor(199, 231, 249),
			logging.DEBUG: QtGui.QColor(250, 250, 250),
			logging.NAG: QtGui.QColor(240, 240, 240),
			logging.NAG2: QtGui.QColor(220, 220, 220),
		}
	"""pybranch
		background_map = {
		logging.NAG: QtGui.QColor(240, 240, 240),
		logging.NAG2: QtGui.QColor(220, 220, 220),
		logging.INFO: QtGui.QColor(255, 255, 192),
		logging.DEBUG: QtGui.QColor(199, 231, 249),
		logging.WARNING: QtGui.QColor(220,220,220),
		logging.ERROR: QtGui.QColor(255, 192, 192),
		logging.CRITICAL: QtGui.QColor(255, 0, 0),
	}
	"""


	def data(self, index, role=Qt.DisplayRole):
		result = None
		if index.isValid():
			record = self._records[index.row()]
			if role in (Qt.DisplayRole, Qt.ToolTipRole):
				try:
					viscols = [c for c in self._columns if c.visible]
					col = viscols[index.column()]
					v = getattr(record, col.name)
					result = v
				except Exception as err:
					#logger.exception('Error')
					pass
			elif role == Qt.BackgroundColorRole:
				result = self.background_map.get(record.levelno)
			elif role == Qt.TextColorRole:
				# bunch of hacky jj color stuff
##				# jj highligh
##				viscols = [c for c in self._columns if c.visible]
##				col = viscols[index.column()]
##				v = getattr(record, col.name)
##				if v == self.highlight:
##					return QtGui.QColor('red')
##				# /jj highlight
##
##				# jj HACK
##				# jj TODO: color prefs
##				if record.name.startswith('threads'):
##					result = QtGui.QColor('grey')
##					# /jj
##				else:
				result = self.foreground_map.get(record.levelno)
			elif role == Qt.FontRole: # Perhaps disable this
				QFont = QtGui.QFont
				result = None
				style = self.style_map.get(record.levelno)
				if style:
					result = QFont(self.font)
					if 'bold' in style:
						result.setWeight(QFont.Bold)
					if 'italic' in style:
						result.setStyle(QFont.StyleItalic)
			elif role == logview.MessageRole: # special role used for searching
				result = record.message
		return result

	def add_record(self, record):
		# Fuck this, too much hassle
		# jj hacking
		#if record.name.startswith('pyqode'):
		#	return
		if record.message == 'CLEAR_LOG':
			self.clear()
			return
##		# /jj
##		pos = len(self._records)
##		if self._capacity and pos >= self._capacity:
##			self.beginRemoveRows(invindex, 0, 0)
##			self._records.popleft()
##			self.endRemoveRows()
##			pos -= 1

		# jj: add time passed since LAST record was added
		tm = time.time()
		if self.time_passed:
			record.time_passed = round(tm-self.time_passed, 4)
		else:
			record.time_passed = 0
		self.time_passed = tm
		# /jj

##		self.beginInsertRows(invindex, pos, pos)
##		self._records.append(record)
##		self.endInsertRows()
		super(MyLogRecordModel, self).add_record(record)


class MyPropertySheetModel(logview.PropertySheetModel):
	def columnCount(self, index):
		# jj: Stretch last column, instead of having an empty one
		return 2

	def headerData(self, section, orientation, role):
		result = None
		if orientation == Qt.Horizontal and role == Qt.DisplayRole:
			try:
				# jj: Stretch last column, instead of having an empty one
				result = ('Name', 'Value')[section]
			except IndexError:
				pass
		return result



class MyFilterRecordModel(logview.FilterRecordModel):
	def __init__(self, parent):
		super(MyFilterRecordModel, self).__init__(parent)
		#self.column_names = [c.name for c in DEFAULT_COLUMNS]
		self.wanted = set([logging.NAG2,
		                   logging.NAG,
		                   logging.DEBUG,
		                   logging.INFO,
		                   logging.IMPORTANT,
		                   logging.WARNING,
				           logging.ERROR,
		                   logging.CRITICAL])

class MyLogListModel(logview.LogListModel):
	def __register_logger(self, name):
		if name in self._registry:
			result = self._registry[name]
		else:
			self.log.info("MyLogListModel.register_logger('%s')" % name)
			#logobj = logging.getLogger(name)
			#if name.startswith('pyqode'):
			#	logobj.setLevel(logging.WARN)
			#name += str(logobj.level)

			parts = name.rsplit('.', 1)
			nodename = parts[-1]
			if len(parts) == 1:
				parent = self._root
			else:
				parent = self.register_logger(parts[0])
			pindex = self.createIndex(0, 0, parent)
			names = [c.name for c in parent.children]
			pos = bisect.bisect(names, nodename)
			result = TreeNode(parent, nodename)
			self._registry[name] = result
			self.beginInsertRows(pindex, pos, pos)
			parent.children.insert(pos, result)
			self.endInsertRows()
		return result


class MainWindow(logview.MainWindow):
	_classes = {'LogRecordModel': MyLogRecordModel,
	            'FilterRecordModel': MyFilterRecordModel,
	            'LogListModel': MyLogListModel,
	            'PropertySheetModel': MyPropertySheetModel}
	_update_detail = logview.QtCore.Signal()

	SCROLL_PAST = 10
	DEFAULT_COLUMNS = DEFAULT_COLUMNS

	def __init__(self, parent=None):
		super(MainWindow, self).__init__()
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(os.path.dirname(__file__)+\
		                             '/atagar.com__section_devLog.png'))
		self.setWindowIcon(icon)

		self.treeModel = self.tmodel
		self.logViewModel = self.recordModel
		self.propertySheetModel = self.propertySheetModel
		qshot.qt.set_windows_app_id('LogView3')

	def setupUi(self, parent):
		super(MainWindow, self).setupUi(parent)
		self.propertyTable.verticalHeader().setDefaultSectionSize(20)
		self.logRecordTable.verticalHeader().setDefaultSectionSize(15)
		self.tbtree.show()
		self._update_detail.connect(self.update_detail)

		self.saveAction = QtGui.QAction(self)
		self.saveAction.triggered.connect(self.saveFile)
		self.saveAction.setShortcut('Ctrl+S')
		self.menu_Help.addAction(self.saveAction)

		assert isinstance(self.recordModel, MyLogRecordModel)
		assert isinstance(self.filterRecordModel, MyFilterRecordModel)
		assert isinstance(self.tmodel, MyLogListModel)

	def saveFile(self):
		self.editorPanel.editor.file.save(self.currentFile)

	def on_master_selection_changed(self, sel, desel):
		self._update_detail.emit()

	def on_detail_click(self, index):
		model = self.propertySheetModel
		col1 = model.data(model.index(index.row(), 0))
		col2 = model.data(model.index(index.row(), 1))
		if (isinstance(col2, basestring)
		    and ('\n' in col2 or len(col2)>200)
		    and index.column() == 2):
			dlg = textinfo.TextInfoDialog(self, col2)
			dlg.exec_()

	def on_clear(self, checked=False):
		##QMessageBox = QtGui.QMessageBox
		##dlg = QMessageBox(QMessageBox.Question, 'Clear All Records?',
		##		          'Are you sure you want to clear all %d collected records?' % len(self.records),
		##		          QMessageBox.Yes | QMessageBox.No)
		##dlg.setInformativeText('This action cannot be undone.')
		##rc = dlg.exec_()
		##if rc == QMessageBox.Yes:
		self._lock.acquire()
		try:
			self.logViewModel.clear()
			##self.treeModel.clear()
			if _qshot_bootstrap.QT_VERSION != 'PyQt5':
				self.propertySheetModel.reset()
		finally:
			self._lock.release()
			self.validate()

	def on_master_data_change(self, index, first, last):
		if RESIZE_COLUMNS_TO_CONTENT:
			view = self.logRecordTable
			for i in range(self.recordModel.columnCount(invindex)):
				view.resizeColumnToContents(i)
			self.stretch_last(self.logRecordTable)

	def update_detail(self):
		# ----------------------------------------------------------------------
		index = self.logRecordTable.currentIndex()
		self.set_search_start(index)
		sindex = self.filterRecordModel.mapToSource(index)
		if sindex.isValid():
			record = self.recordModel.get_record(sindex.row())
		else:
			record = None
		self.propertySheetModel.record = record
		# ----------------------------------------------------------------------
		if record and self.editorPanel.isVisible():
			if ui.PCEF:
				if not hasattr(record, 'pathname_full'):
					record.pathname_full = record.pathname
				self.pathLineEdit.setText(record.pathname_full)
				self.editor.openFile(record.pathname_full)
				self.editor.gotoLine(record.lineno)

				currentVerticalValue = self.editor.verticalScrollBar().value();
				self.editor.verticalScrollBar().setValue(currentVerticalValue + self.SCROLL_PAST)
			elif ui.PYQODE:
				editor = self.editorPanel.editor
				editor.DICT = editor.__dict__
				editor.file.replace_tabs_by_spaces = False
				if editor.file.path != record.pathname:
					editor.file.open(record.pathname)
					if getattr(self, 'darkScheme', None):
						from pyqode.core.modes import PygmentsSH
						sh = editor.modes.append(PygmentsSH(editor.document()))
						sh.color_scheme = 'monokai'

				from pyqode.core import api
				helper = api.TextHelper(editor)
				helper.goto_line(record.lineno-1, move=True)

				self.editorPanel.pathLineEdit.setText(record.pathname)
				self.currentFile = record.pathname

			else:
				with open(record.pathname_full,'r') as f:
					self.editor.setPlainText(f.read())

# pyqode may need this change in C:\qvisten_pipeline\qshot-dev\external\pyqode.core\pyqode\core\managers\file.py


##    def open(self, path, encoding=None, use_cached_encoding=True):
##        ret_val = False
##        if encoding is None:
##            encoding = locale.getpreferredencoding()
##        self.opening = True
##        settings = Cache()
##        self._path = path
##        # get encoding from cache
##        if use_cached_encoding:
##            try:
##                cached_encoding = settings.get_file_encoding(
##                    path, preferred_encoding=encoding)
##            except KeyError:
##                pass
##            else:
##                encoding = cached_encoding
##        enable_modes = os.path.getsize(path) < self._limit
##        for m in self.editor.modes:
##            if m.enabled:
##                m.enabled = enable_modes
##
##        # open file and get its content
##        try:
##            # jj: Fix strange open(x, encoding) bug that suddenly popped up
##            try:
##                file = open(path, 'Ur', encoding=encoding)
##            except:
##                file = open(path, 'Ur')
##            with file:
##                content = file.read()
##                if self.autodetect_eol:
##                    self._eol = file.newlines
##                    if isinstance(self._eol, tuple):
##                        self._eol = self._eol[0]
##                    if self._eol is None:
##                        # empty file has no newlines
##                        self._eol = self.EOL.string(self.preferred_eol)
##                else:
##                    self._eol = self.EOL.string(self.preferred_eol)
##            file.close()
##        except (UnicodeDecodeError, UnicodeError) as e:
##            try:
##                from pyqode.core.panels import EncodingPanel
##                panel = self.editor.panels.get(EncodingPanel)
##            except KeyError:
##                raise e  # panel not found, not automatic error management
##            else:
##                panel.on_open_failed(path, encoding)
##        else:
##            # success! Cache the encoding
##            settings.set_file_encoding(path, encoding)
##            self._encoding = encoding
##            # replace tabs by spaces
##            if self.replace_tabs_by_spaces:
##                content = content.replace("\t", " " * self.editor.tab_length)
##            # set plain text
##            self.editor.setPlainText(
##                content, self.get_mimetype(path), self.encoding)
##            self.editor.setDocumentTitle(self.editor.file.name)
##            ret_val = True
##            _logger().debug('file open: %s', path)
##        self.opening = False
##        if self.restore_cursor:
##            self._restore_cached_pos()
##        self._check_for_readonly()
##        return ret_val


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = MainWindow()
	widget.show()
	app.exec_()