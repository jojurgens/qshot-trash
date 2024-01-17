# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import
from qshot.qsix import basestring, unicode, map2

__all__ = ['mayaFileErrors', 'MayaScene', 'sceneName', 'isEmptyScene', 'FileInfo',
           'FileInfoRead', 'savePrompt', 'openFile']



if __name__=='__main__':
	import time
	from qshot.programs.maya.scene import MayaScene
	mf = MayaScene(r"N:\kardemommeby\FeaTurE\footage\q004.0\anim\q004.0_anim.ma")
	requires = mf.getRequires()

	##shots = mf.getShots()
	##print '\n'.join(shots)

	tm = time.time()
	info = mf.all(nodes=False)
	tm = round(time.time()-tm, 4)
	import pprint
	print(pprint.pformat(info))
	print("read scene in %s seconds" % tm)

	mfall = mf.all(False)
	isOpen = mf.isOpen()
	##range = mf.getRange()
	##refreneces = mf.getReferences()
	##nodes = mf.getNodes()
	##cameras = mf.getCameras()
	##fileInfo = mf.fileInfo.all()
	sys.exit(0)


import time, sys
import logging

import qshot
from qshot import Path, sdict
from qshot.programs.maya import read_ascii

if qshot.core._IS_MAYA:
	import pymel.all as p
	import maya.cmds as mc

LOG = logging.getLogger(__name__)

def mayaFileErrors(func):
	def wrapper(*args, **kw):
		if not args:
			raise ValueError('No path specified')
		pth = Path(args[0])
		if pth.str=='':
			raise ValueError('The currently open file has not been saved yet')
		elif not pth.isfile():
			raise OSError("The file '%s' does not exist.")
		elif pth.ext == 'mb':
			raise ValueError('Cannot read Maya Binary file.') # mayaerror
		return func(*args, **kw)
	return wrapper


class _ProjectFile(Path):
	ftype = 'file'

	def __new__(class_, *args, **kwargs):
##		pathString = '/'.join(args)
##		return unicode.__new__(self, pathString)
		return Path.__new__(class_, *args)

	'''
	def __new__(self, *args, **kwargs):#
		#self.parent = parent
		#parent = args[0]
		root = _unicode(args[0])
		#if _len(args)>1:
		name = args[1]
		step = kwargs.get('step', '')
		ext = kwargs.get('ext', 'ma')


		#self._step = kwargs.get('step')
		#filePath = self.rootPath + (self.step and '/dev' or '')
		#step = self.step and '_'+self.step or ''
		#fileName = kwargs['parent'].entity_code + step + '.' + self.ext
		return ProjectPath.__new__(self, filePath, fileName, **kwargs)
	'''

	def __init__(self, *args, **kwargs):
		# todo: why error when using keyword args - parent=None, step='', masterFile=False,
		self._parent, self._entity = None, None
		if 'parent' in kwargs:
			self._parent = kwargs.pop('parent')
			self._entity = self._parent._entity

		self._step = kwargs.get('step') and kwargs.pop('step') or None
		self._status = kwargs.get('status') and kwargs.pop('step') or None

		self.__dict__.update(kwargs)
		pass


##	def __deepcopy__(self, memo):
##		'''Override deepcopy so path object always remain the same.
##
##		TODO: Do we actually want path objects to ALWAYS be the same object?
##		'''
##		return self

##	@property
##	def svn(self):
##		'''Property. Does lazy import of |SVN| module.'''
##		# Todo: Move this somehwere?
##		# Todo MetaClass thingy?
##		try:
##			return self._svn # hackety hop
##		except:
##
##			# pysvn is expensive, so only import when we actually need it
##			# todo: Should we import in subthread on import of this module? So many things to figure out, oh my.
##			from qsvn import Client
##			self.__class__._svn = Client()
##			return self._svn
##
##	def isSvn(self):
##		return self.svn.isSvn(self)
##
##	@property
##	def status(self):
##		#return self._entity.tasks.status
##		tasks = self._entity.tasks()
##		for t in tasks:
##			if t.data.status_list and t.data.status_list.lower()==self.step:
##				return t.status_list
##		return ''




class MayaScene(Path):
	'''Represents a Maya scene file. ::

	  mf = pf.MayaScene('N:/knerten_03/FooTagE/q003.0/s015.0/anim/q003.0_s015.0_anim.ma')
	  mf.all(False)
	  mf.isOpen()
	  mf.getRange()
	  mf.getReferences()
	  mf.getNodes()
	  mf.getCameras()
	  mf.fileInfo.all()
	'''
	#__instances__ = {}

	def __new__(class_, *args, **kwargs):
		if not args:
			# use currently open file if no path given
			if 'maya' in sys.executable:
				args = [sceneName()]
		args = map2(unicode, args)
		return Path.__new__(class_, *args)

	def __init__(self, *args, **kwargs):
		# todo: why error when using keyword args - parent=None, step='', masterFile=False,
		self._parent, self._entity = None, None
		if 'parent' in kwargs:
			self._parent = kwargs.pop('parent')
			self._entity = self._parent._entity

		self._step = kwargs.get('step') and kwargs.pop('step') or None
		self._status = kwargs.get('status') and kwargs.pop('step') or None

		super(MayaScene, self).__init__(*args, **kwargs)

	def sceneName(self):
		return sceneName()

	def isOpen(self):
		if 'maya' not in sys.executable:
			return False
		return self == sceneName()

	def all(self, nodes=True):
		return {
		    'isOpen': self.isOpen(),
		    'range': self.getRange(),
		    'references': self.getReferences(),
		    'nodes': nodes and self.getNodes() or 'n/a',
		    'cameras': self.getCameras(),
		    'fileInfo': self.fileInfo.all()
		}

	@property
	def fileInfo(self):
		# Instance the full FileInfo class if running inside Maya
		if not hasattr(self, '_fileInfo'):
			if 'maya' in sys.executable and self.isOpen():
				self._fileInfo = FileInfo()
			else:
				self._fileInfo = FileInfoRead(self.str)
		return self._fileInfo

	def prnt(self):
		import pprint
		print('References:\n', pprint.pformat(self.getReferences()))
		print('Cameras:\n', pprint.pformat(self.getCameras()))

	@mayaFileErrors
	def fileTest(self):
		return True

	def _isRead(self, x):
		if isinstance(x, int):
			return x > 0
		else:
			return x

	def getNodes(self, read=None):
		'''Returns all nodes in scene.

		If this is called on current scene inside Maya, returns list of nodes that
		exist in scene. If ``read`` is True, file isn't open in Maya or this is
		called from standalone Python, reads Maya ascii file to extract list of nodes.

		Return is list of tuples containing (type, name, parent).

		This method will take some time with big files (for example,
		5 seconds for a 100 mb file)!'''
		if self.isOpen() and not self._isRead(read): # hmmmm
			return mc.ls()
		return read_ascii.readNodes(self)

	def getReferences(self):
		'''Returns all references in scene by reading Maya Ascii as text.
		Can be run from outside Maya.'''
		return read_ascii.readReferences(self)

	def getRange(self):
		return read_ascii.readRange(self)

	def getCameras(self):
		"""
		Gets cameras in scene, as list of tuples with transform and shape node.
		This is done by by reading the Maya Ascii file as text. Can be run from outside Maya.
		"""
		return read_ascii.readCameras(self)

	def getFileInfo(self):
		return FileInfoRead(self)

	def __getShots(self):
		return read_ascii.readShots(self)

	def getRequires(self):
		return read_ascii.readRequires(self)

##	def getCameras(self):
##		'''Returns cameras in scene by reading Maya Ascii file as text.
##		Can be run from outside Maya.'''
##		cameras = []
##		i = 0
##		found_camera = False
##		camera, shape = '', ''
##		renderable = True
##		for line in open(self):
##			if line.startswith('createNode') and not line.startswith('createNode camera'):
##				if found_camera:
##					cameras.append((camera, shape, renderable))
##				found_camera = False
##				#renderable = False
##			elif line.startswith('createNode camera'):
##				found_camera = True
##				# createNode camera -n "s00Shape4" -p "s004";
##
##				l = line.strip().replace('"','')[:-1].split(' ')
##				camera, shape = l[-1], l[-3]
##				renderable = True
##
##				if i==1000:
##					return cameras
##			elif found_camera:
##				prinxt renderable, camera, line.strip()
##				if 'setAttr ".rnd" no;' in line:
##					renderable = False
##		return cameras
##
##	def getRenderCam(self):
##		cameras = self.getCameras()
##		return [(c[0], c[1]) for c in cameras if c[2]]

##	def _getImagePlanes(self):
##		pass
##
##
##	def _getTextures(self):
##		pass

	@property
	def parent(self):
		return super(MayaScene, self).parent

	def startFile(self):
		'''Launches Maya and loads file.'''
		if not self.exists():
			raise OSError(self.str+' does not exist')
		if self.isdir():
			super(MayaScene, self).startFile()

	def save(self):
		'''Ask to save file IF it needs saving and it isn't a new scene
		(ie untitled, containing only default nodes).

		If ``svn`` is True, uses ``svnSave`` for files that are version controlled.
		'''
		if mc.file(q=1, amf=1):# p?
			if p.mel.exists('svnDoSave') and 'qscripts' not in p.mel.whatIs('svnDoSave').lower():
				p.mel.svnDoSave(1)
			else:
				p.mel.FileMenu_SaveItem()
		else:
			p.mel.warning('No changes to save')

def sceneName():
	scene = mc.file(q=1, amf=1)
	if scene.endswith('/untitled'):
		# Scene hasn't been saved yet, so this class will just be an empty path.
		scene = ''
	return MayaScene(scene)

class FileInfoRead(sdict):
	def __init__(self, pth):
		self.__dict__['_initing'] = True
		self._file = Path(pth)
		if '.mb' in self._file:
			raise Exception('Cannot read Maya Binary file. Use MayaScene.references()')
		refs = {}
		for line in open(self._file):
			if line.startswith('fileInfo'):
				splat = line.split('"')
				k, v = splat[1], splat[3]
				self.__dict__[k] = v
			if line.startswith('createNode'):
				break
		self._initing = False

	def all(self):
		return dict((k,v) for k,v in self.__dict__.items()
		            if k not in ('_file','_initing'))

	def __setattr__(self, key, value):
		if self._initing:
			self.__dict__[key] = value
		else:
			raise Exception('fileInfo can only be modified from inside Maya')
	__setitem__ = __setattr__


class FileInfo(object):
	"""DEPRECATED! Just use default PyMel functionality.
	Front end to Pymel's FileInfo class."""
	def __getattr__(self, key):
		if key=='project_name': return self.project_name
		if key=='project_id': return self.project_id
		if key=='name': return self.name
		if key=='id': return self.id
		try:
			return self.get(key)
		except:
			return ''
	__getitem__ = __getattr__

	def __setattr__(self, key, value):
		#if self.str != sceneName().str:
		#	raise Exception('fileInfo can only be set on the file that is currently open in Maya')
		p.fileInfo[key] = value
	__setitem__ = __setattr__

	def all(self):
		shat = {}
		for k in self.keys():
			shat[k] = self[k]
		return shat

	def get(self, key, default=None):
		return p.fileInfo.get(key, default)
	def has_key(self, key):
		return p.fileInfo.hasKey(key)
	def items(self):
		return list(p.fileInfo.items())
	def keys(self):
		return list(p.fileInfo.keys())
	def values(self):
		return list(p.fileInfo.values())
	def pop(self, *args):
		return p.fileInfo.pop(*args)

	def isShot(self, name):
		return name.startswith('q') and '_s' in name and len(name.split('.'))==3

	@property
	def name(self):
		if p.fileInfo.get('name'):
			return p.fileInfo.get('name')
		name = Path(p.sceneName()).stem.split('_')
		if len(name)<3:
			return ''
		name = '%s_%s' % (name[0], name[1])
		if not self.isShot(name):
			return ''
		p.fileInfo['name'] = name
		print('Set shot name:', shot['name'])
		return name

	@property
	def id(self):
		if p.fileInfo.get('id'):
			return int(p.fileInfo.get('id'))
		name = self.name
		project = {'type': 'Project', 'id': self.project_id}
		from qbrain import Shotgun
		#prinxt [['code', 'is', self.name],
		#       ['project', 'is', project]]
		shot = Shotgun().find_one('Shot', [['code', 'is', self.name],
		                                   ['project', 'is', project]])

		print('Set shot id:', shot['id'])
		p.fileInfo['id'] = shot['id']
		return shot['id']


##def openFile(path):
##	msg = "qload.openFile('%s')" % path
##	print(msg); LOG.info(msg)
##	if savePrompt()==0:
##		return False
##
##	# Maybe this fixes that Martina bug...
##
##	msg = 'qload.openFile - create empty scene'
##	print(msg); LOG.debug(msg)
##
##	p.mel.eval('file -f -new')
##
##	msg = 'qload.openFile - execute file open'
##	print(msg); LOG.debug(msg)
##
##	# Frode: er vell bare om attributter skal v�re short name eller long name i fila som lagers,
##	# 0 er short, 1 er long.  p er vell antall desimaler i tall, default er vell 17. kan ikke se en option for f
##	command = ('file -f -options "v=0;p=17;f=0"  -ignoreVersion  -typ "{ma_mb}" -o "{path}"'
##			   .format(path=path, ma_mb='.mayaBinary' if path.endswith('.mb') else 'mayaAscii'))
##	print(command); LOG.info(command)
##	p.mel.eval(command)
##
##	msg = 'qload.openFile - done'
##	print(msg); LOG.debug(msg)
##	return True



def savePrompt(ignoreEmptyScene=True):#checkNeedSaving=True, checkIsEmpty=True):
	"""
	Save command that behaves just like standard save in Maya gui. Checks if
	scene needs saving, then asks user if they want to save.

	Unlike Maya, this does not ask about saving when scene is empty (meaning it
	has four cameras and less than 100 nodes).
	"""
	if ignoreEmptyScene and isEmptyScene():
		LOG.debug("Scene is empty.")
		return 2

	needsSave = p.mel.eval('file -q -modified')
	if not needsSave:
		LOG.debug("Scene doesn't need saving")
		return 2
	else:
		LOG.debug("Scene needs saving")
		sceneName = p.sceneName() or 'untitled scene'
		ask = p.confirmDialog(t='Save Changes',
				              m='Save changes to %s?' % sceneName,
				              b=['Save','Don\'t Save', 'Cancel'],
				              defaultButton='Save',
				              cancelButton='Cancel'
				              )
		if ask=='Cancel':
			LOG.debug('qload.savePrompt: Cancel')
			print('qload.savePrompt: Cancel')
			return 0
		elif ask=='Don\'t Save':
			LOG.debug('qload.savePrompt: Don\'t Save')
			print('qload.savePrompt: Don\'t Save')
			return 2
		else:
			LOG.debug('qload.savePrompt: Do Save')
			print('qload.savePrompt: Do Save')
			p.mel.FileMenu_SaveItem()

			if not p.sceneName():
				# user probably cancelled saving new file
				return 0
			return 1


def isEmptyScene():
	'''Checks if current scene is empty - ie it only contains 4 cameras and at
	most 100 nodes.'''
	return len(mc.ls(transforms=True))==4 and len(mc.ls())