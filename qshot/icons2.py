from __future__ import print_function
import time
import os as _os
import sys as _sys

import _qshot_bootstrap
from qshot.lib.dicts import sdict as _sdict
from qshot.lib.qpath import Path # must use full path here, not `from qshot import Path`!

_ROOT = Path(_qshot_bootstrap.ICONS_DIR+'/')

if False:
	from qshot.qt import QtGui
	from typing import Union

class Icon(Path):
	__cached_pixmaps__ = {}
	__cached_icons__ = {}
	__cached_images__ = {}

	_maybe_invert = 'maybe'

	if _sys.version_info.major==3:
		__resourced = []
	else:
		__resourced = {}

	def getQPixmap(self, invert=False):
		# type: (Union[bool, str]) -> QtGui.QPixmap

		if invert==self._maybe_invert and qshot._GUI_STYLE=='light':
			invert = True

		if invert:
			key = self + '-inverted'
			if key not in self.__cached_pixmaps__:
				from qshot.qt.QtGui import QImage, QPixmap
				img = QImage(self)
				img.invertPixels() # QtGui.QImage.InvertRgb
				self.__cached_pixmaps__[key] = QPixmap.fromImage(img)
			return self.__cached_pixmaps__[key]

		if self not in self.__cached_pixmaps__:
			from qshot.qt.QtGui import QPixmap
			pixmap = QPixmap(self)
			self.__cached_pixmaps__[self] = pixmap
		return self.__cached_pixmaps__[self]

	def getQImage(self):
		# type: () -> QtGui.QImage
		if self not in self.__cached_images__:
			from qshot.qt.QtGui import QImage
			image = QImage(self)
			self.__cached_images__[self] = image
		return self.__cached_images__[self]

	def getQIcon(self, disabled=''):
		# type: (str) -> QtGui.QIcon
		if self not in self.__cached_icons__:
			from qshot.qt.QtGui import QIcon
			icon = QIcon()
			icon.addPixmap(self.getQPixmap(), QIcon.Normal, QIcon.Off)
			if disabled:
				#_qshot.RAISE_HELL('Checking if disabled icons works as supposed')
				ico =  self.__class__(disabled).getQPixmap()
				icon.addPixmap(ico, QIcon.Disabled, QIcon.Off)
			self.__cached_icons__[self] = icon
		return self.__cached_icons__[self]

	@property
	def url(self): # type: () -> str
		return 'file:///' + str(self.fslash) # py2 str!

	@property
	def QUrl(self):
		from qshot.qt.QtCore import QUrl
		return QUrl(self.url)

	@property
	def QIcon(self):
		return self.getQIcon()

	@property
	def QPixmap(self):
		return self.getQPixmap()

	def resource(self, size=None, disabled=False):
		from _init_qt import QT_VERSION
		if QT_VERSION=='PyQt4':
			return self._qt4_resource(size, disabled)
		else:
			return self.qt5_resource(size, disabled)

	def qt5_resource(self, size=None, disabled=False):
		url = self.url
		key = (url, size, disabled)
		if key not in self.__resourced:
			from qshot.qt.QtCore import QUrl, Qt
			from qshot.qt.QtGui import QTextDocument

			pixmap = self.getQPixmap()
			if size:
				pixmap = pixmap.scaled(
					size, size, Qt.IgnoreAspectRatio, Qt.SmoothTransformation
				)
			doc = QTextDocument()
			doc.addResource
			doc.addResource(
				QTextDocument.ImageResource, QUrl(url), pixmap)
			doc.deleteLater()
			self.__resourced.append((url, size, disabled))
		return url

	def _qt4_resource(self, size=None, disabled=False):
		import base64
		from tempfile import NamedTemporaryFile
		from PyQt4.QtCore import Qt

		url = self.url
		key = (url, size, disabled)
		if key not in self.__resourced:
			pixmap = self.getQPixmap()

			if size:
				pixmap = pixmap.scaled(
					size, size, Qt.IgnoreAspectRatio, Qt.SmoothTransformation
				)
				temp_file = NamedTemporaryFile(delete=False, suffix='.png')
				pixmap.save(temp_file.name, 'PNG')

				with open(self, 'rb') as f:
					image_data = f.read()
				temp_file.close()
			else:
				with open(self, 'rb') as f:
					image_data = f.read()

			encoded_image = base64.b64encode(image_data).decode('utf-8')
			text = 'data:image/png;base64,%s' % encoded_image
			self.__resourced[key] = text
		return self.__resourced[key]
##			# Convert QImage to byte array in PNG format
##			byte_array = io.BytesIO()
##			buffer =  QBuffer(byte_array)
##			buffer.open(QIODevice.WriteOnly)
##			image.save(buffer, 'PNG')  # 'PNG' can be replaced with other formats
##
##			# Encode byte array to Base64
##			encoded_image = base64.b64encode(byte_array.getvalue()).decode('utf-8')
##
##			return 'data:image/png;base64,%s' % encoded_image



_MISSING_ICONS = []

def _list_iconfiles(folderpath):
	if not _os.path.exists(folderpath):
		return []
	return [
		ic for ic in _os.listdir(folderpath)
		if _os.path.splitext(ic)[-1] in ('.png', '.gif', '.ico')
	]

class _Icons(_sdict):
	def __init__(self, path):
		for ic in _list_iconfiles(path):
			key = ic.split('.')[0]
			value = _os.path.join(path, ic)
			setattr(self, key, Icon(value))

	def __getattr__(self, k):
		if k.startswith('.'):
			k = k[1:]
		if k not in _MISSING_ICONS:
			_MISSING_ICONS.append(k)
		return Icon(ICONS + 'gui/grey_16.png')

ICONS = Icon(_ROOT)

filetypes         = _Icons(ICONS + 'fileicons/ext/')
fileicons         = _Icons(ICONS + 'fileicons/')
filetypes.folder  = ICONS + 'fileicons/folder.gif'      # type: ignore
filetypes.folders = _Icons(ICONS + 'fileicons/folders/')# type: ignore
filetypes.tree    = ICONS + 'fileicons/tree.png'        # type: ignore
folders           = _Icons(ICONS + 'fileicons/folders/')


apps    = _Icons(ICONS + 'applications/')
subversion = _Icons(ICONS + 'applications/subversion')
arrow   = _Icons(ICONS + 'icons/arrow/')
gui     = _Icons(ICONS + 'gui/')
icons   = _Icons(ICONS + 'icons/')
view    = _Icons(ICONS + 'icons/view/')
launcher= _Icons(ICONS + 'launcher/')
logos   = _Icons(ICONS + 'logos/')
actions = _Icons(ICONS + 'icons/actions/')
balls   = _Icons(ICONS + 'icons/ball/')
tasks   = _Icons(ICONS + 'icons/tasks/')
film    = _Icons(ICONS + 'icons/film/')
nuke    = _Icons(ICONS + 'nuke/')
qvisten = _Icons(ICONS + 'icons/qvisten')
stupid  = _Icons(ICONS + 'icons/stupid')
silly   = _Icons(ICONS + 'icons/silly')
projects= _Icons(ICONS + 'projects')
icons2  = _Icons(ICONS + 'icons2')
gui_checkboxes = _Icons(_qshot_bootstrap.PACKAGE_ROOT + '/qshot/gui/ui/icons_gui/checkBox')

# ------------------------------------------------------------------------------

class Shotgun(_Icons):
	def __init__(self, rootpath=ICONS + 'shotgun/'):
		for subdir in ('', 'entities', 'status', 'status'):
			path = rootpath+subdir
			for ic in _list_iconfiles(path):
				key = ic.split('.')[0].replace('icon_','')
				value = _os.path.join(path, ic)
				setattr(self, key, Icon(value))
		self.logo = ICONS + 'shotgun/shotgun_logo.png'
		self.logo = ICONS + 'shotgun/shotgun_logo.png'

	def status(self, what):
		return getattr(self, what, '')

shotgun = Shotgun()


class Qshot(_Icons):
	def __init__(self, rootpath=ICONS + 'qs'+'hot/'):
		for subdir in ('', 'entities', 'status', 'step', 'solan'):
			path = rootpath + subdir
			for ic in _list_iconfiles(path):
				key = ic.split('.')[0]
				value = _os.path.join(path, ic)
				setattr(self, key, Icon(value))
		self.logo = ICONS + 'icons/film/clapper.png'

qshot = Qshot()

class StatusIcons(_Icons):
	def __init__(self, rootpath=ICONS + 'shotgun/status'):
		for ic in _list_iconfiles(rootpath):
			key = ic.split('.')[0].replace('icon_','')
			value = _os.path.join(rootpath, ic)
			setattr(self, key, Icon(value))
		self.tcheck = qshot.techCheck
		self.tfix = qshot.techFix
		self.ign = shotgun.omt
		self.vwd = qshot.green_check12

# ------------------------------------------------------------------------------

filetype_jpg   = ICONS + 'fileicons/img_jpg_16.png'
filetype_xml   = ICONS + 'fileicons/excel_csv__postcodeaddresslist.png'

shotgun_logo  = ICONS + 'shotgun/shotgun_logo.png'
maya_logo     = ICONS + 'fileicons/maya_2011_16.png'
view_grouping = ICONS + 'icons/view/icon-attribute-grouping.png'
filetype_folder_open = ICONS + 'icons/folder_open_16.png' #!

folder_open   = ICONS + 'icons/folder_open_16.png' #!
#folder_open   = ICONS + 'icons/actions/nounproject_folder_open.png'


#film1   = ICONS + 'icons/film/dryicons.com--coquette-part-3-icons-set--film.png'
#clapper = ICONS + 'icons/film/clapper_blue.png'
firebug = ICONS + 'icons/firebug_16.png'

# only used by QTray (i think)
executable =       ICONS + 'applications/executable.png'
app_qube =         ICONS + 'applications/executable.png'
app_djv =          ICONS + 'applications/djv.png'
app_executable =   ICONS + 'applications/executable.png'
app_faststone =    ICONS + 'applications/faststone_photo_resizer.png'
app_maya =         ICONS + 'applications/maya.png'
app_nuke14 =       ICONS + 'applications/nuke14.png'
app_nuke32 =       ICONS + 'applications/nuke32.png'
app_photoshop =    ICONS + 'applications/photoshop.png'
app_qube =         ICONS + 'applications/qube.png'
app_spacesniffer = ICONS + 'applications/spacesniffer.png'
app_virtualdub =   ICONS + 'applications/virtualdub.png'
app_vlc =          ICONS + 'applications/vlc.png'
app_wingIDE =      ICONS + 'applications/wingIDE.png'


# qvisten icons
#qvisten_logo = ICONS + 'logos/qvisten-32.png'
qvistenYellow = ICONS + 'icons/qvisten/qvistenYellow.png'
qvistenGreen  = ICONS + 'icons/qvisten/qvistenGreen.png'
qvistenRed    = ICONS + 'icons/qvisten/qvistenRed.png'
qvistenIcons   =_Icons(ICONS + 'icons/qvisten')

# package logos
qshot_logo =  ICONS + 'icons/film/clapper_blue.png'
qRender =     actions.render
healthCheck = ICONS + 'icons/medicine.png'
sg_project =  ICONS + 'shotgun/entities/icon_Project.png'

qproject = {
	'QClock':       launcher.clock,
	'TaskWork':     launcher.clock,
	'User':         stupid.clown,
	'Position':     stupid.santa,
	'Role':         stupid.mime,
	'UserService':  stupid.snowman,
	'Department':   stupid.worm,
	'Software':     launcher.computer,
	'Computer':     launcher.computer,
	'Client':       qvisten.olsenbanden,
	'Project':      icons2.construction,
	'Task':         icons2.task,
	'MyTasks':      icons2.task,
	'TaskGroupDefault': logos.nfi,
	'SoftwareAssignment': launcher.computer,
}

def icon(pth):
	from qshot.qt.QtGui import QIcon, QPixmap
	icon = QIcon()
	if pth:
		icon.addPixmap(QPixmap(pth), QIcon.Normal, QIcon.Off)
	return icon


def get_qvisten_icon():
	pth = __file__.lower()
	if 'c:' in pth and 'qvisten_pipeline' not in pth:
		systray_icon = qvistenIcons.qvistenBlue
	elif 'beta' in pth:
		systray_icon = qvistenIcons.qvistenYellow
	else:
		systray_icon = qvistenIcons.qvistenGreen
	if '-dev' in pth:
		systray_icon = qvistenIcons.qvistenRed
	return systray_icon


class ProjectTypeIcons(_Icons):
	__shared_state__ = {}
	_icon_path = _ROOT + '/qshot/project/project_type' # type: Icon

	def __init__(self):
		if not self.__dict__:
			self.__dict__ = self.__shared_state__

		if self._icon_path.exists():
			for ic in Path(self._icon_path).files('*.png'):
				setattr(self, ic.stem, Icon(ic))

class ProjectTechniqueIcons(ProjectTypeIcons):
	__shared_state__ = {}
	_icon_path = _ROOT + '/qshot/project/technique'

class ProjectStatusIcons(ProjectTypeIcons):
	__shared_state__ = {}
	_icon_path = _ROOT + '/qshot/project/status'



def noteIcons():
	_iconpath = r'C:\qvisten_pipeline\qshot\qshot\entities\note\ui'
	icons = {
		'type': {
			'bug':     gui.transparent,
			'sticky':  Icon(_iconpath+'/sticky.png'),
			'comment': Icon(_iconpath+'/info.png'),
			'todo':    Icon(_iconpath+'/todo.png')
		},
		'status': {
			'unread': shotgun.rdy,
			'read':   shotgun.fin,
			'ip':     shotgun.ip,
			'rev':    shotgun.rev,
			'apr':    shotgun.apr,
			'closed': shotgun.omt
		},
		'entity_types': {
			'Asset':    shotgun.Asset,
			'Shot':     shotgun.Shot,
			'Sequence': qshot.Sequence,
			'Version':  qshot.Version
		}
	}
	return icons

def getProjectIcon(type, what):
	"""Returns project specific icons for type, status and technique"""
	if what is None:
		return
	if type=='project_type' and str(what).lower()=='test':
		return getProjectIcon('status','test')
	if type in ('type', 'project_type'):
		icons = ProjectTypeIcons()
	elif type=='status':
		icons = ProjectStatusIcons()
	elif type=='technique':
		icons = ProjectTechniqueIcons()
	else:
		raise ValueError('Unknown type: '+type)

	name = what.lower().replace(' ','_').replace('/','_')
	return icons.get(name)


"""
Note: Step/status icons are kind of a mess: there are far too many ways to get them
 - step_status_config.get_step_icon() lists ALL step types and returns qshot.Icon instances
 - info.task_rows() generates qrc resources on the fly
 - icons.getStatusIcon() returns urls for existing qrc icons
"""
class Resources(object):
	"""Lists all available qrc resources"""
	__shared_state = {}
	__warnings = []
	def __init__(self):
		if not self.__shared_state:
			self._init()
		self.__dict__ = self.__shared_state

	@classmethod
	def _init(cls):
		from qshot.qt import QtCore
		if not cls.__shared_state:
			icons = {}
			it = QtCore.QDirIterator(':', QtCore.QDirIterator.Subdirectories)
			while it.hasNext():
				if it.next():
					fileName, filePath = it.fileName(), it.filePath()
					print('{filePath}/{fileName}'.format(**locals()))
					cls.__shared_state[_os.path.splitext(fileName)[0]] = filePath

	@classmethod
	def all(cls):
		cls._init()
		return cls.__shared_state

	@classmethod
	def get(cls, name):
		cls._init()
		if name not in cls.__shared_state:
			print('Missing resource: %s' % name)
			return None
		return cls.__shared_state[name]

	@classmethod
	def refresh(cls):
		cls.__shared_state.clear()
		cls.__warnings = []
		cls._init()

	@classmethod
	def exists(cls, name):
		cls._init()
		if name not in cls.__shared_state:
			if name not in cls.__warnings:
				print("Missing qrc resource: '%s'" % name)
				cls.__warnings.append(name)
			return False
		return True

##if __name__=='__main__':
##	res = Resources.all()
##	res
# from qshot.qgrid2.delegates.delegates_scratch import _addPixmapUrlResource # keeping this for reference
def getStatusIcon(status, html=False):
	"""Return Qt resource or html compatible url path to status icon"""
	from qshot.config.tasks import STATUSES
	if status in (None,'', 'None'):
		status_icon = ''
	else:
		if html:
			status_icon = '<img src="%s">' % STATUSES.get(status).icon.url.replace('\\','/')
		else:
			Resources.exists(status)
##				from qshot.qt import QtGui
##				doc = QtGui.QTextDocument()
##				doc.addResource
##				doc.addResource(QtGui.QTextDocument.ImageResource,
##				                shotgun.Sequence_dark.QUrl,
##				                shotgun.Sequence_dark.QPixmap)
##				doc.deleteLater()

			status_icon = '<img src="%s">' % Resources.get(status)
	return status_icon

def getStepIcon(step, html=False):
	"""Return Qt resource or html compatible url path to status icon"""
	# this function was originally info.get_step_icon() and/or
	# task_summary._get_step_icon() - but it all got messed up between branches
	from qshot.config.tasks import STEPS3
	if step in (None,'', 'None'):
		step_icon = ''
	else:
		if html:
			step = STEPS3._all.get(step)
			if step:
				step_icon = '<img src="%s">' % step.icon.url.replace('\\','/')
			else:
				step_icon = ''
		else:
			step_icon = '<img src=":/step/%s">' % step
	return step_icon

"""
def get_status_icon(status, html=False):
	'''Return Qt resource or html compatible url path to status icon'''

	if status in (None,'', 'None'):
		status_icon = ''
	else:
		if html:
			status_icon = '<img src="%s">' % STATUSES.get(status).icon.url.replace('\\','/')
		else:
			status_icon = '<img src=":/status/%s">' % status
	return status_icon

def get_step_icon(step, html=False):
	'''Return Qt resource or html compatible url path to status icon'''
	if step in (None,'', 'None'):
		step_icon = ''
	else:
		if html:
			step = STEPS3['Shot'].get(step)
			if step:
				step_icon = '<img src="%s">' % step.icon.url.replace('\\','/')
			else:
				step_icon = ''
		else:
			step_icon = '<img src=":/step/%s">' % step
	return step_icon
"""

def iconFromString(text):
	"""
	Resolve a string containing a valid import path to an icon - for example
	`qicons.filetypes.mov` or `filetypes.mov`, and return the corresponding
	`Icon` object. Returns a grey default icon if no match found."""
	if '/' in text:
		return Icon(text)
	x = text.split('.')
	if x[0]=='qicons':
		x.pop(0)
	i = 0
	y = globals()[x.pop(0)]
	while x:
		y = getattr(y, x.pop(0))
		i += 1
		if i > 10:
			return Icon(ICONS + 'gui/grey_16.png')
	return y


def resolveQIcon(icon):
	# type: (Union[Icon, QtGui.QIcon, QtGui.QPixmap, QtGui.QImage, str]) -> QtGui.QIcon | None
	if not icon:
		return icon
	from qshot.qt import QtGui
	if isinstance(icon, QtGui.QIcon):
		return icon
	elif isinstance(icon, QtGui.QPixmap):
		qicon = QtGui.QIcon()
		qicon.addPixmap(icon, QtGui.QIcon.Normal, QtGui.QIcon.Off)
		return qicon
	elif isinstance(icon, QtGui.QImage):
		return QtGui.QIcon(QtGui.QPixmap(icon))
	elif isinstance(icon, str):
		return iconFromString(icon).getQIcon()
	elif isinstance(icon, Icon):
		return icon.getQIcon()
	else:
		raise TypeError('Unknown icon type: %s' % type(icon))


_ALL_ICONS = {}
_RANDOM_ICONS = []
def randomIcon():
	global _ALL_ICONS, _RANDOM_ICONS
	if not _ALL_ICONS:
		for k, v in globals().items():
			if isinstance(v, Icon):
				_ALL_ICONS[k] = v
			elif isinstance(v, _Icons):
				for k2, v2 in v.__dict__.items():
					if isinstance(v2, Icon):
						_ALL_ICONS[k2] = v2
	if not _RANDOM_ICONS:
		_RANDOM_ICONS = list(_ALL_ICONS.values())
	from random import randint
	rand = randint(0, len(_RANDOM_ICONS)-1)
	return _RANDOM_ICONS.pop(randint(0, rand))


_STUPID_ICONS = []
def _stupidIcon():
	global _STUPID_ICONS
	stupid = Icon(_ROOT + '/icons/stupid')
	if stupid.exists():
		if not _STUPID_ICONS:
			_STUPID_ICONS = [Icon(f) for f in stupid.files('*png')]
		from random import randint
		rand = randint(0, len(_STUPID_ICONS)-1)
		return _STUPID_ICONS.pop(randint(0, rand))
	return Icon('')

if __name__=='__main__':
	_stupidIcon()
