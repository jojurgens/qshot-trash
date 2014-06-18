import time
from pprint import pformat

# ------------------------------------------------------------------------------
"""
from __future__ import print_function
import sys
from threadedprint import install
print = lambda x: sys.stdout.write("%s\n" % x)

def svette_pupper():
    #install()
    for i in range(10000):
        print(i)
    print('DONE')
if __name__=='__main__':
    svette_pupper()
"""
# set sys.path
import imp, os, sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.config import FEATURE, COMMERCIAL
from qshot import Path
import qshot.api.take as api_take
import qshot.api._base as api
import qshot.programs.dragon.paths as paths
import qshot.programs.dragon.untangle_xml as untangle_xml


# THINK: Do we want to log all events? If so, this will done for every frame shot.
EVENTLOG = True
if EVENTLOG:
	import qshot.sql.events
	qshot.sql.events.NO_EVENTS = True

import qshot.loggers as loggers
logname = loggers.get_logname(__file__)
log = loggers.register_logger(logname).debug


def _log(level, text, verbosity, start_time=0):
	if level <= verbosity:
		if start_time:
			print '[qshot.api.gallery] {0:>5}:  {1}'.format(round(time.time()-start_time, 2), text)
		else:
			print '[qshot.api.gallery] ' + text

def do_take_doodah(takedata, refresh_thumbnail=False, commit=True, start_time=0):
	project = api.resolve('Project', takedata['projectname'])
	shot = api.resolve('Shot', takedata['shotname'], project,
	                   joinedload=['sequence', 'tasks'])
	code = api_take.get_code(**takedata)

	# Get take from database. Create it if it doesn't exist.
	# todo: Maybe create_if is a little unintuitive
	TAKE = api_take.create_if(project, shot, code, commit=False)

	if not EVENTLOG and not TAKE.id:
		# Always log when new take is created
		qshot.sql.events.NO_EVENTS = False

	# Add more data to the take
	# todo: maybe put update function on model
	# todo: what about xml path and such?
	api_take.update(TAKE,
	                code = code,
	                name = code,
	                shots = [shot],
	                sequence = shot.sequence,
	                layer = takedata['layer'],
	                takenum = takedata['takenum'],
	                exposure_num = takedata['exposure_num'],
	                commit = False)

	# read various camera related data from the take.xml file
	try:
		log('read xml')
		xmldata = untangle_xml.extract(takedata['xml'])
		cam = xmldata['X1']['cameraSettings']

		api_take.update(TAKE,
		                aperture = cam['Aperture'],
		                iso      = cam['ISO'],
		                shutter  = cam['Shutter Speed'],
		                image_quality = cam['Image Quality'])
		# We usually get the audio path from the path template, but whatever is
		# set in the take.xmlfile takes priority.
		# todo: Should we audio_offset save this in microseconds or frames?
		audio_offset       = xmldata['audio']['segment']['microsecondOffset']
		TAKE.update(
		    audio    = xmldata['audio']['soundFile'],
		    audio_offset = round(audio_offset * 24 /  1000000.0, 0))

		log(str(cam))
	except:
		log('xml decode error')

	# Real length of take, ie number of jpg frames.
	# (What if it's only raw?. Maybe count files in feed dir instead)
	# todo: Just get the version first, then use that count

	# IMPORTANT: This gives us the *real* number of frames on disk, not the number
	# inside Dragon with virtual, held and hidden frames
	files_fullres    = takedata['takedir'].files('*.jpg')
	TAKE.length_real = len(files_fullres)

	if not TAKE.status:
		TAKE.status  = ['created','shooting'][TAKE.length_real > 0]

	if not TAKE.length_real:
		log('No frames yet')
		db_versions = None
	else:
		db_versions = _version_balooba(project, shot, TAKE, takedata)

	log('commit TAKE: %s' % (TAKE))
	TAKE.commit()
	log('length full/real: %s/%s' % (TAKE.length_full,TAKE.length_real))

	if db_versions:
		_thumbnail_balooba(project, TAKE, db_versions, refresh_thumbnail)

	return TAKE

def _thumbnail_balooba(project, TAKE, db_versions, refresh_thumbnail):
	import qshot.gui.thumbnail.filmstrip as filmstrip

	thumbnail = db_versions[0].thumbnail
	# hacky: create thumbnails for each second shot

	#log('%s - %s' % (TAKE.length_real, TAKE.length_real % 24))
	"""Only create thumbnail on first frame shot, and NOT filmstrip
		Dragon hangs while this is done, so better to let the animator decide
		when to do it inside qShot."""
	if not db_versions[0]._thumbnail or refresh_thumbnail:# or TAKE.length_real > 1:
		tm = time.time()
		log('Create thumbnail')
		filmstrip.do_filmstrip_lalala(project,
			                          print_= False,
			                          refresh = True,
			                          versions = db_versions)
		log('Created thumbnails in %s seconds' % round(time.time()-tm, 3))

	TAKE._thumbnail = db_versions[0]._thumbnail
	log('commit TAKE: %s' % (TAKE))
	TAKE.commit()


def _version_balooba(project, shot, TAKE, takedata):
	import qshot.entities.version.scan_folders4 as scan
	args = dict(step = 'shoot',
	            render_subdirs = takedata['takedir'],
	            metadata = None,
	            cut_in = 1,
	            cut_out = TAKE.length_real,
	            proper_versions_only=False,
	            minimum_length = 1,
	            get_dates = True,
	            get_size = True,
	            prnt = True)

	# IMPORTANT: This gives us the *real* frames on disk, not the frames
	# inside Dragon with virtual, held and hidden frames
	file_versions = scan.find_versions_on_disk(**args)
	log('Found version (%i files)' % len(file_versions[0].files))

	# save versions on current shot
	args = dict(projectdir = FEATURE+'solan2',
	            versions_on_disk = file_versions,
	            name = TAKE.name+'_shoot',
	            code = TAKE.code+'_shoot',
	            layer = TAKE.layer,
	            step = 'shoot',
	            db_versions = TAKE.versions,
	            project = project,
	            shot = shot,
	            take = TAKE,
	            commit=False)
	db_versions_new, db_versions_updated = scan.save_versions(**args)

	db_versions = db_versions_new + db_versions_updated
	if db_versions_new:
		for v in db_versions_new:
			v.add_to_session()
		log('Create new version: %s' % db_versions_new[0])
	else:
		log('Update existing version' % db_versions_updated[0])

	return db_versions

if __name__=='__main__':
	from qshot.programs.dragon import paths
	total_time = time.time()

	TM = time.time()
	for pth in [
	    r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s001-0\xsheet_q349.8_s001-0_X1',
	    r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s002-0\xsheet_q349.8_s002-0_X1',
	    r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s003-0\xsheet_q349.8_s003-0_X1',
	    r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s004-0\xsheet_q349.8_s004-0_X1',
	    r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s005-0\xsheet_q349.8_s005-0_X1',
	    r'N:\solan2\footage\q349.8\dragon_audio_test01\xsheet_q349.8.dgn\xsheet_q349.8_Take_s006-0\xsheet_q349.8_s006-0_X1']:
		start_time = time.time()
		takedata = paths.resolve_takedata_from_path(pth) # fixme: resolves takenum wrong
		takedata.update({
		    'layer': 'xsheet',
		    'takenum': 1,
		    'seqname': 'q349.8',
		    'shotname': 'q349.8_' + takedata['name'].replace('-','.').split('_')[0]
		})
		do_take_doodah(takedata, start_time=start_time)
		print '\nDID TAKE in ',round(time.time()-tm, 3)
		takedata