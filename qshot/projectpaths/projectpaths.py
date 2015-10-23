"""The ProjectPaths module is used by Qshot, but it is partly out of date and
will need a major redesign once Knutsen wraps."""
import os, time
import datetime as dt

import qshot.config as CONFIG
import qshot.lib.helpers as hlp
from qshot.lib.dicts import odict, sdict
from qshot.lib.qpath import Path
import qshot.loggers as loggers

#PADDING = 4
FILETYPES = ('exr', 'dpx', 'jpg', 'jpeg', 'png')
LOCAL_MIRROR = os.environ.get('QVISTEN_SYNC', 'c:/qvisten_sync') + '/'

LOGGING = False
def is_version(pth):
	name = Path(pth).name
	return (name[0:3] == '201') \
	       or (name.startswith('v') and all([x.isdigit() for x in name[1:4]]))

class CompFile(Path):
	pass


class ProjectPaths(sdict):
	if LOGGING:
		__debug = loggers.register_logger('qshot.projectpaths.ProjectPaths').debug

	def __init__(self,
	             projectname='',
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
		#self.__debug('')
		# Such a goddamn hack
		if not projectdir:
			projectdirs = {
			    'knutsen': 'N:/knutsen',
			    'kongsberg_ics': 'P:/kongsberg_ics'
			}
			projectdir = projectdirs.get(projectname)
		self._time_get = 0
		if not projectname:
			#raise ValueError('projectname missing')
			# TODO: FIX THIS Shotgun shot entities no projectname
			projectname = 'solan'

##		if template:
####			raise Exception('you sure about this?')
####			if not isinstance(template, (tpl.Template, dict, odict)):
####				raise TypeError("'template' must be instance of dict, odict or projectpaths_template.Template")
####			if isinstance(template, (dict, odict)):
####				self.template = self.template_class(template)
####			else:
##			self.template = template
##		else


		self.projectname =  projectname
		self.seqname =  seqname
		self.shotname = shotname
		self.assetname = assetname
		self.step = step
		self.version = version
		self.size = size
		self.asset_type = ''
		self.asset_category = ''


		self.project_type = project_type or ''
		self.local = False

		template_module = self._get_template_class(projectname)
		self.template = template_module.Template(shotdir=shotdir)

		if not projectdir:
			if projectname == 'solan2':
				# symlink hack
				projectdir = Path('c:/qvisten/solan2')
			else:
				projectdir = template_module.get_projectdir(self.projectname, '', unc=unc)
		self._projectdir = projectdir
		self.paths = self.template.paths

		self._imseq_class = None

	def _get_template_class(self, projectname):
		if projectname == 'pelle2':
			import qshot.projectpaths.projectpaths_template_pelle2
			return qshot.projectpaths.projectpaths_template_pelle2
		else:
			import qshot.projectpaths.projectpaths_template
			return qshot.projectpaths.projectpaths_template


	def __getitem__(self, key):
		return getattr(self, key)


	def __setitem__(self, key, value):
		setattr(self, key, value)


	def get_all(self, seqname='', shotname='', assetname='', step=''):
		kuken = odict()
		for what in self.paths.keys():
			kuken[what] = self.get(what, seqname, shotname, assetname, step)
		return kuken


	def replace(self, values, return_dict=False):
		'''This needs refactoring, more methods: set_seqname, set_shotname, set_projectname'''
		paths = dict(self.__dict__.copy())
		for k, v in paths.items():
			if isinstance(v, basestring):
				if len(values)>2:
					# avoid recasting Path object too many times as we do the replace operation
					v = unicode(v)
				for from_, to in values:
					v = v.replace(from_, to) # multiple replace on Path object!
				if len(values)>2:
					# cast back to Path
					paths[k] = Path(v)
				else:
					paths[k] = v
			elif return_dict:
				# when returning dict only, we only wantthe paths, not the config
				# stuff belonging to the class itself
				del(paths[k])

		if return_dict:
			return paths
		else:
			cls = self.__class__('','')
			cls.__dict__ = paths
			return cls


	def __deepcopy__(self, memo):
		return self.__class__(**self.initial_args)


	def get_projectdir(self, local=None):
		local = (local is not None) and local or self.local
		return PROJECTPATHS.get(self.projectname, 'PROJECTNAME_MISSING/')


	def __getattr__(self, key):
		if hasattr(self.paths, key):
			return getattr(self.paths, key)
		raise AttributeError(key)


	def get_projectdir(self):
		if self.projectname:
			return PROJECTPATHS.get(self.projectname, 'PROJECTDIR_MISSING')
		return 'PROJECTDIR_MISSING'


	def get(self, what, seqname='', shotname='', assetname='', step='',
	        version='', size='', local=None, quiet=False, **kwargs):
		kwargs.update(locals())
		del(kwargs['self'], kwargs['kwargs'])

		if what=='audio_shot':
			raise Exception('self.get_audio_shot(**kwargs)')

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
				return self._get(**kwargs)
			except:
				return ''
		return self._get(**kwargs)
	GET = get


	def get_dailies(self, today=False, day=None, projectname=''):
		from datetime import datetime
		projectname = projectname or self.projectname
		dailies_dir = self.get('dailies', projectname=projectname)

		if today:
			return dailies_dir + '/' + datetime.now().strftime('%Y-%m-%d')
		if day:
			if isinstance(day, datetime):
				return dailies_dir + '/' + day.strftime('%Y-%m-%d')
			elif isinstance(day, basestring):
				return dailies_dir + '/' + day
			else:
				raise TypeError("'day' must be string or datetime instance")
		return dailies_dir


	def _get_image_sequence_template(self, **kwargs):
		pth = self._get(**kwargs)

		if 'format' in kwargs: # is this in use?
			if kwargs['format'].startswith('.'):
				kwargs['format'] = kwargs['format'][1:]
			pth = pth.replace('jpeg', kwargs['format'])

		if 'framenum' in kwargs:
			pth = pth % kwargs['framenum']
		return pth


	def _get(self, what, seqname='', shotname='', assetname='', step='',
	         version='', local=None, **discard):
		tm = time.time()
		if LOGGING:
			self.__debug2('%s, %s, %s, %s, %s, %s' \
				          % (round(self._time_get, 5), what, seqname, shotname, step, version))
		args = locals().copy()
		del(args['self'], args['discard'])

		for k in ('seqname', 'shotname', 'assetname', 'step', 'version', 'local'):
			if args[k] in ('',None):
				args[k] = getattr(self, k)
		del(seqname, shotname, assetname, step, version, local)

		if args['seqname'] in ('',None) and args['shotname'] not in ('',None):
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
				raise ValueError('Missing required data: '+', '.join(errors))

			path = template_path.replace('SEQ',     replace_strings['seqname']   or 'SEQ')\
				                .replace('SHOT',    replace_strings['shotname']  or 'SHOT')\
				                .replace('ASSET',   replace_strings['assetname'] or 'ASSET')\
				                .replace('STEP',    replace_strings['step']      or 'STEP')\
				                .replace('VERSION', replace_strings['version']   or 'VERSION')\
				                .replace('SIZE',    replace_strings['size']      or 'SIZE')
		else:
			path = template_path

		path = path.replace('PROJECT_DIR', self._projectdir)

		if args['local'] and 'image_sequence' in what:
			path = self.localpath(path)

		if not isinstance(path, Path):
			path = Path(path)

		if self.projectname=='solan':
			path = path.replace('/edit/', '/editorial/') # groan

		self._time_get += time.time()-tm
		# dbconfig
		if 'Amnesty_international/footage/q001.0/shots' in path:
			path = path.replace('q001.0/shots','q001.0')
		return Path(path)


	def _get_replacestrings(self, seqname='', shotname='', assetname='', step='',
	                        version='', size='', **discard):
		'''Get stuff to insert in path string. If seqname, shotname arent't passed
		to this method, use whatever was passed to __init__'''
		values = sdict(
		    #projectdir  = PROJECTPATHS.get(self.projectname, 'PROJECTDIR_MISSING'),
		    assetname = assetname  or self.assetname,
		    seqname   = seqname    or self.seqname,
		    shotname  = shotname   or self.shotname,
		    step      = step       or self.step,
		    version   = version    or self.version,
		    size      = size       or self.size,
		    #local = (local is not None) and local or self.local)
		)
		return values


	def get_compfile(self, seqname='', shotname='', version='VERSION', check_disk=True):
		template = self._get('compfile', seqname, shotname, version=version)
		template = Path(template)

		if version in ('', None, 'VERSION') and check_disk:
			match_str = str(template.name).replace('VERSION', '*')
			parentdir = template.parent
			file_on_disk = ''
			if parentdir.exists():
				versions = template.parent.listdir(match_str)
				if versions:
					file_on_disk = versions[-1]
				else:
					match_str = match_str.replace('_comp_*.nk','_*.nk')
					versions = template.parent.listdir(match_str)
					if versions:
						file_on_disk = versions[-1]

			if file_on_disk:
				try:
					splat = str(file_on_disk.name).partition('_v')[2]
					version_name = 'v%s' % splat.split('_')[0].split('.')[0]
					if not all([x.isdigit() for x in version_name[1:]]):
						version_name = ''
				except:
					version_name = ''
				return CompFile(file_on_disk, versions = versions,
				                match_str = match_str,
				                _exists = True,
				                version_name = version_name,
				                template = template)


		return CompFile(template,
		                versions = None,
		                template = template,
		                _exists = False)


	def get_comp_template(self, seqname='', what='', **discard): # fallback_to_master=True,
		'''
		* Returns the project template if ``what`` is ``'comp_template_project'``.
		* Returns the sequence template if ``what`` is ``'comp_template_seq'``.
		* If ``what`` isnt't passed, returns the sequence template if it exists;
		  otherwise the project template.
		'''
		#if self.projectname!='pelle2':
		#	raise ValueError('Only works with pelle2 for now')

		seqname = seqname or self.seqname

		if 'project' in what or (not seqname and 'seq' not in what):
			tpl = self._get('comp_template_project')

		elif 'seq' in what:
			tpl = self._get('comp_template_seq', seqname)

		else:
			tpl = self.get_comp_template(seqname, 'comp_template_seq')
			if not tpl.exists() and fallback_to_master:
				tpl = self.get_comp_template(seqname, 'comp_template_project')

		if '%' in tpl:
			tpl = tpl % vars(self) # just projectname replaced. refactor coming up

		return tpl


	@property
	def comp_template(self):
		return self.get_comp_template()


	def get_layer(self, seqname='', shotname='',
	              layer='master',
	              renderpass='beauty',
	              version=None,
	              framenum=None,
	              custom1='',
	              format='',
	              **discard):
		self.__debug2('')
		args = locals().copy()
		del(args['self'], args['discard'])

		if not self._imseq_class:
			import qshot.projectpaths._deprecated as prpdepr
			self._imseq_class = prpdepr.GetImageSequence(
			                                   projectname = self.projectname,
			                                   seqname = self.seqname,
			                                   shotname = self.shotname,
			                                   step = 'light',
			                                   local = False)

		imseq, info = self._imseq_class.get_image_sequence(get_info=True, **args)
		return imseq

	@property
	def image_sequence(self):
		return self.get_image_sequence()

	@property
	def movie_shot(self):
		return self.get('movie_shot')


	def __contains__(self, key):
		if key in vars(self):
			return True
		else:
			return key in self.paths



##		for k, p in paths.items():
##			if not k[-1].isdigit():
##				prinxt k.ljust(20), str(p.exists()).ljust(8), p
		return paths


if __name__=='__main__':
	prp = ProjectPaths