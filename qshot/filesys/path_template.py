"""
This VIOLENTLY replaces the old ProjectPaths system with a new system that wraps QTemplates
"""
from __future__ import print_function
from qshot.qsix import basestring

import qshot
from qshot.lib.dicts import sdict
from qshot import loggers

VENDORIZE_QTEMPLATES = True
if VENDORIZE_QTEMPLATES:
	from qshot.lib import qtemplates
else:
	import qtemplates

class PathTemplate(object):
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

		self.projectname =  (
			project if isinstance(project, basestring) else project['code']
		)
		self.seqname =  seqname
		self.shotname = shotname
		self.step = step
		self.version = version
		self._imseq_class = None

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)


	_ppget = lambda slf, *x, **xx: slf.get(secret='barf', *x, **xx)
	def get(self, what, seqname='', shotname='', step='',
	        version='v001', size='', layer='main', frame='%05d', quiet=False,
			secret='', **kwargs):
		kwargs.pop('secret', None)
		del secret
		kwargs.update(locals())
		del(kwargs['self'], kwargs['kwargs'])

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
		else:
			if what in ('platedir', 'editorial', 'footage', 'compfile'):
				return 'Not Implemented'
			raise NotImplementedError(what)