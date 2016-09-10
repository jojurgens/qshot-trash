import time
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

##print 'c', os.path.exists('c:/')
##print 's', os.path.exists('s:/')
if not os.path.exists('s:/'):
	raise Exception('s:/ is missing')
import qshot
print 'Script:        ', __file__
print 'Python version:', sys.version
print 'Python exe:    ', sys.executable
print 'Qshot:         ', qshot
print '.'*80
# ------------------------------------------------------------------------------

import qshot.config as CONFIG
from qshot.config import FEATURE, COMMERCIAL
from qshot import Path
import qshot.api.take as api_take
import qshot.api._base as api
import qshot.programs.dragon.config as dconfig
import qshot.programs.dragon.paths as take_paths
import qshot.programs.dragon.commands as take_commands
import qshot.programs.dragon.xml_read as xml_read
import qshot.thumbnail_party as thumbnail_party
from qshot.programs.dragon.helpers import _log, _log_dict

import qshot.loggers as loggers
logname = loggers.get_logname(__file__)
_debug= loggers.register_logger(logname).debug

def log(x):
	_debug(x)
	print x

def _log1(level, text, verbosity, start_time=0, housekeeping=False):
	print('qshot/scan_take', level, text, verbosity, start_time)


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
                 thumbnail_subprocess = False,
                 housekeeping = False,
                 resolve_refactor = False):
	vrb, st = verbosity, start_time
	del(verbosity, start_time)

	if database_records:
		# Project, Shot and Take database records have been passed by caller
		project, shot, TAKE = (database_records['project'],
		                       database_records['shot'],
		                       database_records['take'])
		code, takedata = TAKE.code, TAKE.extract()
	else:
		TAKE = api.resolve('Take', takedata, joinedload=['project','shots'])
		takedata = TAKE.extract()
		project = TAKE.project
		shot = TAKE.shots[0]

##		# Fetch Project, Shot and Take database records
##		if resolve_refactor:
##			project, shot, code, TAKE, takedata = _resolve_things_REFACTOR(takedata, vrb, st)
##		else:
##			project, shot, code, TAKE, takedata = _resolve_things(takedata, vrb, st)

##	if not TAKE.id:
##		# Hmm, this is run WHILE take is created. Stupid and clumsy
##		# Set the machine the take is shot on
##		TAKE.code = api_take.get_code(shotname, layer, takenum, exposure)
##		TAKE.name = TAKE.code
##
##		import socket
##		TAKE.local_shoot = local_shoot
##		TAKE.machine = socket.gethostname()
##
####	_log1(1, 'Updating take: '%TAKE, vrb, st, housekeeping)
##
##	# Add more data to the take
##	# todo: maybe put update function on model
####	DATA = dict(shots = [shot],
####	            #shotname = shot.code,
####	            #sequence = shot.sequence,
####	            layer = takedata['layer'],
####	            takenum = takedata['takenum'],
####	            rotate = shot.rotate,
####	            created = True, # deprecate
####	            #exposure_num = takedata['exposure_num']
####	            )

	# read various camera related data from the take.xml file
	DATA = _read_xml_data(st, vrb, TAKE, takedata, local_shoot=local_shoot)
	paths = take_paths.get_paths(**takedata)

	# Get files on disk. This gives us the *real* number of frames on disk, not
	# the number inside Dragon with virtual, held and hidden frames
	filecount = _count_files_on_disk(TAKE, paths, DATA)
	if filecount is False:
		# local shooting machine offline?
		return
	DATA['length_real'] = filecount

	CHANGED = []
	if TAKE.length_real != filecount:
		CHANGED.append("Changed 'Length on Disk' from %s to %s" \
		               % (TAKE.length_real, filecount))
	if TAKE.length_xsheet != DATA['length_xsheet']:
		CHANGED.append("Changed 'xsheet length' from %s to %s" \
		               % (TAKE.length_xsheet, DATA['length_xsheet']))

	# Auto set status if it hasn't been set already
	_set_status_and_shootdates(TAKE, shot, DATA, filecount)

	# Update take record
	api_take.update(TAKE, commit=False, **DATA)

	# commit to database
	_log1(3, u'Commit take '+repr(TAKE), vrb, st)
	TAKE.commit()
	_log1(2, u'Committed take '+repr(TAKE), vrb, st)
	_log1(1, 'length full/real: %s/%s' % (TAKE.length_full,TAKE.length_real), vrb, st)

	if filecount:
		db_versions = _create_version(project, shot, TAKE, takedata,
		                              paths['exposure_dir'], 'shoot', vrb, st)
		TAKE.commit()
		print '#1 db versions', db_versions
		print '#2 db refresh_thumbnail', refresh_thumbnail
		#if any([getattr(v, '__NEW__', False) for v in db_versions]):
		for v in db_versions:
			if getattr(v, '__NEW__', False):
				print 'NEW VERSIONS', db_versions  # 2.3.7
				CHANGED.append('Created Version %s' % v)

		if db_versions:
			try:
				if not db_versions[0]._thumbnail and refresh_thumbnail is not False:
					refresh_thumbnail = True
				elif refresh_thumbnail=='maybe' and db_versions[0]._thumbnail:
					print '#3 old thumb/current version', db_versions[0].thumbnail['source_out'],  db_versions[0].length
					if db_versions[0].thumbnail['source_out'] < db_versions[0].length - 24:
						refresh_thumbnail = True
			except Exception as err:
				print 'maybe refresh thumbnails', err
			print '#4 refresh_thumbnail', refresh_thumbnail

			if refresh_thumbnail is True:
				CHANGED.append('Generated thumbnail')
				_create_thumbnail(project, TAKE, db_versions, refresh_thumbnail,
					              start_time=st, verbosity=vrb, rotate=shot.rotate,
				                  thumbnail_subprocess=thumbnail_subprocess)

	try:
		import qshot.sql.helpers as sqh
		sqh.execute("UPDATE VERSION SET MASTER = 1 WHERE CODE     LIKE '%anim1%' AND projectname='hakkebakke' AND step='shoot';")
		sqh.execute("UPDATE VERSION SET master = 0 WHERE CODE NOT LIKE '%anim1%' AND projectname='hakkebakke' AND step='shoot'")
	except:
		pass
	return TAKE, CHANGED

def _set_status_and_shootdates(TAKE, shot, DATA, filecount):
	if TAKE.status in (None,'','wtg','rdy','Planned','planned'):
		status = ['rdy','ip'][filecount > 0]
		# this ALWAYS commits!
		if status != TAKE.status: # 2.3.7
			if 'qshot-dev' in __file__:
				take_commands.set_take_status(TAKE, status, shot=shot)
			else:
				try:
					take_commands.set_take_status(TAKE, status, shot=shot)
				except:
					DATA['status'] = status
	try:
		# set shoot week if shooting has started for real
		if shot.shoot_week in (0,666,None)\
	       and TAKE.status not in (None,'','wtg','rdy','Planned', 'planned','omt'):
			import qshot.apps.sm_schedule.schedule_weeks as weeks
			shot.shoot_week = weeks.CURRENT_WEEK
	except:
		pass

def _count_files_on_disk(TAKE, paths, DATA):
	files_fullres = []
	exposure_dir = paths['exposure_dir']
	if exposure_dir.exists():
		files_fullres = exposure_dir.files('*.jpg')

		# Check for raw frames if no jpg files found
		if not files_fullres:
			files_fullres = exposure_dir.files('*.'+dconfig.RAW_EXT)

	if TAKE.length_real and not files_fullres: # 2.3.7
		# probably local shooting folder offline
		return False

	#used when housekeeping
	if TAKE.length_real != len(files_fullres):
		print 'FILES  NEW LENGTH', TAKE, TAKE.length_real, len(files_fullres)
##		refresh_thumbnail = len(files_fullres) > 1
	if 'length_xsheet' not in DATA:
		print 'XML read error', TAKE
	elif TAKE.length_xsheet != DATA['length_xsheet']:
		print 'XSHEET NEW LENGTH', TAKE, TAKE.length_xsheet, DATA['length_xsheet']
	return len(files_fullres)


def _resolve_things(takedata, vrb, st):
	# Get project and shot from database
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


def _resolve_things_REFACTOR(projectname, TAKE, vrb, st):
	if not isinstance(TAKE, basestring):
		raise TypeError('take')
##	# Get project and shot from database
##	if isinstance(takedata, dict) and 'id' in takedata:
##		TAKE = api.resolve('Take', takedata)
##		return TAKE.project, TAKE.shots[0], TAKE.code, TAKE, TAKE.extract()
##	elif 'model.Take' in str(type(takedata)):
##		_log1(3, 'Take is already database record', vrb, st)
##		TAKE = takedata
##		return TAKE.project, TAKE.shots[0], TAKE.code, TAKE, TAKE.extract()

	TAKE = api.resolve('Take', TAKE, project=projectname)
	#takedata = TAKE.__dict__ # bah
	project = TAKE.project
	shot = TAKE.shots[0]

##	shot = 	api.resolve('Shot',
##		               takedata.get('shotname',takedata.get('shot')),
##	                   project,
##	                   joinedload=['sequence', 'tasks'])
	_log1(3, u'Found project: ' + repr(project), vrb, st)
	_log1(2, u'Found shot: ' + repr(shot), vrb, st)
##	if isinstance(takedata, dict):
##		TAKE = api.resolve('Take', takedata.get('take',
##		                                takedata.get('takename',
##		                                    takedata.get('code'))),
##		                   project)
##		code = TAKE.code
##		takedata = TAKE.extract()
##	else:
	#code = api_take.get_code(**takedata)
	#code = api_take.get_code(shot.code, TAKE.layer, TAKE.takenum)
##	TAKE = api_take.create_if(project, shot, code, commit=False)
	#takedata =
	return project, shot, TAKE#, TAKE.extract()

##def DIRHACK(exposure, takedata):
##	takedir = Path(takedata.get('takedir', takedata.get('path_base')))
##	if 'x1' in takedata.lower():
##		print 'x1 error 3939'



# messed this up in a merge - not sure what
"""
def _resolve_things_REFACTOR_FUCKMERGEMESS(takedata, vrb, st):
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

		TAKE = api_take.create_if(project, shot, code, commit=False)
		takedata = TAKE.extract()
	return project, shot, code, TAKE, takedata

##def DIRHACK(exposure, takedata):
##	takedir = Path(takedata.get('takedir', takedata.get('path_base')))
##	if 'x1' in takedata.lower():
##		print 'x1 error 3939'
"""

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


def _read_xml_data(st, vrb, TAKE, takedata, local_shoot=None):
	# todo: Which camera to read
	# this is getting both take record and take dict
	_log1(2, 'Reading take.xml data: '%TAKE, vrb, st)

	if 1:
		if CONFIG.reload_dragon:
			reload(xml_read)

		paths = take_paths.get_paths(**takedata)
		xml_path = paths['xml']
		if not xml_path.exists():
			return None
		xmldata = xml_read.read(xml_path)
		cam = xmldata['camera']
		DATA = {}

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

		return DATA


def _scan_platedir_print(printdata):
	for k in ('take', 'projectname'):
		if not isinstance(printdata[k], basestring):
			try:
				printdata[k] = printdata[k]['code']
			except:
				pass
	print ("scan_platedir(take='{take}', projectname='{projectname}, commit={commit},"
          " start_time={start_time}, local_shoot={local_shoot})").format(**printdata)

def scan_platedir(take, projectname='', refresh_thumbnail=True, commit=True,
                  start_time=0, verbosity=3, local_shoot=None,
                  thumbnail_subprocess=False, five_k=False, print_nothing=False):
	_args = locals().copy()
	if not print_nothing:
		_scan_platedir_print(locals().copy())
	vrb, st = verbosity, start_time
	del(verbosity, start_time)
	# --------------------------------------------------------------------------

	# CREATE TAKE if needed
	project, shot, TAKE = _resolve_things_REFACTOR(projectname, take, vrb, st)
	del(take)

	paths = take_paths.get_paths(**TAKE.__dict__)
	platedir = paths['plate_dir'].parent
	if five_k:
		platedir = platedir.replace('/plate/', '/plate_5k/')
	if not platedir.exists():
		return TAKE
	for versiondir in platedir.dirs('*v0*'):
		step = 'denoise' if 'v001' in versiondir else 'cleanup'

		db_versions = _create_version(project, shot, TAKE, TAKE,
			                          exposure_dir = versiondir,
			                          step = step,
		                              verbosity = vrb,
		                              start_time = st,
		                              five_k = five_k)

		if not db_versions:
			return TAKE

		if TAKE.status in ('Shoot Done','shoot_done'):
			TAKE.status = 'Denoised'
			TAKE.commit()

		if refresh_thumbnail or not db_versions[0]._thumbnail:
			_create_thumbnail(project, TAKE, db_versions,
				              refresh = True,
				              thumbnail_subprocess = True, # mah
				              start_time = st,
				              verbosity = vrb,
				              rotate = 0) # never rotate denoise thumbnail
	TAKE.commit()
	return TAKE

NEW_VERSIONS = []
def _create_version(project, shot, TAKE, takedata, exposure_dir,
                    step='shoot', five_k = False,
                    verbosity=3, start_time=0):
	# todo: alway use hq for proxy - maybe have fullres, proxy, lowres or something?

	import qshot.entities.version.scan_folders4 as scan
	args = dict(step = step,
	            render_subdirs = exposure_dir,
	            metadata       = {'cut_in': 1,
	                              'cut_out': TAKE.length_real,
	                              'projectname': project.code,
	                              'step': step},
	            cut_in         = 1,
	            cut_out        = TAKE.length_real,
	            minimum_length = 1,
	            get_dates      = True,
	            get_size       = True,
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
## no, no - you silly man. Versions only contain ONE path; we'll need to track
### representations if we gonna do this

	# save versions on current shot
	five_k_str = '_5k' if five_k else ''
	args = dict(projectdir = 'N:/solan2', # you such a joke, man
	            versions_on_disk = versions_on_disk,
	            name = TAKE.code + '_' + step + five_k_str,
	            code = TAKE.code + '_' + step + five_k_str,
	            layer = TAKE.layer,
	            step = step,
	            db_versions = TAKE.versions,
	            project = project,
	            shot = shot,
	            take = TAKE,
	            commit=False)
	# print a giddamn lot of stuff:
	#_log_dict(2, args, verbosity)

	db_versions_new, db_versions_updated = scan.save_versions(**args)
	if db_versions_new:
		NEW_VERSIONS.append(db_versions_new)
		_log1(1, 'New version: '+repr(db_versions_new), verbosity, start_time)
	else:
		_log1(1, 'Updating version: '+repr(db_versions_new), verbosity, start_time)

	db_versions = db_versions_new + db_versions_updated
	if db_versions_new:
		for v in db_versions_new:
			v.add_to_session()
		db_versions_new[0].commit()
	if step!='shoot': # only shoot versions should need rotate; the others are auto rotated by Nuke
		for v in db_versions:
			v.rotate = 0
	_set_exposures_as_renderpasses(db_versions)
	return db_versions


def _set_exposures_as_renderpasses(db_versions):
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

##def _fix_wrong_5k_name():
##	from qshot.sql.model import Version
##	versions = Version.find(Version.projectname=='hakkebakke',
##	                        Version.code.like('%5k%'))
##	for v in versions:
##		if 'plate_5k' not in v.path_base:
##			print v.path_base
##			v.code = 	v.code.replace('_5k','')
##	Version.commit()
##
##_fix_wrong_5k_name()


def _create_thumbnail(project, TAKE, db_versions, refresh,
                      thumbnail_subprocess = True,
                      start_time=0, verbosity=3, rotate=False):
	_log1(1, 'Thumbnail start', verbosity, start_time)

	# bug??? Cant run in subprocess if setting thumbnail on record (needs to
	# add it to THIS session) or is take using version thumbnail, cant remember

	has_thumbnails= any([v._thumbnail not in ('',None) for v in  db_versions])

	if not has_thumbnails or refresh:# or TAKE.length_real > 1:
		tm = time.time()
		log('Create thumbnail')
		shitamaboob = thumbnail_party.create_filmstrip(db_versions,
		                                               rotate=rotate,
		                                               refresh=refresh)
		log('Created thumbnails in %s seconds' % round(time.time()-tm, 3))

		TAKE._thumbnail = db_versions[0]._thumbnail
		log('commit TAKE: %s' % (TAKE))
		TAKE.commit()

		_log1(1, 'Thumbnail done', verbosity, start_time)


if __name__=='__main__':
	print '\n%s\n' % ' '.join(['"%s"' % x for x in sys.argv])
	what, projectname, shots, takes, uuid = sys.argv[1:]

	if shots != 'x':
		shotnames = [x.strip() for x in shots.split(',') if x.strip()]
		from qshot.sql.model import Shot
		shots = Shot.find(Shot.code.in_(shotnames),
		                  Shot.projectname==projectname,
		                  joinedload=['takes'])
		import itertools
		takes = itertools.chain(*[s.takes for s in shots])
	elif takes != 'x':
		takes = [x.strip() for x in takes.split(',') if x.strip()]
	else:
		from qshot.sql.model import Take
		takes = Take.find(Take.projectname=='hakkebakke')


	if what == 'take':
		for t in takes:
			scan_takedir(t)

	elif what in ('plate', 'denoise','cleanup'):
		for t in takes:
			scan_platedir(t, projectname,
			              refresh_thumbnail = None,
			              commit = True,
			              five_k = False)
			scan_platedir(t, projectname,
			              refresh_thumbnail = None,
			              commit = True,
			              five_k = True)
	else:
		raise Exception('First argument must be take, plate, denoise or cleanup')

"""
entities/version/scan_folders_command_4.py  hakkebakke comp q007.0_s010.0
sm/footage/scan_footage.py denoise hakkebakke q007.0_s010.0 x x
sm/footage/scan_footage.py cleanup hakkebakke q007.0_s010.0 x x

"""

"""
C:\qvisten_pipeline\qshot\qshot\entities\version\scan_folders_command_4.py  hakkebakke comp q100.0_s006.0
C:\qvisten_pipeline\qshot\qshot\sm\footage\scan_footage.py denoise hakkebakke q100.0_s005.0 x x
C:\qvisten_pipeline\qshot\qshot\sm\footage\scan_footage.py cleanup hakkebakke q100.0_s006.0 x x
"""