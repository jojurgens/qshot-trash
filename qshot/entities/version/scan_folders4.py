"""Creates versions in qSHot by scanning a folder strucvture, looking for image sequneces.
This is fairly tied up to the Qvisten pipeline."""
SAVED_NEW = []
import os, sys, time
import datetime as dt
import socket
# ------------------------------------------------------------------------------
# set sys.path
if 'maya' not in sys.executable:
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


TEST_ON_LOCAL_DIRS = False
from qshot.lib.qpath import Path
import qshot.lib.qpath.imseq as qpath_imseq
import qshot.entities.version.version as qversion
import qshot.api._base as api
import qshot.sql.model as m
from qshot.sql.model import Version
from qshot.loggers import register_logger, get_logname
_debug = register_logger(get_logname(__file__)).debug
from qshot.config import FEATURE, COMMERCIAL

def LOG(text, prnt=False):
	try:
		if prnt:
			print text
	except UnicodeEncodeError:
		print 'unicode waffles'

FILETYPES = ('exr', 'dpx', 'jpg', 'jpeg', 'png',
             'tga',  'cr2', 'nef', 'tif', 'tiff') #  todo: move to config

EMPTY_DIRS = []
TOO_SHORT = []


def CODE(projectname, step, shotname, path):
	if step=='[step]':
		path = path.split('.%')[0].split('_%')[0].split('%')[0]
		code = Path(path).name
		return code, code, ''

	if projectname=='rulletrappen':
		return CODE2(projectname, step, shotname, path)
	path = Path(path)
	#version, rendername = path.parent.stem, path.stem
	versiondir = path.split('/')[-2]
	layer = 'main'
	if '_' in versiondir:
		layer = '_'.join(versiondir.split('_')[1:])
	llayer = layer

	if projectname=='knutsen':
		layer = extract_layer_name(versiondir)

	code = '%s_%s_%s' % (shotname, step, versiondir)

##		if layer=='main' and not versiondir[-1].isdigit()\
##		   and not any([versiondir.endswith(x) for x in ('beauty','day')]):
##			print  "%s %s %s" % (layer.upper().ljust(10),versiondir.ljust(20),code)

##	if layer=='main':
##		print  "%s %s %s" % (layer.upper().ljust(10),versiondir.ljust(20),code)
	return versiondir, code, layer


def extract_layer_name(versiondir):
	if versiondir.startswith('custom'):
		layer = versiondir.split('-v')[0]
	if versiondir.startswith('main-custom'):
		layer = versiondir.split('main-')[1].split('-v')[0]
	elif 'fog'in versiondir.lower():
		layer = 'fog'
	elif 'cloud' in versiondir.lower():
		layer = 'cloud'
	elif 'rain'in versiondir.lower():
		layer = 'rain'
	elif 'splash'in versiondir.lower():
		layer = 'splash'
##	elif 'fx'in versiondir.lower():
##		layer = 'fx'
##	elif 'fix'in versiondir.lower():
##		layer = 'fix'
	elif 'main-bg'in versiondir.lower():
		layer = 'bg'
	elif 'volum'in versiondir.lower():
		layer = 'volume'
	elif 'smoke'in versiondir.lower():
		layer = 'smoke'
	elif 'preview' in versiondir.lower():
		layer = 'test'
	elif 'test' in versiondir.lower():
		layer = 'test'
	elif 'part' in versiondir.lower():
		layer = 'test'
	elif versiondir.startswith('fx_'):
		layer = versiondir.split('-v')[0]
	elif versiondir.startswith('fix_'):
		layer = versiondir.split('-v')[0]
	elif versiondir.startswith('main-fix_'):
		layer = versiondir.split('main-')[1].split('-v')[0]
	elif '-v'in versiondir:
		layer = versiondir[:versiondir.find('-v')]
	else:
		layer = versiondir

	# only used once or twice:
	for x,y in (('Vol','volume'),('old','test'),('main_v011','main'),('final','main'),
	            ('lightElement','custom_lightElement'),('amandaPass','fix_amandaPass'),
	            ('tankPass','fix_tankPass'), ('v002-main','main')):
		if versiondir.endswith(x):
			layer = y
	for x,y in (('v001','main'),):
		if layer == x:
			layer = y

	for end in ('-layer', '-Layer', '-layer', '_v001'):
		if layer.endswith(end):
			layer = layer[:layer.find(end)]

	return layer

if __name__=='__main__':
	versions = Version.find(Version.projectname=='knutsen',
	                        Version.step=='render')
	for v in versions:
		versiondir, code, layer = CODE(v.projectname, v.step, v.code[:13], v.path_base)

		if v.layer != layer:
			print v.shot.code, versiondir.ljust(20), v.layer.ljust(15), '>', layer
			v.layer = layer
		if v.code != code:
			print v.shot.code, versiondir.ljust(20), v.code.ljust(15), '>',  code
			v.code != code
	Version.commit()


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


# ------------------------------------------------------------------------------
class SearchShotFolder(object):
	def __init__(self, step, shot,
	             projectdir='',
	             renderdir='',
	             path_template='',
	             subdirs=False):
		self.step = step
		self.shot = shot
		self.shotname = shot.code
		self.project = shot.project
		self.projectname = shot.project.code
		self.seqname = shot.seqname
		self.versions = []
		self.renderdir = ''
		self.path_template = ''
		self.subdirs = subdirs

		self.metadata = {'projectname':   self.projectname,
		                 'seqname':       self.seqname,
		                 'shotname':      self.shotname,
		                 'cut_in':        shot.cut_in,
		                 'cut_out':       shot.cut_out,
		                 'path_template': self.path_template,
		                 'step':          self.step}


	def get_renderdir(self):
		if self.renderdir:
			return self.renderdir
		else:
			if self.shot.path_root:
				print NotImplementedError('Shot.path_root') # removed; it's in scan_folders2
			else:
				if not self.path_template:
					self.path_template = \
					    qversion.get_path_template(self.projectname,
					                               self.seqname,
					                               self.shotname,
					                               self.step,
					                               projectdir=self.project.path_root)
				renderdir = self.path_template.split('/VERSION/')[0]
				if self.step == 'light':
					renderdir = renderdir.replace('output_render','output_light')

		renderdir = Path(renderdir)
		if not renderdir.exists():
			# parent of version dir doesn't exist, abort
			return None
		else:
			return renderdir


	def find_versiondirs(self):
		'''Finds all renderdirs for given shot on disk.'''
		# get renderdir template - expected file/dir name, vith VERSION as placeholder
		# todo: refactor use of project/self.projectdir
		# eg ...q001.0/shots/q001.0_s004.0/output_render/VERSION/q001.0_s004.0-beauty.%04d.png
		renderdir = self.get_renderdir()
		if not renderdir:
			return None, []

		if TEST_ON_LOCAL_DIRS:
			renderdir = renderdir.replace('N:', 'D:/sync/N')
			if not Path(renderdir).exists():
				return None, []
			local_dirs = []
			for i, dr in enumerate(subdirs):
				dr = dr.replace('N:', 'D:/sync/N')
				if dr.exists():
					local_dirs.append(dr.replace('N:', 'D:/sync/N'))
			subdirs = local_dirs
		else:
			subdirs = renderdir.dirs()

		return renderdir, subdirs


	def find_versions_on_disk(self,
	                          cut_in = None,
	                          cut_out = None,
	                          minimum_length = 1, # project config
	                          get_dates=True,
	                          get_size=True,
	                          prnt=True):

		# find children of the main render folder. This ought to be the versions
		#renderdir, render_subdirs = self.find_versiondirs()+
		renderdir = self.get_renderdir()
		if not renderdir:
			return None
		render_subdirs = renderdir.dirs()

		args = locals().copy()
		del(args['self'])

		self.versions = find_versions_on_disk(self.step, metadata=self.metadata, **args)
		return self.versions

def	find_versions_on_disk(step,
                            render_subdirs,
                            metadata=None,
                            cut_in = None,
                            cut_out = None,
                            minimum_length = 1, # project config
                            get_dates=True,
                            get_size=True,
                            prnt=True,
                            exclude_filetypes=None,
                            **swallow):

	if not render_subdirs:
		return []

	if isinstance(render_subdirs, basestring):
		render_subdirs = [render_subdirs]
	render_subdirs = map(Path, render_subdirs)
	versions = []

	for i, subdir in enumerate(render_subdirs): # loop through the renderdirs that were discovered by find_versiondirs()
		LOG('\nscanning %i of %i subdirs: %s' \
		    % (i+1, len(render_subdirs), subdir), prnt=prnt)
		if not subdir.exists():
			print 'Missing folder: %s' % subdir
			continue
		files = subdir.files()

		if not files:
			# Add to list of too short imseqs. This isnt't returned; deal with it yourself
			print 'empty:', subdir
			EMPTY_DIRS.append(subdir)
			continue

		# extract image sequences from list of files
		imseqs = qpath_imseq.extract_sequences(files,
		                                       minimum_length=minimum_length,
		                                       get_size=get_size,
		                                       get_date=get_dates,
		                                       exclude_filetypes=exclude_filetypes)

		if not imseqs:
			#LOG('no imseqs found (%i files)'  % len(files))
			continue
		version = extract_filesystem_version(imseqs, step, metadata)

		if version:
			versions.append(version)
			message = ('%i files - fullres: %i, proxy: %i' \
			           % (len(files),
			              version._fullres and len(version._fullres[0].files) or 0,
			              version._proxy   and len(version._proxy[0].files)   or 0))
			print message
			LOG(message)

##		check_errors = [v for v in versions \
##	                    if not any([x in v.code.lower() for x in ('error','x00','test','trash')])]
##		for v in check_errors:
##			while '#2:Missing fullres' in v.errors and self.step in ('animatic','layout','block','anim'):
##				v.errors.pop(v.errors.index('#2:Missing fullres'))

##		# DEPRECATE? Assert versions are alphabetical/chronologically the same. This byust be done within each layer
##		#versions_by_name = sorted(check_errors, key=lambda v: v.code)
##		#versions_by_name.reverse()
##		versions_by_date = sorted(check_errors, key=lambda v: v.dates['newest'])
####		if versions_by_name != versions_by_date:
####			for v in versions:
####				v.errors.insert(0, '#1:Alphabetical/chronological order mismatch')

	return versions


def extract_filesystem_version(imseqs, step='',
                               metadata=None, version_class=None, extract_passes=True):
	'''Extracts version from a list of image sequences (``qpath.imseq.Imseq``),
	or a list of files.

	Returns a list of `qpath.imseq.FileSystemVersion`` objects, unless an alternate
	``version_class`` is passed.

	NOTE: We are assuming that the current folder only contains ONE version for ONE shot
	'''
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

	if step in ('light', 'render'):
		if extract_passes:
			# Qvisten specific - extract render passes based on file name
			imseqsss = imseqs[:]
			render_passes, beauty = extract_render_passes(imseqs)
		else:
			render_passes, beauty = None, None, imseqs

		if not beauty:
			# probably some strangely named shot, so use whichever files were found
			beauty = [imseqs[0]] # damnit
		version = qversion.FileSystemVersion('code', 'name',
		                                     beauty, render_passes,
		                                     metadata=metadata)

	else:
		version = qversion.FileSystemVersion('CODE', name, imseqs,
		                                     metadata=metadata)

	if not version.equal_length: # all imseqs inside folder are same length
		# TODO: Missing frames when length mismatch
		version.errors.append('#1:Fullres/proxy different length')
##	if version.missing_frames:
##		version.errors.append('#1:Missing frame (%i)'%len(version.missing_frames))
	if version.overshoot and 'animatic' not in step: # imseq longer than length specifiedin metadata
		version.errors.append('#2:Too many frames')

	# solan/pelle hack
	for i, e in enumerate(version.errors):
		if e == '#2:Missing proxy':
			if version.filetypes==['png']:
				version.errors[i] = '#5:Missing fullres'

	return version

def extract_render_passes(imseqs):
	"""Extract passes (beauty, zdepth, etc) from a list of image sequence"""
	id_passes, render_passes, beauty = None, None, None
	if any(['beauty' in imq['name'] for imq in imseqs]):
		id_passes = {}
		render_passes = {}
		beauty = []

		for imq in imseqs:
			chunks = imq['files'][0].split('.')
##			# This is just for pelle id passes, so actuallu it's deprecated'
##			if chunks[-1]=='png' and all([x.isdigit() for x in chunks[-3]]): # name.num.ext
##				id_passes.setdefault(chunks[-2], [])
##				id_passes[chunks[-2]].append(imq)
##			else:
			passname = chunks[-3].split('-')[-1]
			if passname=='beauty':
				beauty.append(imq)
			else:
				render_passes.setdefault(passname, [])
				render_passes[passname].append(imq)
	return render_passes, beauty

if __name__=='__main__':
	imseqs = [
	    {'name': 'render_v001-beauty',
	     'files': [('/project/render-beauty.%04d.exr' % i) for i in range(20)]},
	    {'name': 'render_v001-zdepth',
	     'files': [('/project/render-zdepth.%04d.exr' % i) for i in range(20)]},
	    {'name': 'render_v001-aov',
	     'files': [('/project/render-aov.%04d.exr' % i) for i in range(20)]},
	]
	render_passes, beauty = extract_render_passes(imseqs)
	assert len(render_passes)==2
	assert len(beauty)==1


##		# TODO: Total change how to set path_root, path_full. Just chipping off drive is meaningless
##		v.path_root, v.path_base = path_rot_hackySchmacky(v.path_root, v.path_base)
def _path_banana(projectdir, path_full):
	path_root = projectdir
	path_full = path_full.replace('\\','/')
	if path_root not in path_full:
		path_root = ''
		path_base = path_full
	else:
		path_base = path_full.replace(projectdir, '')
		if path_root.endswith('/'):
			path_root = path_root[:-1]
		if path_base.startswith('/'):
			path_base = path_base[1:]

	# oh but what the FUCK, man. Fix this bug. Using path_full above, and that HAS extension
	for ext in FILETYPES:
		path_base = path_base.replace('.'+ext, '.%s')
	return path_root, path_base



def save_versions(projectdir,
                  versions_on_disk,
                  db_versions = None,
                  code = None,
                  name = None,
                  layer = None,
                  step = None,
                  project = None,
                  sequence = None,
                  shot = None,
                  take = None,
                  commit = True):
	# print '\n'.join(v.path_full for v in versions_on_disk)
	args = locals().copy()
	try:
		_debug(unicode(locals()))
	except:
		print 'unicode error'

	db_versions_new = []
	db_versions_updated = []

	if not isinstance(db_versions, dict):
		# todo 2014-10-03 normalize, use some qpath.compare function?
		# fixed Alvaro bug (orphan versions)
		db_version_dict = {}
		for v in db_versions:
			if not v.path_base:
				print 'VERSION ERROR', v
			else:
				db_version_dict[v.path_base.lower()] = v
		#dict((v.path_base.lower(), v) for v in db_versions)
	else:
		db_version_dict = db_versions
	del(db_versions)

	for v in versions_on_disk:
		v.path_root, v.path_base = _path_banana(projectdir, v.path_full)

		# todo 2014-10-03 normalize, use some qpath.compare function?
		db_version = db_version_dict.get(v.path_base.lower())
		step = step or v.step

		if db_version is None:
			# 2015-02-27: only set code,layer,step,project shot etc on NEW versions
			name, code,layer = args['name'],args['code'],args['layer']
			if (name,code,layer) == (None, None, None):
				name, code, layer = CODE(v.metadata['projectname'], step,
					                     v.metadata['shotname'], v.path_base)
			db_version = Version(code = code,
			                     name = name,
			                     layer = layer,
			                     step = step,
			                     project = project,
			                     sequence = sequence,
			                     shot = shot,
			                     take = take)
			db_version.__NEW__ = True
			db_versions_new.append(db_version)
			if commit:
				Version.session.add(db_version)
		else:
			db_version.__NEW__ = False
			db_versions_updated.append(db_version)

		version_args = dict(days         = len(v.dates['days']),
		                    source_out   = v.end, # clean up!
		                    equal_length = v.equal_length,
		                    _errors      = v.errors,
		                    _filetypes   = v.filetypes, #!!!
		                    length       = v.length, #!
		                    missing_frameranges = v.missing_frameranges,
		                    path_root    = v.path_root,
		                    path_base    = v.path_base,
		                    source_in    = v.start,
		                    size         = v.size,
		                    age_difference = v.dates['age_difference'].seconds)

		if not sequence and shot:
			version_args['sequence_id'] = shot.sequence_id
		if 'sequence' in version_args and 'sequence_id' in version_args and not sequence:
			# old bugfix - what the hell is this for
			del(version_args['sequence'])

		if v.dates['newest']: # str(v.dates['newest']).split('.')[0], str(db_version.newest)
			if str(v.dates['newest']).split('.')[0] != str(db_version.newest):
				db_version.newest = v.dates['newest']
				#print str(v.dates['newest']).split('.')[0] , str(db_version.newest)

		if v.dates['oldest']: # str(v.dates['oldest']).split('.')[0], str(db_version.oldest)
			if str(v.dates['oldest']).split('.')[0] != str(db_version.oldest):
				db_version.oldest = v.dates['oldest']
				str(v.dates['oldest']).split('.')[0] , str(db_version.oldest)

		if 'solan2' not in v.path_base:
			if step=='shoot': # Solan2 render passes bug 38386
				step
			if v.render_passes:
				db_version._render_passes = ','.join(sorted(v.render_passes.keys()))
			else:
				db_version._render_passes = None

		for key, value in version_args.items():
			if key in ('_errors', '_filetypes'):
				if value:
					if db_version[key] != ','.join(value):
						db_version[key] = value
				elif db_version[key] is not None:
					db_version[key] = None
			else:
				value_db = db_version[key];SARDIN=key,value
				if key=='size':
					key
				if value_db != value:
					db_version[key] = value

	versions = db_versions_new + db_versions_updated
	if not versions:
		return [],[]
	set_master(versions, step, take)

	if commit:
		Version.session.commit()
	SAVED_NEW.extend(db_versions_new)
	return db_versions_new, db_versions_updated


def set_master(versions, step, take=None, commit=False):
	versions = sorted(versions, key=lambda x: x.code)
	versions.reverse()
	if 'q666' in versions[0].code:
		return

	if step == 'render':
		# todo, master per layer
		found_master = False
		main_versions = [v for v in versions if v.layer == 'main']
		extra_layers = [v for v in versions if v.layer != 'main']

		if any([v.master is True for v in extra_layers]):
			print 'Not a master layer'
			v

		real_versions = [v for v in main_versions
		                 if v.status not in ('purge','purged','omt')]
		if real_versions and not real_versions[0].master:
			print 'Last not master',v
			v
		del(real_versions)


		if main_versions \
		   and all([v.status in ('purge','purged','omt') for v in main_versions]):
			# all versions are purge/omit
			if all([v.master in (False, None) for v in main_versions]):
				# master NOT set on any existing versions; set it on last one
				print 'MASTER      %s (status/master: %s/%s>True)' % (v, v.status,v.master)
				main_versions[0].master = True
				if commit:
					Version.commit()
			return
		for v in main_versions:
			if v.layer == 'main':
				if v.status in ('purge','purged','omt'):
					if v.master is True:
						print 'REMOVE      %s (status/master: %s/%s>False)' % (v, v.status,v.master)
						v.master = False
					else:
						pass
					#print 'IGNORE      %s (status/master: %s/%s)' % (v, v.status,v.master)
				else:
					if found_master:
						if v.master is True:
							print 'not master:     %s (status/master: %s/%s>False)' % (v, v.status,v.master)
							v.master = False
					else:
						# first decent version
						# todo: check length
						if v.master in (False, None):
							print 'MASTER      %s (status/master: %s/%s>True)' % (v, v.status,v.master)
							v.master = True
						found_master = True
			elif v.master is True:
				print 'not main:   %s (status/master: %s/%s>False)' % (v, v.status,v.master)
				v.master = False
	else:
		if versions[0].project.technique.lower() == 'stop motion' and take:
			try:
				versions[0].master = take.main
			except:
				print 'Failed to set version.master to Take.main (%s)' % take.main
			#if 'anim1' in versions[0].code or step=='comp':
			#	versions[0].master = True
		else:
			versions[0].master = True # hnggggh, takes
	if commit:
		Version.commit()

# hmmm
"""
q006.0_s007.0
q009.0_s004.0
q012.0_s003.0
q015.5_s002.0
q015.5_s017.0
q006.0_s002.0

q002.5_s029.0 padding
q046.0_x last version no bg
q071.0_s005.0_render_main-amandaPass

"""


##if __name__=='__main__':
##	allversions = Version.find(Version.projectname=='knutsen',
##	                           Version.code.like('q059.0_s006.0%'),
##	                           Version.step=='render')
##	versions = {}
##	for v in allversions:
##		versions.setdefault(v.shot_id, [])
##		versions[v.shot_id].append(v)
##	for shot_id, versions in versions.items():
##		set_master(versions, 'render', False)
##	Version.commit()

##	versions = {}
##	for v in allversions:
##		versions.setdefault(v.code, [])
##		versions[v.code].append(v)
##	dupes = [vers for k, vers in versions.items() if len(vers)>1]
##	for v in allversions:
##		versions.setdefault(v.shot_id, [])
##		versions[v.shot_id].append(v)
"""
[Version(code='q001.0_s001.0_render_main-v007', id=22044), Version(code='q001.0_s001.0_render_main-v007', id=21620)]
[Version(code='q005.0_s028.0_render_main-v005', id=27720), Version(code='q005.0_s028.0_render_main-v005', id=26601)]
[Version(code='q009.0_s002.0_render_fx_rain-v011', id=28221), Version(code='q009.0_s002.0_render_fx_rain-v011', id=28222)]
[Version(code='q011.0_s007.0_render_main-v001_beauty', id=26252), Version(code='q011.0_s007.0_render_main-v001_beauty', id=24760)]
[Version(code='q011.0_s008.0_render_main-v002', id=26253), Version(code='q011.0_s008.0_render_main-v002', id=26088)]
[Version(code='q011.0_s009.0_render_main-v001_beauty', id=26254), Version(code='q011.0_s009.0_render_main-v001_beauty', id=24768)]
[Version(code='q011.0_s010.0_render_main-v001_beauty', id=26255), Version(code='q011.0_s010.0_render_main-v001_beauty', id=24772)]
[Version(code='q011.0_s011.0_render_main-v001_beauty', id=26256), Version(code='q011.0_s011.0_render_main-v001_beauty', id=24776)]
[Version(code='q011.0_s012.0_render_main-v001_beauty', id=26257), Version(code='q011.0_s012.0_render_main-v001_beauty', id=24780)]
[Version(code='q011.0_s013.0_render_main-v001_beauty', id=26258), Version(code='q011.0_s013.0_render_main-v001_beauty', id=24783)]
[Version(code='q011.0_s014.0_render_main-v001_beauty', id=26259), Version(code='q011.0_s014.0_render_main-v001_beauty', id=24786)]
[Version(code='q011.0_s015.0_render_main-v001_beauty', id=26260), Version(code='q011.0_s015.0_render_main-v001_beauty', id=24789)]
[Version(code='q011.0_s016.0_render_main-v003', id=26261), Version(code='q011.0_s016.0_render_main-v003', id=26089)]
[Version(code='q011.0_s017.0_render_main-v001_beauty', id=26262), Version(code='q011.0_s017.0_render_main-v001_beauty', id=24795)]
[Version(code='q011.0_s018.0_render_main-v001_beauty', id=26263), Version(code='q011.0_s018.0_render_main-v001_beauty', id=24798)]
[Version(code='q011.0_s019.0_render_main-v003', id=26264), Version(code='q011.0_s019.0_render_main-v003', id=26090)]
[Version(code='q011.0_s020.0_render_main-v003', id=26265), Version(code='q011.0_s020.0_render_main-v003', id=26091)]
[Version(code='q011.0_s021.0_render_main-v003', id=26266), Version(code='q011.0_s021.0_render_main-v003', id=26092)]
[Version(code='q011.0_s022.0_render_main-v003', id=26267), Version(code='q011.0_s022.0_render_main-v003', id=26093)]
[Version(code='q011.0_s023.0_render_main-v001_beauty', id=26268), Version(code='q011.0_s023.0_render_main-v001_beauty', id=24813)]
[Version(code='q011.0_s024.0_render_main-v003', id=26269), Version(code='q011.0_s024.0_render_main-v003', id=26094)]
[Version(code='q011.0_s025.0_render_main-v003', id=26270), Version(code='q011.0_s025.0_render_main-v003', id=26099)]
[Version(code='q011.0_s026.0_render_main-v001_beauty', id=26271), Version(code='q011.0_s026.0_render_main-v001_beauty', id=24822)]
[Version(code='q011.0_s027.0_render_main-v003', id=26272), Version(code='q011.0_s027.0_render_main-v003', id=26096), Version(code='q011.0_s027.0_render_main-v003', id=26097)]
[Version(code='q011.0_s028.0_render_main-v001_beauty', id=26273), Version(code='q011.0_s028.0_render_main-v001_beauty', id=24828)]
[Version(code='q011.0_s029.0_render_main-v001_beauty', id=26274), Version(code='q011.0_s029.0_render_main-v001_beauty', id=24831)]


MASTER      Version(code='q059.0_s001.0_render_main-v002', id=26797) (status/master: purge/False>True)
REMOVE      Version(code='q009.0_s001.0_render_main-v009', id=26419) (status/master: omt/True>False)
MASTER      Version(code='q009.0_s001.0_render_main-v008', id=25936) (status/master: None/False>True)
REMOVE      Version(code='q009.0_s004.0_render_main-v009', id=25616) (status/master: omt/True>False)
MASTER      Version(code='q009.0_s004.0_render_main-v008', id=25944) (status/master: None/False>True)
MASTER      Version(code='q046.0_s001.0_render_main-v013', id=27491) (status/master: None/False>True)
MASTER      Version(code='q046.0_s002.0_render_main-v004', id=27353) (status/master: None/False>True)
MASTER      Version(code='q046.0_s003.0_render_main-v004', id=27379) (status/master: None/False>True)
MASTER      Version(code='q046.0_s004.0_render_main-v004', id=27380) (status/master: None/False>True)
MASTER      Version(code='q046.0_s005.0_render_main-v004', id=27345) (status/master: None/False>True)
MASTER      Version(code='q046.0_s006.0_render_main-v004', id=27387) (status/master: None/False>True)
MASTER      Version(code='q046.0_s007.0_render_main-v004', id=27364) (status/master: None/False>True)
MASTER      Version(code='q046.0_s008.0_render_main-v004', id=27388) (status/master: None/False>True)
MASTER      Version(code='q046.0_s009.0_render_main-v004', id=27402) (status/master: None/False>True)
MASTER      Version(code='q046.0_s010.0_render_main-v004', id=27394) (status/master: None/False>True)
MASTER      Version(code='q046.0_s011.0_render_main-v004', id=27418) (status/master: None/False>True)
MASTER      Version(code='q046.0_s012.0_render_main-v004', id=27403) (status/master: None/False>True)
MASTER      Version(code='q046.0_s013.0_render_main-v004', id=27419) (status/master: None/False>True)
MASTER      Version(code='q046.0_s014.0_render_main-v004', id=27365) (status/master: None/False>True)
MASTER      Version(code='q046.0_s015.0_render_main-v004', id=27420) (status/master: None/False>True)
MASTER      Version(code='q046.0_s016.0_render_main-v004', id=27470) (status/master: None/False>True)
MASTER      Version(code='q046.0_s017.0_render_main-v004', id=27594) (status/master: None/False>True)
MASTER      Version(code='q071.0_s002.0_render_main-v002', id=26535) (status/master: None/False>True)
MASTER      Version(code='q071.0_s003.0_render_main-v002', id=26536) (status/master: None/False>True)
MASTER      Version(code='q071.0_s004.0_render_main-v002', id=26553) (status/master: None/False>True)
MASTER      Version(code='q071.0_s005.0_render_main-v002', id=26537) (status/master: None/False>True)
MASTER      Version(code='q071.0_s006.0_render_main-v002', id=26560) (status/master: None/False>True)
MASTER      Version(code='q071.0_s008.0_render_main-v003', id=26819) (status/master: None/False>True)
MASTER      Version(code='q071.0_s009.0_render_main-v003', id=26832) (status/master: None/False>True)
MASTER      Version(code='q071.0_s010.0_render_main-v003', id=26828) (status/master: None/False>True)
MASTER      Version(code='q071.0_s011.0_render_main-v003', id=26875) (status/master: None/False>True)
MASTER      Version(code='q008.7_s011.0_render_main-v003', id=27722) (status/master: None/False>True)
MASTER      Version(code='q071.0_s008.5_render_main-v003', id=26825) (status/master: None/False>True)
MASTER      Version(code='q071.0_s014.0_render_main-v003', id=26821) (status/master: None/False>True)
MASTER      Version(code='q017.0_s015.0_render_main-v010', id=27741) (status/master: None/False>True)
not master:     Version(code='q017.0_s015.0_render_main-v008', id=27153) (status/master: None/True>False)
MASTER      Version(code='q047.0_s002.0_render_main-v003', id=25730) (status/master: None/False>True)
MASTER      Version(code='q047.0_s003.0_render_main-v003', id=25744) (status/master: None/False>True)
MASTER      Version(code='q047.0_s010.0_render_main-v003', id=25864) (status/master: None/False>True)
MASTER      Version(code='q059.0_s006.0_render_main-v002', id=25568) (status/master: purge/False>True)


"""



def scan_sequence(projectname, step='', seqname='', shotnames=None, callback=None):
	# find given project in db
	project = api.resolve('Project', projectname)

	if shotnames and isinstance(shotnames, basestring):
		shotnames = [shotnames]
	if shotnames == ['']:
		shotnames = []

	# find ALL versions belonging to project. TODO: Restrict to given shots

	db_versions = m.Version.query().filter(m.Version.project==project,
	                                       m.Version.step==step)

	if shotnames:
		shot_ids = m.Shot.query(m.Shot.id).filter(m.Shot.project==project,
		                                          m.Shot.code.in_(shotnames))
		shot_ids = [s[0] for s in shot_ids]
		db_versions.filter(m.Version.shot_id.in_(shot_ids))
	db_versions = dict((v.path_base, v) for v in db_versions.all())

	# find ALL seqs belonging to project. TODO: Restrict to given shots
	seqs = m.Sequence.query(joinedload=['shots'])\
	    .filter(m.Sequence.project==project)
	if seqname:
		seqs = seqs.filter(m.Sequence.code==seqname)
	# todo: limit seq query if shotnames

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


def scan_shot(project,
              shot,
              step,
              create_thumbnails=False,
              refresh_thumbnail=False,
              callback_before=None,
              callback_after=None,
              ):
	"""Search a single shot for new versions of given step (anim, render, comp) etc"""
	tm = time.time()

	# Resolve name strings, id ints, dicts to db_records, or use given db_record
	project = api.resolve('Project', project)
	shot = api.resolve('Shot', shot, project=project, joinedload=['versions'])
	if not project:
		project = shot.project

	db_versions = shot.versions

	if callable(callback_before):
		callback_before(shot)

	# do the scan
	scanner = SearchShotFolder(step, shot)
	versions_on_disk = scanner.find_versions_on_disk()

	if not versions_on_disk:
		return []

	##	for v in versions_on_disk:
	##		v._SHOT_OBJ = shot
	##		v.step = step
	"""
	code = None,
					  name = None,
					  layer = None,
					  step = None,
					  project = None,
					  sequence = None,
					  shot = None,
					  take = None,
					  commit = True)
	"""

	# save versions on current shot
	db_versions_new, db_versions_updated = \
	    save_versions(project.path_root, versions_on_disk, db_versions,
	                  step=step, project=project, sequence=shot.sequence, shot=shot)
	for v in db_versions_new + db_versions_updated:
		print v, '%s, %s files' % (v.newest, v.length)
	print 'Updated qShot versions on %s %s in %s seconds' \
	      % (shot.code, step, round(time.time()-tm,1))

	if callable(callback_after):
		callback_after(shot, db_versions)

	if create_thumbnails or refresh_thumbnail:
		# todo: this needs some cleanimg. Only refresh if outdated
		import qshot.gui.thumbnail.filmstrip as filmstrip
		filmstrip.do_filmstrip_lalala(project,
		                              refresh=refresh_thumbnail,
		                              versions=db_versions,
		                              print_=True)
	return db_versions_new + db_versions_updated


def _VERSION_DROP_HACK_(shot, dropped):
	project = api.resolve('Project', shot['project'])
	# UNITTEST THIS 3873 - resolve shot fails when passing project
	# shot = api.resolve('Shot', shot['project'], joinedload=['versions'])
	shot = api.resolve('Shot', shot['code'], project=project, joinedload=['versions'])
	folders = []
	for f in dropped:
		if Path(f).isdir():
			folders.append(f)
		else:
			folders.append(Path(f).parent)

	for f in folders:
		versions_on_disk = find_versions_on_disk(
		    step = 'unknown',
		    render_subdirs = [f],
		    metadata={'projectname':   shot['projectname'],
		              'seqname':       shot['seqname'],
		              'shotname':      shot['code'],
		              'cut_in':        shot['cut_in'],
		              'cut_out':       shot['cut_out'],
		              'path_template': '',
		              'step':          'unknown'},
		    minimum_length = 1,
		    get_dates=True,
		    get_size=True,
		    prnt=True)
		versions_on_disk

		if versions_on_disk:
			step = '[step]'
			# QVISTEN SPECIFIC
			if 'output_anim' in f or 'output_block' in f:
				step = 'anim'
			if 'output_light' in f or 'output_render' in f:
				step = 'render'
			if 'output_comp' in f:
				step = 'comp'
			db_versions_new, db_versions_updated = \
			    save_versions(project.path_root,
			                  versions_on_disk,
			                  shot.versions,
			                  step = step,
			                  project = project,
			                  sequence = shot.sequence,
			                  shot = shot)
			yield db_versions_new + db_versions_updated

			import qshot.gui.thumbnail.filmstrip as filmstrip
			import subprocess
			command_args = dict(projectname=project.code,
			                    refresh=False,
			                    versions=[v.id for v in db_versions_new],
			                    print_=True)
			command = '%s "%s"' % (filmstrip.__file__, str(command_args))
			print command
			#yield db_versions_new + db_versions_updated
			process = subprocess.Popen(command, shell=True,
			                           stdin=subprocess.PIPE,
			                           stdout=subprocess.PIPE,
			                           stderr=subprocess.STDOUT,
			                           creationflags=0x08000000)
			#print process.communicate()
		else:
			yield None



if __name__=='__main__':
	#scan_shot('rulletrappen', 'render', 'q003.0_s001.0', None, True, True)
	# scan_shot('solan2', 'q009.0_s020.0', 'resize')
	print 'scan_shot start'
	scan_shot(*sys.argv[1:])
	#  C:/python26/python.exe "c:/qvisten_pipeline/qshot-dev/qshot/entities/version/scan_folders_command_4.py"
	# knutsen layout,block,anim,sim,render,comp q002.0_s020.0