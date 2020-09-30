import time
from scan_scene import *
from scan_scene import _set_filedates, _read_xml_data, _create_version
import qshot.sql.events


def scan_takedir2(take,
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

	TAKE = take
	project = take.project
	shot = take.shots[0]
	code, takedata = TAKE.code, TAKE.extract()

	"""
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
	"""
	DATA = {}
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
			files_fullres = exposure_dir.listdir('*.cr3')
			if not files_fullres:
				files_fullres = exposure_dir.listdir('*.cr2')
				if not files_fullres:
					files_fullres = exposure_dir.listdir('*.nef')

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
			if qshot.DEV:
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
	# usually layer,rotate,name,sequence,shotname,created,takenum,head,length_xsheet,
	# length_real,tail,code,cut_in,shots,cut_out,image_quality,exposures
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
			if qshot.DEV:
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


