import os, sys, time
import logging
##sys.path.insert(0, __file__.split('external')[0])
##
##try:
##	import _qshot_bootstrap
##except:
##	sys.path.append(__file__.split('external')[0])
##	import _qshot_bootstrap
##
##from _qt import QtCore, QtGui, Qt, QT_VERSION

sys.path.append(__file__.split('external')[0])
sys.path.append(__file__.split('external')[0]+'/vendor') # temp hack until next python upgrade
sys.path.append(__file__.split('logview')[0]) # haha
#sys.path.append(r'C:\qvisten_pipeline\python')
os.environ['QT_API'] = 'PyQt4' #QT_VERSION.lower() # pyqode.qt needs this

import qshot
import qshot.qt
from qshot.qt import QtCore, QtGui, Qt, QT_VERSION
#import _pyqode_patch
logging.getLogger('pyqode').setLevel(666)

DARK_STYLE = True
SHOTGUN_STYLE = False
#QtGui.DARKSCHEME = DARK_STYLE # ugly hack - fix later

##uglyPyFolderHackShit = r'C:\qvisten_pipeline\python'
##for pth in (uglyPyFolderHackShit,
##            os.path.join(uglyPyFolderHackShit, 'pyqode.qt'),
##            os.path.join(uglyPyFolderHackShit, 'pyqode.core')):
##	if pth not in sys.path:
##		sys.path.append(pth)

try:
	# Stupid import hacking - will cleanup and rename these modules
	from logview import MainWindow
	del MainWindow
	import logview
except ImportError:
	import logview.logview as logview
import ui

# Colors for NAG, NAG2 and NOTICE steps will not be set if you run this
# module directly, as Qshot's custom logging system will need to be
# imported. Please use MAIN.pyw for that to happen
import colors

try:
	import qshot.loggers2 as qs_loggers
except:
	sys.append(__file__.split('external')[0])
	import qshot.loggers2 as qs_loggers

if not hasattr(logging,'NAG'):
	# Quick hack to support Qshot's custom log levels
	logging.NAG = qs_loggers.NAG
	logging.NAG2 = qs_loggers.NAG2
	logging.DEBUG2 = qs_loggers.DEBUG2
	logging.NOTICE = qs_loggers.NOTICE



DEFAULT_COLUMNS = [
    logview.Column('pathname', 'Path name', False),
    logview.Column('filename', 'File name', False),
    logview.Column('name', 'Logger name'),
    logview.Column('lineno', 'Line no.', True),
    logview.Column('funcName', 'Function', True),
    logview.Column('time_passed', 'Time Passed', True),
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
	foreground_map = {} # Use defaults from colors.TEXT
	background_map = {} # Use defaults from colors.BACKGROUND

	def __init__(self, *args, **kwargs):
		super(MyLogRecordModel, self).__init__(*args, **kwargs)
		self.time_passed  = None

	def data(self, index, role=Qt.DisplayRole):
		result = None
		#reload(colors)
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
				result = self.background_map.get(record.levelno,
				                                 colors.BACKGROUND['default'])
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
				result = self.foreground_map.get(record.levelno,
				                                 colors.TEXT.get(record.levelno))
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
		if record.message == 'CLEAR_LOG':
			self.clear()
			return

		# Add time passed since LAST record was added
		tm = time.time()
		if self.time_passed:
			record.time_passed = round(tm-self.time_passed, 4)
		else:
			record.time_passed = 0
		self.time_passed = tm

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
		self.wanted = set([logging.NAG2,
		                   logging.NAG,
		                   logging.DEBUG,
		                   logging.DEBUG2,
		                   logging.INFO,
		                   logging.NOTICE,
		                   logging.WARNING,
				           logging.ERROR,
		                   logging.CRITICAL])

class MyLogListModel(logview.LogListModel):
	def __register_logger(self, name):
		if name in self._registry:
			result = self._registry[name]
		else:
			self.log.info("MyLogListModel.getLogger('%s')" % name)
			#logobj = logging.getLogger(name)
			#if name.startswith('pyqode'):
			#	logobj.setLevel(logging.WARN)
			#name += str(logobj.level)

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
		                             '/ui/atagar.com__section_devLog.png'))
		self.setWindowIcon(icon)

		self.treeModel = self.logListModel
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
		assert isinstance(self.logListModel, MyLogListModel)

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
			##if QT_VERSION not in ('PySide2', 'PyQt5'):
			##	self.propertySheetModel.reset()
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
			self.editorPanel.openFile(record.pathname, record.lineno-1)
		if record:
			self.currentFile = record.pathname
		else:
			self.currentFile = ''

##			else:
##				with open(record.pathname_full,'r') as f:
##					self.editor.setPlainText(f.read())

# pyqode may need this change in C:\qvisten_pipeline\qshit-dev\external\pyqode.core\pyqode\core\managers\file.py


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