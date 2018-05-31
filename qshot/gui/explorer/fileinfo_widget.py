import os, time, sys
from qshot.qt import QtGui, QtCore, Qt
tm = time.time()
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
from qshot.lib.qpath import Path
import qshot.qt.spyder.explorer as ex
import qshot.config as CONFIG
import qshot.projectpaths
import qshot.gui.explorer.explorer_widget_scratch as scratch

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
ADRESSBAR = False


IMGFILES = '.jpg .jpeg .png .gif .tif .tiff .tga .exr .dpx'.split(' ')
TEXTFILES = ('.py .pyw .mel .txt .js .html .yaml .ini .editMA .rv'
			'.log .nfo .xml .obj .mtl .xgen .rst .md .ini').split(' ')
MOVIES = '.mov .mp4 .m4v .mpg .mpeg .avi'.split(' ')
SHOW_MOV = True



class FileInfoWidget(QtGui.QWidget):
	#_log = _loggers.register_logger(_LOGNAME+'.FileInfoWidget')
	_info, _debug, _debug2, _debug3 = \
	    _loggers._make_sidebar_loggers('_EXPLORER')

	def __init__(self, parent, app):
		super(FileInfoWidget, self).__init__(parent)
		assert parent.objectName()
		self.setObjectName(parent.objectName()+'/FileInfoWidget')

		self.main_layout = QtGui.QVBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		self.main_layout.setContentsMargins(0,0,0,0)
		self.setLayout(self.main_layout)

		self._debug2('build InfoTreeWidget')
		self.treewidget = InfoTreeWidget(self)
		self._debug2('build InfoTreeWidget done')

		self.codePanel = CodePanel(self)

		self.text = QtGui.QTextEdit(self)
		self.text.setFont(QtGui.QFont('courier'))
		self.text.setWordWrapMode(QtGui.QTextOption.NoWrap)
		self.text.setTabStopWidth(30)

		tm = time.time()
		import qshot.qt.mediaviewer as mediaviewer
##		if not QtGui.qt5:

		# TODO: Each FileInfo widget has its own MediaViewer. We're reusing the
		# same MediaViewer for the Gallery - maybe we want to do that here as well?
		# Otherwise, we'll risk ending up with lot of VLC instances all over the
		# place
		name = self.objectName()+'/mediaViewer'
		self.mediaViewer = mediaviewer.MediaViewer(self, ['x','y'], app=app,
		                                           objectname2018=name, tip = '')
		self.mediaViewer.setContentsMargins(0,0,0,0)
		self.mediaViewer.toolbar.hide()
		self.mediaViewer.layout().setContentsMargins(0,0,0,0)
		#self.setMaximumWidth(700)

		self.main_layout.addWidget(self.mediaViewer)
		self.main_layout.addWidget(self.text)
		self.main_layout.addWidget(self.codePanel)
		self.main_layout.addWidget(self.treewidget)

		self.showWidget('nada')
		#print 'IMAGEVIEWER', round(time.time()-tm, 3)

	def showWidget(self, which):
		self.text.setVisible(which=='text')
		self.mediaViewer.setVisible(which=='mediaViewer')
		self.treewidget.setVisible(which=='treewidget')
		self.codePanel.setVisible(which=='codePanel')


	def load(self, path):
		self._debug(path)
		if os.path.isdir(path):
			return True
		pth = path.lower()
		path = Path(path)
		ext = path.ext
		self.mediaViewer.pausePlayback()

		if pth.endswith('take.xml'):
			import qshot.programs.dragon.xml_read as xml_read
			data = xml_read.read(pth)
			import pprint
			text = pprint.pformat(data)
			self.text.setText(text)
			self.showWidget('text')

		elif ext in ['.py','.pyw'] or any([pth.endswith(x) for x in TEXTFILES]):
			self.codePanel.openFile(path)
			self.showWidget('codePanel')

##		elif any([pth.endswith(x) for x in TEXTFILES]):
##			self.text.setText(path.read())
##			self.showWidget('text')

		elif any([pth.endswith(x) for x in IMGFILES])\
		     or any([pth.endswith(x) for x in MOVIES]):
			self.showWidget('mediaViewer')
			# hack, no real method on MediaViewer for adding images/movies
			self._debug('Add item to Explorer mediaViewer')
			self.mediaViewer.addMedia(path)
			#self.mediaViewer.setMedia(0)
			#self.mediaViewer.setMedia.pixmap = QtGui.QPixmap(pth)

		elif pth.endswith('.ma'):
			self.set_maya_info(pth)
			self.showWidget('treewidget')

		elif pth.endswith('.nk') or pth.endswith('.nk~'):
			self.showWidget('treewidget')
			self.set_nuke_info(pth)

##		elif any ([pth.endswith(x) for x in MOVIES]):
##			#self.showWidget('movie')
##			self.set_movie_info(pth)

		elif pth.split('/')[-2] == 'output_render':
			files = path.files('*beauty*', fast=True, guess=True)
			files = [f for f in files \
			         if '.exr' not in f and '.dpx' not in f \
			         and f.split('.')[-2].isdigit()]
			if len(files)>24:
				previewframe = files[24]
			elif files:
				previewframe = files[0]
			else:
				previewframe = ''
			if previewframe:
				self.showWidget('mediaViewer')
				self.mediaViewer._imageViewer.pixmap = QtGui.QPixmap(previewframe)
			else:
				self.showWidget('nada')
				return False

		elif pth.split('/')[-2] == 'output_comp':
			files = path.files(fast=True, guess=True)
			files = [f for f in files \
			         if '.exr' not in f and '.dpx' not in f \
			         and f.split('.')[-2].isdigit()]
			if len(files)>24:
				previewframe = files[24]
			elif files:
				previewframe = files[0]
			else:
				previewframe = ''
			if previewframe:
				self.showWidget('mediaViewer')
				self.mediaViewer._imageViewer.pixmap = QtGui.QPixmap(previewframe)
			else:
				self.showWidget('nada')
				return False

		else:
			# cheap solan hack
			if '/takes/' in pth:
				if Path(path, 'take.xml').exists():
					return self.load(path/'take.xml')
				elif Path(path.parent, 'take.xml').exists():
					return self.load(path.parent/'take.xml')
			self.showWidget('nada')
			return False

		return True


	def set_maya_info(self, path):
		self._debug(path)
		import qshot.programs.maya.scene as scene
		mscene = scene.MayaScene(path)
		tm = time.time()
		cameras = mscene.getCameras()
		cameras2 = qshot.sdict()

		# Hacky fix incompatibility in mscene.getCameras() - sometimes it returns
		# list and sometimes dict. Different in PySide2 branch perhaps?
		if isinstance(cameras, list):
			# Oh man, can data be both string or dict?
			# Let's try one thing and wait for it to fail if the other happens
			for name, data in cameras:
				camstr = []
				if isinstance(data, basestring):
					cameras2[name] = data
				else:
					raise TypeError('camera data')
		else:
			for name, data in cameras.items():
				camstr = []
				for k in sorted(data.keys()):
					camstr.append('%s: %s' % (k, data[k]))
				cameras2[name] = ' - '.join(camstr)

		##shots = mscene.readShots()

		references = mscene.getReferences()
		print 'read references',round(time.time()-tm, 3); tm = time.time()

		framerange = mscene.getRange()
		print 'read framerange',round(time.time()-tm, 3); tm = time.time()

		fileinfo = mscene.getFileInfo()
		print 'read fileinfo',round(time.time()-tm, 3); tm = time.time()

		requires = mscene.getRequires()
		requires.sort()
		print 'read requires',round(time.time()-tm, 3); tm = time.time()

		eqdict = {'ai':[],'mia':[],'mib':[],'other':[]}
##		fett = ['ai', 'mia', 'mib', 'other']
##		for req in requires:
##			fo x in fett:
##				if req.startswit

		print 'READ MAYA SCENE', time.time()-tm

		self.treewidget.fill_maya(fileinfo, framerange, cameras2, references, requires)

		self.treewidget.show()
		self.text.hide()

	def set_nuke_info(self, path):
		self._debug(path)
		from qshot.programs.nuke import nukefile
		nf = nukefile.NukeFile(path)
		writenodes = nf.get_writenodes()
		readnodes = nf.get_readnodes()
		root = nf.get_root()
		plugins = nf.get_plugins()

		self.treewidget.fill_nuke(root, readnodes, writenodes, plugins)

		self.treewidget.show()
		self.text.hide()

# Try to extract movie info. Deprecated, since we display the movie in vlc widget
##	def set_movie_info(self, path):
##
##		self.text.hide()
##		self.mediaViewer.hide()
##		self.treewidget.hide()
##
##		if path.lower().endswith('.mov') and not SHOW_MOV:
##			from qshot.lib.video import MediaInfo
##			info = MediaInfo(path)
##			self.treewidget.clear()
##			self.treewidget.fill([(None,info)])
##			self.treewidget.show()
##		else:
##			if not self.movieInfoPanel:
##				from qshot.qt.phonon_player import VideoPlayer
##				#self.movieInfoPanel.deleteLater()
##				self.movieInfoPanel = VideoPlayer(self, '')
##				self.main_layout.insertWidget(0, self.movieInfoPanel)
##			self.movieInfoPanel.show()
##			self.movieInfoPanel.setMovie(path)
##			self.movieInfoPanel.player.play()


class DebugTab(QtGui.QWidget):
	def __init__(self, parent):
		super(DebugTab, self).__init__(parent)
		layout = QtGui.QVBoxLayout(self)
		self.label = QtGui.QPlainTextEdit('')
		self.label.setReadOnly(True)
		layout.addWidget(self.label)
		font = QtGui.QFont('courier')
		self.label.setFont(font)

	def load(self, text):
		self.label.setPlainText(text)


ROTFYLLING = False
from qshot.lib.dicts import sdict
class InfoTreeWidget(QtGui.QTreeWidget):
	_log = _loggers.register_logger(_LOGNAME+'.InfoTreeWidget')

	def __init__(self, *args, **kwargs):
		super(InfoTreeWidget, self).__init__(*args, **kwargs)
		self._log.debug('')
		#self.header().setHidden(True)
		self.setSelectionMode(QtGui.QTreeWidget.SingleSelection)
		self.header().setHorizontalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
		#self.header().setResizeMode(0, QHeaderView.ResizeToContents)
		self.header().setStretchLastSection(True)
		self.setColumnWidth(0, 150)
		#self.setFirstColumnSpanned(True)
		self.setColumnCount([2,3][ROTFYLLING])

		self.headerItem().setText(0, "")
		self.headerItem().setText(1, "")
		self.headerItem().setSizeHint(0, QtCore.QSize(200, 15))

		if ROTFYLLING:
			self.headerItem().setText(2, "")
			#self.header().hide()
			self.setColumnHidden(0, True)
		self.setRootIsDecorated(True)
		self.setAlternatingRowColors(True)
		self.setMouseTracking(True)
		#self.setSortingEnabled(True)

	def fill_maya(self, fileinfo, framerange, cameras, references, requires):
		self._log.debug('')
		self.clear()
		fileinfo = sdict(dict((k, v) for k,v in fileinfo.items() \
		                if k not in ('osv', 'application', '_file', '_initing', 'cutIdentifier')))

		fileinfo['range timeline'] = fileinfo['range animation'] = 'error'
		if framerange:
			if framerange.get('min') is not None and framerange.get('max') is not None:
				fileinfo['range timeline'] = '%i-%i' % (framerange['min'], framerange['max'])
				fileinfo['range animation'] = '%i-%i' % (framerange['ast'], framerange['aet'])
		references = sdict(dict((k, v['path']) for k,v in references.items()))
		##cameras = sdict(dict((x[0], x[1]) for x in cameras))

		if ROTFYLLING:
			rootitem = QtGui.QTreeWidgetItem (self);
			rootitem.setText(0, 'x')
			rootitem.setText(1, 'y')
			rootitem.setText(2, 'z')
			rootitem.setExpanded(True)
			self.addTopLevelItem(rootitem)

		items = [('File Info', fileinfo),
		         ('References', references),
		         ('Cameras', cameras)]
		self.fill(items)
		self.fill([('Requires', requires)], 'list')

	def fill_nuke(self, root, readnodes, writenodes, plugins):
		self._log.debug('')
		self.clear()

		root.pop('userKnobs','')
		d_writenodes, d_readnodes = {}, {}
		for entries, killkeys in [
		    (writenodes, ('xpos', 'ypos', 'version', 'checkHashOnRead')),
		    (readnodes, ('gl_color', 'label', 'xpos', 'ypos'))]:
			for node in entries:
				for k in killkeys:
					node.pop(k,'')

		allnodes = [root] + readnodes + writenodes
		for n in allnodes:
			for k, v in n.items():
				if isinstance(v, float):
					n[k] = int(v)


		self.fill([('Project Settings', root)])
		self.fill([('Plugins', plugins)])

		entries = [('Read Nodes', readnodes),
		           ('Write Nodes', writenodes)]


		for category, nodes in entries:
			groupitem = QtGui.QTreeWidgetItem();
			groupitem.setText(0, category)
			self.addTopLevelItem(groupitem)
			groupitem.setExpanded(True)
			for node in nodes:
				nodeitem = QtGui.QTreeWidgetItem();
				nodeitem.setText(0, node['name'])
				nodeitem.setText(1, node['file'])
				groupitem.addChild(nodeitem)

				node = node.items()
				node.reverse()
				for k, v in node:
					if k=='file':
						continue
					item = QtGui.QTreeWidgetItem();
					item.setText(0, k)
					item.setText(1, str(v))
					nodeitem.addChild(item)


	def fill(self, entries, datatype='dict'):
		self._log.debug('')
		for category, data in entries:
			if category:
				groupitem = QtGui.QTreeWidgetItem();
				groupitem.setText(0+ROTFYLLING, category)
				self.addTopLevelItem(groupitem)
				if category not in ('Cameras','Requires','Clips'):
					groupitem.setExpanded(True)

			if datatype=='list':
				for v in data:
					item = QtGui.QTreeWidgetItem();
					item.setText(0, '')
					item.setText(1+ROTFYLLING, v)
					groupitem.addChild(item)
			else:
				for k,v in data.items():
					item = QtGui.QTreeWidgetItem();
					item.setText(0+ROTFYLLING, k)
					item.setText(1+ROTFYLLING, str(v))
					if category:
						groupitem.addChild(item)
					else:
						self.addTopLevelItem(item)

	def selectedEntities(self):
		return [x.DATA for x in self.selectedItems()]


	def select_items(self, seqnames, blockSignals=True):
		self._log.debug('')
		if blockSignals:
			self.blockSignals(True)
		seqnames = map(unicode, seqnames)
		items = []
		for item in self.items:
			text = unicode(item.text()).split(' ')[0]
			item.setSelected(text in seqnames)
			if text in seqnames:
				items.append(item)
		if not seqnames or seqnames==['']:
			self.clear_selection()
		else:
			self.scrollToItem(items[0])
		self.blockSignals(False)

class SvnTab(QtGui.QWidget):
	_log = _loggers.register_logger(_LOGNAME+'.SvnTab')

	def __init__(self, parent):
		self._log.debug('')
		super(SvnTab, self).__init__(parent)
		self.main_layout = QtGui.QVBoxLayout(self)
		self.setLayout(self.main_layout)

		#self.treewidget = QtGui.QPlainTextEdit(self)

		self.text = QtGui.QTextEdit(self)
		self.text.setFont(QtGui.QFont('courier'))
		self.text.setWordWrapMode(QtGui.QTextOption.NoWrap)
		self.text.setTabStopWidth(30)

		self.main_layout.addWidget(self.text)

	def load(self, path):
		self._log.debug(path)
		try:
			try:
				import qsvn.svnlog2 as svnlog
			except:
				if r'S:\pipeline\qscripts\qscripts_current\qscripts\packages' not in sys.path:
					sys.path.append(r'S:\pipeline\qscripts\qscripts_current\qscripts\packages')
					import qsvn.svnlog2 as svnlog

			log = svnlog.SvnLog()
			log.read(path, 50)
			text = log.html()
			self.text.setHtml(text)
		except Exception as err:
			self.text.setHtml(repr(err))

class CodePanel(QtGui.QWidget):
	#def __init__(self, parent)
	def buildWidget(self):
		try:
			import ui_mainwindow
		except:
			sys.path.insert(0, qshot.ROOT_EXTERNAL+'/logview')
			import ui_mainwindow
			sys.path.pop(0)

		self.panel = ui_mainwindow.EditorPanel(self)
		layout = QtGui.QVBoxLayout(self)
		layout.addWidget(self.panel)
		self.setLayout(layout)
		self.built = True

	def showEvent(self, event):
		if getattr(self, 'built', False) is not True:
			self.buildWidget()
			self.built = True
		super(CodePanel, self).showEvent(event)

	def openFile(self, path):
		if getattr(self, 'built', False) is not True:
			self.buildWidget()
			self.built = True
		self.panel.editor.file.open(path)



def mayaInfoWidget(path=''):
	standalone = False
	if not QtGui.QApplication.instance():
		qapp = QtGui.QApplication([])
		standalone = True
	widget = FileInfoWidget(None, None)
	if path:
		widget.set_maya_info(path)
	if standalone:
		import qshot.qt.darkscheme as ds
		ds.applyScheme(widget)
		widget.resize(400,500)
		widget.show()
		sys.exit(qapp.exec_())
	return widget

if __name__=='__main__':
	mayaInfoWidget(r"N:\kutoppen\footage\q012.0\anim\q012.0_anim.ma")
