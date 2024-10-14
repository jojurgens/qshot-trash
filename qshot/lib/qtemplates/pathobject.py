import sys
from warnings import warn
import qshot
from qshot.lib.qtemplates.template import _NONE, get as _template_get, _NonetyNone
if qshot.TYPE_CHECKING:
	from typing import Any
	from qshot.lib.qpath import Qpath



class QvistenPathConfig(object):
	"""
	Various stupid Qvisten-specific hacks. This is a bit dirty, but without
	any of this, using the QTemplates system becomes very hard, as it's
	impossible to remember all the different defaults for various steps and
	filepath types.

	We did a fair amount of cleaning in the 2023 template, but it's still a
	bit of a mess that hopefully can be improved during the making of Full Gass
	and Tix/Tannfeen.
	"""
	default_template = 2023.0
	default_aov_name = 'beauty'

	output_filetypes = {
		2023.0: {
			# These are actually the Sabeltann2 defaults, warts and all
			'default':    ('',    'jpg'),
			'comp':       ('exr', 'jpg'),
			'render':     ('exr', 'png'),
			'animcache':  ('',    'png'),
			'cfxsim':     ('',    'png'),
			'slaprender': ('',    'png'), # some older versions on Sabeltann2 are jpg!
			'lightprep':  ('exr', 'jpg'),
			'light':      ('exr', 'jpg'),
			'preview':    ('exr', 'jpg'),
			'render':     ('exr', 'jpg'),
			'comp':       ('exr', 'jpg'),
		}
	}

	def guess_project(self, rootdir):
		project = ''
		if  'sabeltann2/' in rootdir.replace('\\', '/'):
			project = 'sabeltann2'
		elif 'fullgass/' in rootdir.replace('\\', '/'):
			project = 'fullgass'
		return project

	def guess_version(self, project, step):
		if step in ('layout', 'blast', 'anim', 'comp'):
			return ''
		else:
			return 'latest'

	def guess_layer(self, project, step):
		#if step in ('layout', 'blast', 'anim', 'comp'):
		return 'main'

	def guess_filetype(self, project, step, fullres, proxy):
		# type: (str, str, bool, bool) -> str
		if fullres and proxy:
			raise ValueError('Cannot have both `fullres` and `proxy` set to True')
		filetype_default = self.output_filetypes[self.default_template].get(
			step, self.output_filetypes[self.default_template]['default']
		)
		if proxy:
			ext = filetype_default[1]
		elif fullres:
			ext = filetype_default[0]
			if not ext:
				raise ValueError("Step '%s' has no fullres file type" % step)
		else:
			# HACK: QTemplates have some obscure bug where an empty `extra` entry
			# is added if ext is set to amnything not azAZ. Probably Daniel trying
			# to be smart and use regex. Deal with it later.
			return 'EXTWTF'
		return ext

	def _stupid_aov(self, project, step, default_aov_name=''):
		if project in ('sabeltann2', 'fullgass') and step in ('layout', 'block', 'anim'):
			return 'beauty'
		return ''

class PathTemplate(object):
	config = QvistenPathConfig()

	def __init__(
			self,

			# common template values
			projectdir = '',
			rootdir    = '',
			step       = '',
			version    = '',
			ext        = '',
			extra      = '',

			# assset values
			asset      = '',
			type       = '',
			variant    = '',

			# sequence/shot values
			seq        = '',
			shot       = '',
			layer      = 'main',
			aov        = '',
			framenum   = '%05d', # type: str|int
			frame      = '%05d', # type: str|int # alias for `framenum`

			# non-template stuff
			path_only       = True,
			strict          = True,
			template        = 2023.0,
			template_text   = '',
			custom_template = False,
			cached          = True, # cache QTemplates, rather than parsinng yaml files every time
			**kwargs
		):
		guess_args = _magic_args_resolver(locals())
		self._projectdir = guess_args['projectdir']
		self._rootdir    = guess_args['rootdir']
		self._seq        = guess_args['seq']
		self._framenum   = guess_args['framenum']
		self._frame      = guess_args['frame']

		# Ugly formatting, but less scrolling of code:
		(
			self._step, self._version, self._ext, self._extra, self._asset, self._type, self._variant, self._shot, self._layer,
			self._aov, self._path_only, self._strict, self._template, self._template_text, self._custom_template, self._cached
		) = (
			step, version, ext, extra, asset, type, variant, shot, layer, aov,
			path_only, strict, template, template_text, custom_template, cached
		)
		if sys.version_info.major==2:
			for k, v in self.__dict__.items():
				if isinstance(v, long): # type: ignore
					self.__dict__[k] = int(v)


	def get(self, key, **kwargs):
		args = {}
		for k, v in self.__dict__.items():
			if v != '':
				args[k[1:]] = v
		args.update(**kwargs)
		args = _magic_args_resolver(args)

		if args.get('step') in ('cfxsim', ) and key in (
			'cache_versiondir', 'cachefile_full', 'cachedir'
			):
			# Custom hack here - the root folder is set to temp-storage
			args['projectdir'] = args['rootdir'] = r'\\qfile01.qvisten.no\temp-storage\sabeltann2'

		pth = _template_get(key, **args)
		pth.template_args = {k: v for k, v in args.items() if not isinstance(v, _NonetyNone)}

		return pth

	# ----------------------------------------------------------------------------------
	##def shotdir(self, **kwargs):
	##	"""
	##	sequencedir:
	##		template: '{projectdir}/@footage_root_name/{seq}'
	##	sequence_workdir:
	##		template: '@sequencedir/{step}'
	##	shotdir:
	##		<<: *SHOT
	##		template: '@sequence_workdir/{shot}'
	##	"""
	##	# The `shotdir` entry makes no sense with Qvisten's sequence-based workflows
	##	# - there is no single main shot folder the way there is with assets.
	##	# One would expect it to be something like `/movie/footage/seq/shot`, but
	##	# we use `/movie/footage/seq/step/shot`. Also, it's hard to remember the
	##	# difference bewteen `shotdir` and `shot_workdir`. So for now, we'll
	##	# simply return the seqdir instead
	##	return self.get('seqdir', **kwargs)
	"""
	sequencedir:
        <<: *SEQUENCE
        template: '{projectdir}/@footage_root_name/{seq}'
        type: folder

	sequence_workdir:
		<<: *SEQUENCE
		template: '@sequencedir/{step}'
		type: folder
	"""
	def sequencedir(self, **kwargs):
		"""
		'{projectdir}/@footage_root_name/{seq}'
		"""
		return self.get('sequencedir', **kwargs)

	def sequence_workdir(self, **kwargs):
		"""
		@sequencedir/{step}
		"""
		return self.get('sequence_workdir', **kwargs)

	def shot_workdir(self, **kwargs):
		"""
		sequencedir: '{projectdir}/@footage_root_name/{seq}'
		sequence_workdir: '@sequencedir/{step}'
		shot_workdir: '@sequence_workdir/{shot}'
		"""
		# FixMe: config for whether this is a shot based or sequence based project
		args = _extract_args(kwargs)
		step = args['step'] or self._step
		if step in ('layout', 'block', 'anim'):
			# thse all share the 'anim' folder
			pth = self.get('sequence_workdir', **args).parent + '/anim'
		elif step=='comp':
			# Comp is currently the only step that has individual shot folders
			pth = self.get('shot_workdir', **args)
		else:
			pth = self.get('sequence_workdir', **args)
		return pth

	def cache(
		    self, step='', shot='', layer='',
			version='', # type: str|int
			ext='', seq='', extra='', rootdir='',
			folder=False, filename=False, guess_arguments=True
		):
		# type: (...) -> Qpath
		"""::
           'N:/sabeltann2/feature',
           shot='q015.0_s001.0',
           layer='main',
           version='latest'
           'shot': 'q015.0_s001.0',
           'step': 'animcache',
           'layer': 'main',
           'version': 'latest',
           'ext': 'usd'

           cache_versiondir:
               <<: *CACHE
               template: '@cachedir/{layer}/{version}'
               type: folder

           cachefile_bare:
               <<: *OUTPUT
               template: '{shot}-{step}-{layer}-{version}-{extra}.{ext}'
               type: file

           cachefile_full: &CACHEFILE_FULL
               <<: *CACHE
               template: '@cache_versiondir/@cachefile_bare'
		"""
		# Path template things that needs fixing/cleaning:
		# * slaprender have `extra=preview`
		# * slaprender have `main`, others do not
		# * usda not working on animcache
		# * no .usd - only .usda on slaprender
		if guess_arguments:
			if not layer:
				layer = 'main' if step in ('slaprender',) else ''
			if not version:
				version = 'latest' if step in ('slaprender',) else ''
			if not ext:
				ext = 'usda' if step=='slaprender' else 'usd'
			if not extra and step=='slaprender':
				extra = 'preview'

		args = _extract_args(locals())

		if folder:
			return self.get('cache_versiondir', **args)
		elif filename:
			return str(self.get('cachefile_bare', **args))
		else:
			return self.get('cachefile_full', **args)

	def _test_cache(self):
		tpl = PathTemplate(
			'N:/sabeltann2/feature',
			shot='q015.0_s001.0',
			layer='main',
			version='latest'
		)
		#pth = tpl.cachedir(step='animcache')
		#print(pth.exists(), pth)

		args = {
			'shot': 'q015.0_s001.0',
			'step': 'animcache',
			'layer': 'main',
			'version': 'latest',
			'ext': 'usd'
		}
		cachedir = tpl.get('cachefile_full', **args)
		print(cachedir.exists(), cachedir)

	def output(
		    self, step='', shot='', layer='', version='', # type: str|int
			aov='', frame='%05d', # type: str|int
			eye='', ext='', seq='', extra='', rootdir='',
			folder=False, filename=False, fullres=False, proxy=False,
			guess_arguments=True
		):
		# type: (...) -> Qpath
		"""
		**Template:**
		``@output_versiondir/@outputfile_bare``

		**Full template:**
		``'{rootdir}/{type}/{step}/{seq}/{shot}/{layer}/{version}/{shot}-{step}-{layer}-{version}-{extra}-{aov}-{eye}.{frame}.{ext}'``

		**Example:** ``N:/sabeltann2/feature/output/render/q059.0/q059.0_s001.0/BG/v001/q059.0_s001.0-render-BG-v001.01001.jpg``
		::

		   tpl = PathTemplate(projectdir='N:/sabeltann2/feature', shot='q059.0_s001.0')
		   tpl.output(step='render', frame=1001, layer='BG') # ...output/render/q059.0/q059.0_s001.0/BG/v001/q059.0_s001.0-render-BG-v001.01001.jpg
		   tpl.output(step='render', frame=1001, layer='BG', folder=True) # ...output/render/q059.0/q059.0_s001.0/BG/v001
		"""

		# Stupid Qvisten hacks:
		if guess_arguments:
			project = self.config.guess_project(rootdir or self._rootdir)

			if not version:
				version = self.config.guess_version(project, step or self._step)

			if not layer:
				layer = self.config.guess_layer(project, step or self._step)

			if not (self._aov or aov):
				aov = self.config._stupid_aov(project, step or self._step)

			if not (self._ext or ext):
				ext = self.config.guess_filetype(project, step or self._step, fullres, proxy)
		#------------------------------------------------------------------

		args = _extract_args(locals())

		if folder:
			result = self.get('output_versiondir', **args)
		elif filename:
			result = str(self.get('outputfile_bare', **args))
		else:
			result = self.get('outputfile_full', **args)

		if not any([proxy, fullres]):
			result = result.replace('EXTWTF', '%s')

		return result


def _extract_args(args):
	# Get args for PathTemplate.get(), removing various arguments only
	# used by the individual methods on PathTemplate
	args2 = {
		k: v for k, v in args.items()
		if v not in ('', None)
		and k not in (
			'self', '__class__', 'kwargs',
			'guess_arguments', 'fullres', 'proxy', 'folder', 'filename'
		)
	}
	return args2

def _magic_args_resolver(args, in_place=True):
	if not in_place:
		args = args.copy()
	for pairs in [
		('projectdir', 'rootdir'),
		('rootdir', 'projectdir'),
		('framenum', 'frame'),
		('frame', 'framenum')
	]:
		if (
			args.get(pairs[0]) not in ('', None, '%05d')
			and args.get(pairs[1]) in ('', None, '%05d')
		):
			args[pairs[1]] = args[pairs[0]]

	if args.get('shot') and not args.get('seq'):
		args['seq'] = args['shot'].split('_')[0]

	if args and in_place:
		args.update(args)
	return args

if __name__=='__main__':
	from qshot.lib.qtemplates.pathobject import PathTemplate as c
	tpl = PathTemplate('N:/fullgass/feature', shot='q001.3_s002.5')
	tpl.cache(step='animcache', ext='qcache')
	tpl