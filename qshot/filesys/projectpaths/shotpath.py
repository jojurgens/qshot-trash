from __future__ import print_function
from qshot.qsix import basestring, unicode, long, map2

import os
from qshot import Path, odict, RAISE_HELL
import qshot.config.tasks as cnft
from qshot.programs.maya.scene import MayaScene
from qshot.filesys import constants as ppk
from qshot.filesys.path_template import PathTemplate
from qshot.qsix import map2

PADDING = 5
BLAST_TO_OUTPUT = os.getenv('BLAST_TO_OUTPUT', False)

def _deathmurderkill(msg):
	if not os.getenv('RUNNING_UNITTEST'):
		RAISE_HELL(msg)

class SeqPath(Path):
	"""DEPRECATED. STAY THE FUCK AWAY"""
	def __new__(class_, projectname, code):
		pth = PathTemplate(projectname, code)._ppget(ppk.SEQDIR, seqname=code)
		return unicode.__new__(class_, unicode(pth))

	def __init__(self, projectname, code):
		self.projectpaths = PathTemplate(projectname, code)
		self.projectname = projectname
		self.code = code

	def _files(self, path_class, parentdir, filetypes):
		if not parentdir.exists():
			return []
		if isinstance(filetypes, basestring):
			filetypes = [filetypes]
		return map2(path_class, parentdir.files(filetypes))

	# All the methods below take kw, even though they're not used
	# anywhere yet. But I'm pretty sure there's a lot of scenarios where
	# we'll need them, so let's just go for it

	def animdir(self, **kw):
		"""The animdir and lightdir may exist on the sequence or shot level - sometime both"""
		_deathmurderkill('SeqPath')
		return self.projectpaths._ppget(ppk.ANIMDIR)

	def anim(self, **kw):
		"""Return default path to anim file"""
		_deathmurderkill('SeqPath')
		parentdir = self.animdir(**kw)
		return MayaScene(parentdir, '%s_anim.ma' % self.code)

	def animfiles(self, **kw):
		parentdir = self.animdir(**kw)
		_deathmurderkill('SeqPath')
		if not parentdir.exists():
			return []
		return map2(MayaScene, parentdir.files(['*.ma','*.mb']))

	def lightdir(self, **kw):
		_deathmurderkill('SeqPath')
		return self.projectpaths._ppget(ppk.LIGHTDIR)

	def light(self, **kw):
		"""Return default path to light file"""
		_deathmurderkill('SeqPath')
		parentdir = self.lightdir(**kw)
		return MayaScene(parentdir, '%s_light.ma' % self.code)

	def lightfiles(self, **kw):
		_deathmurderkill('SeqPath')
		parentdir = self.lightdir(**kw)
		return self._files(MayaScene, parentdir, ['*.ma','*.mb'])

	def shotdir(self, shotname):
		return ShotPath(self.projectname, self.code, shotname)


class ShotPath(Path):
	"""DEPRECATED. STAY THE FUCK AWAY"""
	# This *mainly* uses the ProjectPaths class, and *mainly* has the same
	# interface, but it's old and crappy in lots of places, so it will be
	# gradually phased out. This class will eventually cover all shot path
	# needs
	def __new__(class_, projectname, seqname, code='', relative=False, unc=False):
		_deathmurderkill('ShotPath')
		if not code:
			code = seqname
			seqname = seqname.split('_')[0]

		projectpaths = PathTemplate(projectname, seqname, code)
		path = projectpaths._ppget(ppk.SHOTDIR, seqname, code)
		backslash = False

		if relative:
			path = path.split(projectname+'/', 1)[1]
			#return unicode.__new__(class_, unicode(path)[1:])
		elif unc:
			# hack, deal with it later
			path = unicode(path).replace('N:/', '//qfile02.qvisten.no/')
			path = path.replace('/','\\')
		return unicode.__new__(class_, unicode(path))

	def __init__(self, projectname, seqname, code='', relative=False, unc=False):
		_deathmurderkill('ShotPath')
		if not code:
			code = seqname
			seqname = seqname.split('_')[0]
		self.projectpaths = PathTemplate(projectname, seqname, code)
		self.projectname = projectname
		self.seqname = seqname
		self.code = code
		self._shit_options = {'relative': relative, 'unc': unc}

	def _resolve_path(self, path, template='', args=None):
		if template:
			path_unclean = path = template.format(**args)
			if path[1] == ':':
				# make sure drive letters are upper case
				path = path[0].capitalize()+path[1:]

		if self._shit_options['relative']:
			path = path.split(self.projectname+'/', 1)[-1]\
			           .split(self.projectname+'\\',1)[-1]
		if self._shit_options['unc']:
			path = path.replace('N:', r'\\qfile02.qvisten.no')
		path = Path(path)
		path._args = args
		path._template = template
		return path

	def moviepath(self, step):
		_deathmurderkill('ShotPath')
		pth = self.projectpaths._ppget(ppk.MOVIE_SHOT, step=step)
		return self._resolve_path(pth)

	def outdir(self, step, layer='', version=None, resolve=True,
	           include_versiondir=False, force_outputdir=BLAST_TO_OUTPUT, **x):
		_deathmurderkill('ShotPath')
		"""
		Get path to the various output folders. This is a custom hack that has
		only been tested with Sabeltann.

		Unfortunately, we have quite a lot of differences in the naming
		conventions for output folders and files, so doing this with a
		single template is impossible. We will stick to this on Sabeltann -
		fixing it is probably too much work - and do a major cleanup in time
		for Knutsen.
		"""
		# This does NOT use the ProjectPaths templates. They're just ugly
		# and disgisting when it comes to output paths
		from qshot.filesys import PROJECTPATHS_NEEDFIX
		if step in ('layout', 'block', 'anim', 'comp'):
			if force_outputdir:
				tpl = '{output}/{step}/{seq}/shots/{shot}'
				if include_versiondir:
					tpl += '/{version}'
			else:
				tpl = '{shotdir}/output_{step}'
				if include_versiondir:
					tpl += '/{version}'
		elif step in ('render', 'assetsim'):
			tpl = '{output}/{step}/{seq}/shots/{shot}'
			if include_versiondir:
				tpl += '/{layer}-{version}'
		else:
			tpl = '{output}/{step}/{seq}/shots/{shot}'
			if include_versiondir:
				tpl += '/{version}'

		args = {
		    'shotdir': self,
		    'step': step,
		    'layer': layer or '{layer}',
		    'seq': self.seqname,
		    'shot': self.code,
		}
		if '{output}' in tpl:
			args['output'] = self.projectpaths._ppget(ppk.OUTPUT + '_' + step)

		if include_versiondir:
			if version in (None, ''):
				args['version'] = 'v{version:03d}'
			else:
				args['version'] = 'v{:03d}'.format(version)
		if not resolve:
			return tpl
		return self._resolve_path('', tpl, args)

	def imgfile(self, step, layer='', version=None, renderpass='', ext='%s',
	            framenum=None, padding=PADDING, resolve=True, **x):
		_deathmurderkill('ShotPath')
		# layout etc: q005.0_s001.0_layout_v001.%05d.%s
		# comp        q901.0_s001.0_comp_v001.%04d.%s
		# cache_anim: q030.0_s006.0_cache_anim_v001.%05d.%s

		# assetsim:   q030.0_s006.0-assetsim-main-v001.%04d.%s
		# vfx:        q076.0_s009.0_vfx_corn_preview.%05d.%s
		# render      q005.0_s028.0-main-v002-beauty.%05d.%s
		#             q002.0_s001.0-DSP_Off_CHAR-v001-beauty.%04d.%s

		# N:\sabeltann\output\cache_anim\q005.0\shots\q005.0_s001.0\v001\preview\q005.0_s001.0_cache_anim_v001.00981.jpg
		# N:\sabeltann\output\cache_anim\q005.0\shots\q005.0_s001.0\v001\cache\benjamin\benjamin.abc
		if step in ('layout', 'block', 'anim', 'comp', 'cache_anim'):
			tpl = '{shot}_{step}_{version}.PAD.{ext}'
			##if not ext and step!:
			##	ext = 'exr' if step=='comp' else 'jpeg'
		#elif step=='assetsim':
		#	tpl = '{shot}_{step}_{layer}_preview.PAD.{ext}' # padding is 4 or 5
		elif step=='vfx':
			# damnit:
			# q076.0_s003.0.vfx.v001.%05d.%s
			# q076.0_s009.0_vfx_corn_preview.%05d.%s
			tpl = '{shot}_{step}_{layer}.PAD.{ext}'
		elif step == 'render':
			tpl = '{shot}-{layer}-{version}-{renderpass}.PAD.{ext}'
		elif step=='assetsim':
			tpl = '{shot}-{step}-{layer}-{version}.PAD.{ext}'
		else:
			tpl = '{shot}-{layer}-{version}.PAD.{ext}'

		if framenum:
			if isinstance(framenum, (int, long)) and padding:
				framenum = str(framenum).zfill(padding)
			tpl = tpl.replace('.PAD.', '.%s.' % framenum)
		elif padding:
			tpl = tpl.replace('.PAD.', '.%0{}d.'.format(padding))

		args = {
		    'shotdir': self,
		    'step': step,
		    'ext': ext,
		    'renderpass': renderpass or '{renderpass}',
		    'layer': layer or '{layer}',
		    'seq': self.seqname,
		    'shot': self.code,
		}
		if version in (None, ''):
			args['version'] = 'v{version:03d}'
		else:
			args['version'] = 'v{:03d}'.format(version)
		if not resolve:
			return tpl

		return tpl.format(**args)

	def cachedir(self):
		_deathmurderkill('ShotPath')
		# Hack, fix later
		return self.outdir(step, **kwargs) / 'cache'

	def imgpath(self, step, layer='', version=None, renderpass='', ext='%s',
	            framenum=None, padding=PADDING):
		return self.projectpaths._ppget(
			'image_sequence_' + step,
			layer=layer,
			version=version,
			version_padding=padding
		)
		_deathmurderkill('ShotPath')
		args = locals().copy(); del args['self']
		pth = self.outdir(include_versiondir=True, **args)
		if step not in ('layout', 'block', 'anim', 'comp', 'render'):
			pth += '/preview'
		pth += '/'+ self.imgfile(**args)
		isinstance(pth, Path)
		return pth

	def outdir_template(self, *args, **kw):
		_deathmurderkill('ShotPath')
		return self.outdir(resolve=False, *args, **kw)

	def imgfile_template(self, *args, **kw):
		_deathmurderkill('ShotPath')
		return self.imgfile(resolve=False, *args, **kw)

	def imgpath_template(self, *args, **kw):
		_deathmurderkill('ShotPath')
		return '{}/{}'.format(self.outdir_template(*args, **kw),
		                      self.imgfile_template(*args, **kw))

	def all(self, check_exists=False, filepaths=False, folders=True,
	        force_outputdir=BLAST_TO_OUTPUT, **args):
		_deathmurderkill('ShotPath')
		steps = cnft.get_steps('Shot', self.projectname)
		data = odict(shotdir = self)

		for step in steps:
			if filepaths:
				pth = self.imgpath(step, force_outputdir=force_outputdir, **args)
				data['imgpath_'+step] = pth
			if folders:
				pth = self.outdir(step, force_outputdir=force_outputdir, **args)
				data['outdir_'+step] = pth

		#for step in steps:
		#	pth = self.moviepath(step)
		#	if filepaths:
		#		data['moviepath_'+step] = pth
		#	if folders:
		#		data['moviedir_'+step] = pth.parent

		if check_exists:
			data2 = odict(shotdir = self)
			for k, pth in data.items():
				data2[k] = [pth, pth.exists()]
			return data2
		return data

	def imgpath_layout(self, **kwargs):
		_deathmurderkill('ShotPath')
		return self.imgpath('layout', **kwargs)

	def imgpath_block(self, **kwargs):
		_deathmurderkill('ShotPath')
		return self.imgpath('layout', **kwargs)



if __name__=='__main__':
	sp = ShotPath('sabeltann', 'q001.0_s001.0')
	sp = ShotPath(**{'code': u'q141.0_s002.0',
	                 'projectname': u'sabeltann',
	                 'relative': False,
	                 'seqname': u'q141.0',
	                 'unc': False})
	sp.outdir_anim
	sp.outdir_clothsim

	print('moviepath:', sp.moviepath('anim'))
	args = {'layer': 'beauty', 'version': 1, 'ext': 'jpg', 'padding': 5, 'framenum': 1001}
	SABEL_STEPS = cnft.get_steps('Shot', 'sabeltann')
	for st in SABEL_STEPS:
		print('{:>13} {}'.format(st, sp.outdir(st, **args)))

	for key, (pth, exists) in sp.all(check_exists=True, **args).items():
		print('{:>23} ({:<5}) - {}'.format(key, str(exists), pth))


	from . import shotpath_test
	shotpath_test._test()
	shotpath_test._demo()