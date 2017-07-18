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
import qshot.lib.spyder.explorer as ex
import qshot.config as CONFIG
import qshot.projectpaths
import qshot.gui.explorer_widget_scratch as scratch

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
ADRESSBAR = False


IMGFILES = '.jpg .jpeg .png .gif .tif .tiff .tga .exr .dpx'.split(' ')
TEXTFILES = ('.py .pyw .mel .txt .js .html .yaml .ini .editMA .rv'
             ' .log .nfo .xml .obj .mtl .xgen').split(' ')
MOVIES = '.mov .mp4 .m4v .mpg .mpeg .avi'.split(' ')
SHOW_MOV = True
class FileInfoWidget(QtGui.QWidget):
	def __init__(self, parent, app_id):
		super(FileInfoWidget, self).__init__(parent)
		self.main_layout = QtGui.QVBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		self.main_layout.setContentsMargins(0,0,0,0)
		self.setLayout(self.main_layout)

		self.treewidget = InfoTreeWidget(self)

		self.text = QtGui.QTextEdit(self)
		self.text.setFont(QtGui.QFont('courier'))
		self.text.setWordWrapMode(QtGui.QTextOption.NoWrap)
		self.text.setTabStopWidth(30)

		tm = time.time()
		import qshot.qt.imageviewer as imageviewer
		images = [(r"C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/"
		           "packages/qshot/qshot_2_1/qshot/lib/Ida_Lupino_03.jpg")]

		if not QtGui.qt5:
			self.image = imageviewer.MainWindow(self, images, app_id=app_id)
			self.image.setContentsMargins(0,0,0,0)
			self.image.toolbar.hide()
			self.image.layout().setContentsMargins(0,0,0,0)
			#self.image.setFixedSize(320, 240)

			self.setMaximumWidth(700)
		else:
			self.image = QtGui.QWidget(self)
		self.main_layout.addWidget(self.image)
		self.movie = None#VideoPlayer(self, '')
		self.main_layout.addWidget(self.text)
		self.main_layout.addWidget(self.treewidget)

		self.showWidget('nada')
		#print 'IMAGEVIEWER', round(time.time()-tm, 3)


	def showWidget(self, which):
		self.text.setVisible(which=='text')
		if self.movie:
			self.movie.setVisible(which=='movie')
		self.image.setVisible(which=='image')
		self.treewidget.setVisible(which=='treewidget')

	def load(self, path):
		if os.path.isdir(path):
			return True

		if path.endswith('take.xml'):
			import qshot.programs.dragon.xml_read as xml_read
			data = xml_read.read(path)
			import pprint
			text = pprint.pformat(data)
			self.text.setText(text)
			self.showWidget('text')

		elif any([path.lower().endswith(x) for x in TEXTFILES]):
			self.text.setText(Path(path).read())
			self.showWidget('text')

		elif any ([path.lower().endswith(x) for x in IMGFILES]):
			self.showWidget('image')
			self.image._imageViewer.pixmap = QtGui.QPixmap(path)

		elif path.endswith('.ma'):
			self.set_maya_info(path)
			self.showWidget('treewidget')

		elif path.endswith('.nk') or path.endswith('.nk~'):
			self.showWidget('treewidget')
			self.set_nuke_info(path)

		elif any ([path.lower().endswith(x) for x in MOVIES]):
			#self.showWidget('movie')
			self.set_movie_info(path)

		elif path.split('/')[-2] == 'output_render':
			files = Path(path).files('*beauty*', fast=True, guess=True)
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
				self.showWidget('image')
				self.image._imageViewer.pixmap = QtGui.QPixmap(previewframe)
			else:
				self.showWidget('nada')
				return False

		elif path.split('/')[-2] == 'output_comp':
			files = Path(path).files(fast=True, guess=True)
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
				self.showWidget('image')
				self.image._imageViewer.pixmap = QtGui.QPixmap(previewframe)
			else:
				self.showWidget('nada')
				return False

		else:
			# cheap solan hack
			pth = Path(path)
			if '/takes/' in path:
				if Path(pth, 'take.xml').exists():
					return self.load(pth/'take.xml')
				elif Path(pth.parent, 'take.xml').exists():
					return self.load(pth.parent/'take.xml')
			self.showWidget('nada')
			return False

		return True


	def set_maya_info(self, path):
		import qshot.programs.maya.scene as scene
		mscene = scene.MayaScene(path)
		tm = time.time()
		cameras = mscene.getCameras()
		cameras2 = qshot.sdict()
		for name, data in cameras:
			camstr = []
			# Oh man, can data be both string or dict?
			# Let's try one thing and wait for it to fail if the other happens
			if isinstance(data, basestring):
				cameras2[name] = data
			else:	
				raise TypeError('camera data')
			#for k in sorted(data.keys()):
			#	camstr.append('%s: %s' % (k, data[k]))
			#cameras2[name] = ' - '.join(camstr)
		#shots = mscene.readShots()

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
		from qshot.programs.nuke import nukefile
		nf = nukefile.NukeFile(path)
		writenodes = nf.get_writenodes()
		readnodes = nf.get_readnodes()
		root = nf.get_root()
		plugins = nf.get_plugins()

		self.treewidget.fill_nuke(root, readnodes, writenodes, plugins)

		self.treewidget.show()
		self.text.hide()

	def set_movie_info(self, path):

		self.text.hide()
		self.image.hide()
		self.treewidget.hide()

		if path.lower().endswith('.mov') and not SHOW_MOV:
			from qshot.lib.video import MediaInfo
			info = MediaInfo(path)
			self.treewidget.clear()
			self.treewidget.fill([(None,info)])
			self.treewidget.show()
		else:
			if not self.movie:
				from qshot.qt.phonon_player import VideoPlayer
				#self.movie.deleteLater()
				self.movie = VideoPlayer(self, '')
				self.main_layout.insertWidget(0, self.movie)
			self.movie.show()
			self.movie.setMovie(path)
			self.movie.player.play()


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


ROTFYLLING = 0
from qshot.lib.dicts import sdict
class InfoTreeWidget(QtGui.QTreeWidget):
	def __init__(self, *args, **kwargs):
		super(InfoTreeWidget, self).__init__(*args, **kwargs)
		#self.header().setHidden(True)
		self.setSelectionMode(QtGui.QTreeWidget.SingleSelection)
		self.header().setHorizontalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
		#self.header().setResizeMode(0, QHeaderView.ResizeToContents)
		self.header().setStretchLastSection(True)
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
	def __init__(self, parent):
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
	mayaInfoWidget('N:/knutsen/footage/q002.0/anim/q002.0_anim.ma')