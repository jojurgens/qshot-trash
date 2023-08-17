"""
This VIOLENTLY replaces the old ProjectPaths system with a new system that wraps QTemplates
"""
from __future__ import print_function
from qshot.qsix import basestring, unicode, long

import os, time, sys
import datetime as dt

import qshot
import qshot.config as CONFIG
import qshot.lib.helpers as hlp
from qshot.lib.dicts import sdict
from qshot import loggers

from qshot import Path

PATH = Path
LOGGING = True

VENDORIZE_QTEMPLATES = True
if VENDORIZE_QTEMPLATES:
	from qshot.lib import qtemplates
else:
	import qtemplates

class PathTemplate(object):
	if LOGGING:
		_log = loggers.getLogger(__name__)

	_cached_projectdirs = {}

	def __init__(self,
	             project = '',
	             seqname = '',
	             shotname = '',
	             step = '',
	             projectdir = '',
				 version = '',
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
##		self.template = projectpaths_template.Template(projectdir=projectdir)
##		self.paths = self.template.paths
		self._imseq_class = None

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)

	def __deepcopy__(self, memo):
		return self.__class__(**self.initial_args)

	_ppget = lambda slf, *x, **xx: slf.get(secret='barf', *x, **xx)
	def get(self, what, seqname='', shotname='', step='',
	        version='v001', size='', layer='main', frame='%05d', quiet=False,
			secret='', **kwargs):
		#from qshot.lib import qtemplates
		#import qtemplates
		kwargs.pop('secret', None)
		#if kwargs.pop('secret', None):
		#	qshot.RAISE_HELL('secretions')
		del secret
		kwargs.update(locals())
		del(kwargs['self'], kwargs['kwargs'])

##		result = self._do_get(**kwargs) # old pooper

		if ( what in ('seqdir', 'shotdir', 'animdir', 'lightdir', 'compdir')
			 or what.startswith('image_sequence_')
			 or what.startswith('output_')
			 ):
			template_version = 2023 if self.projectname == 'sabeltann2' else 2020
			what2 = what
			product_type = ''
			step = ''
			ext = ''

			if what.startswith('output_'):
				step = what.split('output_')[1]
				if template_version == 2020:
					what2 = 'output_version_compatibility_ugliness'
				else:
					what2 = 'productdir'
					product_type = 'output'

			elif what.startswith('image_sequence_'):
				step = what.split('image_sequence_')[1]
				ext = 'jpg'
				if template_version == 2020:
					what2 = 'version_imseq'
				else:
					what2 = 'outputfile_full'

			elif template_version > 2020:
				if what == 'seqdir':
					what2 = 'sequencedir'
				elif what2 == 'animdir':
					what2 = 'sequence_workdir'
					step = 'anim'
				elif what2 == 'lightdir':
					what2 = 'sequence_workdir'
					step = 'light'
				elif what2 == 'compdir':
					what2 = 'shot_workdir'
					step = 'comp'

			template_args = dict(
				#key  =  what2,
				projectdir = self.projectdir,
				rootdir    = self.projectdir, # not quite sure about this./..
				step       = step,
				version    = version,
				ext        = ext,
				extra      = '',
				asset      = '',
				type       = product_type,
				variant    = 'default',
				seq        = seqname or self.seqname,
				shot       = shotname or self.shotname,
				layer      = layer,
				aov        = 'beauty',
				frame      = frame,
				path_only  = True,
				strict     = True,
				cached     = True,
				template   = template_version,
				template_text = '',
				custom_template = False
			)

			result = qtemplates.get(what2, **template_args)
			return result
		"""
			if template_version==2023:
				return result2

			if frame and frame != '%05d' and '%05d' in result:
				if result % frame != result2:
					msg = 'pp error: %s\n\t%s\n\t%s' % (what, result, result2)
					print(msg)
			else:
				if result != result2:
					msg = 'pp error: %s\n\t%s\n\t%s' % (what, result, result2)
					print(msg)
					msg
				else:
					return result
		else:
			qshot.RAISE_HELL('PPGET', what)

		#print(
		#	'**PROJECTPATHS\n\t%s %s %s'
		#	% (what, result, {k: v for k, v in kwargs.items() if k!='what' and v})
		#)

	_get = lambda slf, *x, **xx: slf._do_get(secret='barf', *x, **xx)

	def _do_get(self, what, seqname='', shotname='', assetname='', step='',
				version='',  layer='PANG', **discard):
		#if discard['secret']:
		#	qshot.RAISE_HELL('secretions')
		args = locals().copy()
		del args['self'], args['discard']
		tm = time.time()
		if LOGGING:
			msg = ('%s, %s, %s, %s, %s, %s' \
			       % (round(self._time_get, 5), what, seqname, shotname, step, version))
			self._log.debug(msg)

		for k in ('seqname', 'shotname', 'assetname', 'step', 'version', 'layer'):
			if args[k] in ('', None):
				args[k] = getattr(self, k, None)
		del(seqname, shotname, assetname, step, version, layer)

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
				.replace('LAYER',   replace_strings.get('layer') or 'LAYER')\
				.replace('VERSION', replace_strings['version']   or 'VERSION')
		else:
			path = template_path

		path = path.replace('PROJECT_DIR', self.projectdir)

		if not isinstance(path, PATH):
			path = PATH(path)

		if self.projectname=='solan':
			path = path.replace('/edit/', '/editorial/') # groan

		self._time_get += time.time()-tm
		return PATH(path)

	def _get_replacestrings(self, seqname='', shotname='', assetname='', step='',
	                        version='', size='', layer='', **discard):
		'''Get stuff to insert in path string. If seqname, shotname arent't passed
		to this method, use whatever was passed to __init__'''
		values = sdict(
			seqname   = seqname    or self.seqname,
			shotname  = shotname   or self.shotname,
			step      = step       or self.step,
			version   = version    or self.version,
			layer     = layer      or 'LAYER_FOR_FUCKS_SAKE',
		)
		return values

	def __contains__(self, key):
		if key in vars(self):
			return True
		else:
			return key in self.paths
		"""