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
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as QCONFIG
import qshot.icons2 as qicons2

def Assetfile_injectValue(self, columnName, entities):
	qshot.C.MEDIAVIEWER_INJECT_VALUE # ide navigation
	#self.pageGrid.gridUpdater.injectRows(entities)
	#data = dict((x['id'], x[columnName]) for x in entities)
	ids = [x['id'] for x in entities]
	cond = {'conditions': {'conditions': [['id','is',ids]]}}

	result = self.pageGrid.LOADER.load17(cond, injectRows2018=True)
	self.pageGrid.MODEL.layoutChanged.emit()

def openFileComand2016(entity, force_external_app=False, rv=False):
	import os
	import subprocess
	from qshot import Path
	import qshot.projectpaths.fix_paths as fix_paths
	import qconfig.environment as qenv

	path = Path(entity['path'])

	if rv or str(entity['format']) == 'imseq':
		rv = qenv.get_rv()
		if str(entity['format']) == 'imseq':
			path = fix_paths.join_projectdir(entity['project'], entity['path_origin'])
		if Path(path).exists():
			if str(entity['format']) == 'imseq':
				path = Path(path).splitnum('%', join=True)
			print ('"%s" "%s"' % (rv, path))
			subprocess.Popen('"%s" "%s"' % (rv, path))
			return True, path
		else:
			return 'missing', path

	elif entity['format'] == 'movie':
		#path = fix_paths.join_projectdir(entity['project'], entity['path_origin'])
		if not path.exists():
			if not entity['path_origin']:
				return 'missing', path

			path = Path(fix_paths.join_projectdir(entity['project'], entity['path_origin']))
			if not path.exists():
				return 'missing', path

		for vlc in (r"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
		            r"S:\pipeline\programfiles\video\VideoLAN\vlc.exe"):
			if Path(vlc).exists():
				#--fullscreen
				cmd = '"%s" "%s" --loop' % (vlc, unicode(path).replace('/','\\'))
				#bat = Path().tempfile('qshot_vlc', '.bat').write(cmd)
				process = subprocess.Popen(cmd)
				print cmd
				#prinxt process.communicate()
				#bat.remove()
				return True, path

	elif force_external_app:
		os.startfile(path)
		return True, path

	return False, path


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
		data = item.itemRowSourceData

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
		                               project_id=data.get('project_id'))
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
	columnConfig = parent_menu.first.kolumnConfig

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
				                         'value':value['value'],
		                                 'hello': 'show_multi_edit_gui-32313'})
	dialog.goBaby.connect(save)


RELOAD_STATUS_PAINT = False
def StatusDelegate__paint(self, painter, option, index):
	cell = self.getData(index, True)

	if cell['isGroupingRow']:
		return self.paintGroupRow(painter, option, index)

	self.paintBackground(painter, option, index, cell._columnConfig)
	r = option.rect
	x, y, w, h  = r.x(), r.y(), r.width(), r.height()

	DRAW_CENTERED = True

	painter.setPen(self.cachedColors('fontColor'))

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


def removeMargins(page):
	pg = page.gui.page_layout
	widgets = {}
	dlg = QtGui.QDialog(page.widget)

	for name, widget in pg.__dict__.items():
		if hasattr(widget, 'setContentsMargins'):
			widget.setContentsMargins(0,0,0,0)

	# And then set the margins we want
	if page.GUI.isSubTab():
		page.widget.setContentsMargins(7,10,0,0)
	else:
		page.widget.setContentsMargins(7,0,0,0)
		pg.centerSplitter.setContentsMargins(9,1,6,0)
		pg.centerSplitter_topContentWidget.setContentsMargins(0,0,0,4)
		pg.centerSplitter_bottomContentWidget.setContentsMargins(0,4,0,0)
		pg.grid_mainLayout.setContentsMargins(0,4,0,0)
		pg.sidebarParent.setContentsMargins(0,2,0,0)

	import qshot.qt.qthelpers as qth
	qth.testGuiMargins(page)



# s7lv1a
import qshot
from qshot.qt import Qt, QtCore, QtGui
def sylviasNumbers(self, painter, option, index,
                   colConfigX, rowDataX, cellDataX, fontColor):
		rect = option.rect
		height = rect.height()
		margin_left = 1
		margin_right = 1
		painter.save()
		try:
			painter.setPen(fontColor.toRgb()) # cache this! # fontColor.toRgb().red(),fontColor.toRgb().green(),fontColor.toRgb().blue()
		except:
			painter.setPen(fontColor)

		vertical_align = Qt.AlignTop
		horizontal_align = Qt.AlignRight
		col = self.columnSingle.code

		rowData = rowDataX
		if col=='bid_days':
			if not qshot._SYLVIAS_HACK or qshot._REAL_BID:
				value = rowData['bid_days']
			else:
				bid1, bid2 = rowData['bid_days'], rowData['bid2']
				value = (bid2 or bid1) or None

		elif col=='bid2' and qshot._SYLVIAS_HACK:
			if not qshot._REAL_BID:
				value = rowData['bid2']
			else:
				value = None

		elif col=='remaining':
			if not qshot._SYLVIAS_HACK or qshot._REAL_BID:
				value = rowData['remaining']
			else:
				bid2, adj, work = ((rowData['bid2'] or rowData['bid_days']) or 0,
					               rowData['days_adjust'] or 0,
					               rowData['worked'] or 0)
				value = bid2 + adj - work

		elif col=='remaining2':
			if not qshot._SYLVIAS_HACK or qshot._REAL_BID:
				if rowData['bid2']:
					bid2, adj, work = ((rowData['bid2'] or rowData['bid_days']) or 0,
						               rowData['days_adjust'] or 0,
						               rowData['worked'] or 0)
					value = bid2 + adj - work
				else:
					value = None
			else:
				value = None
		text = '' if value in ('', None, 0) else str(value)

		paintRect = QtCore.QRect(rect.x() + 2 + margin_left,
		                         rect.y() + 2,
		                         rect.width() - 4 - (margin_left + margin_right),
		                         height - 4)
		painter.setClipRect(paintRect)
		painter.drawText(paintRect, vertical_align | horizontal_align, text)

		painter.restore()