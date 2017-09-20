import time
import datetime as dt
from pprint import pformat

# ------------------------------------------------------------------------------
# set sys.path
import imp, os, sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

print 'c', os.path.exists('c:/')
print 's', os.path.exists('s:/')
if not os.path.exists('s:/'):
	raise Exception('s is missing')
# ------------------------------------------------------------------------------

import qshot.config as CONFIG
from qshot.config import FEATURE, COMMERCIAL
from qshot import Path
import qshot.api.take as api_take
import qshot.api._base as api
import qshot.sql.model as m
import qshot.programs.dragon.config as dconfig
import qshot.programs.dragon.paths as take_paths
import qshot.programs.dragon.commands as take_commands
import qshot.programs.dragon.xml_read as xml_read
import qshot.thumbnail_party as thumbnail_party
from qshot.programs.dragon.helpers import _log, _log_dict
import qshot.sql.events

def _log1(level, text, verbosity, start_time=0, housekeeping=False):
	return
	#_log('qshot/scan_take', level, text, verbosity, start_time)


def find_takes(shots):
	for shot in shots: # shot = shits[0]
		#shot = shot.copy()
		#shot['shotname'] = shot.pop('code') # code/shotname is handled by get_paths()
		for local_shoot in (True,False):
			paths = take_paths.get_paths(local_shoot=local_shoot, **shot)
			if paths['scene_dir'].exists():
				takedirs = paths['scene_dir'].dirs()
				for takedir in takedirs: # takedir = takedirs[0]
					try:
						takedata = take_paths.resolve_takedata_from_path(takedir)
					except:
						continue
					scan_takedir(takedata)


def scan_takedir(takedata,
                 refresh_thumbnail = None,
                 commit = True,
                 start_time = 0,
                 verbosity = 3,
                 local_shoot = None,
                 database_records = None,
                 thumbnail_subprocess = True,
                 housekeeping = False,
                 resolve_refactor = False,
                 return_refactor = False,
                 force = False):
	no_events = qshot.sql.events.NO_EVENTS2
	qshot.sql.events.NO_EVENTS2 = True
	vrb, st = verbosity, start_time
	del(verbosity, start_time)

	# CREATE TAKE if needed. This must be done when this function is called by QTake.
	# Of course it's bloody stupid to have that functionality here (2017-01)
	if database_records:
		project, shot, TAKE = (database_records['project'],
		                       database_records['shot'],
		                       database_records['take'])
		code, takedata = TAKE.code, TAKE.extract()
	else:
		#if resolve_refactor:
		#	project, shot, code, TAKE, takedata = _resolve_things_REFACTOR(takedata, vrb, st)
	#else:
		tm = time.time()
		project, shot, code, TAKE, takedata = _resolve_things(takedata, vrb, st)
		print 'scan_takedir - %s' % TAKE.code
		print '    scan_takedir: resolve', round(time.time()-tm, 3)

	if not TAKE.id:
		# Take is being created so set machine name. Should happen elsewhere?
		import socket
		TAKE.local_shoot = local_shoot
		TAKE.machine = socket.gethostname()

##	_log1(1, 'Updating take: '%TAKE, vrb, st, housekeeping)

	# Add more data to the take
	# todo: maybe put update function on model
	DATA = dict(code     = code,
	            name     = code,
	            shots    = [shot],
	            shotname = shot.code,
	            sequence = shot.sequence,
	            layer    = takedata['layer'],
	            takenum  = takedata['takenum'],
	            rotate   = shot.rotate,
	            created  = True, # deprecate
	            #exposure_num = takedata['exposure_num']
	            )

	# read various camera related data from the take.xml file
	tm = time.time()
	# Add info from take.xml to DATA (todo 2017-01: refactor so it just returns data)
	_cut = _read_xml_data(st, vrb, TAKE, takedata, DATA, local_shoot=local_shoot)
	length_xsheet = DATA.get('length_xsheet')
	length_take_before_scan = TAKE.length_real
	print '    scan_takedir: read xml',round(time.time()-tm, 3)
	#api_take.update(TAKE, commit=False, **DATA)

	# TEMP X1 - refactor
	# use actual exposure dir for now?
	#exposure_dir = DIRHACK('exposure', takedata)
	paths = take_paths.get_paths(**takedata)

	#---------------------------------------------------------------------------
	# Get files on disk. This gives us the *real* number of frames on disk, not
	# the number inside Dragon with virtual, held and hidden frames
	files_fullres = []
	exposure_dir = paths['exposure_dir']
	tm = time.time()
	if exposure_dir.exists():
		files_fullres = exposure_dir.listdir('*.jpg') # calling it `files_fullres` and then looking for jpgs is silly

		# Check for raw frames if no jpg files found
		if not files_fullres:
			files_fullres = exposure_dir.listdir('*.'+dconfig.RAW_EXT)
		print ('    scan_takedir: check folder - %s sec; %i jpg frames'
	           % (round(time.time()-tm, 3), len(files_fullres)))
	else:
		qshot.sql.events.NO_EVENTS2 = no_events
		if return_refactor:
			return {'take': TAKE,
			        'result': 'missing_folder'}
		return None

##	if not TAKE.length_real and not files_fullres:
##      return jabba jabba

	if TAKE.length_real and not files_fullres:
		# Maybe take has beeen moved to server, but Take.moved is still False
		qshot.sql.events.NO_EVENTS2 = no_events
		if return_refactor:
			return {'take': TAKE,
			        'result': 'no_files_found'}
		return None

	#used when housekeeping
	if TAKE.length_real != len(files_fullres):
		print 'FILES  NEW LENGTH', TAKE, TAKE.length_real, len(files_fullres)
	if 'length_xsheet' not in DATA:
		print 'XML read error', TAKE
	elif TAKE.length_xsheet != DATA['length_xsheet']:
		print 'XSHEET NEW LENGTH', TAKE, TAKE.length_xsheet, DATA['length_xsheet']

	# 2017 update - set started to start frame of first frame in take, excluding backup frames
##	if files_fullres \
##	   and ((TAKE.status not in ('Denoised','Shoot Done', 'omt')
##	         or TAKE.description in ('',None))\
##	        or TAKE.started > dt.datetime(2017, 9, 17)):
##		0
	_set_filedates(TAKE, paths, files_fullres)


	if not force \
	   and TAKE.length_real == len(files_fullres) \
	   and TAKE.length_xsheet == length_xsheet:
		# do nothing more
		print 'Take unchanged'
		if return_refactor:
			return {'take': TAKE,
			        'result': 'filecount_unchanged'}
		return TAKE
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
			if 'qshot-dev' in __file__:
				take_commands.set_take_status(TAKE, status, shot=shot)
			else:
				try:
					take_commands.set_take_status(TAKE, status, shot=shot)
				except:
					DATA['status'] = status
	try:
		# Set shoot week if shooting has started for real - TODO: Update this for Solan
		if shot.shoot_week in (0,666,None)\
	       and TAKE.status not in (None,'','wtg','rdy','Planned', 'planned','omt'):
			import qshot.apps.sm_schedule.schedule_weeks_solan3 as weeks
			shot.shoot_week = weeks.CURRENT_WEEK
	except:
		shot
	# --------------------------------------------------------------------------

##	_log_dict(2, DATA, vrb)

	# Update take record
	# usually layer,rotate,name,sequence,shotname,created,takenum,head,length_xsheet,length_real,tail,code,cut_in,shots,cut_out,image_quality,exposures
	api_take.update(TAKE, commit=False, **DATA)

	# commit to database
##	_log1(3, u'Commit take '+repr(TAKE), vrb, st)

	# cheap fix for setting main take 2016-05-31
	set_take_main(TAKE)
##	TAKE.commit()
##	_log1(2, u'Committed take '+repr(TAKE), vrb, st)
##	_log1(1, 'length full/real: %s/%s' % (TAKE.length_full,TAKE.length_real), vrb, st)

	if length_take_before_scan != len(files_fullres)\
	   or len(files_fullres) and not TAKE.versions:
		db_versions = _create_version(project, shot, TAKE, takedata, exposure_dir,
		                              'shoot', vrb, st)
		TAKE.commit()
		#print '#1 db versions', db_versions
		#print '#2 db refresh_thumbnail', refresh_thumbnail
		if any([getattr(v, '__NEW__', False) for v in db_versions]):
			print 'NEW VERSIONS', db_versions
		if db_versions:
			if 'qshot-dev' in __file__:
				_create_shot_thumbnail(refresh_thumbnail, project, shot, TAKE,
				                       db_versions, thumbnail_subprocess, st, vrb)
			else:
				try:
					_create_shot_thumbnail(refresh_thumbnail, project, shot, TAKE,
					                       db_versions, thumbnail_subprocess, st, vrb)
				except Exception as err:
					print 'ERROR maybe refresh thumbnails', err
			#print '#4 refresh_thumbnail', refresh_thumbnail
			#fitteprosessen(refresh_thumbnail, shot, st, project, vrb, TAKE, thumbnail_subprocess)
	else:
		TAKE.commit()

	qshot.sql.events.NO_EVENTS2 = no_events
	if return_refactor:
		return {'take': TAKE,
		        'result': 'updated'}
	else:
		return TAKE

SET_OLDEST = False
def _set_filedates(take, paths, files_fullres):
	if files_fullres:
		files_by_date = {}
		for f in files_fullres:
			files_by_date[f.modified().datetime] = f
		oldest = sorted(files_by_date)[0]

		if SET_OLDEST:
			backup_by_date, oldest_backup = {}, None
			if paths.backup_dir.exists():
				for f in paths.backup_dir.listdir('*.jpg'):
					backup_by_date[f.modified().datetime] = f
				if backup_by_date:
					oldest_backup =  sorted(backup_by_date)[0]

		take.started = oldest
		if SET_OLDEST:
			take.oldest_frame = None
		if take.status in ('',None,'rdy','ip'):
			take.finished = None
		else:
			take.finished = sorted(files_by_date)[-1]

		# Add a user friendly note if dates are different. Using description column for now
		if SET_OLDEST:
			diff = 0
			#if take.started: # print 'take: ',take.started,'\n','oldest',oldest
			if backup_by_date:
				# print 'oldest_backup: ',oldest_backup,'\n','oldest         ',oldest
				if oldest > oldest_backup:
					diff = (oldest - oldest_backup).total_seconds()
				#else:
				#	diff = (oldest_backup - oldest).total_seconds()

				if diff > 2:
					take.oldest_frame = oldest_backup
					oldest_backup = oldest_backup.strftime('%B %d, %H.%M')
					if diff < 120:
						take.description = '%s seconds difference' % (int(diff))
					elif diff < 7200:
						take.description = '%s minutes difference' % (int(diff/60))
					else:
						take.description = '%s hours difference' % (int(diff/60/60))
					print take.code, ' - ', take.description.replace('\n', ' - ')
				else:
					take.description = ''



def _create_shot_thumbnail(refresh_thumbnail, project, shot, TAKE, db_versions,
                           thumbnail_subprocess, st, vrb):
	if not db_versions[0]._thumbnail and refresh_thumbnail is not False:
		refresh_thumbnail = True
	elif refresh_thumbnail=='maybe' and db_versions[0]._thumbnail:
		len_thumb, len_version = (db_versions[0].thumbnail['source_out'],
		                          db_versions[0].length)

		if len_thumb < len_version - 24:
			# Update thumbnail if at least 24 frames have been shot since last time thumb was created
			print ('_create_shot_thumbnail #1: thumb source: %i;  version length: %i' \
			       % (len_thumb, len_version))
			refresh_thumbnail = True
		elif TAKE.status.lower() in ('shoot done', 'denoised') \
		     and len_thumb < len_version:
			print ('_create_shot_thumbnail #2: shoot done/denoised -  '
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
		                  start_time=st, verbosity=vrb, rotate=shot.rotate,
		                  thumbnail_subprocess=thumbnail_subprocess)


def set_take_main(take):
	# could also do this:
	"""
	@sq.orm.validates('layer')
	def _validate_layer(self, key, value):
		# Set Take.main to True on anim1 takes automatically
		if value=='anim1' and not self.main:
			self.main = True
		return value
	"""#2017-01 Get, not set
	if not isinstance(take, m.Take):
		raise TypeError("'take' must be an SqlAlchemy instance")
	if not any([t.main for t in take.shots[0].takes]):
		# no existing take is main, so set this one to main if it's anim1 layer
		take.main = take.layer == 'anim1'
##	elif take.main is None:
##		if any([t.main for t in take.shots[0].takes]):
##			# another take is already set to main
##			take.main = False
##		else:
##			take.main = take.layer == 'anim1'
	return take.main

def _resolve_things(takedata, vrb, st):
	# Get project and shot from database
	takedata = qshot.compatibility.entity_dict(takedata)
	try:
		import qshot.sql.model as m
		project = takedata.project
		shot = takedata.shots[0]
		assert isinstance(project, m.Project)
		assert isinstance(shot, m.Shot)
	except:
		project = api.resolve('Project',
	                      takedata['projectname'])
		shot = api.resolve('Shot',
	                       takedata['shotname'],
	                       project,
	                       joinedload=['sequence', 'tasks'])

	_log1(3, u'Found project: ' + repr(project), vrb, st)
	_log1(2, u'Found shot: ' + repr(shot), vrb, st)

	if 'model.Take' in str(type(takedata)):
		_log1(3, 'Take is already database record', vrb, st)
		code = takedata.code
		TAKE = takedata
		takedata = takedata.extract() # hack
	elif isinstance(takedata, (int,long)) \
	     or (isinstance(takedata, dict) and 'id' in takedata):
		TAKE = api.resolve('Take', takedata)
		code = TAKE.code
	else:
		code = api_take.get_code(**takedata)
		# Get take from database. Create it if it doesn't exist.
		# todo: Maybe `create_if` is a little unintuitive
		TAKE = api_take.create_if(
		    project, shot, code, commit=False, data=takedata)
	return project, shot, code, TAKE, takedata

# 2.3.7 - probably not used
def _resolve_things_REFACTOR(takedata, vrb, st):
	# Get project and shot from database
	if isinstance(takedata, dict) and 'id' in takedata:
		TAKE = api.resolve('Take', takedata)
		return TAKE.project, TAKE.shots[0], TAKE.code, TAKE, TAKE.extract()
	elif 'model.Take' in str(type(takedata)):
		_log1(3, 'Take is already database record', vrb, st)
		TAKE = takedata
		return TAKE.project, TAKE.shots[0], TAKE.code, TAKE, TAKE.extract()

	project = api.resolve('Project',
	                      takedata.get('projectname',takedata.get('project')))
	shot = api.resolve('Shot',
		               takedata.get('shotname',takedata.get('shot')),
	                   project,
	                   joinedload=['sequence', 'tasks'])

	_log1(3, u'Found project: ' + repr(project), vrb, st)
	_log1(2, u'Found shot: ' + repr(shot), vrb, st)


	if isinstance(takedata, dict):
		TAKE = api.resolve('Take', takedata.get('take',
		                                takedata.get('takename',
		                                    takedata.get('code'))),
		                   project)
		code = TAKE.code
		takedata = TAKE.extract()
	else:
		code = api_take.get_code(**takedata)
		# Get take from database. Create it if it doesn't exist.
		# todo: Maybe `create_if` is a little unintuitive
		TAKE = api_take.create_if(project, shot, code, commit=False)
		takedata = TAKE.extract()
	return project, shot, code, TAKE, takedata
# /2.3.7


##def DIRHACK(exposure, takedata):
##	takedir = Path(takedata.get('takedir', takedata.get('path_base')))
##	if 'x1' in takedata.lower():
##		print 'x1 error 3939'


def __qshot_30_set_take_status(TAKE, DATA, shot):
	"""Auto set status if it hasn't been set already"""
	if TAKE.status in (None,'','wtg','rdy','Planned','planned'):
		# set to In Progress if any frames have been shot, else Ready to Start
		status = ['rdy','ip'][DATA['length_real'] > 0]

		# this ALWAYS commits!
		if IS_DEV:
			take_commands.set_take_status(TAKE, status, shot=shot)
		else:
			try:
				take_commands.set_take_status(TAKE, status, shot=shot)
			except Exception as err:
				print 'ERROR: set_take_status failed'
				print repr(err)
				DATA['status'] = status

def __qshot_30_set_shoot_week(shot, TAKE):
	"""	set shoot week if shooting has started for real"""
	def do_it():
		if shot.shoot_week in (0,666,None)\
	       and TAKE.status not in (None,'','wtg','rdy','Planned', 'planned'):
			import qshot.programs.dragon.schedule_weeks as weeks
			shot.shoot_week = weeks.CURRENT_WEEK
	if IS_DEV:
		set_shoot_week()
	else:
		try:
			set_shoot_week()
		except Exception as err:
			print 'ERROR: set_shoot_week failed'
			print repr(err)


def _read_xml_data(st, vrb, TAKE, takedata, DATA, local_shoot=None):
	# todo: Which camera to read
	# todo: 2017-01 get, not set
	# this is getting both take record and take dict
	_log1(2, 'Reading take.xml data: '%TAKE, vrb, st)

	def read():
		if CONFIG.reload_dragon:
			reload(xml_read)

##		tm = time.time()
		paths = take_paths.get_paths(**takedata)
##		print '  -- read xml>get_paths',round(time.time()-tm, 3)

		xml_path = paths['xml']
##		tm = time.time()
		if not xml_path.exists():
##			print '  -- read xml_path.exists NOT',round(time.time()-tm, 3)
			return None
##		tm = time.time()
		xmldata = xml_read.read(xml_path)
##		print '  -- read xml',round(time.time()-tm, 3)
		tm = time.time()
		cam = xmldata['camera']

##		DATA.update({'iso':      cam['ISO'],
##			         'shutter':  cam['Shutter Speed'],
##			         'image_quality': cam['Image Quality']}) # push down
		DATA['image_quality'] = cam['Image Quality']

		if dconfig.DRAGON_SET_APERTURE:
			# When shooting with completely manual lenses, the aperture value in
			# take.xml will be wrong and must be entered manually
			DATA['aperture'] = cam['Aperture']

		# We usually get the audio path from the path template, but whatever is
		# set in the take.xmlfile takes priority.
		# todo: Should we save audio_offset in microseconds or frames?
		if xmldata.get('audio'):
			DATA['audio_offset']  = xmldata['audio']['microsecondOffset']
			DATA['audio_offset']  = round(DATA['audio_offset'] * 24 /  1000000.0, 0)
			DATA['audio']         = xmldata['audio']['soundFile']
		DATA['length_xsheet'] = len(xmldata['edl'])
		DATA['exposures']     = len([x for x in xmldata.keys() if x.startswith('X')])

		CUTS = {'head': None,
		        'cut_in': None, # assume default to be true unless an x-sheet note tells us differently
		        'cut_out': None,
		        'tail': None}

# extract cut in/out; broken
		try:
			for frame in sorted(xmldata['notes']['notes'].keys()):
				note = xmldata['notes']['notes'][frame]
				if note.lower()=='head':
					CUTS['head'] = int(frame)
				if note.lower()=='start':
					CUTS['cut_in'] = int(frame)
				if note.lower()=='end':
					CUTS['cut_out'] = int(frame)

			# Only set tail if end is set and total length is more
			if CUTS['cut_out'] and CUTS['cut_out'] < DATA['length_xsheet']:
				CUTS['tail'] = None
			DATA.update(CUTS)
		except Exception as err:
			print err
##		print '  -- parse xml',round(time.time()-tm, 3)
		return CUTS
	"""
	AttributeError("'int' object has no attribute 'lower'",)
	Path(u'C:/qvisten/solan2/footage/q036.0/shots/q036.0_s037.0/take/q036-0_s037-0.dgn/q036-0_s037-0_Take_anim1-t1/take.xml')

	"""

	if 'qshot-dev' in __file__:
		return read()
	else:
		try:
			return read()
		except Exception as err:
			#_log1(1, 'xml decode error: %s' % repr(err), vrb, st)
			print 'xml decode error: %s' % repr(err)


# improved a lot in 2.3.7
def scan_denoisedir(takedata, refresh_thumbnail=True, commit=True,
                    start_time=0, verbosity=3, local_shoot=None,
                    thumbnail_subprocess=False):
	print 'scan_denoisedir(**%s)' % str(locals())
	vrb, st = verbosity, start_time
	del(verbosity, start_time)

	# CREATE TAKE if needed
	project, shot, code, TAKE, takedata = _resolve_things(takedata, vrb, st)
	paths = take_paths.get_paths(**takedata)
	exposure_dir = paths['plate_dir']
	#if '/qvisten' in exposure_dir.lower():
	#	exposure_dir = 'N:/' + exposure_dir[10:]
	db_versions = _create_version(project, shot, TAKE, takedata,
	                              paths['plate_dir'],
	                              'denoise', vrb, st)

	if not db_versions:
		return

	# NOT if missing frames, you fuck
	if TAKE.status in ('Shoot Done','shoot_done', 'Resized','resized'):
		TAKE.status = 'Denoised'
		TAKE.commit()

	# never rotate denoise thumbnail
	#if db_versions:
	if refresh_thumbnail or not db_versions[0]._thumbnail:
		_create_thumbnail(project, TAKE, db_versions,
			              refresh_thumbnail = True,
			              thumbnail_subprocess = True,
			              start_time = st,
			              verbosity = vrb,
			              rotate = 0)
	TAKE.commit()
	return TAKE


# improved a lot in 2.3.7
def scan_cleanupdir(takedata, refresh_thumbnail=False, commit=True,
                    start_time=0, verbosity=3, local_shoot=None,
                    thumbnail_subprocess=False):
	print 'scan_cleanupdir(**%s)' % str(locals())
	vrb, st = verbosity, start_time
	del(verbosity, start_time)

	# CREATE TAKE if needed
	project, shot, code, TAKE, takedata = _resolve_things(takedata, vrb, st)
	paths = take_paths.get_paths(**takedata)
	exposure_dir = paths['plate_dir']
	exposure_dir = exposure_dir.replace('v001','v002')
	#if '/qvisten' in exposure_dir.lower():
	#	exposure_dir = 'N:/' + exposure_dir[10:]
	if not exposure_dir.exists():
		return TAKE
	db_versions = _create_version(project, shot, TAKE, takedata,
	                              exposure_dir,
	                              'cleanup', vrb, st)

	if not db_versions:
		return TAKE
		"""
		(project, TAKE, db_versions, refresh_thumbnail,
                      thumbnail_subprocess = True,
                      start_time=0, verbosity=3, rotate=False):
		"""
	if TAKE.status in ('Shoot Done','shoot_done', 'Resized','resized','Denoised'):
		TAKE.status = 'Cleanup'
		TAKE.commit()

	if refresh_thumbnail or not db_versions[0]._thumbnail:
		_create_thumbnail(project, TAKE, db_versions,
			              refresh_thumbnail = True,
			              thumbnail_subprocess = True,
			              start_time = st,
			              verbosity = vrb,
			              rotate = 0) # never rotate denoise thumbnail
	TAKE.commit()
	return TAKE


def _create_version(project, shot, TAKE, takedata, exposure_dir,
                    step='shoot',
                    verbosity=3, start_time=0):
	# todo: alway use hq for proxy - maybe have fullres, proxy, lowres or something?

	import qshot.entities.version.scan_folders4 as scan
	args = dict(step = step,
	            render_subdirs = exposure_dir,
	            metadata       = None,
	            cut_in         = 1,
	            cut_out        = TAKE.length_real,
	            minimum_length = 1,
	            get_dates      = True,
	            get_size       = True,
	            prnt           = True,
	            exclude_filetypes = ['dng','xmp'])
	# todo 2.3.7 - exclude +300 files
	# IMPORTANT: This gives us the *real* frames on disk, not the frames
	# inside Dragon with virtual, held and hidden frames
	_log1(1, 'Look for versions in %s' % exposure_dir, verbosity, start_time)
	versions_on_disk, files = scan.find_versions_on_disk(**args)

	if versions_on_disk:
		_log1(1, 'Found version (%i files)' % len(versions_on_disk[0].files), verbosity, start_time)
	else:
		_log1(1, 'Found no versions - project/shot/take: %s/%s/%s' %\
	          (project, shot, TAKE), verbosity, start_time)

##	# HQ PROXY DIRTY HACK
## no, no - you silly man. Versions only contain ONE path; we'll need to track representations if we gonna do this
	# save versions on current shot
	args = dict(projectdir = FEATURE+'solan2',
	            versions_on_disk = versions_on_disk,
	            name = TAKE.code+'_'+step,
	            code = TAKE.code+'_'+step,
	            master = TAKE.main,
	            layer = TAKE.layer,
	            step = step,
	            db_versions = TAKE.versions,
	            project = project,
	            shot = shot,
	            take = TAKE,
	            commit=False)
	_log_dict(2, args, verbosity)

	db_versions_new, db_versions_updated = scan.save_versions(**args)
	if db_versions_new:
		_log1(1, 'New version: '+repr(db_versions_new), verbosity, start_time)
	else:
		_log1(1, 'Updating version: '+repr(db_versions_new), verbosity, start_time)

	db_versions = db_versions_new + db_versions_updated
	if db_versions_new:
		for v in db_versions_new:
			v.add_to_session()
		db_versions_new[0].commit()
	if step!='shoot':
		for v in db_versions:
			v.rotate = 0
	very_cheap_exposure_hack(db_versions)
	return db_versions


# 2.3.7
def very_cheap_exposure_hack(db_versions):
	changed = False
	for v in db_versions:
		frame = v.pathXX() % v.source_in
		exposures = []
		for i in range(16):
			if Path(frame.replace('X1','X%i'%(i+1))).exists():
				exposures.append(i+1)
		renderpasses_string = 'X'+',X'.join(map(str, exposures))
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
                      thumbnail_subprocess = True,
                      start_time=0, verbosity=3, rotate=False):
	_log1(1, 'Thumbnail start', verbosity, start_time)

##	#thumbnail = db_versions[0].thumbnail
##	# hacky: create thumbnails for each second shot
##
##	#log('%s - %s' % (TAKE.length_real, TAKE.length_real % 24))
##	"""Only create thumbnail on first frame shot, and NOT filmstrip
##		Dragon hangs while this is done, so better to let the animator decide
##		when to do it inside qShot."""

	# bug???
	# cant run in subprocess if setting thumbnauil on record (nees to add it to THIS session)
	# or is take using version thumbnail, cant remember
	has_thumbnails= any([v._thumbnail not in ('',None) for v in  db_versions])
	if not has_thumbnails or refresh_thumbnail:# or TAKE.length_real > 1:
		tm = time.time()
		log('Create thumbnail')
		for version in db_versions:
			thumbnail_party.create_filmstrip(version,
			                                 refresh = True,
			                                 rotate = rotate)

		TAKE._thumbnail = db_versions[0]._thumbnail
		log('commit TAKE: %s' % (TAKE))
		TAKE.commit()
		_log1(1, 'Thumbnail done', verbosity, start_time)


import qshot.loggers as loggers
logname = loggers.get_logname(__file__)
log = loggers.register_logger(logname).debug

##if __name__=='__main__':
##	TAKEDATA = {'NEW': True,
##	            'code': u'q008.0_s003.0_anim1_t4',
##	            'id': 4354,
##	            'local_shoot': True,
##	            'layer': u'anim1',
##	            'takenum': 4,
##	            'project_id': 958,
##	            'projectname': u'hakkebakke',
##	            'retired': False,
##	            'rotate': None,
##	            'seqname': u'q008.0',
##	            'sequence_id': 2604,
##	            'shotname': u'q008.0_s003.0'}
##	scan_takedir(TAKEDATA)

# cleanup_shot solan2 cleanup_shot q002.0_s014.0
if __name__=='__main__':
	print '-'*100
	print 'SCRIPT',__file__
	print 'ARGS  ',' '.join(sys.argv[1:])
	print '-'*100
	if len(sys.argv)==1:
		projectname, takename = 'solan2', 'q002.0_s016.0_anim1_t1'
	else:
		projectname, takename = sys.argv[1], sys.argv[2]
	from qshot.sql.model import Take
	take = Take.find_one(Take.projectname==projectname,
	                     Take.code==takename)
	if len(sys.argv)==1:
		scan_cleanupdir(take)
	if len(sys.argv) > 3:
		scan_denoisedir(take)
	else:
		scan_convertdir(take)


"""
from qshot.sql.model import Take
takes = Take.find(Take.projectname=='solan2',
                  Take.status!='omt',
                  Take.status!='planned')
for t in takes:
	scan_takedir(t)
"""
