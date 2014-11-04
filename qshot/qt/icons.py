from qshot.icons2 import *
from qshot.icons2 import _Icons
##import os
##try:
##	from qshot.qt.QtGui import QIcon, QPixmap, QImage
##except:
##	pass
##from qshot.lib.dicts import sdict
##from qshot.lib.qpath import Path
##
##import time
##tm = time.time()
##
##class Icon(Path):
##	__cached_pixmaps__ = {}
##	__cached_icons__ = {}
##	__cached_images__ = {}
##
##	def getQIcon(self):
##		icon = QIcon()
##		icon.addPixmap(QPixmap(self), QIcon.Normal, QIcon.Off)
##		icon.path = self
##		return icon
##
##	def getQPixmap(self):
##		if self not in self.__cached_pixmaps__:
##			pixmap = QPixmap(self)
##			pixmap.path = self
##			self.__cached_pixmaps__[self] = pixmap
##		return self.__cached_pixmaps__[self]
##
##	def getQImage(self):
##		if self not in self.__cached_images__:
##			image = QImage(self)
##			image.path = self
##			self.__cached_images__[self] = image
##		return self.__cached_images__[self]
##
##	def getQIcon(self, disabled=None):
##		if self not in self.__cached_icons__:
##			icon = QIcon()
##			icon.addPixmap(self.getQPixmap(), QIcon.Normal, QIcon.Off)
##			if disabled:
##				ico =  self.__class__(disabled).getQPixmap()
##				icon.addPixmap(ico, QIcon.Disabled, QIcon.Off)
##			self.__cached_icons__[self] = icon
##		return self.__cached_icons__[self]
##
##	@property
##	def url(self):
##		return 'file:///'+self.str
##
##	@property
##	def QUrl(self):
##		from qshot.qt.QtCore import QUrl
##		return QUrl(self.url)
##
##
##	@property
##	def QIcon(self):
##		return self.getQIcon()
##
##	@property
##	def QPixmap(self):
##		return self.getQPixmap()
##
##
##class _Icons(sdict):
##	def __init__(self, path):
##		for ic in [ic for ic in os.listdir(path) if ic.endswith('.png') or ic.endswith('.gif') or ic.endswith('.ico')]:
##			key = ic.split('.')[0]
##			value = os.path.join(path, ic)
##			setattr(self, key, Icon(value))
##
##	def __getattr__(self, k):
##		if k.startswith('.'):
##			k = k[1:]
##		return self.__dict__.get(k, '')
##
##
##
##HERE = os.path.dirname(__file__).replace('\\', '/')
##ROOT = HERE.split('/packages/')[0].lower()
##
##### STARTUP PATHS
####if 'qvisten_pipeline' in ROOT:
####	if os.path.exists('C:/Users/joju/OneDrive/pipeline/qscripts/qscripts_jj2/qscripts'):
####		ROOT = 'C:/Users/joju/OneDrive/pipeline/qscripts/qscripts_jj2/qscripts'
####	else:
####		ROOT = 'S:/pipeline/qscripts/qscripts_current/qscripts'
###ICONS = Icon(ROOT + '/packages/gui/resources/')
##ICONS = Icon('S:/pipeline/qscripts/qscripts_current/qscripts/packages/gui/resources/')
##del(HERE)
##
##if Path('C:/qvisten_pipeline/qicons').exists():
##	ICONS = Icon(r'C:/qvisten_pipeline/qicons/')
##
##
##
##
##filetypes         = _Icons(ICONS + 'fileicons/ext/')
##filetypes.folder  = ICONS + 'fileicons/folder.gif'
##filetypes.folders = _Icons(ICONS + 'fileicons/folders/')
##filetypes.tree    = ICONS + 'fileicons/tree.png'
##
##apps    = _Icons(ICONS + 'applications/')
##subversion = _Icons(ICONS + 'applications/subversion')
##arrow   = _Icons(ICONS + 'icons/arrow/')
##gui     = _Icons(ICONS + 'gui/')
##icons   = _Icons(ICONS + 'icons/')
##view    = _Icons(ICONS + 'icons/view/')
##logos   = _Icons(ICONS + 'logos/')
##actions = _Icons(ICONS + 'icons/actions/')
##balls   = _Icons(ICONS + 'icons/ball/')
##tasks   = _Icons(ICONS + 'icons/tasks/')
##film    = _Icons(ICONS + 'icons/film/')
##nuke    = _Icons(ICONS + 'nuke/')
##maya    = _Icons(ICONS + 'maya/')
##qvisten = _Icons(ICONS + 'icons/qvisten')
##
##
### ------------------------------------------------------------------------------
##
##class Shotgun(_Icons):
##	def __init__(self, rootpath=ICONS + 'shotgun/'):
##		for subdir in ('entities', 'status'):
##			path = rootpath+subdir
##			for ic in [ic for ic in os.listdir(path) if ic.endswith('.png')]:
##				key = ic.split('.')[0].replace('icon_','')
##				value = os.path.join(path, ic)
##				setattr(self, key, Icon(value))
##		self.logo = ICONS + 'shotgun/shotgun_logo.png'
##		self.logo = ICONS + 'shotgun/shotgun_logo.png'
##
##	def status(self, what):
##		return getattr(self, what, '')
##
##shotgun = Shotgun()
##shotgun.Sequence_dark = ICONS + 'shotgun/entities_dark/icon_Sequence.png'
##
##
##class Qshot(_Icons):
##	def __init__(self, rootpath=ICONS + 'qshot/'):
##		for subdir in ('entities', 'status', 'step', 'solan'):
##			path = rootpath+subdir
##			for ic in [ic for ic in os.listdir(path) if ic.endswith('.png')]:
##				key = ic.split('.')[0]
##				value = os.path.join(path, ic)
##				setattr(self, key, Icon(value))
##		self.logo = ICONS + 'icons/film/clapper.png'
##
##qshot = Qshot()
##
### this needs to be deprecated SO BAD
##class StatusIcons(_Icons):
##	def __init__(self, rootpath=ICONS + 'shotgun/status'):
##		for ic in [ic for ic in os.listdir(rootpath) if ic.endswith('.png')]:
##			key = ic.split('.')[0].replace('icon_','')
##			value = os.path.join(rootpath, ic)
##			setattr(self, key, Icon(value))
##		self.tcheck = qshot.techCheck
##		self.tfix = qshot.techFix
##		self.ign = shotgun.omt
##		self.vwd = qshot.green_check12
##		self.view = qshot.green_check12
##
### ------------------------------------------------------------------------------
##
##
##
##balls = sdict()
##for _color in ('blue', 'green', 'grey', 'greyDark', 'red', 'yellow'):
##	balls[_color] = ICONS + 'icons/ball/%s.png' % _color
##del(_color)
##
##filetype_jpg   = ICONS + 'fileicons/img_jpg_16.png'
##filetype_xml   = ICONS + 'fileicons/excel_csv__postcodeaddresslist.png'
##
##shotgun_logo  = ICONS + 'shotgun/shotgun_logo.png'
##maya_logo     = ICONS + 'fileicons/maya_2011_16.png'
##view_grouping = ICONS + 'icons/view/icon-attribute-grouping.png'
##filetype_folder_open = ICONS + 'icons/folder_open_16.png' #!
##folder_open   = filetype_folder_open
##executable    = ICONS + 'applications/executable.png'
##
##film1   = ICONS + 'icons/film/dryicons.com--coquette-part-3-icons-set--film.png'
##clapper = ICONS + 'icons/film/clapper.png'
##firebug = ICONS + 'icons/firebug_16.png'
##
##app_qube =         ICONS + 'applications/executable.png'
##app_djv =          ICONS + 'applications/djv.png'
##app_executable =   ICONS + 'applications/executable.png'
##app_faststone =    ICONS + 'applications/faststone_photo_resizer.png'
##app_maya =         ICONS + 'applications/maya.png'
##app_nuke14 =       ICONS + 'applications/nuke14.png'
##app_nuke32 =       ICONS + 'applications/nuke32.png'
##app_photoshop =    ICONS + 'applications/photoshop.png'
##app_qube =         ICONS + 'applications/qube.png'
##app_spacesniffer = ICONS + 'applications/spacesniffer.png'
##app_virtualdub =   ICONS + 'applications/virtualdub.png'
##app_vlc =          ICONS + 'applications/vlc.png'
##app_wingIDE =      ICONS + 'applications/wingIDE.png'
##
##
### qvisten icons
##qvisten_logo = ICONS + 'logos/qvisten-32.png'
##qvistenYellow = ICONS + 'icons/qvisten/qvistenYellow.png'
##qvistenGreen  = ICONS + 'icons/qvisten/qvistenGreen.png'
##qvistenRed    = ICONS + 'icons/qvisten/qvistenRed.png'
##qvistenIcons   =_Icons(ICONS + 'icons/qvisten')
##
### package logos
##qshot_logo =  clapper
##qRender =     actions.render
##qrender =     actions.render
##healthCheck = ICONS + 'icons/medicine.png'
##sg_project =  ICONS + 'shotgun/entities/icon_Project.png'
##
##
##
##def icon(pth):
##	from qshot.qt.QtGui import QIcon, QPixmap
##	icon = QIcon()
##	if pth:
##		icon.addPixmap(QPixmap(pth), QIcon.Normal, QIcon.Off)
##	return icon
##
##
##def get_qvisten_icon():
##	pth = __file__.lower()
##	if 'c:' in pth and 'qvisten_pipeline' not in pth:
##		systray_icon = qvistenIcons.qvistenBlue
##	elif 'beta' in pth:
##		systray_icon = qvistenIcons.qvistenYellow
##	else:
##		systray_icon = qvistenIcons.qvistenGreen
##	if 'jj' in pth or '_dev' in pth:
##		systray_icon = qvistenIcons.qvistenRed
##	return systray_icon
##
##
###prinxt 'INIT QICONS: %s' % round(time.time()-tm, 3)