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
FISTFUCK = False#'jj' in __file__

import qshot.sql.model as m
from qshot.sql.model import Version, Media

# don't log events when creating versions/media
# todo: do create events for updates, and maybe the insert
#import qshot.sql.events
#qshot.sql.events.NO_EVENTS = False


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

FILETYPES = ('exr', 'dpx', 'jpg', 'jpeg', 'png',
             'tga',  'cr2', 'nef', 'tif', 'tiff') #  todo: move to config

EMPTY_DIRS = []
TOO_SHORT = []


MOVIE_DIR = r'N:\solan\dailies\2013-05-27'

def CODE3(projectname, step, shotname, path):
##	versiondir = path.split('/')[-2]
##	return
##
##	if step=='anim':
##		dirname = Path(path).parent.name
##		code = shotname+'_anim'
##		name = 'v001'
##		if dirname.startswith('v') and all([x.isdigit() for x in dirname[1:]]):
##			code += '_'+dirname
##			name = dirname
##		if all([x.isdigit() for x in dirname]):
##			code += '_v'+dirname
##			name = 'v'+dirname
##		return name, code, 'main'
##
##	if projectname=='rulletrappen':
	path = Path(path)
	#version, rendername = path.parent.stem, path.stem
	versiondir = path.split('/')[-2]
	layer = 'main'
	if '_' in versiondir:
		layer = '_'.join(versiondir.split('_')[1:])

	code = '%s_%s_%s' % (shotname, step, versiondir)
	return versiondir, code, layer

##if __name__=='__main__':
##	print CODE3(u'knutsen', 'layout', u'q005.0_s029.0',
##	      u'footage/q005.0/shots/q005.0_s029.0/output_layout/v001/q005.0_s029.0_layout_v001.%06d.%s')

def CODE2(projectname, step, shotname, path):

	if step=='anim':
		dirname = Path(path).parent.name
		code = shotname+'_anim'
		name = 'v001'
		if dirname.startswith('v') and all([x.isdigit() for x in dirname[1:]]):
			code += '_'+dirname
			name = dirname
		if all([x.isdigit() for x in dirname]):
			code += '_v'+dirname
			name = 'v'+dirname
		return name, code, 'main'

	if projectname=='rulletrappen':
		path = Path(path)
		version, rendername = path.parent.stem, path.stem
		layer = 'main'
		if '_' in version:
			layer = '_'.join(version.split('_')[1:])

		code = '%s_%s_%s' % (shotname, step, version)
		return version, code, layer

##	if step=='anim':
##		dirname = Path(path).parent.name
##		code = shotname+'_anim'
##		name = 'v001'
##		if dirname.startswith('v') and all([x.isdigit() for x in dirname[1:]]):
##			code += '_'+dirname
##			name = dirname
##		if all([x.isdigit() for x in dirname]):
##			code += '_v'+dirname
##			name = 'v'+dirname
##		return name, code, ''


ACUMMU = 0
def CODE(projectname, step, shotname, path):
	'''Desperate attempt at extracting sensible version names - including Martin's
	insane naming conventions'''
##	if 'q001.0_s005.0_l_v2/q001.0_s005.0_light' not in version['path_base']:
##		return 'a','b'
##	if projectname in ('pelle2', 'solan'):
##		raise ValueError(projectname)
##	#step = step or version['step']
##	if projectname=='hakkebakke_pilot':
##		code = f.stem
##		if code.startswith('HBS'):
##			code =


	if projectname == 'rulletrappen':
		return CODE2(projectname, step, shotname, path)
	elif projectname == 'knutsen':
		return CODE3(projectname, step, shotname, path)
##		code = Path(path).stem
##		#code = code.split('%03')[0].split('%04')[0].split('%05')[0].split('#')[0]
##		code = code.split('-')[0]
##		code = code.split('%03')[0].split('%04')[0].split('%05')[0]
##		if code.endswith('.'):
##			code = code[:-1]
##		if '_v' in code:
##			name = 'v'+code.split('_v')[-1]
##		else:
##			name = code
##
##		if step not in code and 'v' not in code:
##			code = code + '_render_' + Path(path).parent.name
##			name = Path(path).parent.name
##		return name, code, ''

	if step=='anim':
		dirname = Path(path).parent.name
		code = shotname+'_anim'
		name = 'v001'
		if dirname.startswith('v') and all([x.isdigit() for x in dirname[1:]]):
			code += '_'+dirname
			name = dirname
		if all([x.isdigit() for x in dirname]):
			code += '_v'+dirname
			name = 'v'+dirname
		return name, code, ''

	tm = time.time()
	path = path.split('%03')[0].split('%04')[0].split('%05')[0]
	#prinxt 'time1',round(time.time()-tm, 4)
	tm = time.time()
	path = Path(path)
	parent, stem = path.parent.stem, path.stem
	stem = stem.replace('-beauty','')
	#prinxt 'time2',round(time.time()-tm, 4)
	ACUMMU = time.time()-tm

	def strip_shotname(x):
		chunks = x.split('_')
		new_chunks = []
		for c in chunks:
			if c.startswith('q'):
				continue
			if c.startswith('s') and len(c)>2:
				if all([t in list('01234567890.') for t in c[1:]]):
					continue
			new_chunks.append(c)
		return '_'.join(new_chunks)

	parent = strip_shotname(parent)
	stem = strip_shotname(stem)

	def clean_name(name, remove):
		if name == remove:
			return ''
		for variation in ('_'+remove+'_', '_'+remove, remove+'_'):
			name = name.replace(variation, '')
		return name

	parent = clean_name(parent, shotname)
	parent = clean_name(parent, shotname.replace('.0',''))
	parent = clean_name(parent, shotname[-2])
	parent = clean_name(parent, step)

	stem = clean_name(stem, shotname)
	stem = clean_name(stem, shotname.replace('.0',''))
	stem = clean_name(stem, shotname[-2])
	stem = clean_name(stem, step)

	if parent.lower() not in stem.lower():
		name = '%s_%s' % (parent, stem)
	else:
		name = stem
	code = '%s_%s' % (shotname, step)


	if name.startswith('_('):
		name = name.replace('_(','').replace(')','')
	if not name:
		name = 'v001'

	name = name.replace(' ', '_').replace('__', '_').replace('__', '_')
	code = code.replace(' ', '_').replace('__', '_').replace('__', '_')

	if name.startswith('_'):
		name = name[1:]
	if name.endswith('_'):
		name = name[:-1]
	if name.startswith('('):
		name = name.replace('(','').replace(')','')

	if name.replace('(','').replace(')','') not in code:
		code = code+'_%s'%name
	return name, code, ''


##VERSIONS = m.Version.find(m.Version.self.projectname=='hydro_seeds')
##for v in VERSIONS:
##	name, code = CODE('hydro_seeds', v.shot.code, '', v.extract())
##	v.name = name
##	v.code = code
##	prinxt code.ljust(60,'.') + name.ljust(30,'.'), v.path_base
##m.Version.commit()




# ------------------------------------------------------------------------------
class SearchShotFolder(object):
	def __init__(self, project, step, sequence, shot, projectdir='', renderdir='', path_template='', subdirs=False):
		self.projectdir, self.project, self.sequence, self.shot, self.step, self.renderdir, self.path_template, self.subdirs \
		    = projectdir, project, sequence, shot, step, renderdir, path_template, subdirs
		self.projectname = project.code
		self.seqname = sequence and sequence.code or None
		self.shotname = shot and shot.code or None
		self.versions = []
		self.renderdir = None#.get_renderdir()


	def get_renderdir(self):
		if self.renderdir:
			return self.renderdir
		else:
			if self.shot.path_root:
				root = self.shot.path_root
				#if 'shots' not in root and Path(self.shot.path_root, 'shots').exists():
				#	root = root + '/shots'
				if self.step=='animatic':
					renderdir = root + '/output_animatic'
				elif self.step=='layout':
					renderdir = root + '/output_layout'
				elif self.step=='block':
					renderdir = root + '/output_block'
				elif self.step=='anim':
					renderdir = root + '/output_anim'
				elif self.step=='light':
					renderdir = root + '/output_light'
				elif self.step=='render':
					renderdir = root + '/output_light'
				elif self.step=='comp':
					renderdir = root + '/output_comp'
				else:
					raise ValueError('Unknown step: %s'%self.step)
			else:
				if not self.path_template:
					self.path_template = qversion.get_path_template(self.projectname, self.seqname,
						                              self.shotname, self.step, projectdir=self.projectdir)

				if self.step=='anim' and self.projectname=='pelle2': # hacky schmacky
					self.path_template = self.path_template.replace('/anim/', '/block/')
					self.path_template = self.path_template.replace('_anim.', '_block.')
					renderdir = Path(self.path_template).parent
	##				if renderdir.exists():
	##					return [renderdir]
	##				return
				else:
					renderdir = self.path_template.split('/VERSION/')[0]
					if self.step == 'light':
						renderdir = renderdir.replace('output_render','output_light')

		renderdir = Path(renderdir)
		if not renderdir.exists():
			# parent of version dir doesn't exist, abort
			return None
		else:
			return renderdir



	def find_renderdirs(self):
		'''Finds all renderdirs for given shot on disk.'''
		# get renderdir template - expected file/dir name, vith VERSION as placeholder
		# todo: refactor use of project/self.projectdir
		# eg ...q001.0/shots/q001.0_s004.0/output_render/VERSION/q001.0_s004.0-beauty.%04d.png
		renderdir = self.get_renderdir()
		if not renderdir:
			return None, []
##		if subdirs:
##			subdirs = [f for f in renderdir.walk(files=False)]
##		else:
		subdirs = renderdir.dirs()

		if FISTFUCK:
			renderdir = renderdir.replace('N:', 'D:/sync/N')
			if not Path(renderdir).exists():
				return '', []
			shitbangHACK = []
			for i, dr in enumerate(subdirs):
				dr = dr.replace('N:', 'D:/sync/N')
				if dr.exists():
					shitbangHACK.append(dr.replace('N:', 'D:/sync/N'))
			subdirs = shitbangHACK

		return renderdir, subdirs


	def find_versions_on_disk(self,
	                          cut_in=None,
	                          cut_out=None,
	                          proper_versions_only=False,
	                          minimum_length = 6, # project config
	                          get_dates=True,
	                          get_size=True,
	                          prnt=True):
		# move some of this up to init
		self.metadata = {'projectname':self.projectname,
		                 'seqname':self.seqname,
		                 'shotname':self.shotname,
		                 'cut_in':cut_in,
		                 'cut_out':cut_out,
		                 'path_template':self.path_template,
		                 'step':self.step}
		#_debug(str(metadata))

		# find children of the main render folder. This ought to be the versions
		renderdir, render_subdirs = self.find_renderdirs()

		if not renderdir:
			return

		versions = []

		for i, subdir in enumerate(render_subdirs): # loop through the renderdirs that were discovered by find_renderdirs()
			LOG('\nscanning %i of %i subdirs: %s' \
		        % (i+1, len(render_subdirs), subdir), prnt=prnt)
			files = subdir.files()

			if not files:
				# Add to list of too short imseqs. This isnt't returned; deal with it yourself
				#prinxt 'empty:', subdir
				print 'empty:', subdir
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
	##		else:
			# extract image sequences from list of files
			imseqs = qpath_imseq.extract_sequences(files,
			                                       minimum_length=minimum_length,
			                                       get_size=get_size,
			                                       get_date=get_dates)

			if not imseqs:
				#LOG('no imseqs found (%i files)'  % len(files))
				continue


##			if self.step=='anim':
##				version = qversion.FileSystemVersion('TEMP NAME', 'TEMP NAME',
##				                                     imseqs,
##				                                     metadata = self.metadata,
##				                                     requires_fullres = False)
##			else:
			version = self.extract_version(imseqs, self.metadata)


			if version:
				versions.append(version)
##				message = ('%s: %i files - fullres: %i, proxy: %i' \
##			               % (version.code, len(files),
##			                  version._fullres and len(version._fullres[0].files) or 0,
##			                  version._proxy   and len(version._proxy[0].files)   or 0))
				message = ('%i files - fullres: %i, proxy: %i' \
			               % (len(files),
			                  version._fullres and len(version._fullres[0].files) or 0,
			                  version._proxy   and len(version._proxy[0].files)   or 0))
				print message
				LOG(message)

		check_errors = [v for v in versions \
	                    if not any([x in v.code.lower() for x in ('error','x00','test','trash')])]
		for v in check_errors:
			while '#2:Missing fullres' in v.errors and self.step in ('animatic','layout','block','anim'):
				v.errors.pop(v.errors.index('#2:Missing fullres'))

		# DECREPATE? Assert versions are alphabetical/chronologically the same. This byust be done within each layer
		#versions_by_name = sorted(check_errors, key=lambda v: v.code)
		#versions_by_name.reverse()
		versions_by_date = sorted(check_errors, key=lambda v: v.dates['newest'])
##		if versions_by_name != versions_by_date:
##			for v in versions:
##				v.errors.insert(0, '#1:Alphabetical/chronological order mismatch')

		self.versions = versions
		return self.versions


	def extract_version(self, imseqs,
	                    metadata=None, version_class=None, extract_passes=True):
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

		# User must have passed list of files, not list of Imseqs
		if isinstance(imseqs[0], basestring):
			raise TypeError('Expected list of image sequences; got list of strings')

		name = os.path.basename(os.path.dirname(imseqs[0].files[0]))

		if self.step in ('light', 'render'):
			if extract_passes:
				# Qvisten specific - extract render passes based on file name
				imseqsss = imseqs[:]
				id_passes, render_passes, beauty = self._extract_passes(imseqs)
##				if not id_passes and not render_passes and not beauty:
##					# N:/pelle2/footage/q029.0/shots/q029.0_s012.0/output_render/incoming/q029_s012_campfire_tk02.zip
##					# N:/pelle2/footage/q029.0/shots/q029.0_s009.0/output_render/FX_campfire_tk02/q029_s009_campfire_lookDev_tk02.2901.tga
##					imseqs # completely wrong thing
##				else:
##					imseqs = beauty
			else:
				id_passes, render_passes, beauty = None, None, imseqs

##			# Extract Version.code from the beauty pass or the *first* image sequence.
##			#re load(qpath_imseq)
##			code = 'WHATEVER, DUDE'
##			qpath_imseq.get_code_from_filepath(self,
##				                                      metadata['shotname'],
##				                                      imseqs[0].files[0])
##			#except:
##			#	code = 'piss'

			if not beauty:
				# probably some strangely named shot, so use whichever files were found
				beauty = imseqs[0]
			version = qversion.FileSystemVersion('code', 'name',
			                                     beauty, render_passes, id_passes, #todo: what if more beauties
				                                 metadata=metadata)
			version
				#version = qpath_imseq.Version(code, imseqs[0], render_passes=render_passes,
				#                              id_passes=id_passes, metadata=metadata)

		else:
##			reloax(qpath_imseq)
##			code = qpath_imseq.get_code_from_filepath(self,
##				                                      metadata['shotname'],
##				                                      imseqs[0].files[0])

			is_take, wrong_name, wrong_shot = False, False, False
			# SOLAN ERROR DETECTION REMOVED
##			for imq in imseqs:
##				basename = os.path.basename(imq.files[0])
##				if self.projectname=='solan':
##					# qvisten: look for animation takes in comp output folder
##					if is_solan_take(basename):
##						version.errors.append('#1:Footage is take') # name, priority
##	##			elif not qversion.is_versionname(basename):
##	##				qversion.is_versionname(code)
##	##				wrong_name = True
##	##
##	##			if not basename.startswith(metadata['shotname']):
##	##				# this assumes that parentdir_name SHOULD start with self.shotname.
##	##				# Wont work with different naming conventions.
##	##				# todo: Move to qconfig.nameing
##	##				wrong_shot = True


			# SHITFUCK: creating qpath_imseq.Version for render,
			# but qversion.FileSystemVersion here
			version = qversion.FileSystemVersion('CODE', name, imseqs,
			                                     metadata=metadata)
			#version2 = qpath_imseq.Version.Version(code, name, imseqs, metadata=metadata)


##		#try:
##		import qconfig.naming as naming
##		wrong_name, wrong_shot = False, False
##		try:
##			if not naming.is_versionname(code):
##				naming.is_versionname(code)
##				wrong_name = True
##		except:
##			wrong_name = True
##			try:
##				naming.is_versionname(code)
##			except:
##				pass

##
##		if not '{0}_{1}'.format(*code.split('_')) == metadata['shotname']:
##			# hm, tricky. Assert that shot name of version is what we're expecting
##			# need more advanced way of figuring that out
##			wrong_shot = True

	##	if wrong_name:
	##		version.errors.append('#3:Wrong version name') # name, priority
##		if wrong_shot:
##			version.errors.append('#2:Wrong shot name?')
		if not version.equal_length: # all imseqs inside folder are same length
			# TODO: Missing frames when length mismatch
			version.errors.append('#1:Fullres/proxy different length')
	##	if version.missing_frames:
	##		version.errors.append('#1:Missing frame (%i)'%len(version.missing_frames))
		if version.overshoot and self.step != 'animatic': # imseq longer than length specifiedin metadata
			version.errors.append('#2:Too many frames')

		# solan/pelle hack
		for i, e in enumerate(version.errors):
			if e == '#2:Missing proxy':
				if version.filetypes==['png']:
					version.errors[i] = '#5:Missing fullres'

		return version

	def _extract_passes(self, imseqs):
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


##		# TODO: Total change how to set path_root, path_full. Just chipping off drive is meaningless
##		v.path_root, v.path_base = path_rot_hackySchmacky(v.path_root, v.path_base)
def _path_banana(projectdir, path_full):
	path_root = projectdir
	path_base = path_full.replace(projectdir, '')
	if path_root.endswith('/'):
		path_root = path_root[:-1]
	if path_base.startswith('/'):
		path_base = path_base[1:]

	# oh but what the FUCK, man. Fix this bug. Using path_full above, and that HAS extension
	for ext in FILETYPES:
		path_base = path_base.replace('.'+ext, '.%s')
	return path_root, path_base


def save_versions(projectdir, versions_on_disk, db_versions): # print '\n'.join(v.path_full for v in versions_on_disk)
	try:
		_debug(unicode(locals()))
	except:
		print 'unicode error'

	def setval(key, imseq, media):
		current_value = getattr(imseq, key, None)
		if hasattr(media, key)\
	       and getattr(imseq, key) != media[key]:
			setattr(media, key, current_value)

	#db_version_dict = db_version_dict or {}
	db_versions_new = []
	db_versions_updated = []

	if not isinstance(db_versions, dict):
		db_version_dict = dict((v.path_base, v) for v in db_versions)
	else:
		db_version_dict = db_versions
	del(db_versions)

	#shot_ids = [v.metadata['shot']['id'] for v in versions_on_disk]
	for v in versions_on_disk:
##		if v._placeholder:
##			raise Exception('decrepated: Version.placeholder')
		MEDIAS = []

		v.path_root, v.path_base = _path_banana(projectdir, v.path_full)

		db_version = db_version_dict.get(v.path_base)

		#media = _create_media_entity(v, projectdir)
		#MEDIAS.extend(media)

		name, code, layer = CODE(v.metadata['projectname'], v.step,
		                         v.metadata['shotname'], v.path_base)

		if db_version is None:
			db_version = Version(code = code)
			db_version.__NEW__ = True
			#db_version_dict[v.path_base] = db_version
			db_versions_new.append(db_version)
			Version.session.add(db_version)
		else:
			db_version.__NEW__ = False
			db_versions_updated.append(db_version)

##		# HAKKE HACK
##		if projectdir==u"N:/hakkebakke_pilot" and v.step=='anim':
##			v.step = 'clean'

		version_args = dict(code = code,
	                        name = name,
		                    layer = layer,
	                        age_difference= v.dates['age_difference'].seconds,
	                        #checked       = dt.datetime.now(),
	                        days          = len(v.dates['days']),
	                        source_out    = v.end, # clean up!
	                        equal_length  = v.equal_length,
	                        _errors       = v.errors,
	                        _filetypes    = v.filetypes,
	                        #_id_passes    = sorted(v.id_passes.keys()),
	                        length        = v.length,
	                        #media         = MEDIAS,
	                        missing_frameranges = v.missing_frameranges,
	                        #oldest        = v.dates['oldest'],
	                        #overshoot     = (v.overshoot,None)[v.metadata['projectname']=='solan'],
	                        #newest        = v.dates['newest'],
	                        path_root     = v.path_root,
	                        path_base     = v.path_base,
	                        source_in     = v.start,
	                        size          = v.size,
	                        step          = v.step,
	                        #type          = v.type
	                        shot          = v._SHOT_OBJ,
	                        project       = v._SHOT_OBJ.project
	                        )

		if v.dates['newest']:
			if str(v.dates['newest']).split('.')[0] != str(db_version.newest):
				db_version.newest = v.dates['newest']
				print str(v.dates['newest']).split('.')[0] , str(db_version.newest)

		if v.dates['oldest']:
			if str(v.dates['oldest']).split('.')[0] != str(db_version.oldest):
				db_version.oldest = v.dates['oldest']
				str(v.dates['oldest']).split('.')[0] , str(db_version.oldest)

		if v.render_passes:
			db_version._render_passes = ','.join(sorted(v.render_passes.keys()))
		else:
			db_version._render_passes = None
		#jo changed 'size' on Version 'rulletrappen/q001.0_s002.0_render_v001' from 2147483647 to 3598486856
		#jo changed 'size' on Version 'rulletrappen/q001.0_s002.0_render_v003' from 2147483647 to 4935171566

		#def CODE(projectname, step, shotname, path):

##		name, code = CODE(v.metadata['projectname'], v.step,
##	                      v.metadata['shotname'], v.path_base)
##		version_args['code'] = code
##		version_args['name'] = name



		for key, value in version_args.items():
			if key in ('_errors', '_filetypes'):
				if db_version[key] != ','.join(value):
					db_version[key] = value
			else:
				value_db = db_version[key]
				if key=='size':
					key
				if value_db != value:
					db_version[key] = value

##		if not db_version.errors:# != v.errors:
##			db_version.errors = ['a','b','c']

##			version = Version(**version_args)
##			__new_versions[v.code] = v, version, MEDIAS
##			Version.session.add(version)
##			for med in MEDIAS:
##				med.version = version

	#if v.step == 'render':
	versions = db_versions_new + db_versions_updated
	versions = sorted(versions, key=lambda x: x.code)
	versions.reverse()
	if v.step == 'render':
		# todo, master per layer
		found_master = False
		for v in versions:
			if v.layer == 'main' and not found_master:
				print 'MASTER    ', v
				v.master = True
				found_master = True
			else:
				print 'not master', v
				v.master = False
	else:
		versions[0].master = True


	Version.session.commit()
	return db_versions_new + db_versions_updated

##def _create_media_entity(v, projectdir):
##	return
##	medias = []
##	for type, imseqs in (('proxy', v._proxy),('fullres', v._fullres)):
##		for imseq in imseqs:
##			imseq.path_root, imseq.path_base = \
##		        _path_banana(projectdir, imseq.path_full)
##
##			media_code = v.code+ '(%s)' % type
##			media = Media(code = media_code,#+ '-' + type,
##		                  age_difference= imseq['dates']['age_difference'].seconds,
##		                  checked       = dt.datetime.now(),
##		                  days          = len(imseq['dates']['days']),
##		                  end           = imseq.end,
##		                  length        = imseq.length,
##		                  _missing_frames=str(imseq.frameranges['missing_frames']),
##		                  missing_frameranges = imseq.frameranges['missing_frameranges_str'],
##		                  oldest        = imseq['dates']['oldest'],
##		                  newest        = imseq['dates']['newest'],
##		                  padding       = imseq.padding,
##		                  path_root     = imseq.path_root,
##		                  path_base     = imseq.path_base,
##		                  path_full     = imseq.path_full,
##		                  #project       = v._SHOT_OBJ.project,
##		                  #shot          = v._SHOT,
##		                  start         = imseq.start,
##		                  size          = imseq.size,
##		                  type          = imseq.type
##		                  #shot          = v._SHOT_OBJ,
##		                  #checked   = imseq['dates']['checked'],
##		                  )
##			#try:
##			media.project = v._SHOT_OBJ.project
##			media.shot = v._SHOT_OBJ
##
##			medias.append(media)
##	return medias

def main(projectname, step='', seqname='', shotnames=None, callback=None):
	# find given project in db
	project = m.Project.query().filter(m.Project.code==projectname).one()

	if shotnames and isinstance(shotnames, basestring):
		shotnames = [shotnames]
	if shotnames == ['']:
		shotnames = []

	# find ALL versions belonging to project. TODO: Restrict to given shots
	db_versions = m.Version.find(m.Version.project==project,
                                 m.Version.step==step)
	db_versions = dict((v.path_base, v) for v in db_versions)

	# find ALL seqs belonging to project. TODO: Restrict to given shots
	seqs = m.Sequence.query(joinedload=['shots'])\
	                     .filter(m.Sequence.project==project)
	if seqname:
		seqs = seqs.filter(m.Sequence.code==seqname)
	seqs = seqs.order_by(m.Sequence.code).all()

	found_versions = [] # only used for return
	for seq in seqs:
		# run scan_sequence on each seq
		updated_and_new_versions = scan_sequence(project, step, seq,
		                                         db_versions, shotnames,
		                                         callback=None)
		if updated_and_new_versions:
			found_versions.extend(updated_and_new_versions)

	return found_versions



def scan_sequence(project, step, seq, db_versions, shotnames, callback):
	if not isinstance(seq, m.Sequence):
		raise TypeError('not isinstance(seq, m.Sequence)')
	projectdir=project.path_root

	saved_versions = []
	for shot in seq.shots:
		tm = time.time()
		if callable(callback):
			callback(shot)
		if shotnames and shot.code not in shotnames:
			continue

		# init the SearchShotFolder class
		scanner = SearchShotFolder(project, step, seq, shot, projectdir=projectdir)

		# do the scan
		scanner.find_versions_on_disk(shot.cut_in, shot.cut_out, minimum_length = 3)

		if not scanner.versions:
			continue

		for v in scanner.versions:
			v._SHOT_OBJ = shot
			v.step = step

		# save versions on current shot
		save_result = save_versions(projectdir, scanner.versions, db_versions)
		saved_versions.extend(save_result)
		print 'Searched %s (%s) in %s seconds' % (shot.code, step, round(time.time()-tm,1))
	return saved_versions



"""
NOT IN USE
def get_media_by_seq(prnt=True):
	'''Ask for all media to speed things up. Version.media is late eval lazy shit,
	so asking for that on each shot will hammer the database to death

	Todo: maybe use options
	'''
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
"""


if __name__=='__main__':
	args = sys.argv
	args
##	tm = time.time()
##	#main('hydro_seeds', 'light')
##	#main('pelle2', 'light', 'q001.0')
##	#main('hydro_seeds', 'comp')
##	versions_anim = main('kongsberg', 'anim')
##	versions_light = main('kongsberg', 'light')
##	versions_comp = main('kongsberg', 'comp')
##	prinxt 'SCAN PELLE RENDER', time.time()-tm
##
##	#main('pelle2', 'comp', '')
##	#main('solan', 'comp')


##	MOVIES = {}
##	feature_root = geth
##	for mov in Path(r'{feature_root}\solan\editorial\reels\assets').files('*comp.mov'):
##		shot = mov.stem[:13]
##		MOVIES[shot] = mov.modified().datetime
##
##	shots = m.Shot.find(m.Shot.self.projectname=='solan')
##	for s in shots:
##		date = MOVIES.get(s.code)
##		if date:
##			s.MOVIE_DATE = MOVIES.get(s.code)
##	m.Shot.session.commit()