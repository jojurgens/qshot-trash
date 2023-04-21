"""

"""
from __future__ import print_function
from qshot.qsix import basestring, unicode, long

import os, time
import datetime as dt

import qshot
import qshot.config as CONFIG
import qshot.lib.helpers as hlp
from qshot.lib.dicts import odict, sdict
from qshot import loggers

from qshot import Path
from . import projectpaths_template
from . import projectpaths_deprecated
from . import _properties_mixin
PATH = Path
LOGGING = True




class ProjectPaths(projectpaths_deprecated.ProjectPathsRefactorHackadoodle):
	if LOGGING:
		_log = loggers.getLogger('qshot.projectpaths.ProjectPaths')

	_cached_projectdirs = {}

	def __init__(self,
	             project = '',
	             seqname = '',
	             shotname = '',

	             assetname = '',
	             step = '', #todo: move step argument up
	             version = '',
	             asset_type = '',
	             asset_category = '',
	             size = None,

	             unc = False,
	             projectdir = '',
	             project_type = '',
	             template = None,

	             classes = None,

	             cut_in = 0,

	             # template args - need to clean this up:
	             shotdir = '',
	             **kwargs):
		if not project:
			project = kwargs.get('projectname','')
		#self._log.debug('')
		# Deprecatd arghuments. This hasn't raised anything in ages, so guess they're safe to remove
		if assetname or asset_type or asset_category or classes or cut_in or template:
			qshot.RAISE_HELL('fuck a duck')

		if projectdir:
			self.projectdir = projectdir
		else:
			try:
				self.projectdir = project['path_root']
			except TypeError:
				if project in self._cached_projectdirs:
					self.projectdir = self._cached_projectdirs[project]
				else:
					from qshot import api
					query = ("SELECT path_root FROM Project WHERE code='%s'" % project)
					self.projectdir = api.execute_query(query)[0]['path_root']
					self._cached_projectdirs[project] = self.projectdir

		self._time_get = 0

		self.projectname =  (project if isinstance(project, basestring)
		                     else project['code'])
		self.seqname =  seqname
		self.shotname = shotname
		self.step = step
		if not qshot.DEV:
			self.assetname = assetname
			self.size = size
			self.asset_type = ''
			self.asset_category = ''
			self.project_type = project_type or ''
			self.version = version
			self.local = False

		self.template = projectpaths_template.Template(shotdir=shotdir)
		self.paths = self.template.paths
		self._imseq_class = None

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)
	def __deepcopy__(self, memo):
		return self.__class__(**self.initial_args)

	_ppget = lambda slf, *x, **xx: slf.get(*x, **xx)
	def get(self, what, seqname='', shotname='', assetname='', step='',
	        version='', size='', local=None, quiet=False, **kwargs):
		self.seqname = seqname or self.seqname
		self.shotname = shotname or self.shotname
		self.step = step or self.step
		kwargs.update(locals())

		del(kwargs['self'], kwargs['kwargs'])

		if what == 'movie_shot':
			return self._deprecated_editorial.movie_shot

		if what=='audio_shot':
			raise Exception('Use self.get_audio_shot(**kwargs)')

		if what in ('comp_template_project', 'comp_template_seq'):
			return self.get_comp_template(**kwargs)

		if 'image_sequence' in what:
			if quiet:
				try:
					return self._get_image_sequence_template(**kwargs)
				except:
					return ''
			return self._get_image_sequence_template(**kwargs)

		if quiet:
			try:
				return self._do_get(**kwargs)
			except:
				return ''
		return self._do_get(**kwargs)

	_get = lambda slf, *x, **xx: slf._do_get(*x, **xx)
	def _do_get(self, what, seqname='', shotname='', assetname='', step='',
				version='', local=None, **discard):
		args = locals().copy()
		del(args['self'], args['discard'])
		tm = time.time()
		if LOGGING:
			msg = ('%s, %s, %s, %s, %s, %s' \
			       % (round(self._time_get, 5), what, seqname, shotname, step, version))
			self._log.debug(msg)

		for k in ('seqname', 'shotname', 'assetname', 'step', 'version', 'local'):
			if args[k] in ('',None):
				args[k] = getattr(self, k, None)
		del(seqname, shotname, assetname, step, version, local)

		if args['seqname'] in ('',None) and args['shotname'] not in ('',None): # qvisten specific - use qshot.config.naming
			args['seqname'] = args['shotname'].split('_')[0]

		try:
			template_requires = self.template.paths[what].requires # blahhrggg
		except:
			template_requires = self.template.paths[what].requires # blahhrggg

		#if not template_requires

		template_path = self.paths[what]

		if any(template_requires.values()):
			errors = []
			replace_strings = self._get_replacestrings(**args)
			for attr in replace_strings.keys():#,'version', 'size'):
				if template_requires[attr] and not args[attr]:
					errors.append(attr)

			if errors:
				raise qshot.exc.ArgumentError('Missing required data: '+', '.join(errors))


			if qshot.DEV:
				path = template_path.replace('SEQ',     replace_strings['seqname']   or 'SEQ')\
				                    .replace('SHOT',    replace_strings['shotname']  or 'SHOT')\
				                    .replace('STEP',    replace_strings['step']      or 'STEP')
			else:
				path = template_path.replace('SEQ',     replace_strings['seqname']   or 'SEQ')\
				                    .replace('SHOT',    replace_strings['shotname']  or 'SHOT')\
				                    .replace('ASSET',   replace_strings['assetname'] or 'ASSET')\
				                    .replace('STEP',    replace_strings['step']      or 'STEP')\
				                    .replace('VERSION', replace_strings['version']   or 'VERSION')\
				                    .replace('SIZE',    replace_strings['size']      or 'SIZE')
		else:
			path = template_path

		path = path.replace('PROJECT_DIR', self.projectdir)

		if args['local'] and 'image_sequence' in what:
			path = self.localpath(path)

		if not isinstance(path, PATH):
			path = PATH(path)

		if self.projectname=='solan':
			path = path.replace('/edit/', '/editorial/') # groan

		self._time_get += time.time()-tm
		# dbconfig
		if 'Amnesty_international/footage/q001.0/shots' in path:
			path = path.replace('q001.0/shots','q001.0')
		return PATH(path)

	def _get_replacestrings(self, seqname='', shotname='', assetname='', step='',
	                        version='', size='', **discard):
		'''Get stuff to insert in path string. If seqname, shotname arent't passed
		to this method, use whatever was passed to __init__'''
		if qshot.DEV:
			values = sdict(
				seqname   = seqname    or self.seqname,
				shotname  = shotname   or self.shotname,
				step      = step       or self.step
			)
		else:
			values = sdict(
				assetname = assetname  or self.assetname,
				seqname   = seqname    or self.seqname,
				shotname  = shotname   or self.shotname,
				step      = step       or self.step,
				version   = version    or self.version,
				size      = size       or self.size,
			)
		return values

	def __contains__(self, key):
		if key in vars(self):
			return True
		else:
			return key in self.paths


def get_stupid_outputdir_hack_2022(entity, step, layer='main'):
	if entity['entity_type']=='Task':
		seqname = entity['code'].split('_')[0]
		shotname = '_'.join(entity['code'].split('_')[:2])
	elif entity['entity_type']=='Sequence':
		pth = ('{projectdir}/output/{step}/{seqname}'
			   .format(projectdir=entity['project']['path_root'],
					   seqname=entity['code'],
					   **locals()))
		return pth
	else:
		seqname = entity['seqname']
		shotname = entity['code']
	pth = ('{projectdir}/output/{step}/{seqname}/shots/{shotname}'
		   .format(projectdir=entity['project']['path_root'], **locals()))
	return pth

##if __name__=='__main__':
##	ppaths = ProjectPaths('odd', 'q001.0', 'q001.0_s001.0', step='layout')
##	print ppaths.shotdir
##	print ppaths.get('shotdir')
##
##	editorial = ppaths.editorial
##	print editorial
##	print editorial.seqdir
##	print editorial.shotdir
##	print editorial.movie_shot
##
##
##	output = ppaths.output
##	print 'root  ', output.root
##	print 'render', output.render
##	print 'water ', output.water
##	print 'comp  ', output.comp




if __name__=='__main__':
##	tm = time.time()
##	ppaths = ProjectPaths('odd', 'q001.0', 'q001.0_s001.0', step='layout')
##	print 'init', round(time.time()-tm, 3)
##
##	tm = time.time()
##	ppaths = ProjectPaths('odd', 'q001.0', 'q001.0_s001.0', step='layout')
##	print 'init2', round(time.time()-tm, 3)
##
##	print ppaths.shotdir
##	print ppaths.get('shotdir')
##
##	editorial = ppaths.editorial
##	print editorial
##	print editorial.seqdir
##	print editorial.shotdir
##	print editorial.movie_shot
##	print '-'*30
##
##	output = ppaths.output
##	print 'root  ', output.root
##	print 'render', output.render
##	print 'water ', output.water
##	print 'comp  ', output.comp
##	print '-'*30

	tm = time.time()
	ppaths = ProjectPaths('kutoppen', 'q001.0', 'q001.0_s001.0', projectdir='X:/kufloppen')
	print('init3 %s' % round(time.time()-tm, 3))

	output = ppaths.output
	isinstance(output, Output)
	print('root  ' + output.root)
	print('cache_anim' + output.cache_anim)
	print('render' + output.render)
	print('water ' + output.water)
	print('water ' +  output.water)
	print(output.get_version('comp', version=2))
	output.get_version('comp', version=1)
	print(ppaths.output.get_version('comp', version=2))
	print(ppaths.output.get_version('comp', version=2, renderpass='KUK', filetype='esxr'))
	ppaths.output.get_version('comp', version=2)
##from qshot.projectpaths import ProjectPaths
##
##
##
##if __name__=='__main__':
##	prp = ProjectPaths('kutoppen', 'q001.0', 'q001.0_s001.0')
##	print prp.output_render
##	print prp.output_comp
##	print prp.outputdir('kazooba')