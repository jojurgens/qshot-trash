from __future__ import print_function

from __future__ import division
import time
from datetime import datetime
from qshot.qsix import unicode
from qshot.qsix import range2
from qshot.qsix import map2

# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp, os
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.config import drives
from qshot import Path
import qshot.api as api
import qshot.sql.model as m
import qshot.sm.takepaths as take_paths
import qshot.sm.slatepaths as slate_paths
import qshot.programs.dragon.commands as take_commands
import qshot.sm.dragonframe.xml_read as xml_read
import qshot.thumbnail as thumbnail_party
import qshot.sql.events

from qshot import loggers
LOG = loggers.getLogger(__file__)


def scan_takedir(take,
                 refresh_thumbnail = None,
                 commit = True,
                 local_shoot = None,
                 database_records = None,
                 thumbnail_subprocess = True,
                 housekeeping = False,
                 resolve_refactor = False,
                 return_refactor = False,
                 force = False):
	"""Check files in Dragonframe take folder and update various data in QShot"""
	total_time = time.time()
	no_events = qshot.sql.events.NO_EVENTS2
	qshot.sql.events.NO_EVENTS2 = True

	TAKE = api.resolve('Take', take, joinedload=['shots'])
	print('%s: Scanning %s' % (datetime.now().strftime('%H:%M:%S'), TAKE))

	project = TAKE.project
	if not TAKE.shots:
		if ' ERROR: NO SHOTS' not in TAKE.code:
			TAKE.status = 'rej'
			TAKE.code += ' ERROR: NO SHOTS'
			TAKE.commit()
		if return_refactor:
			return {'take': TAKE,
			        'result': 'no_shots'}

		return TAKE
	shot = TAKE.shots[0]
	code, takedata = TAKE.code, TAKE.extract()

	if project['code']==qshot.KARDEMOMMEBY:
		paths = slate_paths._get_paths_from_take(takedata)
	else:
		paths = take_paths.get_paths(**takedata)

	# Extract xsheet data etc from take.xml
	DATA = _read_xml_data(paths.xml)
	if DATA is None:
		# Debug this
		DATA = _read_xml_data(paths.xml)


	tm = time.time()

	# Read various camera related data from the take.xml file an add to DATA
	#   (todo 2017-01: refactor so it just returns data)
	##length_xsheet = DATA.get('length_xsheet')
	length_take_before_scan = TAKE.length_real
	##print '    scan_takedir: read xml',round(time.time()-tm, 3)
	#---------------------------------------------------------------------------

	# Get files on disk. This gives us the *real* number of frames on disk, not
	# the number inside Dragon with virtual, held and hidden frames.

	files_fullres = []
	exposure_dir = paths['exposure_dir']
	tm = time.time()
	if exposure_dir.exists():
		files_fullres = exposure_dir.listdir('*.jpg') # calling it `files_fullres` and then looking for jpgs is silly

		# Check for raw frames if no jpg files found
		if not files_fullres:
			for filetype in ('*.cr3', '*.cr2', '*.nef', '*.tif'):
				files_fullres = exposure_dir.listdir(filetype)
				if files_fullres:
					break

		print('    scan_takedir: check folder - %s sec; %i jpg frames'
	           % (round(time.time()-tm, 3), len(files_fullres)))
	else:
		qshot.sql.events.NO_EVENTS2 = no_events
		if return_refactor:
			return {'take': TAKE,
			        'result': 'missing_folder'}
		return None

	if TAKE.length_real and not files_fullres:
		# Grini Movies: Maybe take has beeen moved to server, but Take.moved is still False
		# Momme: Probably not synced to Oslo yet
		qshot.sql.events.NO_EVENTS2 = no_events
		if return_refactor:
			return {'take': TAKE,
			        'result': 'no_files_found'}
		return None

	#used when housekeeping
	if TAKE.length_real != len(files_fullres):
		print('FILES  NEW LENGTH: %s - %s > %s' % (TAKE, TAKE.length_real, len(files_fullres)))
	if 'length_xsheet' not in DATA:
		print('XML read error - %s' % TAKE)
	elif TAKE.length_xsheet != DATA['length_xsheet']:
		print('XSHEET  NEW LENGTH: %s - %s > %s' % (TAKE, TAKE.length_xsheet, DATA['length_xsheet']))

	_set_filedates(TAKE, paths, files_fullres)

	if not force \
	   and TAKE.length_real == len(files_fullres) \
	   and TAKE.length_xsheet == DATA.get('length_xsheet'):
		# do nothing more
		print('Take unchanged')
		if return_refactor:
			return {'take': TAKE,
			        'result': 'filecount_unchanged'}
		return TAKE
		### FUCKFIXwhile we sort out the thumbnail mess
		##if TAKE.rotate:
		##	versions = [v for v in take.versions if v.step=='shoot']
		##	if not versions:
		##		qshot._BREAKPOINT
		##	else:
		##		if not all([v.rotate==TAKE.rotate]):
		##			qshot._BREAKPOINT
		##		else:
		##			if return_refactor:
		##				return {'take': TAKE,
		##						'result': 'filecount_unchanged'}
		##			return TAKE
		##else:
		##	# do nothing more
		##	print('Take unchanged')
		##	if return_refactor:
		##		return {'take': TAKE,
		##				'result': 'filecount_unchanged'}
		##	return TAKE
	# --------------------------------------------------------------------------

	# Real length of take, ie number of jpg frames.
	# (What if it's only raw?. Maybe count files in feed dir instead)
	# todo: Just get the version first, then use that count
	DATA['length_real'] = len(files_fullres)

	# Auto set status if it hasn't been set already
	if TAKE.status in (None,'','wtg','rdy','Planned','planned'):
		status = ['rdy','ip'][DATA['length_real'] > 0]
		# this ALWAYS commits!
		if status != TAKE.status:
			if qshot.DEV:
				take_commands.set_take_status(TAKE, status, shot=shot)
			else:
				try:
					take_commands.set_take_status(TAKE, status, shot=shot)
				except:
					DATA['status'] = status
	# --------------------------------------------------------------------------

	# Update take record
	# usually layer,rotate,name,sequence,shotname,created,takenum,head,length_xsheet,
	# length_real,tail,code,cut_in,shots,cut_out,image_quality,exposures
	api.update_take(TAKE, commit=False, **DATA)

	# cheap fix for setting main take 2016-05-31
	set_take_main(TAKE)
	print('    length full/real: %s/%s' % (TAKE.length_full, TAKE.length_real))

	if length_take_before_scan != len(files_fullres)\
	   or len(files_fullres) and not TAKE.versions:
		db_versions = _create_version(project, shot, TAKE, takedata, exposure_dir, 'shoot')
		if commit:
			TAKE.commit()

		if any([getattr(v, '__NEW__', False) for v in db_versions]):
			print('NEW VERSIONS: %s' % db_versions)
		if db_versions:
			if qshot.DEBUGMODE:
				_create_shot_thumbnail(refresh_thumbnail,
									   project, shot, TAKE, db_versions,
									   thumbnail_subprocess=thumbnail_subprocess)
			else:
				try:
					_create_shot_thumbnail(refresh_thumbnail,
										   project, shot, TAKE, db_versions,
										   thumbnail_subprocess=thumbnail_subprocess)
				except Exception as err:
					print('ERROR maybe refresh thumbnails - %s' % err)
	else:
		TAKE.commit()

	if return_refactor:
		return {'take': TAKE,
		        'result': 'updated'}
	else:
		return TAKE

##def _create_shot_thumbnail(refresh_thumbnail, project, shot, TAKE, db_versions):
##
##	print('%s: Finished scanning %s in %s seconds'
##		  % (datetime.now().strftime('%H:%M:%S'), TAKE, time.time()-total_time))
##	qshot.sql.events.NO_EVENTS2 = no_events

def _set_filedates(take, paths, files_fullres):
	if files_fullres:
		files_by_date = {}
		for f in files_fullres:
			files_by_date[f.modified().datetime] = f
		oldest = sorted(files_by_date)[0]

		take.started = oldest
		##if SET_OLDEST:
		##	take.oldest_frame = None
		if take.status in ('',None,'rdy','ip'):
			take.finished = None
		else:
			take.finished = sorted(files_by_date)[-1]

def _create_shot_thumbnail(refresh_thumbnail, project, shot, TAKE,
						   db_versions, thumbnail_subprocess):
	if not db_versions[0]._thumbnail and refresh_thumbnail is not False:
		refresh_thumbnail = True
	elif refresh_thumbnail=='maybe' and db_versions[0]._thumbnail:
		len_thumb, len_version = (db_versions[0].thumbnail['source_out'],
		                          db_versions[0].length)

		if len_thumb < len_version - 24:
			# Update thumbnail if at least 24 frames have been shot since last time thumb was created
			print('_create_shot_thumbnail #1: thumb source: %i;  version length: %i' \
			       % (len_thumb, len_version))
			refresh_thumbnail = True
		elif TAKE.status.lower() in ('shoot done', 'denoised') \
		     and len_thumb < len_version:
			print('_create_shot_thumbnail #2: shoot done/denoised -  '
			       'thumb source: %i; version length: %i') % (len_thumb, len_version)
			# take has finished and we want to have all frames in filmstrip
			refresh_thumbnail = True

	if refresh_thumbnail is not True:
		try:
			# for some reason the filmstrip tends to NOT be generated - should
			# investigate on which machines this happens - oh YEAH, because take
			# is too short the first time the sucker runs
			filmstrip = Path(db_versions[0].thumbnail['filmstrip_path'] % 320)
			refresh_thumbnail = len_version > 1 and not filmstrip.exists()
		except:
			pass

	if refresh_thumbnail is True:
		_create_thumbnail(project, TAKE, db_versions, refresh_thumbnail,
		                  rotate=TAKE.rotate, thumbnail_subprocess=thumbnail_subprocess)


def set_take_main(take):
	if not isinstance(take, m.Take):
		raise TypeError("'take' must be an SqlAlchemy instance")

	if take.projectname==qshot.KARDEMOMMEBY:
		take.main = take.layer == 'dummyref' and take.status not in ('omt', 'rej')
	else:
		take.main = take.layer == 'anim1' and not take.status not in ('omt', 'rej')
	return take.main

def _read_xml_data(xmlfile):
	DATA = {}
	def read():
		if not Path(xmlfile).exists():
			return {}
		xmldata = xml_read.read(xmlfile)

		# We usually get the audio path from the path template, but whatever is
		# set in the take.xmlfile takes priority.
		# todo: Should we save audio_offset in microseconds or frames?
		if xmldata.get('audio'):
			DATA['audio_offset']  = xmldata['audio']['microsecondOffset']
			DATA['audio_offset']  = round(DATA['audio_offset'] * 24 //  1000000.0, 0)
			DATA['audio']         = xmldata['audio']['soundFile']

		DATA['length_xsheet'] = len(xmldata.get('edl', []))
		DATA['exposures']     = len([x for x in xmldata.keys() if x.startswith('X')])
		DATA['comment'] = []
		for frame, note in xmldata['notes_frames'].items():
			DATA['comment'].append('%s: %s' % (frame, unicode(note['notes']).replace('-', ',')))
		DATA['comment'] = ' - '.join(DATA['comment'])
		return DATA

	if qshot.DEV:
		return read()
	else:
		try:
			return read()
		except Exception as err:
			print('xml decode error: %s' % repr(err))

def _create_version(project, shot, TAKE, takedata, exposure_dir, step='shoot'):
	# todo: alway use hq for proxy - maybe have fullres, proxy, lowres or something?

	import qshot.sm.footage._deprecated.old_scan_folders as scan
	args = dict(step = step,
	            render_subdirs = exposure_dir,
	            metadata       = None,
	            ##cut_in         = 1,
	            ##cut_out        = TAKE.length_real,
	            minimum_length = 1,
	            get_dates      = True,
	            get_size       = True,
	            exclude_filetypes = ['dng','xmp'])
	# IMPORTANT: This gives us the *real* frames on disk, not the frames
	# inside Dragon with virtual, held and hidden frames
	##LOG.debug('Look for versions in %s' % exposure_dir)
	versions_on_disk, files = scan.find_versions_on_disk(**args)

	##if not versions_on_disk:
	##LOG.debug('Found version (%i files)' % len(versions_on_disk[0].files))
	##else:
	##LOG.debug('Found no versions - project/shot/take: %s/%s/%s' % (project, shot, TAKE))

	# save versions on current shot
	args = dict(projectdir = drives.feature+'solan2',
	            versions_on_disk = versions_on_disk,
	            name = TAKE.code+'_'+step,
	            code = TAKE.code+'_'+step,
	            master = TAKE.layer.lower()=='dummyref',
	            layer = TAKE.layer,
				rotate = TAKE.rotate,
	            step = step,
	            db_versions = TAKE.versions,
	            project = project,
	            shot = shot,
	            take = TAKE,
	            commit=False)

	db_versions_new, db_versions_updated = scan.save_versions(**args)
	if db_versions_new:
		print('New version: '+repr(db_versions_new))
	##else: LOG.debug('Updating version: '+repr(db_versions_new))

	db_versions = db_versions_new + db_versions_updated
	#afor v in db_versions:
	#a	v.rotate = TAKE.rotate # Just deal with it here - don't wan to mess with scan_versions
	if db_versions_new:
		for v in db_versions_new:
			v.add_to_session()
		db_versions_new[0].commit()

	if step!='shoot':
		for v in db_versions:
			v.rotate = 0
	else:
		for v in db_versions:
			v.rotate = TAKE.rotate
			v.master = TAKE.layer.lower()=='dummyref'

	very_cheap_exposure_hack(db_versions)
	return db_versions

def very_cheap_exposure_hack(db_versions):
	changed = False
	for v in db_versions:
		frame = v._path2022()
		if '%jpg' in frame:
			print("%jpg in frame 2020-09")
			frame = frame.replace('%jpg', 'jpg')
		if '%tif' in frame:
			print("%tif in frame 2020-09")
			frame = frame.replace('%tif', 'tif')
		frame = frame % v.source_in
		exposures = []
		for i in range2(16):
			if Path(frame.replace('X1','X%i'%(i+1))).exists():
				exposures.append(i+1)
		renderpasses_string = 'X'+',X'.join(map2(str, exposures))
		if v._render_passes != renderpasses_string:
			if renderpasses_string is None:
				# Solan2 render passes bug 38386
				# Damnit, some bug here. Renderpasses keep being reset to None.
				# No idea where it happens
				renderpasses_string
			v._render_passes = renderpasses_string
			changed = True
	if changed:
		db_versions[0].commit()

def _create_thumbnail(project, TAKE, db_versions, refresh_thumbnail,
                      thumbnail_subprocess = True, rotate=False):
	has_thumbnails= any([v._thumbnail not in ('',None) for v in  db_versions])
	if not has_thumbnails or refresh_thumbnail:# or TAKE.length_real > 1:
		##LOG.debug(('Create thumbnail')
		for version in db_versions:
			thumbnail_party.create_filmstrip2(version,
			                                 refresh = True,
			                                 rotate = rotate)

		TAKE._thumbnail = db_versions[0]._thumbnail
		TAKE.commit()
		print('Thumbnail done')

# Deleted scan_denoisedir(), scan_cleanupdir(), _resolve_things() - 74ed1f1a6fab882ce72fed71fa5294d2efe7ed7e