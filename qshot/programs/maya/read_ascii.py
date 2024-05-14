__all__ = ['readCameras', 'readNodes', 'readRange', 'readReferences',
           'readReferences', 'readRequires']
import time, sys
from qshot import Path
from qshot import sdict


def mayaFileErrors(func):
	def wrapper(*args, **kw):
		if not args:
			raise ValueError('No path specified')
		pth = Path(args[0])
		if pth.str=='':
			raise ValueError('The currently open file has not been saved yet')
		elif not pth.isfile():
			raise OSError("The file '%s' does not exist." % pth)
		elif pth.ext == 'mb':
			raise ValueError('Cannot read Maya Binary file.') # mayaerror
		return func(*args, **kw)
	return wrapper





##@mayaFileErrors
##def readCameras(path, max_lines=1000):
##	cameras = []
##	i = 0
##	for line in open(path):
##		i += 1
##		if line.startswith('createNode camera'):
##			# createNode camera -n "s00Shape4" -p "s004";
##
##			l = line.strip().replace('"','')[:-1].split(' ')
##			cameras.append((l[-1], l[-3]))
##		if i==max_lines:
##			return cameras
##	return cameras
##
##@mayaFileErrors
##def readCameras2(path, max_lines=1000):
##	# aspect: setAttr ".cap" -type "double2" 122 456 ;
##	# focal: setAttr ".fl" 3566;
##	cameras = []
##	i = 0
##	for line in open(path):
##		i += 1
##		if line.startswith('createNode camera'):
##			# createNode camera -n "s00Shape4" -p "s004";
##
##			l = line.strip().replace('"','')[:-1].split(' ')
##			cameras.append((l[-1], l[-3]))
##		if i==max_lines:
##			return cameras
##	return cameras
##
##if __name__=='__main__':
##	readCameras2

#@mayaFileErrors
def _printError(what, linenum, line, err):
	print(
		'what error %s on line %s (%s): %s'
		% (errno, linenum, line.strip(), repr(err))
	)

def readCameras(path, max_lines=1000):
	# aspect: setAttr ".cap" -type "double2" 122 456 ;
	# focal: setAttr ".fl" 3566;
	cameras = {}
	i = 0
	got_cam = False
	for line in open(path):
		i += 1
		try:
			if line.startswith('createNode camera'):
				# createNode camera -n "s00Shape4" -p "s004";
				l = line.strip().replace('"','')[:-1].split(' ')
				got_cam = l[-1]
				cameras[got_cam] = {
					'transform': l[-1],
					'shape': l[-3],
					'focalLength': None,
					'aspectRatio': None
				}
			elif got_cam:
				line = line.split(';')[0].strip()
				if '".cap"' in line:
					try:
						w, h = map(float, line.split(' ')[-2:])
						cameras[got_cam]['aspectRatio'] = round(w / h, 2)
					except Exception as err:
						_printError('readCameras 1', i, line, err)

				elif '".fl"' in line:
					# got:   "setAttr -l on \".fl\""
					# expect: setAttr -l on ".fl" 50;
					if line.strip() != 'setAttr -l on ".fl"':
						try:
							cameras[got_cam]['focalLength'] = float(line.split(' ')[-1])
						except Exception as err:
							_printError('readCameras 1', i, line, err)
				elif line.startswith('createNode'):
					got_cam = None
		except Exception as err:
			_printError('readCameras 1', i, line, err)

		if i==max_lines:
			return cameras
	return cameras


def readRange(path):
	i = 0
	for line in open(path):
		i += 1
		if '-type "string" "playbackOptions -min' in line:
			# error in K:\lindgren\2021_kajsakavat\footage\q012.0\anim\q012.0_anim-jo-test.ma:
			# 	setAttr ".b" -type "string" "playbackOptions -min 1.0416666667 -max 125 -ast 1.0416666667 -aet 208.3333333333 ";
			try:
				plb = line.strip().split('"')[-2].split(' ')
				return sdict(
					min=float(plb[2]),
					max=float(plb[4]),
					ast=float(plb[6]),
					aet=float(plb[8])
				)
			except Exception as err:
				_printError('readRange', i, line, err)
		if i==1000:
			return {}
	return sdict(min=None, max=None, ast=None, aet=None)

#@mayaFileErrors
def readReferences(path, max_lines=1000):
	try:
		import scene # avoid circular import
	except:
		from . import scene
	refs = {}
	FILE = open(path, 'r')
	line = FILE.readline()
	if any([x in line for x in ('8.5','8.0','2009','2010','2011','2012','2013','2014')]):
		FILE.close()
		# This is an older file. ASCII entries for references changed with
		# Maya 2016 or 2015 (not sure which)
		def _readReferences_olderMayaVersions(path):
			refs = {}
			i = 0
			for line in open(path):
				if line.startswith('requires'):
					break
				line = line.replace('"','').replace(';', '')
				if line.startswith('file'):
					try:
						f = line.split()
						if '-rdi' in line:
							refs[f[4]] = {
								'depth': f[2],
								'namespace': f[4],
								'referenceNode': f[-2],
								'path': scene.MayaScene(f[-1])}
							refs[f[4]]['loaded'] = '-dr' in line
					except Exception as err:
						_printError('readReferences 1', i, line, err)
				if i > max_lines:
					break
				i += 1
			return refs
		return _readReferences_olderMayaVersions(path)

	i = 0
	while line:
		line = line.replace('\n','').replace('\r','')
		if line.startswith('requires'):
			break
		line = line.replace('"','').replace(';', '')
		if line.startswith('file'):
			f = line.split()
			if '-rdi' in line:
				try:
					refs[f[4]] = {
						'depth': f[2],
						'namespace': f[4],
						'referenceNode': f[6]}
					refs[f[4]]['loaded'] = '-dr' in line
					line = FILE.readline()
					if ';' not in line:
						line = FILE.readline()
					refs[f[4]]['path'] = scene.MayaScene(line.split('"')[-2])
				except Exception as err:
					_printError('readReferences 2', i, line, err)
		line = FILE.readline()
		if i > max_lines:
			break
		i += 1
	FILE.close()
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
def readRequires(path, max_lines=1000):
	things = []
	requiresLine = False
	i = 0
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
		if i > max_lines:
			break
		i += 1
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
def __readShots(path):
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


class __FileInfoRead(sdict):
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
		return self.__dict__

	def __setattr__(self, key, value):
		if self._initing:
			self.__dict__[key] = value
		else:
			raise Exception('fileInfo can only be modified from inside Maya')
	__setitem__ = __setattr__



if __name__=='__main__':
	testdir = Path(__file__).parent / '_testfiles'
	# just test this on some old Qvisten Maya files
	refs_85   = readReferences(testdir / 'references_maya_85.ma')
	refs_2012 = readReferences(testdir / 'references_maya_2012.ma')
	refs_2016 = readReferences(testdir / 'references_maya_2016.ma')
	[x['path'] for x in refs_85.values()] # fix path:renderLayersByName
	[x['path'] for x in refs_2012.values()]
	[x['path'] for x in refs_2016.values()]
	refs_2016

##if __name__=='__main__':
##	mf = MayaScene(r"N:\knutsen\footage\q002.0\anim\q002.0_anim.ma")
##	req = readRequires(mf)
##	shots = readShots(mf)
##	print '\n'.join(shots)
##	tm = time.time()
##	info = mf.all(nodes=False)
##	tm = round(time.time()-tm, 4)
##	import pprint
##	print pprint.pformat(info)
##	print "read scene in %s seconds" % tm
##	s
##	##mfall = mf.all(False)
##	##isOpen = mf.isOpen()
##	##range = mf.getRange()
##	##refreneces = mf.getReferences()
##	##nodes = mf.getNodes()
##	##cameras = mf.getCameras()
##	##fileInfo = mf.fileInfo.all()


1