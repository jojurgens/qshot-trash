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

from qshot import Path
import qshot.programs.dragon.paths as paths
import qshot.programs.dragon.untangle_xml as untangle_xml


import qshot.loggers as loggers
logname = loggers.get_logname(__file__)
log = loggers.register_logger(logname).debug

def do_take_doodah(takedata, commit=True):
	from qshot.sql.model import Project, Shot, Take
	from qshot.api.all import resolve
	takepaths = paths.get_paths(**takedata)

	project = resolve('Project', takedata['project_name'])
	shot = resolve('Shot', takedata['shot_name'].replace('-','.'), project)
	take = resolve('Take', takedata['code'], project, errors='ignore')
	log('db project: %s' % project)
	log('db shot: %s' % shot)
	log('db take: %s' % take)

	if not take:
		log('Create take')
		take = Take(code =  takedata['code'],
		            project = project,
		            shots = [shot],
		            take = takedata['takenum'],
		            layer = takedata['layer'],
		            exposure = takedata['exposure'],
		            head = 0,
		            tail = 0,
		            seqname = shot.seqname,
		            shotname = shot.code)

	try:
		log('read xml')
		xmldata = untangle_xml.extract(takedata['xml'])
		cam = xmldata['X1']['cameraSettings']
		take.aperture      = cam['Aperture']
		take.iso           = cam['ISO']
		take.shutter       = cam['Shutter Speed']
		take.image_quality = cam['Image Quality']
		log(str(cam))
	except:
		log('xml decode error')

	files_fullres = takedata['takedir'].files('*.jpg')

	take.name        = takedata['name']
	take.length_full = shot.cut_duration + 0 + 0
	take.length_real = len(files_fullres)
	take.status      = ['created','shooting'][take.length_real > 0]
	take.path_root   = takedata['takedir']

	#if not take.id and take.length_real > 0:
	if take.length_real == 0:
		log('No frames yet')
	else:
		import qshot.entities.version.scan_folders4 as scan
		args = dict(step = 'shoot',
		            render_subdirs = takedata['takedir'],
		            metadata = None,
		            cut_in = 1,
		            cut_out = take.length_real,
		            proper_versions_only=False,
		            minimum_length = 1,
		            get_dates = True,
		            get_size = True,
		            prnt = True)
		file_versions = scan.find_versions_on_disk(**args)
		log('Found version (%i files)' % len(file_versions[0].files))

##		# a bit hacky: Replace the fullres cr2 with jpg, and the proxy with feed/hq
##		# this is just to make thumbnail creation easier, need to deal w in qshot as well
##		for fv in file_versions:
##			if fv._fullres:
##				for i,f in enumerate(fv._fullres):
##					fv._fullres[i].path = fv._fullres[i].path.replace('.cr2','.jpg')
##					fv._fullres[i].path_full = fv._fullres[i].path_full.replace('.cr2','.jpg')
##			if fv._proxy:
##				for i,f in enumerate(fv._proxy):
##					fv._proxy[i].path      = takepaths['hq'] +'/' + Path(fv._proxy[i].path).name
##					fv._proxy[i].path_full = takepaths['hq'] +'/' + Path(fv._proxy[i].path).name

		# save versions on current shot
		args = dict(projectdir = 'N:/solan2',
		            versions_on_disk = file_versions,
		            name = take.name+'_shoot',
		            code = take.code+'_shoot',
		            layer = take.layer,
		            step = 'shoot',
		            db_versions = take.versions,
		            project = project,
		            take = take,
		            commit=False)
		db_versions_new, db_versions_updated = scan.save_versions(**args)

		db_versions = db_versions_new + db_versions_updated
		if db_versions_new:
			for v in db_versions_new:
				v.add_to_session()
			log('Create new version: %s' % db_versions_new[0])
		else:
			log('Update existing version' % db_versions_updated[0])

	if not take.id:
		take.add_to_session()

	log('commit take: %s' % (take))
	take.commit()
	log('length full/real: %s/%s' % (take.length_full,take.length_real))

	import qshot.gui.thumbnail.filmstrip as filmstrip
	if db_versions:
		thumbnail = db_versions[0].thumbnail
		# hacky: create thumbnails for each second shot

		# The % (modulo) operator yields the remainder from the division of the
		# first argument by the second. The numeric arguments are first converted
		# to a common type
		log('%s - %s' % (take.length_real, take.length_real % 24))
		if not db_versions[0]._thumbnail or take.length_real:# % 24 == 0:
			tm = time.time()
			log('Create thumbnail')
			filmstrip.do_filmstrip_lalala(project,
				                          print_=False,
				                          refresh=True,
				                          versions = db_versions)
			log('Created thumbnails in %s seconds' % round(time.time()-tm, 3))

if __name__=='__main__':
	from qshot.programs.dragon import paths
	TM = time.time()
	pth = r'D:\solan2\footage\q004.0\takes\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim-t1\q004-0_s001-0_anim-t1_X1'
	takedata = paths.resolve_takedata_from_path(pth)
	do_take_doodah(takedata)

##	#do_take_doodah(takedata)
##	#print round(time.time()-tm, 3)
##	HAKKE_ROOT = Path(r'H:\hakkebakke_pilot\HBS_001.dgn\HBS_001_Take_01\HBS_001_01_X1')
##	HAKKE_ROOT = Path(r'R:\feature\hakkebakkeskogen_pilot\takes')
##	for shotdir in HAKKE_ROOT.dirs('*.dgn'):
##		for takedir in shotdir.dirs('*_Take_*'):
##			for exposure in takedir.dirs('*_X*'):
##				tm = time.time()
##				takedata = paths.resolve_take_from_path_HAKKEBAKKE(exposure)
##				do_take_doodah(takedata)
##				print round(time.time()-tm, 3), exposure
##	print 'DONE', round(time.time()-TM, 3)
