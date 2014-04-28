import os, time
import datetime as dt

import qshot.config as CONFIG
import qshot.lib.helpers as hlp
from qshot.lib.dicts import odict, sdict
from qshot.lib.qpath import Path
import qshot.loggers as loggers
import qshot.lib.qpath.imseq as imseq


import projectpaths_template as tpl
import _properties_mixin

if CONFIG.reload_scripts: reload(tpl)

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
##	def __init__(self, *args, **kwargs):
##		Path.__init__(self, *args)
##		vars(self).update(kwargs)

#class ProjectPaths(sdict, _properties_mixin.ProjectPaths_Properties_mixin):
class ProjectPaths(sdict):
	if LOGGING:
		__debug = loggers.register_logger('qshot.projectpaths.ProjectPaths').debug

	template_class = tpl.Template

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
	             **kwargs):
		#self.__debug('')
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
##		else:
		self.template = self.template_class()

		self.projectname =  projectname
		self.seqname =  seqname
		self.shotname = shotname
		self.assetname = assetname
		self.step = step
		self.version = version
		self.size = size
		self.asset_type = ''
		self.asset_category = ''

		self._projectdir = projectdir
		if not projectdir:
			self._projectdir = tpl.get_projectdir(self.projectname, '', unc=unc)

		self.project_type = project_type or ''
		self.local = False

		#self.template = self.get_template(template)
		self.paths = self.template.paths

		self._imseq_class = None

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)

# WHAT THE FUCK IS THE POINT!
##	def get_template(self, template):
##		template = template or tpl.Template()
##		return template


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


##	def get_local_path(self, path, check_exists=False):
##		'''linux shit
##		Path(LOCAL_MIRROR, '////'+str(path).split(':')[0] + str(path).split(':')[1])
##		Path(u'\\\\\\\\N\\pelle2\\footage\\q002.0\\shots\\q002.0_s001.0\\output_anim\\block\\q002.0_s001.0_block.1001.jpg')
##		Path(LOCAL_MIRROR, '//'+str(path).split(':')[0] + str(path).split(':')[1])
##		Path(u'\\\\N\\pelle2\\footage\\q002.0\\shots\\q002.0_s001.0\\output_anim\\block\\q002.0_s001.0_block.1001.jpg')
##		Path(LOCAL_MIRROR, '/'+str(path).split(':')[0] + str(path).split(':')[1])
##		Path(u'/N/pelle2/footage/q002.0/shots/q002.0_s001.0/output_anim/block/q002.0_s001.0_block.1001.jpg')
##		'''
##		try:
##			local_file = Path(LOCAL_MIRROR, str(path).split(':')[0] + str(path).split(':')[1])
##			if check_exists and not local_file.exists():
##				return Path(path)
##			return local_file
##		except:
##			return Path(path)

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
		#what = kwargs.pop('what', 'image_sequence_%s' % kwargs['step'])
		#try:
		pth = self._get(**kwargs)
		#except:
		#	return ''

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
##		if not any([x for x in [values['seqname'], values['shotname'],
##		                        values['shotname']] if not x.endswith('MISSING')]):
##			raise ValueError('Not enough data. Need seqname, shotname or assetname to be defined')

		return values


##	def get_framenums(self, step, cut_in, cut_out, edit_in, edit_out, padded=False):
##		if step=='animatic':
##			#if edit_in and edit_out
##			start, end = edit_in, edit_out
##		else:
##			start, end = cut_in, cut_out
##		if padded:
##			return str(start).zfill(PADDING), str(end).zfill(PADDING)
##		else:
##			return start, end
##
##	def get_audio_shot(self, seqname='', shotname='', head=0, tail=0, local=False, **swallow): # make this private?
##		self.__debug2('')
##		pth = self.paths['audio_shot']
##		pth = self._get('audio_shot', seqname, shotname)
##		if local:
##			pth = self.get_local_path(pth)
##		return Path(pth % (head, tail))
##
##	def get_movie(self, seqshot, seqname='', shotname='', step='',
##	              get_info=True, **discard):
##		self.__debug('')
##		args = {'seqname':seqname, 'shotname':shotname, 'step':step}
##		movie = self._get('movie_shot', **args)
##		return Movie(movie, metadata=args)


	def get_compfile(self, seqname='', shotname='', version='VERSION', check_disk=True):
##		if not version and check_disk:
##			version = 'VERSION'
##		else:
##			ve
		template = self._get('compfile', seqname, shotname, version=version)
		template = Path(template)

		if version in ('', None, 'VERSION') and check_disk:
			match_str = template.name.str.replace('VERSION', '*')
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
		if self.projectname!='pelle2':
			raise ValueError('Only works with pelle2 for now')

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
			self._imseq_class = GetImageSequence(
			                          projectname=self.projectname,
			                          seqname=self.seqname,
			                          shotname=self.shotname,
			                          step='light',
			                          local=False)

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
##				print k.ljust(20), str(p.exists()).ljust(8), p
		return paths


class GetImageSequence(ProjectPaths):
	'''Fairly hacky way of guessing image sequences based on file structure only.

	todods;
	getters for image sequence
	take self.seqname or passed seqname etc
	'''
	__debug = loggers.register_logger('qshot.projectpaths.GetImageSequence').debug
	__debug2 = loggers.register_logger('qshot.projectpaths.GetImageSequence').warn

	def __init__(self, projectname='', seqname='', shotname='', step='',
	             cut_in=None, cut_out=None, local=False):
		self.__debug2('')
		self.__dict__ = locals()

		self.initial_args = locals().copy()
		del(self.initial_args['self'])

		self.projectname = projectname  or 'PROJECTNAME_MISSING'
		self.seqname     = seqname  or 'SEQNAME_MISSING'
		self.shotname    = shotname or 'SHOTNAME_MISSING'
		self.step        = step     or 'STEP_MISSING'
		self.cut_in      = cut_in
		self.cut_out     = cut_out

		del(self.self)
		self.pending = []

		args = dict(
	        projectname = self.projectname,
	        project_type = 'feature',
	        cut_in = '#',
	        seqname = seqname or 'SEQ',
	        shotname = shotname or 'SHOT',
	        step = step or 'STEP',
	        imseq_separator = '_',
	    )

		self.paths = ProjectPaths(**args)
		self._projectpaths = ''
		self.missing_thumbnails = []

	def get_projectdir(self, local=None):
		self.__debug2('')
		local = (local is not None) and local or self.local
		return tpl.PROJECTPATHS.get(self.projectname, 'PROJECTNAME_MISSING/')


	def get_latest_sucker(self, seqname='', shotname='', step='',
	                      cut_in=None, cut_out=None):
		#self.__debug('')
		args = dict(seqname=seqname, shotname=shotname, step=step,
		            cut_in=cut_in, cut_out=cut_out,
		            latest_only=True)
		versions = self.get_image_sequence(**args)

		if versions:
			return versions[-1] # first or last?
		return []
##		if get_template_if_missing:
##			return self.get_placeholder(seqname, shotname, step)

##		elif get_template_if_missing:
##			path_template = self.get_path_template(seqname, shotname, step,
##		                                        cut_in, cut_out)
##
##			metadata = {'seqname': seqname  or self.seqname,
##		                'shotname':shotname or self.shotname,
##		                'step':    step     or self.step,
##		                'cut_in': cut_in, 'cut_out':cut_out}
##			files = [path_template % f for f in range(cut_in, cut_out+1)]
##
##			return imseq.ImseqPlaceholder(files,
##			                              path_template = path_template,
##			                              metadata = metadata)
##		return None

	def get_placeholder(self, seqname='', shotname='', step='', **discard):
		path_template = self.get_path_template(seqname, shotname, step)
		import qshot.projectpaths.projectpaths_scratch as scratch
		return scratch.Version(path_template, placeholder=True)


	def get_image_sequence(self, seqname='', shotname='', step='',
	                       cut_in=None, cut_out=None,
	                       latest_only=False, **discard):
##		if 'latest_only' in discard:
##			raise Exception('decrepated latest_only')
##		if 'middle_frame' in discard:
##			raise Exception('decrepated middle_frame')
##		if 'local' in discard:
##			raise Exception('decrepated local')
##		if 'get_info' in discard:
##			raise Exception('decrepated get_info')
		if not discard.get('suck'):
			123

		imseq_template = self.get_path_template(seqname, shotname, step)

		metadata = {'seqname': seqname  or self.seqname,
		            'shotname':shotname or self.shotname,
		            'step':    step     or self.step,
	                'cut_in': cut_in,
		            'cut_out':cut_out}
		del(seqname, shotname)

		if self.projectname=='solan':
			# HACK SHIT FUCK oh no no no
			# TODFO: jpg, jpeg, png proxy option
			imseq_template = imseq_template.replace('.png', '.jpeg')

		if step=='block': # pelle hack
			versions = []
##			[imseq.Imseq(imseq_template % cut_in,
##			                        template=imseq_template,
##			                        metadata=metadata)]
		else:
			versions = self.get_versions(imseq_template, latest_only, metadata)

		return versions
##			if isinstance(version, list):
##				raise TypeError('oh come on')
##			if version:
##				return version
##			else: # do we ever get here? get_versions just returns empty version I think if nothing found
##				return imseq.Imseq(imseq_template, missing=True)

##		else:
##			imseq_path = (imseq_template, (imseq_template % cut_in))[cut_in is not None]
##			return [imseq.Imseq(path=imseq_path)]

	def get_path_template(self, seqname, shotname, step):
		seqname  = seqname  or self.seqname
		shotname = shotname or self.shotname
		step     = step     or self.step
		self.__debug2('')

		if step.lower() == 'take':
			#return '', {'missing':True}
			raise ValueError('take')

		#cut_in =  [cut_in, self.cut_in][cut_in is None]
		#cut_out = [cut_out, self.cut_out][cut_out is None]

		imseq_template = self.get_step_specific(
		    seqname, shotname, step, version='VERSION')

		return imseq_template


	def get_versions(self, imseq_tpl, latest_only, metadata=None):
		'''Fairly brute force way of finding rendered image sequences, where the
		only thing we know for certain is the main render output folder'''

		renderdir = Path(imseq_tpl.split('/VERSION/')[0])

		# Get all subfolders of renderdir - use those that match version folder rules
		render_subdirs = []
		version_names = []
		versions = []
		found_latest = False

		if renderdir.exists():
			render_subdirs = [rd for rd in renderdir.dirs() if self.is_version(rd)]
			render_subdirs.reverse() # let's hope they're alphabetized; start with latest one
			version_names = [str(rd.name) for rd in render_subdirs]
			del(rd)

		versions = []

		for subdir in render_subdirs:
			#f, version_name = str(subdir.name)
			files = [f for f in subdir.listdir() \
			         if any([f.split('.')[-1].lower() in FILETYPES])]

			if not files:
				# report empty version dirs here
				continue

			import qshot.lib.qpath.imseq as qpath_imseq
			import qshot.projectpaths.projectpaths_scratch as scratch
			#reload(scratch)

			imseqs = qpath_imseq.find_sequences(files)

			versions_in_this_dir = qpath_imseq.find_versions(imseqs,
			                                    missing=False,
			                                    metadata=metadata,
			                                    template = imseq_tpl,
			                                    version_class = scratch.Version)
			if len(versions_in_this_dir)>1:
				print 'more than one version in',subdir

			if versions_in_this_dir:
				versions.append(versions_in_this_dir[0])

				if latest_only:
					return versions

		return versions

##
##			for f in files:
##				# for rendered files, we can't be sure if the lowres version
##				# is png or jpg. Just guess based on the first encountered
##				# png or jpg file
##				# todo: What about other formats?
##
##
##
##				if f.split('.')[-1].lower() in FILETYPES: # oh fuck me then
##					# Qvisten hack to deal with id pass names from Arnold
##					# ensure that last character before extension is a frame number
##					chunks = f.split('.')
##
##					# pelle/arnold only:
##					if all([x.isdigit() for x in chunks[-2]]):
##						# this is the newest version we've found, so just return that
##						# unless we wanna get all
##						versions.append(imseq.Imseq(f,
##						                             template = imseq_tpl,
##						                             missing = False,
##						                             files = files,
##						                             _where = 'get_versions 2',
##						                             metadata = metadata,
##						                             version_name = str(subdir.name),
##						                             #version_names = version_names,
##						                             #latest=True
##						                             ))
##						if latest_only:
##							break
##					del(f,x,chunks)
##
##		#if latest_only:
##		#if versions:
##		return versions




	def is_version(self, pth):
		return is_version(pth)

	def get_thumbnail(self, seqname='', shotname='', step='',
	                  cut_in=None, cut_out=None, edit_in=None, edit_out=None,
	                  check_exists=True, size=64,
	                  get_source_file=False, return_orig_and_thumb=False, local=None, **swallow):
		return self.paths.get('thumbnail', seqname=seqname,
		                       shotname=shotname, step=step)
	# decrepated a shitload


	def get_step_specific(self, seqname, shotname, step, version):
		'''Get the image sequence for a specific pipeline step;
		eg *preview/seq/shot/block, preview/seq/shot/anim/.
		'''

		"""
		By default, all pipeline steps will follow the same folder structure,
		so we just use one standard path template and insert the 'anim', 'light',
		'render' etc

		For example, parsed template may be: ::

		  edit_paths['image_sequence'] = project/footage/seq1/shot2/preview/STEP

		Which is used as ::

		  project/footage/seq1/shot2/preview/block
		  project/footage/seq1/shot2/preview/anim
		  project/footage/seq1/shot2/preview/comp

		But we can use completely different paths for certain steps if we want to,
		by using separate edit_paths for those steps:

		  >>> edit_paths['image_sequence_animatic']
		  'project/animatic/seq1/shot2/playblast'
		"""
		if 'image_sequence_' + step in self.paths: # ie 'image_sequence_animatic'
			pth = self.get(('image_sequence_' + step),
			                seqname=seqname, shotname=shotname, step=step, version=version)
			#pth = self.paths['image_sequence_' + step]
		else:
			#pth = self.paths['image_sequence'].replace('STEP', step)
			pth = self.get(('image_sequence'),
			                seqname=seqname, shotname=shotname, step=step, version=version)
		return pth

	def set(self, projectname='', seqname='', shotname='', step=''):
		self.projectname = projectname or self.projectname
		self.seqname = seqname or self.seqname
		self.shotname = shotname or self.shotname
		self.step = step or self.step


def find_versions(shot, step, projectpaths=None, db_versions=None):
	def find_db_versions(self):
		from qshot.sql.model import Version
		db_versions = Version.find(
		    shotdata = [s.data['_sql'] for s in self.shotdata],
		    step = step
		)

	projectpaths = projectpaths or GetImageSequence(shot.projectname)

	args = dict(
	    seqname = shot.seqname,
	    shotname = shot.code,
	    step = step,
	    cut_in = shot.cut_in,
	    cut_out = shot.cut_out,
	    #get_template_if_missing = True
	)

	# get_latest_sucker() finds the latest image sequence. It runs as one
	# thread, since network speed is the main issue, so multiple threads
	# probably won't make that much difference
	version = projectpaths.get_latest_sucker(**args)

	if not version:
		version = projectpaths.get_placeholder(**args)
	version._SHOT_OBJ = shot

	return version



def test():
	prp = ProjectPaths('pelle2', 'q002.0', 'q002.0_s001.0', step='comp')

	print prp.get('image_sequence_comp')
	prp.get('image_sequence_comp')
	print prp.get('image_sequence_comp', format='exr')
	prp.get('image_sequence_comp', format='exr')
	print prp.get('image_sequence_comp', format='exr', framenum=12)
	print prp.get('image_sequence_comp', format='exr', framenum=12)

	#assert prp.get('image_sequence_comp') == prp.get_image_sequence()

	assert prp.get('image_sequence_comp') ==\
	       'N:/pelle2/footage/q002.0/shots/q002.0_s001.0/output_comp/v001/q002.0_s001.0_comp_v001.%04d.jpeg'

	assert prp.get('image_sequence_comp', format='exr') ==\
	       'N:/pelle2/footage/q002.0/shots/q002.0_s001.0/output_comp/v001/q002.0_s001.0_comp_v001.%04d.exr'

	assert prp.get('image_sequence_comp', framenum=12) ==\
	       'N:/pelle2/footage/q002.0/shots/q002.0_s001.0/output_comp/v001/q002.0_s001.0_comp_v001.0012.jpeg'



	import qshot.shotlist
	cachefiles = sdict([(f.stem, f) \
	                    for f in qshot.shotlist.get_sequence_cachefiles('pelle2')])
	help(f)
	for seq in cachefiles.keys():
		shotlist = qshot.shotlist.ShotList(
		                         projectname='pelle2',
		                         datafile=cachefiles[seq],
		                         seqname = seq, # lame'o
		                         datasource = 'maya' # lame'o
		)
		for shit in shotlist:
			shit.latest_only('light')


if __name__=='__main__':
	tm = time.time()
	prp = ProjectPaths('pelle2', 'q002.0', 's002.0_s001.0')
	print prp.get('seqdir')
	print prp.get('shotdir')
	print time.time() - tm
##	prp.get_comp_template()
##
##	prp = ProjectPaths('pelle2', 'q002.0')
####	print 'comp_template_project', prp.comp_template_project
####	print 'comp_template_seq    ', prp.comp_template_seq
####
####	print 'comp_template_project', prp.comp_template_project
####	print 'comp_template_seq    ', prp.comp_template_seq
##
##	print 'comp_template_project', prp.get_comp_template(what='comp_template_project')
##	print 'comp_template_seq    ', prp.get_comp_template(what='comp_template_seq')
##	print 'comp_template        ', prp.get_comp_template()
##
##	print 'comp_template_project', prp.get_comp_template(what='comp_template_project')
##	print 'comp_template_seq    ', prp.get_comp_template(what='comp_template_seq')
##	print 'comp_template        ', prp.get_comp_template()
##
##	import qshot.shotlist as shotlist
##	#seqnames = shotlist.get_sequences('pelle2')
##	shotl = shotlist.ShotList('pelle2', seqname='q034.0')
##	for shot in shotl.shots:
##		compfile = shot.projectpaths.get_compfile()
##		print shot.name, shot.paths.get_compfile()
##
##	prp = ProjectPaths('pelle2')
##	prp.get_compfile(shotname='q034.0_s001.0')
##
##	seqs = {}
##	for seqname in seqnames:
##		seq = shotlist.ShotList(projectname='pelle2', seqname=seqname,
##		                        datasource='maya',
##		                        step = 'light',
##		                        get_image_sequence=True)
##		seqs[seqname] = [s.image_sequence_info for s in seq]
##
##	seqs
##



