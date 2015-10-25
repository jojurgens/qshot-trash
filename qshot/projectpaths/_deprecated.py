from qshot.projectpaths.projectpaths import *


class GetImageSequence(ProjectPaths):
	'''
	TOTALLY DEPRECATED!

	Fairly hacky way of guessing image sequences based on file structure only.

	todods;
	getters for image sequence
	take self.seqname or passed seqname etc

	Only used by MovieDrop and Qread (I think)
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


	def get_placeholder(self, seqname='', shotname='', step='', **discard):
		path_template = self.get_path_template(seqname, shotname, step)
		import qshot.projectpaths.projectpaths_scratch as scratch
		return scratch.Version(path_template, placeholder=True)


	def get_image_sequence(self, seqname='', shotname='', step='',
	                       cut_in=None, cut_out=None,
	                       latest_only=False, **discard):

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
		else:
			versions = self.get_versions(imseq_template, latest_only, metadata)

		return versions


	def get_path_template(self, seqname, shotname, step):
		seqname  = seqname  or self.seqname
		shotname = shotname or self.shotname
		step     = step     or self.step
		self.__debug2('')

		if step.lower() == 'take':
			#return '', {'missing':True}
			raise ValueError('take')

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


	def is_version(self, pth):
		return is_version(pth)


	def get_thumbnail(self, seqname='', shotname='', step='',
	                  cut_in=None, cut_out=None, edit_in=None, edit_out=None,
	                  check_exists=True, size=64,
	                  get_source_file=False, return_orig_and_thumb=False, local=None, **swallow):
		return self.paths.get('thumbnail', seqname=seqname,
		                       shotname=shotname, step=step)
	# deprecated a shitload


	def get_step_specific(self, seqname, shotname, step, version):
		if 'image_sequence_' + step in self.paths: # ie 'image_sequence_animatic'
			pth = self.get(('image_sequence_' + step),
			                seqname=seqname, shotname=shotname, step=step, version=version)
		else:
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
		raise Exception("s.data['_sql']")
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



##	if check_exists and not PATH(path).exists():
##		path = '{projectdir_}/assets/'
##		if not PATH(path).exists():
##			return ''
##	pathx = path + '{type}/{subtype}/'
##	if check_exists and not PATH(pathx).exists():
##		pathx = path + '{type}/'
##	path = pathx
##
##	path += '{code}/'
##	return path.format(**locals()) # unicode errors

##if __name__=='__main__':
##	from qshot.sql.model import Project, Asset
##	project = Project.find_one(Project.code=='pelle2')
##	asses = Asset.query().filter(Asset.project==project).all()
##	for ass in asses:
##		prinxt ass, assetdir(ass.extract(), True)
##	prinxt assetdir({'type':'char','subtype':'main','code':'pelle',
##	          'project': {'code':'pelle2',
##	                      'project_type': 'feature'}})
##
##	tm = time.time()
##	prp = ProjectPaths('pelle2', 'q002.0', 's002.0_s001.0')
##	prp = ProjectPaths('pelle2')
##	prinxt prp.get('seqdir')
##	prinxt prp.get('shotdir')
##	prinxt time.time() - tm
##	test()