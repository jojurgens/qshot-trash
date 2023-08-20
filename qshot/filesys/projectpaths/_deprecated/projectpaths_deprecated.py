"""
Moving a bunch of ProjectPaths methods here, to make the rest of the code more manageable
"""
import qshot
from qshot.qsix import unicode, basestring
from qshot import odict
from qshot import Path
PATH = Path
from . import _properties_mixin

from qshot.config.debug2 import PROJECTPATHS_REFACTOR
if PROJECTPATHS_REFACTOR.pp_version != 1:
	qshot.RAISE_HELL('old projectpaths')

# Filthy hack - list all projects that follow the old footage folder
# structure (not output folder), and that we know have versions
# in Qshot. At the moment, only Kutoppen follows the new convention
OLDSCHOOL_FOLDERSTRUCTURE = (
    'amnesty_international,aukrust_maaneferd,bp_india,coop_bygg_truck,elias,'
    'fjordland_alver,goretex_lucywalker,hakkebakke,hakkebakke_pilot,hakkebakke_purgatory,'
    'hunderfossen_felleskjopet,hunderfossen_rollercoaster,hydro_seeds,jotun,knerten4,'
    'knutsen,knutsen2_pitch,kongsberg,kongsberg_dc,kongsberg_ics,kongsberg_kda,'
    'kongsberg_protector,kongsberg_uae,kuddle_01,monster_flower,morkel,odd,'
    'olsenbanden_2016,olsenbanden_2017,pelle2,rema,rulletrappen,solan,solan1_textless2,'
    'solan2,solan2_animatic3,solan2_animatic4,solan3,solan3_purgatory,solan_temp,'
    'stratos_melky,stratos_the_moovie_pitch').split(',')


#PADDING = 4
LOGGING = False

def is_version(pth):
	name = PATH(pth).name
	return (name[0:3] == '201') \
	       or (name.startswith('v') and all([x.isdigit() for x in name[1:4]]))

class CompFile(PATH):
	pass

class ProjectPathsRefactorHackadoodle(_properties_mixin.ProjectPaths_Deprecated):

	def get_all(self, seqname='', shotname='', assetname='', step=''):
		qshot.RAISE_HELL('Deprecated ProjectPaths method')
		stuff = odict()
		for what in self.paths.keys():
			stuff[what] = self._pp____get(what, seqname, shotname, assetname, step)
		return stuff

	# January 2016
	def replace(self, values, return_dict=False, secret=''):
		'''This needs refactoring, more methods: set_seqname, set_shotname, set_projectname'''
		if not secret:
			qshot.RAISE_HELL('Dont call ProjectPaths.replace() directly')
		qshot.RAISE_HELL('Deprecated ProjectPaths method')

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
					paths[k] = PATH(v)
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
	_ppreplace = lambda slf, *x, **xx: slf._ppreplace(secret='sldlskd', *x, **xx)

	def get_dailies(self, today=False, day=None):
		qshot.RAISE_HELL('Deprecated ProjectPaths method')

		from datetime import datetime
		dailies_dir = self._pp____get('dailies')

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
		#qshot.RAISE_HELL('Deprecated ProjectPaths method')
		pth = self._do_get(**kwargs)

		if 'format' in kwargs: # is this in use?
			if kwargs['format'].startswith('.'):
				kwargs['format'] = kwargs['format'][1:]
			pth = pth.replace('jpeg', kwargs['format'])

		if 'framenum' in kwargs:
			pth = pth % kwargs['framenum']
		isinstance(pth, Path)
		return pth


	def get_compfile(self, seqname='', shotname='', version='VERSION', check_disk=True):
		qshot.RAISE_HELL('Deprecated ProjectPaths method')

		template = self._do_get('compfile', seqname, shotname, version=version)
		template = PATH(template)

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

		Used by nuke.load_shot
		'''
		qshot.RAISE_HELL('Deprecated ProjectPaths method')

		seqname = seqname or self.seqname

		if 'project' in what or (not seqname and 'seq' not in what):
			tpl = self._do_get('comp_template_project')

		elif 'seq' in what:
			tpl = self._do_get('comp_template_seq', seqname)

		else:
			tpl = self.get_comp_template(seqname, 'comp_template_seq')
			if not tpl.exists() and fallback_to_master:
				tpl = self.get_comp_template(seqname, 'comp_template_project')

		if '%' in tpl:
			tpl = tpl % vars(self) # just projectname replaced. refactor coming up

		return tpl

	@property
	def comp_template(self):
		qshot.RAISE_HELL('Deprecated ProjectPaths method')

		return self.get_comp_template()

	def get_layer(self, seqname='', shotname='',
	              layer='master',
	              renderpass='beauty',
	              version=None,
	              framenum=None,
	              custom1='',
	              format='',
	              **discard):
		qshot.RAISE_HELL('Deprecated ProjectPaths method')

		self._log.debug('')
		args = locals().copy()
		del(args['self'], args['discard'])

		if not self._imseq_class:
			import qshot.filesys.projectpaths._deprecated as prpdepr
			self._imseq_class = prpdepr.GetImageSequence(
			                                   projectname = self.projectname,
			                                   seqname = self.seqname,
			                                   shotname = self.shotname,
			                                   step = 'light',
			                                   local = False)

		imseq, info = self._imseq_class.get_image_sequence(get_info=True, **args)
		return imseq


	@property
	def output(self):
		qshot.RAISE_HELL('deprecated (uses footage folder)')
		return Output(self.projectname, self.projectdir, self.seqname, self.shotname)

	@property
	def editorial(self):
		qshot.RAISE_HELL('Deprecated ProjectPaths method')
		return Editorial(self.projectname, self.projectdir, self.seqname,
		                 self.shotname, self.step)
	@property
	def _deprecated_editorial(self):
		return Editorial(self.projectname, self.projectdir, self.seqname,
		                 self.shotname, self.step)

	@property
	def output(self):
		qshot.RAISE_HELL('Deprecated ProjectPaths method')
		qshot.RAISE_HELL('deprecated (uses footage folder)')
		return Output(self.projectname, self.projectdir, self.seqname, self.shotname)

	@property
	def movie_shot(self):
		qshot.RAISE_HELL('Deprecated ProjectPaths method')
		return self.editorial.movie_shot




class Editorial(PATH):
	# Still used by various movie path functions
	_cache = {}
	def __new__(class_, projectname, projectdir, seqname, shotname='', step=''):
		return unicode.__new__(class_, unicode(projectdir + '/editorial'))

	def __init__(self, projectname, projectdir, seqname, shotname='', step=''):
		#qshot.RAISE_HELL('Deprecated ProjectPaths class: Editorial')
		self.root = projectdir + '/editorial'
		self.projectname = projectname
		self.projectdir = projectdir
		self.seqname = seqname
		self.shotname = shotname
		self.step = step
		self.DICT = self.__dict__

	def get_movie_shot(self, seqname='', shotname='', step='', filetype='mov'):
		tpl = ('sequences/{seqname}/shots/{step}/{shotname}_{step}.{filetype}')

		path = PATH(self, tpl.format(seqname = seqname or self.seqname,
		                             shotname = shotname or self.shotname,
		                             step = step or self.step,
		                             filetype = filetype))
		# PROJECT SPECIFIC HACK
		if self.projectname=='knutsen':
			# Movies on Knutsen had different naming, so just search on disk for which movie to return
			seqdir = path.parent
			if seqdir not in  self._cache:
				self._cache[seqdir] = path.parent.files('*mov')
			for mov in self._cache[seqdir]:
				if (shotname or self.shotname) in mov:
					return mov
		else:
			return path

	@property
	def seqdir(self):
		return PATH(self, 'sequences', self.seqname)

	@property
	def shotdir(self):
		return PATH(self.seqdir, 'shots')

	@property
	def movie_shot(self):
		if '' in (self.seqname, self.shotname, self.step):
			print('ERROR: seqname, shotname, step not set')
			return 'ERROR: seqname, shotname, step not set'
		return self.get_movie_shot(self.seqname, self.shotname, self.step)


class OutputPath(Path):
	#def __new__(class_, path, **kwargs):
	#	return unicode.__new__(class_, unicode(projectdir + '/editorial'))

	def __init__(self, path, output, template='', projectname='', projectdir='',
	             root='', step='', seqname='', shotname='',
	             version='', renderpass='', filetype='', **swallow):
		qshot.RAISE_HELL('Deprecated ProjectPaths class: OutputPath')

		self.output = output
		self.projectname = projectname
		self.projectdir = projectdir
		self.root = root
		self.step = step
		self.seqname = seqname
		self.shotname = shotname
		self.version = version
		self.renderpass = renderpass
		# Cannot set `filetype` on Path instance, as that is already a property
		# method on qpath.Path - and obviously `ext` is in use
		self._filetype = filetype
		self.template = template
		Path.filetype

"""
paths = ProjectPaths('kutoppen', 'q001.0', 'q001.0_s001.0', projectdir='X:/kufloppen')
paths.seqdir
Path(u'X:/kufloppen/footage/q001.0')
paths.shotdir
Path(u'X:/kufloppen/footage/q001.0/shots/q001.0_s001.0')
paths.animdir
Path(u'X:/kufloppen/footage/q001.0/anim')
paths.output
<qshot.filesys.projectpaths.projectpaths.Output object at 0x0000000003486C50>
paths.output.render
OutputPath(u'X:/kufloppen/output/render/q001.0/shots/q001.0_s001.0')
paths.output.render_version
"""


class Output(_properties_mixin.Output_PropertiesMixin):
	def __init__(self, projectname, projectdir, seqname, shotname,
	             version=None, renderpass='', filetype=''):
		qshot.RAISE_HELL('Deprecated ProjectPaths class: Output')

		if version is not None and not isinstance(version, (int,long)):
			raise TypeError('version must be int')

		self.projectname = projectname
		self.projectdir = projectdir

		self.template_dir = '{root}/{step}/{seqname}/shots/{shotname}'
		self.template_version = '/v{version:03}/{shotname}_{step}_v{version:03}}-{renderpass}.{filetype}'

		self.seqname = seqname
		self.shotname = shotname
		self.version = version
		self.renderpass = renderpass
		self.filetype = filetype

	def _replace(self, path, root='', seqname='', shotname='',
	             step='', version='', renderpass='', filetype='', **swallow):
		if root or self.root:
			path = path.replace('{root}', root or self.root)
		if seqname or self.seqname:
			path = path.replace('{seqname}', seqname or self.seqname)
		if shotname or self.shotname:
			path = path.replace('{shotname}', shotname or self.shotname)
		if step:
			path = path.replace('{step}', step)
		if version or self.version:
			path = path.replace('{version:03}', '%03d' % (version or self.version))
		if renderpass or self.renderpass:
			path = path.replace('{renderpass}', renderpass or self.renderpass)
		if filetype or self.filetype:
			path = path.replace('{filetype}', filetype or self.filetype)
		return path

	def _args_from_locals(self, locals_):
		args = self.__dict__.copy()
		for k, v in locals_.items():
			if k not in ('self','args','path') and v not in ('', None):
				args[k] = v
		return args

	def get_dir(self, step='', seqname='', shotname=''):
		qshot.RAISE_HELL('Output.get_dir')
		if step.startswith('q'):
			raise qshot.QvistenError('step appears to be a seqname')

		args = self._args_from_locals(locals())
		path = self._replace(self.template_dir, **args)
		return OutputPath(path, output=self, template=self.template_dir, **args)

	#@property
	def get_version(self, step='', seqname='', shotname='',
	                version=None, renderpass='', filetype=''):
		path = self.get_dir(step, seqname, shotname)
		path = str(path) + '/v{version:03}/{shotname}_{step}_v{version:03}-{renderpass}.{filetype}'

		args = self._args_from_locals(locals())
		path = self._replace(path, **args)

		return OutputPath(path, output=self, **args)

	@property
	def root(self):
		if self.projectname=='kutoppen':
			return self.projectdir + '/output'
		else:
			return self.projectdir + '/footage'