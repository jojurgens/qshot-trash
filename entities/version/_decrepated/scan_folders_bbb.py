


##		# @projectspecific
##		def is_solan_take(name):
##			take_layers = ['animation', 'animation2', 'bgplate', 'bgplate2', 'cleanplate',
##					       'denoise', 'fgplate', 'fgplate2', 'light', 'moco', 'timelapse',
##					       'xsheets']
##			try:
##				chunks = name.split('_')
##				if not chunks[2].startswith('t') and not all([x.isdigit() for x in chunks[2][1:]]):
##					return False
##				if chunks[3] not in take_layers:
##					return False
##				chunks[4] = chunks[4].split('.')[0]
##				if not chunks[4].lower()[0]=='x' and not all([x.isdigit() for x in chunks[4][1:]]):
##					return False
##			except:
##				# different naming convention; let's just assume it isnt't a  take
##				return False
##			return True
##
##		assert is_solan_take('q001.0_s001.0_t002_animation_X1.jpg')
##		assert is_solan_take('q001.0_s001.0_t001_cleanplate_X3')
##		assert not is_solan_take('q001.0_s001.0_animation_X1')
##		assert not is_solan_take('q001.0_s001.0_comp')
##
##
##		# @projectspecific
##		def SOLAN_extract_version(self,  imseqs,
##				                  metadata=None, version_class=None):
##			_debug(str(locals()))
##			if not imseqs:
##				raise ValueError('no imseqs')
##			if not isinstance(imseqs, (list,tuple)):
##				raise TypeError('imseqs')
##
##			parentdirs = [os.path.dirname(imq.files[0]) for imq in imseqs]
##			if len(set(parentdirs))>1:
##				raise ValueError('one folder at a time, thank you')
##
##			if isinstance(imseqs[0], basestring):
##				# user must have passeed list of files, not list of Imseqs
##				imseqs = extract_sequences(imseqs, **kwargs)
##
##			# solan CODE: shotname, parentdir, self.step
##			# solan NAME: name of parentdir; usually v001 etc
##			NAME = os.path.basename(parentdirs[0])
##			CODE = '%s-%s-%s' % (metadata['shotname'], metadata['self.step'], NAME)
##
##			#import qshot.naming as nm+
##			is_take, wrong_name, wrong_shot = False, False, False
##
##			for imq in imseqs:
##				if any([is_take, wrong_name, wrong_shot]):
##					break
##				basename = os.path.basename(imq.files[0])
##				if is_solan_take(basename):
##					is_take = True
##				elif not qversion.is_versionname(basename):
##					qversion.is_versionname(CODE)
##					wrong_name = True
##
##				if not basename.startswith(metadata['shotname']):
##					# this assumes that name SHOULD start with shotname.
##					# Wont work with different naming conventions.
##					# todo: Move to qconig.nameing
##					wrong_shot = True
##
##			# CREATE VERSION
##			version = qversion.FileSystemVersion(CODE, NAME, imseqs, metadata=metadata)
##
##			if is_take:
##				version.errors.append('#1:Footage is take') # name, priority
##			if wrong_name:
##				version.errors.append('#3:Wrong version name') # name, priority
##			if wrong_shot:
##				version.errors.append('#2:Wrong shot name')
##
##			return version



import os, sys, time
import datetime as dt
import socket
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
	if os.path.basename(x)=='':
		raise Exception('cant find qshot directory')
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.lib.qpath import Path
import qshot.lib.qpath.pathstr as pathstr
import qshot.lib.qpath.imseq as qpath_imseq
import qshot.projectpaths
import qconfig.environment
import qscripts_config as qsconfig
import qshot.entities.version.version as qversion
import qshot.sql.model as m


from qshot.loggers import register_logger
_debug = register_logger('qshot.entities.version.version').debug

def LOG(text, prnt=False):
	try:
		if prnt:
			print text
	except UnicodeEncodeError:
		print 'unicode waffles'
# qvisten specific. This changes depending on whether this is run on network
# or directly on server
FEATURE_ROOT = ['N:/', 'D:/feature/'][socket.gethostname().lower()=='qfile01']

FILETYPES = ('exr', 'dpx', 'jpg', 'jpeg', 'png') #  todo: move to config

WRITE_CACHE = False
READ_CACHE = False
CACHEDIR = r'G:\sync\SkyDrive\pipeline\qscripts\qscripts_jj2\db\solan_files'
if not os.path.exists(CACHEDIR):
	CACHEDIR = r'S:\pipeline\qscripts\qscripts_jj2\db\solan_files'

EMPTY_DIRS = []
TOO_SHORT = []


MOVIE_DIR = r'N:\solan\dailies\2013-05-27'

# ------------------------------------------------------------------------------

def find_renderdirs(projectname, seqname, shotname, step, path_template='',
                    proper_versions_only=False):
	'''Finds all renderdirs for given shot on disk.'''

	shotnum = shotname.split('_')[-1] # bbb
	renderdir = Path(r'S:\pipeline\qshot_test_projects\big_buck_bunny\output\08_a-team\%s\%s'\
	           % (shotnum, step.upper())) # bbb
	if not renderdir.exists():
		# parent of version dir doesnt exist, abort
		return

	render_subdirs = renderdir.dirs()
	if proper_versions_only: # yes if comp?
		render_subdirs = [rd for rd in renderdir.dirs() \
		                  if qversion.is_versionname(rd.name.lower())]

	return render_subdirs


def find_versions_on_disk(projectname, seqname, shotname, step,
                          cut_in=None, cut_out=None,
                          path_template='',
                          proper_versions_only=False,
                          minimum_length = 6, # project config
                          get_dates=True,
                          get_size=True,
                          prnt=True):
	metadata = {'projectname':projectname,'seqname':seqname,'shotname':shotname,
	            'cut_in':cut_in,'cut_out':cut_out,
	            'path_template':path_template,'step':step}
	_debug(str(metadata))

	render_subdirs = find_renderdirs(projectname, seqname, shotname,
		                                 step, path_template, proper_versions_only)
	if not render_subdirs:
		return

	versions = []

	for i, subdir in enumerate(render_subdirs): # loop through the renderdirs that were discovered by find_renderdirs()
		LOG('\nscanning %i of %i subdirs: %s' \
			% (i+1, len(render_subdirs), subdir), prnt=prnt)
		files = subdir.files()

		if not files:
			# Add to list of too short imseqs. This isnt't returned; deal with it yourself
			#prinxt 'empty:', subdir
			EMPTY_DIRS.append(subdir)
			continue

#		imseqs = None
##		if len(files) < minimum_length: # run through the files that we've fiund in the rendrdir, and try to extract image sequences from them
##			# Skip very short image sequences. If we KNOW the length of the shot, and it is indeed that short, include it anyway.  ##seqs unless shot really is that short
##			## Note that we may not necessarily KNOW the length of the shot,
##			## so can't always check for that
##			# TODO: Count proxy and fullres separately to decide what's too short?
##			if (cut_in is not None and cut_out is not None)\
##			   and cut_out - cut_in < minimum_length:
##				imseqs = qpath_imseq.extract_sequences(files, minimum_length=1)
##			else:
##				prinxt 'too short (%i): %s' % (len(files), subdir)
##				# Add to list of too short imseqs.
##				# This isn't returned by function; deal with it yourself
##				TOO_SHORT.append((subdir, files))

		# extract image sequences from list of files
		imseqs = qpath_imseq.extract_sequences(files,
	                                           minimum_length=minimum_length,
	                                           get_size=get_size,
	                                           get_date=get_dates)

		if not imseqs:
			#LOG('no imseqs found (%i files)'  % len(files))
			continue

		version = extract_version(projectname, step, imseqs, metadata)

		if version:
			versions.append(version)
			message = ('%s: %i files - fullres: %i, proxy: %i' \
			           % (version.code, len(files),
			              version._fullres and len(version._fullres[0].files) or 0,
			              version._proxy   and len(version._proxy[0].files)   or 0))
			print message
			LOG(message)
	# emnsure alphabetical order matches chronological (silly?)
	versions_by_name = sorted(versions, key=lambda v: v.code)
	versions_by_date = sorted(versions, key=lambda v: v.dates['newest'])

	if versions_by_name != versions_by_date:
		for v in versions:
			v.errors.insert(0, '#1:Date mismatch')

	return versions


def extract_version(projectname, step, imseqs, metadata=None,
                          version_class=None,
                          get_passes=True,
                          is_qvisten_arnold=False):
	'''Extracts versions from a list of image sequences (``qpath.imseq.Imseq``),
	or a list of files.

	Returns a list of `qpath.imseq.FileSystemVersion`` objects, unless an alternate
	``version_class`` is passed.

	This function handles passes and id passes correctly for Pelle2
	'''
	# We are assuming that the current folder only contains ONE version for ONE shot
	# TODO: Handle multiple versions per folder?

	#_debug(str(locals())) unicode!
	if not imseqs:
		raise ValueError('no imseqs')

	if not isinstance(imseqs, (list,tuple)):
		raise TypeError('imseqs')

	# Make sure that all passed file belong to the same folder
	parentdirs = [os.path.dirname(imq.files[0]) for imq in imseqs]
	if len(set(parentdirs))>1:
		raise ValueError('All image sequences must belong to the same folder')
	del(parentdirs, imq)

	if isinstance(imseqs[0], basestring):
		# User must have passed list of files, not list of Imseqs
		raise TypeError('Expected list of image sequences; got list of strings')

	name = os.path.basename(os.path.dirname(imseqs[0].files[0]))

	#if any(['beauty' in f for f in and step=='render']):
	if is_qvisten_arnold:
		version = _extract_version__qvisten_arnold(get_passes, imseqs, step, projectname, metadata, name)

	else:
		# TODO code getter
		code, name = get_code(imseqs, metadata, step)
		version = qversion.FileSystemVersion(code, name, imseqs, metadata=metadata)

	if not version.equal_length:
		# TODO: Missing frames when length mismatch
		version.errors.append('#1:Fullres/proxy different length')

	if version.overshoot:
		version.errors.append('#2:Too many frames')

	return version

def get_code(imseqs, metadata, step):
	pth = Path(imseqs[0].files[0])
	daddy, filename = pth.parent.name, pth.splitnum()[0].name
	if filename.endswith('.'):
		filename = filename[:-1]
	code = filename
	if daddy in filename or filename in daddy:
		code = filename
	else:
		code = '%s (%s)' % (filename, daddy)

	if metadata['shotname'] not in code:
		code = metadata['shotname'] + '_' + code
	if step.lower() not in code.lower():
		code += '_'+step

	name = daddy # ha ha ha
	return code, name

def _extract_version__qvisten_arnold(get_passes, imseqs, step, projectname, metadata, name):
	if get_passes:
		# Qvisten specific - extract render passes based on file name
		imseqsss = imseqs[:]
		id_passes, render_passes, beauty = _qvisten_extract_passes(imseqs)
		if not id_passes and not render_passes and not beauty:
			# N:/pelle2/footage/q029.0/shots/q029.0_s012.0/output_render/incoming/q029_s012_campfire_tk02.zip
			# N:/pelle2/footage/q029.0/shots/q029.0_s009.0/output_render/FX_campfire_tk02/q029_s009_campfire_lookDev_tk02.2901.tga
			imseqs # completely wrong thing
		else:
			imseqs = beauty
	else:
		id_passes, render_passes, beauty = None, None, imseqs

	# Extract Version.code from the beauty pass or the *first* image sequence.
	reload(qpath_imseq)
	#try:
	code = qpath_imseq.get_code_from_filepath(projectname, step,
	                                          metadata['shotname'],
	                                          imseqs[0].files[0])

	if not beauty:
		# probably some strangely named shot, so use whichever files were found
		beauty = imseqs[0]
	version = qversion.FileSystemVersion(code, name, imseqs,#todo: what if more beauties
	                                     metadata=metadata)
	return version

def _qvisten_extract_passes(imseqs):
	#_debug(str(locals()))
	def get_pass(f):
		type = ''
		chunks = f.split('.')
		# pelle id passes are always '
		if chunks[-1]=='png' and all([x.isdigit() for x in chunks[-3]]): # name.num.ext
			return 'id_pass', chunks[-2]
		else:
			passname = chunks[-3].split('-')[-1]
			self.passes.setdefault(passname, {})
			self.passes[passname].setdefault(chunks[-1], [])
			self.passes[passname][chunks[-1]].append(f)

	id_passes, render_passes, beauty = None, None, None
	if any(['beauty' in imq.name for imq in imseqs]):
		id_passes = {}
		render_passes = {}
		beauty = []

		for imq in imseqs:
			chunks = imq.files[0].split('.')
			# pelle id passes are always '
			if chunks[-1]=='png' and all([x.isdigit() for x in chunks[-3]]): # name.num.ext
				id_passes.setdefault(chunks[-2], [])
				id_passes[chunks[-2]].append(imq)
			else:
				passname = chunks[-3].split('-')[-1]
				if passname=='beauty':
					beauty.append(imq)
				else:
					render_passes.setdefault(passname, [])
					render_passes[passname].append(imq)
	return id_passes, render_passes, beauty


def save_versions(versions_on_disk, db_versions):
	_debug(str(locals()))
	from qshot.sql.model import Version, Media

	# don't log events when creating versions/media
	# todo: do create events for updates, and maybe the insert
	import qshot.sql.events
	qshot.sql.events.NO_EVENTS = True

	def setval(key, imseq, media):
		current_value = getattr(imseq, key, None)
		if hasattr(media, key)\
		   and getattr(imseq, key) != media[key]:
			setattr(media, key, current_value)

	db_versions = db_versions or {}
	__new_versions = {}

	if not isinstance(db_versions, dict):
		db_versions = dict((v._path, v) for v in db_versions)

	#shot_ids = [v.metadata['shot']['id'] for v in versions_on_disk]
	for v in versions_on_disk:
		if v._placeholder:
			continue

		# look for identical vesions that already exist in the db
		# if found, only update the media
		# TODO: CHECK THIS
		db_version = db_versions.get(v.path_base)

		MEDIAS = []

		for type, imseqs in (('proxy', v._proxy),('fullres', v._fullres)):
			for imseq in imseqs:
				media_code = v.code+ '(%s)' % type
				media = Media(code = media_code,#+ '-' + type,
							  age_difference= imseq['dates']['age_difference'].seconds,
							  checked       = dt.datetime.now(),
							  days          = len(imseq['dates']['days']),
							  end           = imseq.end,
							  length        = imseq.length,
							  _missing_frames=str(imseq.frameranges['missing_frames']),
							  missing_frameranges = imseq.frameranges['missing_frameranges_str'],
							  oldest        = imseq['dates']['oldest'],
							  newest        = imseq['dates']['newest'],
							  padding       = imseq.padding,
							  path_root     = imseq.path_root,
							  path_base     = imseq.path_base,
							  path_full     = imseq.path_full,
							  #project       = v._SHOT_OBJ.project,
							  #shot          = v._SHOT,
							  start         = imseq.start,
							  size          = imseq.size,
							  type          = imseq.type
				              #shot          = v._SHOT_OBJ,
							  #checked   = imseq['dates']['checked'],
							  )
				try:
					media.project = v._SHOT_OBJ.project
					media.shot = v._SHOT_OBJ
				except:
					pass
				dt.timedelta

				MEDIAS.append(media)

		# todo: look for missing viewables

		if db_version:
			e = None
			# already have version; only update viewables if they have changed
			#existing_viewables = sorted([e.code for e in db_version.media])
			#medias_current  = sorted([e.code for e in medias])

			# only set version.media if the new list is different from the old one
			if sorted([e.code for e in db_version.media])\
			   != sorted([e.code for e in medias]):
				db_version.media = medias
			del(e)

			db_version.updated_at = dt.datetime.now()
		else:
			# create new version
			version_args = dict(code = v.code,
						        name = v.name,
						        age_difference= v.dates['age_difference'],
						        #checked       = dt.datetime.now(),
						        days          = len(v.dates['days']),
						        source_out    = v.end, # clean up!
						        equal_length  = v.equal_length,
						        _errors       = v.errors,
						        _filetypes    = v.filetypes,
						        _id_passes    = sorted(v.id_passes.keys()),
						        length        = v.length,
						        media         = MEDIAS,
						        missing_frameranges = v.missing_frameranges,
						        oldest        = v.dates['oldest'],
						        overshoot     = (v.overshoot,None)[v.metadata['projectname']=='solan'],
						        newest        = v.dates['newest'],
						        path_root     = v.path_root,
						        path_base     = v.path_base,
						        path_full     = v.path_full,
						        _render_passes= sorted(v.render_passes.keys()),
						        source_in     = v.start,
						        size          = v.size,
						        step          = v.step,
						        #type          = v.type
						        shot          = v._SHOT_OBJ,
						        project       = v._SHOT_OBJ.project
						        )

			version = Version(**version_args)
			__new_versions[v.code] = v, version, MEDIAS
			Version.session.add(version)
			for med in MEDIAS:
				med.version = version

		Version.session.commit()
		e = version.errors



def get_media_by_seq(prnt=True):
	"""Ask for all media to speed things up. Version.media is late eval lazy shit,
	so asking for that on each shot will hammer the database to death

	Todo: maybe use options
	"""
	tm = time.time()
	med, media_by_seq = None, {}
	#medias = m.Media.query().filter(m.Media.project==project).all()
	medias = m.Media.query().all()
	for med in medias:
		media_by_seq.setdefault(med.shot.sequence.code, [])
		media_by_seq[med.shot.sequence.code].append(med)
	if prnt:
		print 'get_media_by_seq(): %i rows - %s seconds' \
		      % (sum([len(med) for med in media_by_seq.values()]), round(time.time()-tm))
	return media_by_seq


#MEDIA_BY_SEQ = {}
#MEDIA_BY_SEQ = get_media_by_seq()

def scan_sequence(seq, step):
	if not isinstance(seq, m.Sequence):
		raise TypeError('not isinstance(seq, m.Sequence)')

	tm = time.time()
	#shot_ids = [s.id for s in seq.shots]
	#delete_versions = [] # requires lazy subquery
	#delete_medias = [] # requires lazy subquery
##	SESSION = m.Project.session
##	DIE = []
##	DONT_DIE = []
##	for s in seq.shots:
##		for v in s.versions:
##			if v.step==step:
##				DIE.append(v)
##				SESSION.delete(v)
##			else:
##				DONT_DIE.append(v)
##
####	## DELETE EXISTING VERSIONS . per seq? todo: merge
####	# cascade timed out, so delete medias first
####	for media in MEDIA_BY_SEQ.get(seq.code, []): # todo: Version>Media cascade
####		SESSION.delete(media)
##
##	SESSION.commit()
##	prinxt 'DELETE', time.time()-tm

	for s in seq.shots:
		versions_on_disk = find_versions_on_disk(
	                           s.project.code, s.sequence.code, s.code, step,
	                           s.cut_in, s.cut_out,
	                           #CACHE=cache,
	                           minimum_length = 3)

		if not versions_on_disk:
			continue
		#vv = dict((v.path_base, v) for v in versions_on_disk)
		for v in versions_on_disk:
			v._SHOT_OBJ = s
			v.step = step

		save_versions(versions_on_disk, None)


if __name__=='__main__':

	##	args = sys.argv # solan q002.0
	##	if len(args)>1:
	##		projectname = args[1]
	##	if len(args)>2:
	##		seqname = args[2]

	projectname = 'pelle2'
	step = 'comp'
	seqname = ''

def main(projectname, step, seqname=''):
	project = m.Project.query().filter(m.Project.code==projectname).one()

	#seqname = 'q025.5'
	seqs = m.Sequence.query().filter(m.Sequence.project==project)
	if seqname:
		seqs = seqs.filter(m.Sequence.code==seqname)
	seqs = seqs.all()

	for seq in seqs:
		#seqnum = float(seq.code[1:6])
		#if step=='render' and seqnum<36:
		#	continue
		scan_sequence(seq, step)

if __name__=='__main__':
	tm = time.time()
	main('big_buck_bunny','anim')#,'08_a-team')
	main('big_buck_bunny','render')#,'08_a-team')
	main('big_buck_bunny','comp')#,'08_a-team')

	print 'SCAN PELLE RENDER', time.time()-tm
	#main('pelle2', 'comp', '')
	#main('solan', 'comp')


##	MOVIES = {}
##	feature_root = geth
##	for mov in Path(r'{feature_root}\solan\editorial\reels\assets').files('*comp.mov'):
##		shot = mov.stem[:13]
##		MOVIES[shot] = mov.modified().datetime
##
##	shots = m.Shot.find(m.Shot.projectname=='solan')
##	for s in shots:
##		date = MOVIES.get(s.code)
##		if date:
##			s.MOVIE_DATE = MOVIES.get(s.code)
##	m.Shot.session.commit()