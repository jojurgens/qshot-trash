import time, sys
from qshot import Path
from qshot.lib.dicts import sdict

if 'maya' in sys.executable:
	import pymel.all as p
	import maya.cmds as m
else:
	p = None
	m = None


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

	  mf = pf.MayaScene('N:/knerten_03/footage/q003.0/s015.0/anim/q003.0_s015.0_anim.ma')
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
				args = [sceneName().str]
		return Path.__new__(class_, *args)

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
		print 'References:\n',pprint.pformat(self.getReferences())
		print 'Cameras:\n',pprint.pformat(self.getCameras())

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
			return m.ls()
		return readNodes(self)

	def getReferences(self):
		'''Returns all references in scene by reading Maya Ascii as text.
		Can be run from outside Maya.'''
		return readReferences(self)

	def getRange(self):
		return readRange(self)

	def getCameras(self):
		'''Returns cameras in scene by reading Maya Ascii file as text.
		Can be run from outside Maya.'''
		return readCameras(self)

	def getFileInfo(self):
		return FileInfoRead(self)

	def getShots(self):
		return readShots(self)

	def getRequires(self):
		return readRequires(self)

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

#RuntimeError: Valid string arguments for the -loadReferenceDepth flag are 'all', 'none' and 'topOnly'.
##	def openFile(self, force=False, loadReferenceDepth='default', returnNewNodes=False, **kwargs):
##		'''Open this file in Maya.
##
##		:param str loadReferenceDepth:
##		  Used to specify which references should be loaded. Valid types are:
##
##		    * *default*: Use Maya preference setting.
##			* *all*: Load all references.
##			* *none*: Load no references.
##			* *topOnly*: Load top-level references only.
##
##		  When ``loadReference`` is *none*, only path validation is performed.
##		  This can be used to replace a reference without triggering reload.
##		:param bool force:
##		  Open the file without saving the current one first.
##		:param bool returnNewNodes:
##		  Return a list of new nodes added to the current scene.
##		:param str type:
##		  Set the type of this file.  By default this can be any one of: mayaAscii,
##		  mayaBinary, mel,  OBJ, directory, plug-in, audio, move, EPS, Adobe(R)
##		  Illustrator(R), image plug-ins may define their own types as well.
##		  Return a string array of file types that match this file.
##		'''
##		p.openFile(str(self), force=force, loadReferenceDepth=loadReferenceDepth,
##		           returnNewNodes=returnNewNodes, type=type)

##	def importFile(self, namespace=''):
##		'''Import file into scene.'''
##		pass
##
##	def createReference(self, namespace=''):
##		'''Reference file into scene.'''
##		pass


	def save(self):
		'''Ask to save file IF it needs saving and it isn't a new scene
		(ie untitled, containing only default nodes).

		If ``svn`` is True, uses ``svnSave`` for files that are version controlled.
		'''
		if m.file(q=1, amf=1):# p?
			if p.mel.exists('svnDoSave') and 'qscripts' not in p.mel.whatIs('svnDoSave').lower():
				p.mel.svnDoSave(1)
			else:
				p.mel.FileMenu_SaveItem()
		else:
			p.mel.warning('No changes to save')

def sceneName():
	scene = p.sceneName()
	if scene.endswith('/untitled'):
		# Scene hasn't been saved yet, so this class will just be an empty path.
		scene = ''
	return MayaScene(scene)


def isEmptyScene():
	'''Checks if current scene is empty - ie it only contains 4 cameras and at
	most 100 nodes.'''
	return len(m.ls(transforms=True))==4 and len(m.ls())


class FileInfoRead(sdict):
	def __init__(self, pth):
		self.__dict__['_initing'] = True
		self._file = Path(pth)
		if '.mb' in self._file:
			raise Exception, 'Cannot read Maya Binary file. Use MayaScene.references()'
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
		return self.__dict__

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
		return p.fileInfo.items()
	def keys(self):
		return p.fileInfo.keys()
	def values(self):
		return p.fileInfo.values()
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
		print 'Set shot name:', shot['name']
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

		print 'Set shot id:', shot['id']
		p.fileInfo['id'] = shot['id']
		return shot['id']


@mayaFileErrors
def readCameras(path):
	cameras = []
	i = 0
	for line in open(path):
		if line.startswith('createNode camera'):
			# createNode camera -n "s00Shape4" -p "s004";

			l = line.strip().replace('"','')[:-1].split(' ')
			cameras.append((l[-1], l[-3]))
			if i==1000:
				return cameras
	return cameras

@mayaFileErrors
def readRange(path):
	for line in open(path):
		if '-type "string" "playbackOptions -min' in line:
			#line = '	setAttr ".b" -type "string" "playbackOptions -min 222 -max 333 -ast 111 -aet 444 ";'
			plb = line.strip().split('"')[-2].split(' ')
			return sdict(min=int(plb[2]), max=int(plb[4]), ast=int(plb[6]), aet=int(plb[8]))
	return sdict(min=None, max=None, ast=None, aet=None)

@mayaFileErrors
def readReferences(path):
	refs = {}
	for line in open(path):
		if line.startswith('requires'):
			break
		line = line.replace('"','').replace(';', '')
		if line.startswith('file'):
			f = line.split()
			if '-rdi' in line:
				refs[f[4]] = {
			        'depth': f[2],
			        'namespace': f[4],
			        'referenceNode': f[-2],
			        'path': MayaScene(f[-1])
			    }

				refs[f[4]]['loaded'] = '-dr' in line
	return refs

@mayaFileErrors
def readNodes(path):
	nodes = []
	for line in open(path):
		if line.startswith('createNode'):
			l = line.strip().replace('"','')[:-1].split(' ')
			if len(l)==4:
				nodes.append((l[1], l[3], 'WORLD'))
			elif len(l)==5:
				nodes.append((l[1], l[4], None))
			elif len(l)==6:
				nodes.append((l[1], l[3], l[5]))
			elif len(l)==7:
				nodes.append((l[1], l[4], l[6]))
			else:
				pass
	return nodes

@mayaFileErrors
def readRequires(path):
	things = []
	requiresLine = False
	for line in open(path):
		if 'requires maya ' in line:
			continue
		line = line.strip()
		if line.startswith('requires'):
			requiresLine = True
		if requiresLine:
			linex = line.replace('requires ','').replace(';','')
			words = [w.strip().replace('"','')\
			         for w in linex.split('-nodeType ') if w.strip()]
			things.extend(words)
		if requiresLine and line.endswith(';'):
			requiresLine = False
	return things

_attrs_shot = (('startFrame', 'sf', 'float'),
              ('endFrame',           'ef',   'float'),
              ('sequenceStartFrame', 'ssf',  'float'),
              ('scale',              's',    'float'),
              ('preHold',            'prh',  'float'),
              ('postHold',           'psh',  'float'),
              ('sequenceEndFrame',   'se',   'float'),
              ('clip',               'clp',  'string'),
              ('clipScale',          'cs',   'float'),
              ('clipPreHold',        'cprh', 'float'),
              ('clipPostHold',       'cpsh', 'float'),
              ('clipZeroOffset',     'czo',  'float'),
              ('clipDuration',       'cdr',  'float'),
              ('clipValid',          'cv',   'bool'),
              ('favorite',           'fav',  'bool'),
              ('cameras',            'cam',  'string'),
              ('currentCamera',      'ccm',  'string'),
              ('track',              'tk',   'int'),
              ('trackState',         'ts',   'int'),
              ('shotName',           'sn',   'string'),
              ('members',            'mbr',  'string'),
              ('wResolution',        'wres', 'int'),
              ('hResolution',        'hres', 'int'))

import fnmatch

@mayaFileErrors
def readShots(path):
	shots = []
	reading_shot = False
	shots = {}
	shot = {}
	sequencer = ''
	for line in open(path):
		line = line.strip()
		if line.startswith('createNode sequencer'):
			sequencer = line.split('"')[-2]
		if line.startswith('createNode shot'):
			reading_shot = True
			name = line.split('"')[-2]
			shot = {'_shotNode': name}
		elif line.startswith('createNode'):
			reading_shot = False
			if shot:
				shots[shot['_shotNode']] = shot
			shot = None
		elif reading_shot and 'setAttr' in line:
			#assert 'setAttr' in line
			attr = line.split('setAttr ')[1].split('"')[1][1:]
			value = line.split(' ')[-1].split(';')[0].replace('"','')
			for longname, shortname, datatype in _attrs_shot:
				if attr in (longname, shortname):
					if datatype=='float':
						shot[longname] = float(value)
					elif datatype=='int':
						shot[longname] = int(value)
					elif datatype=='bool':
						shot[longname] = [False, True][value=='true']
					else:
						shot[longname] = value
					attr = None
			if attr:
				shot[attr] = value

		if line.startswith('connectAttr'):
			# camera
			if fnmatch.fnmatch(line, '*.msg"*.ccm"*'):
				camera = line.split('"')[1].split('.')[0]
				shotNode = line.split('"')[-2].split('.')[0]
				# parsing error: q004.0_anim_coastal_road.ma - q004_0_s006_0:q004_0_s006_0
				#shots.setdefault(shotNode, {})
				if shotNode in shots:
					shots[shotNode]['currentCamera'] = camera
			# imagePlane
			if fnmatch.fnmatch(line, '*.msg"*.clp"*'):
				incoming = line.split('"')[1].split('.')[0]
				shotNode = line.split('"')[-2].split('.')[0]
				#shots.setdefault(shotNode, {})
				if shotNode in shots:
					shots[shotNode]['clip'] = incoming
			# sequencer
			if fnmatch.fnmatch(line, '*.msg"*.shts"*'):
				shotNode = line.split('"')[1].split('.')[0]
				sequencer = line.split('"')[-2].split('.')[0]
				#shots.setdefault(shotNode, {})
				if shotNode in shots:
					shots[shotNode]['_sequencer'] = sequencer


	return sorted(shots.values(), key=lambda x: x['startFrame'])




def savePrompt(ignoreEmptyScene=True):#checkNeedSaving=True, checkIsEmpty=True):
	"""Save command that behaves just like standard save in Maya gui. Checks if
	scene needs saving, then asks user if he wants to save. Does Svn Save/commit
	where applicable.

	Unlike Maya, this does not ask about saving when scene is empty (meaning it
	has four cameras and less than 100 nodes)."""
	if ignoreEmptyScene and isEmptyScene():
		#print "Scene is empty."# Don't bother saving"
		return 2
	needsSave = p.mel.eval('file -q -amf')
	if not needsSave:
		#print "Scene doesn't need saving"
		return 2
	else:
		sceneName = p.sceneName() or 'untitled scene'
		ask = p.confirmDialog(t='Save Changes',
				              m='Save changes to %s?' % sceneName,
				              b=['Save','Don\'t Save', 'Cancel'],
				              defaultButton='Save',
				              cancelButton='Cancel'
				              )
		if ask=='Cancel':
			return 0
		elif ask=='Don\'t Save':
			return 2
		else:
			try:
				p.mel.svnSave()
			except:
				p.mel.FileMenu_SaveItem()

			if not p.sceneName():
				# user probably cancelled saving new file
				return 0
			return 1



def get_svn_revision(scene=None):
	try:
		scene = scene or p.sceneName()
		revision = p.mel.system("svn info \"%s\"" % scene)
		if 'Not a versioned' in revision:
			return ' - svn: none'

		if 'Revision: ' in revision:
			revision = revision.split('Revision: ')[-1].split('\r')[0]

		if all([x.isdigit() for x in revision]):
			return int(revision)
		return -1
	except:
		return -666


def openFile(path):
	"""Uses Maya's standard ``performFileAction``, so that all
	preferences are respected (reference loading, for example)"""
	# We should use savePrompt, which won't ask to save if scene is empty,
	# but we're using default Maya open functionality (performFileAction),
	# so Maya will ask no matter what
	## savePrompt()
	path = path.replace('\\','/')
	operationMode = 'Open' # "Import" "Open" Reference

	# Use default Maya open functionality (performFileAction) so that referencing
	# settings are observed. Should refactor this so that we dont't have to rely
	# on Maya's function
	saveOperationMode = p.melGlobals.get('gv_operationMode', 'string')
	p.melGlobals.set('gv_operationMode', operationMode.capitalize())
	result = p.mel.performFileAction(path, 1, '')
	p.melGlobals.set('gv_operationMode', saveOperationMode) # is this necessary?
	return result

if __name__=='__main__':
	mf = MayaScene(r"N:\knutsen\footage\q002.0\anim\q002.0_anim.ma")
	req = readRequires(mf)
	shots = readShots(mf)
	print '\n'.join(shots)
	tm = time.time()
	info = mf.all(nodes=False)
	tm = round(time.time()-tm, 4)
	import pprint
	print pprint.pformat(info)
	print "read scene in %s seconds" % tm
	s
	##mfall = mf.all(False)
	##isOpen = mf.isOpen()
	##range = mf.getRange()
	##refreneces = mf.getReferences()
	##nodes = mf.getNodes()
	##cameras = mf.getCameras()
	##fileInfo = mf.fileInfo.all()


1