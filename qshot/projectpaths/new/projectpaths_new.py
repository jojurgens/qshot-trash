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
from . import projectpaths_template_new as projectpaths_template

PATH = Path
LOGGING = True

class ProjectPaths(object):
	if LOGGING:
		_log = loggers.getLogger('qshot.projectpaths.ProjectPaths')

	_cached_projectdirs = {}

	def __init__(self,
	             project = '',
	             seqname = '',
	             shotname = '',
	             step = '',
	             version = 'v%03d', # hmmm...
	             projectdir = '',
	             **kwargs):
		if not project:
			project = kwargs.get('projectname','')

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
		self.version = version
		self.template = projectpaths_template.Template(projectdir=projectdir)
		self.paths = self.template.paths
		self._imseq_class = None

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)

	def __deepcopy__(self, memo):
		return self.__class__(**self.initial_args)

	get = lambda slf, *x, **xx: slf._ppget(secret='barf', *x, **xx)
	def _ppget(self, what, seqname='', shotname='', step='',
	        version='', size='', layer='', quiet=False,
			**kwargs):
		kwargs.pop('secret', None)
		#if kwargs.pop('secret', None):
		#	qshot.RAISE_HELL('secretions')

		kwargs.update(locals())
		del(kwargs['self'], kwargs['kwargs'])
		result = self._do_get(**kwargs)
		#print(
		#	'**PROJECTPATHS\n\t%s %s %s'
		#	% (what, result, {k: v for k, v in kwargs.items() if k!='what' and v})
		#)
		return result

	def _do_get(self, what, seqname='', shotname='', assetname='', step='',
				version='',  **discard):
		#if discard['secret']:
		#	qshot.RAISE_HELL('secretions')
		args = locals().copy()
		del(args['self'], args['discard'])
		tm = time.time()
		if LOGGING:
			msg = ('%s, %s, %s, %s, %s, %s' \
			       % (round(self._time_get, 5), what, seqname, shotname, step, version))
			self._log.debug(msg)

		for k in ('seqname', 'shotname', 'assetname', 'step', 'version'):
			if args[k] in ('', None):
				args[k] = getattr(self, k, None)
		del(seqname, shotname, assetname, step, version)

		if args['seqname'] in ('', None) and args['shotname'] not in ('', None):
			args['seqname'] = args['shotname'].split('_')[0]

		template_requires = self.template.paths[what].requires
		template_path = self.paths[what]

		if any(template_requires.values()):
			errors = []
			replace_strings = self._get_replacestrings(**args)
			for attr in replace_strings.keys():#,'version', 'size'):
				if template_requires[attr] and not args[attr]:
					errors.append(attr)

			if errors:
				raise qshot.exc.ArgumentError('Missing required data: '+', '.join(errors))

			path = template_path\
				.replace('SEQ',     replace_strings['seqname']   or 'SEQ')\
				.replace('SHOT',    replace_strings['shotname']  or 'SHOT')\
				.replace('STEP',    replace_strings['step']      or 'STEP')\
				.replace('VERSION', replace_strings['version']   or 'VERSION')
		else:
			path = template_path

		path = path.replace('PROJECT_DIR', self.projectdir)

		if not isinstance(path, PATH):
			path = PATH(path)

		self._time_get += time.time()-tm
		return PATH(path)

	def _get_replacestrings(self, seqname='', shotname='', assetname='', step='',
	                        version='', size='', **discard):
		'''Get stuff to insert in path string. If seqname, shotname arent't passed
		to this method, use whatever was passed to __init__'''
		values = sdict(
			seqname   = seqname    or self.seqname,
			shotname  = shotname   or self.shotname,
			step      = step       or self.step,
			version   = version    or self.version,
		)
		return values

	def __contains__(self, key):
		if key in vars(self):
			return True
		else:
			return key in self.paths
