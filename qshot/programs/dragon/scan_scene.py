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
# ------------------------------------------------------------------------------

import qshot.config as CONFIG
from qshot.config import FEATURE, COMMERCIAL
from qshot import Path
import qshot.api.take as api_take
import qshot.api._base as api
import qshot.gui.thumbnail.filmstrip as filmstrip
import qshot.programs.dragon.config as dconfig
import qshot.programs.dragon.paths as take_paths
import qshot.programs.dragon.commands as take_commands
import qshot.programs.dragon.xml_read as xml_read
from qshot.programs.dragon.helpers import _log, _log_dict

# THINK: Do we want to log all events? If so, this will be done for every frame shot.
EVENTLOG = True
if not EVENTLOG:
	import qshot.sql.events
	qshot.sql.events.NO_EVENTS = True

def _log1(level, text, verbosity, start_time=0):
	_log('qshot/scan_take', level, text, verbosity, start_time)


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


def scan_takedir(takedata, refresh_thumbnail=False, commit=True,
                 start_time=0, verbosity=3, local_shoot=None):
	vrb, st = verbosity, start_time
	del(verbosity, start_time)

	# CREATE TAKE if needed
	project, shot, code, TAKE, takedata = _resolve_things(takedata, vrb, st)

	if not EVENTLOG and not TAKE.id:
		_log1(1, 'Created new take: '%TAKE, vrb, st)
		# Always use EventLog when new take is created
		qshot.sql.events.NO_EVENTS = False

	if not TAKE.id:
		import socket
		TAKE.local_shoot = local_shoot
		TAKE.machine = socket.gethostname()

##	if not TAKE.id:
##		if CONFIG.MULTI_EXPOSURE:
##			paths = take_paths.get_paths(dragon_only=False, **takedata)
##			TAKE.path_base = paths['take_dir']
##		else:
##		TAKE.path_base = takedata['takedir']
	_log1(1, 'Updating take: '%TAKE, vrb, st)

	# Add more data to the take
	# todo: maybe put update function on model
	#if takedata['hostname'] and not hostname
	DATA = dict(code = code,
	            name = code,
	            shots = [shot],
	            shotname = shot.code,
	            sequence = shot.sequence,
	            layer = takedata['layer'],
	            takenum = takedata['takenum'],
	            rotate = shot.rotate,
	            created = True, # decrepate
	            #exposure_num = takedata['exposure_num']
	            )

	# read various camera related data from the take.xml file
	_read_xml_data(st, vrb, TAKE, takedata, DATA, local_shoot=local_shoot)

	# TEMP X1 - refactor
	# use actual exposure dir for now?
	#exposure_dir = DIRHACK('exposure', takedata)
	paths = take_paths.get_paths(**takedata)

	# IMPORTANT: This gives us the *real* number of frames on disk, not the number
	# inside Dragon with virtual, held and hidden frames
	files_fullres = []
	exposure_dir = paths['exposure_dir']
	if TAKE.local_shoot and not TAKE.moved:
		# SOLAN LOCAL_SHOOTING GENIUS HACK
		exposure_dir = Path(r'\\%s%s' % (TAKE.machine, exposure_dir[2:].replace('/', '\\')))

	if exposure_dir.exists():
		files_fullres = exposure_dir.files('*.jpg')

		# Check for raw frames if no jpg files found
		if not files_fullres:
			files_fullres    = exposure_dir.files('*.'+dconfig.RAW_EXT)

	# Real length of take, ie number of jpg frames.
	# (What if it's only raw?. Maybe count files in feed dir instead)
	# todo: Just get the version first, then use that count
	DATA['length_real'] = len(files_fullres)

	#228b status
	if TAKE.status in (None,'','wtg','rdy','Planned'): # set status if it isnt set
		status = ['rdy','ip'][DATA['length_real'] > 0]
		# this ALWAYS commits!
		if 'qshot-dev' in __file__:
			take_commands.set_take_status(TAKE, status, shot=shot)
		else:
			try:
				take_commands.set_take_status(TAKE, status, shot=shot)
			except:
				DATA['status'] = status

	_log_dict(2, DATA, vrb)

	# Update take record
	api_take.update(TAKE, commit=False, **DATA)

	# commit to database
	_log1(3, u'Commit take '+repr(TAKE), vrb, st)
	TAKE.commit()
	_log1(2, u'Committed take '+repr(TAKE), vrb, st)
	_log1(1, 'length full/real: %s/%s' % (TAKE.length_full,TAKE.length_real), vrb, st)

	if len(files_fullres):
		db_versions = _create_version(project, shot, TAKE, takedata, exposure_dir, vrb, st)
		TAKE.commit()

		if db_versions:
			_create_thumbnail(project, TAKE, db_versions, refresh_thumbnail,
			                  vrb, st, shot.rotate)

	try:
		import qshot.sql.helpers as sqh
		sqh.execute("UPDATE VERSION SET MASTER = 0 WHERE CODE NOT LIKE '%anim%' AND projectname='solan2' AND step='shoot'")
		sqh.execute("UPDATE VERSION SET MASTER = 1 WHERE CODE     LIKE '%anim%' AND projectname='solan2' AND step='shoot';")
	except:
		pass
	return TAKE


def _resolve_things(takedata, vrb, st):
	# Get project and shot from database
	project = api.resolve('Project',
	                      takedata['projectname'])
	shot = api.resolve('Shot',
	                   takedata['shotname'],
	                   project,
	                   joinedload=['sequence', 'tasks'])
	_log1(3, u'Found project: ' + repr(project), vrb, st)
	_log1(2, u'Found shot: ' + repr(shot), vrb, st)

	if 'model.Take' in str(type(takedata)):
		print 'Take is already database record'
		code = takedata.code
		TAKE = takedata
		takedata = takedata.extract() # hack
	else:
		code = api_take.get_code(**takedata)

		# Get take from database. Create it if it doesn't exist.
		# todo: Maybe `create_if` is a little unintuitive
		TAKE = api_take.create_if(project, shot, code, commit=False)
	return project, shot, code, TAKE, takedata

##def DIRHACK(exposure, takedata):
##	takedir = Path(takedata.get('takedir', takedata.get('path_base')))
##	if 'x1' in takedata.lower():
##		print 'x1 error 3939'


def _read_xml_data(st, vrb, TAKE, takedata, DATA, local_shoot=None):
	# todo: Which camera to read
	# this is getting both take record and take dict
	_log1(2, 'Reading take.xml data: '%TAKE, vrb, st)

	def read():
		if CONFIG.reload_dragon:
			reload(xml_read)

		paths = take_paths.get_paths(**takedata)
		xml_path = paths['xml']
		if TAKE.local_shoot and not TAKE.moved:
			# SOLAN LOCAL_SHOOTING GENIUS HACK
			xml_path = r'\\%s%s' % (TAKE.machine, xml_path[2:].replace('/', '\\'))
		xmldata = xml_read.read(xml_path)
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

		CUTS = {'head': 1,
		        'cut_in': 10, # assume default to be true unless an x-sheet note tells us differently
		        'cut_out': None,
		        'tail': None}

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
			CUTS['tail'] = DATA['length_xsheet']
		DATA.update(CUTS)

	if 'qshot-dev' in __file__:
		return read()
	else:
		try:
			return read()
		except Exception as err:
			#_log1(1, 'xml decode error: %s' % repr(err), vrb, st)
			print 'xml decode error: %s' % repr(err)


def _create_version(project, shot, TAKE, takedata, exposure_dir,
                   verbosity=3, start_time=0):
	# todo: alway use hq for proxy - maybe have fullres, proxy, lowres or something?
	#exposure_dir = DIRHACK('exposure', takedata)

##	if TAKE.local_shoot and not TAKE.moved:
##		# SOLAN LOCAL_SHOOTING GENIUS HACK
##		# dont need this, it's done above, ut maybe someone else is calling this? Dont think so
##		exposure_dir = r'\\%s%s' % (TAKE.machine, exposure_dir[2:].replace('/', '\\'))
	import qshot.entities.version.scan_folders4 as scan
	args = dict(step = 'shoot',
	            render_subdirs = exposure_dir,
	            metadata       = None,
	            cut_in         = 1,
	            cut_out        = TAKE.length_real,
	            minimum_length = 1,
	            get_dates      = True,
	            get_size       = True,
	            prnt           = True)
	# IMPORTANT: This gives us the *real* frames on disk, not the frames
	# inside Dragon with virtual, held and hidden frames
	_log1(1, 'Look for versions in %s' % exposure_dir, verbosity, start_time)
	versions_on_disk = scan.find_versions_on_disk(**args)
	#if versions_on_disk:
	_log1(1, 'Found version (%i files)' % len(versions_on_disk[0].files), verbosity, start_time)

##	# HQ PROXY DIRTY HACK
## no, no - you silly man. Versions only contain ONE path; we'll need to track representations if we gonna do this
	# save versions on current shot
	args = dict(projectdir = FEATURE+'solan2',
	            versions_on_disk = versions_on_disk,
	            name = TAKE.code+'_shoot',
	            code = TAKE.code+'_shoot',
	            layer = TAKE.layer,
	            step = 'shoot',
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

	return db_versions


def _create_thumbnail(project, TAKE, db_versions, refresh_thumbnail,
                      start_time=0, verbosity=3, rotate=False):
	_log1(1, 'Thumbnail start', verbosity, start_time)

	#thumbnail = db_versions[0].thumbnail
	# hacky: create thumbnails for each second shot

	#log('%s - %s' % (TAKE.length_real, TAKE.length_real % 24))
	"""Only create thumbnail on first frame shot, and NOT filmstrip
		Dragon hangs while this is done, so better to let the animator decide
		when to do it inside qShot."""
	if not db_versions[0]._thumbnail or refresh_thumbnail:# or TAKE.length_real > 1:
		tm = time.time()
		log('Create thumbnail')
		filmstrip.filmstrip_command(project,
		                            print_= False,
		                            refresh = True,
		                            rotate = rotate,
		                            versions = db_versions)
		log('Created thumbnails in %s seconds' % round(time.time()-tm, 3))

		TAKE._thumbnail = db_versions[0]._thumbnail
		log('commit TAKE: %s' % (TAKE))
		TAKE.commit()
		_log1(1, 'Thumbnail done', verbosity, start_time)



import qshot.loggers as loggers
logname = loggers.get_logname(__file__)
log = loggers.register_logger(logname).debug




##	    r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s001-0\xsheet_q349.8_s001-0_X1',
##	    r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s002-0\xsheet_q349.8_s002-0_X1',
##	    r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s003-0\xsheet_q349.8_s003-0_X1',
##	    r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s004-0\xsheet_q349.8_s004-0_X1',
##	    r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s005-0\xsheet_q349.8_s005-0_X1',
##	    r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s006-0\xsheet_q349.8_s006-0_X1']:
##		takedata.update({
##		    'layer': 'xsheet',
##		    'takenum': 1,
##		    'projectname': 'solan2',
##		    'seqname': 'q349.8',
##		    'shotname': takedata['name'][:13]
##		})
if __name__=='__main__':
	start_time = time.time()

	TM = time.time()
	# r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s001-0\xsheet_q349.8_s001-0_X1',

	for pth in [r'N:\solan2\footage\q349.7\takes\q349-7_s001-0.dgn\q349-7_s001-0_Take_fitteTEST-t2\q349-7_s001-0_fitteTEST-t2_X1']:
		start_time = time.time()
		takedata = take_paths.resolve_takedata_from_path(pth) # fixme: resolves takenum wrong

		scan_takedir(takedata, start_time=start_time)
		print '\nDID TAKE in ',round(time.time()-start_time, 3)
		takedata

##if __name__=='__main__':
##	start_time = time.time()
##	from qshot.sql.model import Take
##	take = Take.find_one(Take.code=='q002.0_s001.0_anim1_t5_x1')
##	scan_takedir(take, start_time=start_time)