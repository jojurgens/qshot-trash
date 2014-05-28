from projectpaths import ProjectPaths, GetImageSequence


'''
meth:get_path_template(projectname, seqname, shotname, step):
	Get the image sequence for a specific pipeline step;
	eg *preview/seq/shot/block, preview/seq/shot/anim/.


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
'''





'''
proxy fullres
movie movie_high movie_web movie_editorial
proxy_left fullres_left proxy_right fullres_right
movie_left movie_right
'''


##def find_latest_version(shot, step, projectpaths=None, db_versions=None):
##	def find_db_versions(self):
##		from qshot.sql.model import Version
##		db_versions = Version.find(
##		    shotdata = [s.data['_sql'] for s in self.shotdata],
##		    step = step
##		)
##
##	projectpaths = projectpaths or GetImageSequence(shot.projectname)
##
##	args = dict(
##	    seqname = shot.seqname,
##	    shotname = shot.code,
##	    step = step,
##	    cut_in = shot.cut_in,
##	    cut_out = shot.cut_out,
##	    #get_template_if_missing = True
##	)
##
##	# get_latest_sucker() finds the latest image sequence. It runs as one
##	# thread, since network speed is the main issue, so multiple threads
##	# probably won't make that much difference
##	version = projectpaths.get_latest_sucker(**args)
##
##	if not version:
##		version = projectpaths.get_placeholder(**args)
##	version._SHOT_OBJ = shot
##
##	return version

##	step      = Column(String(8))
##	status    = Column(String(16))
##	current   = Column(Boolean)
##	source_in = Column(Integer)
##	source_out= Column(Integer)
##	length    = Column(Integer)
##	modified  = Column(DateTime)
##
##	_path      = Column(String(256))
##	_missing_frames = Column(String(2048), info={'join': ','})
##	_missing_frameranges = Column(String(2048))
##	_filetypes = Column(String(32),  info={'join': ','})
##	_id_passes = Column(String(512), info={'join': ','})
##	_passes    = Column(String(512), info={'join': ','})
##	_errors    = Column(String(512), info={'join': '\n'})
##	_versions  = Column(String(512), info={'join': ','})