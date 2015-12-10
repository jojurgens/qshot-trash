#!/usr/bin/python
# -*- coding: utf-8-*-
from qshot import Path
from qshot.projectpaths.projectpaths import ProjectPaths
from qshot.lib.qpath.qpath import FILETYPES_IMAGE
from qshot.config import FEATURE, COMMERCIAL

try:
	from qshot.programs.maya.scene import MayaScene as _MayaScene
except Exception as err:
	class _MayaScene(object):
		GODDAMN_IMPORT_ERROR = err


class SeqPath(Path):
	TYPE = 'SeqPath'
	template = '{projectdir}/asset/{asset_type}/{code}'

	def __new__(class_, projectname, code):
		class_._projectpaths = ProjectPaths(projectname, code)
		path = class_._projectpaths.get('seqdir', seqname=code)
		return unicode.__new__(class_, unicode(path))

	def __init__(self, projectname, code):
		loc = locals().copy()
		self._projectpaths = ProjectPaths(projectname, code)
		self.projectname = projectname
		self.code = code

	@property
	def animdir(self):
		return self._projectpaths.get('animdir')

	@property
	def anim(self):
		return _MayaScene(self.animdir, '%s_anim.ma' % self.code)

	@property
	def anim(self):
		return _MayaScene(self.animdir, '%s_anim.ma' % self.code)

	@property
	def animfiles(self):
		return map(_MayaScene, self.animdir.files(['*.ma','*.mb']))

	@property
	def lightdir(self):
		return self._projectpaths.get('lightdir')

	@property
	def light(self):
		return _MayaScene(self.lightdir, '%s_light.ma' % self.code)

	@property
	def lightfiles(self):
		return map(_MayaScene, self.lightdir.files(['*.ma','*.mb']))

	def get_shotdir(self, shotname):
		return self._projectpaths.get('shotdir', shotname)


if __name__=='__main__':
	pth1 = SeqPath('knutsen', 'q001.0')
	pth = SeqPath('knutsen', 'q025.0')
	print 'SeqPath:           ', pth
	print 'SeqPath.animdir:   ', pth.animdir
	print 'SeqPath.anim:      ', pth.anim
	print 'SeqPath.animfiles: ', pth.animfiles
	print 'SeqPath.lightdir:  ', pth.lightdir
	print 'SeqPath.lightfiles:', pth.lightfiles
	pass
