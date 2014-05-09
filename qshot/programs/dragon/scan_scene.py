import time
from pprint import pformat
from qshot import Path

SOLAN_ROOT = Path(r'N:\solan2\footage\q004.0\takes\q004.0_s004.0.dgn\q004.0_s004.0_Take_anim_t1')

FULLRES_FORMAT = 'cr2' # nef, tif etc
TAKE_PADDING = 1

CONFIG = {
    'hakkebakke_pilot': {
        'take_padding': 1,
        'head': 0,
        'tail': 0,
        'format_fullres': 'cr2',
        'format_proxy': 'jpg'
    },
    'solan2': {
        'take_padding': 6,
        'head': 0,
        'tail': 0,
        'format_fullres': 'cr2',
        'format_proxy': 'jpg'
    }
}

def resolve_take_from_path_HAKKEBAKKE(takedir):
	"""Example of extracting relevant data from a different folder structure.
	This is for the Hakkebakke pilot, where takes were named
	``HBS_001.dgn/HBS_001_Take_01`` etc."""
	takedir     = Path(takedir)
	projectname = 'hakkebakke_pilot'
	config = CONFIG[projectname]
	shotname    = 'q001.0_s%03d.0' % int(takedir.name[4:7])
	take_num    = int(takedir[-1])
	pad         = config['take_padding']
	take_str    = '%0'+str(config['take_padding'])+'d'
	layer       = 'anim'
	exposure    = int(takedir[-1])

	code = takedir.name#.lower()#'%s_%s_t%02d_x%i' % (shotname, layer, take_num, exposure)
	name = ('%s_t{0}_x%i'.format(take_str)) % (layer, take_num, exposure)


	import qshot.programs.dragon.untangle_xml as untangle_xml
	reload(untangle_xml)
	take_xml = untangle_xml.extract(takedir.parent/'take.xml')


	data = {'projectname': projectname,
	        'shotname': shotname,
	        'code': code,
	        'name': name,
	        'takedir': takedir,
	        'xml': take_xml,
	        'camera': take_xml['X%i'%exposure]['cameraSettings'],
	        #'audio': take_xml[]['cameraSettings'],
	        'files_proxy': takedir.files('*.'+config['format_proxy']),
	        'files_fullres': takedir.files('*.'+config['format_fullres']),
	        'layer': layer,
	        'take_num': int(take_num),
	        'exposure': exposure,
	    }
	if 'audio' in take_xml:
		data['audio'] = {'path': take_xml['audio']['soundFile']}
		data['audio'].update(take_xml['audio']['segment'])
	else:
		data['audio'] = None
	return data


def resolve_take_from_path(takedir):
	"""Extracts data from the path to a Dragon take folder. This *on;lu* works with Qvisten naming convetions."""
	takedir = Path(takedir)
	projectname = takedir.splitall()[1]
	shotname = takedir.name[:13]
	take_num = takedir[-1]
	layer = takedir.name[19:-3]

	takedirs = [x for x in takedir.dirs() if '_X' in x]
	takedir = takedirs[0]
	code = takedir.name
	exposure = int(takedir[-1])


	#shot = Shot.find_one(Shot.code==shotname,
	#	                 Shot.projectname==projectname)
	#take = Shot.find(Take.code==code, Take.project==PROJECT

	return {'projectname': projectname,
	        'shotname': shotname,
	        'code': code,
	        'name': name,
	        'takedir': takedir,
	        'files_proxy': takedir.files('*.jpg'),
	        'files_fullres': takedir.files('*.'+FULLRES_FORMAT),
	        'layer': layer,
	        'take_num': int(take_num),
	        'exposure': exposure}
##takedata = resolve_take_from_path(SOLAN_ROOT)
##print '\n',pformat(takedata)

def do_take_doodah(takedata):
	##	take_print = takedata.copy()
	##	take_print['files_proxy'] = take_print['files_proxy'][0].str
	##	take_print['files_fullres'] = take_print['files_fullres'][0].str
	##	take_print['xml'] = takedata['xml']['xml']['path']
	##	print pformat(take_print)
	##	del(take_print)
	##	return

	from qshot.sql.model import Project, Shot, Take
	from qshot.api.all import resolve

	#def resolve_entities(project, shot, take, **swallow):
	project = resolve('Project', takedata['projectname'])
	shot = resolve('Shot', takedata['shotname'], project)
	take = resolve('Take', takedata['code'], project, errors='ignore')

	if not take:
		take = Take(code =  takedata['code'],
			    #name = take_name,
			    project = project,
			    shots = [shot],
			    take = takedata['take_num'],
			    layer = takedata['layer'],
			    exposure = takedata['exposure'],
			    head = 0,
			    tail = 0,
			    seqname = shot.seqname,
			    shotname = shot.code)

	cam = takedata['camera']
	take.name        = takedata['name']
	take.length_full = shot.cut_duration + 0 + 0
	take.length_real = len(takedata['files_fullres'])
	take.status      = ['created','shooting'][take.length_real > 0]
	take.path_root   = takedata['takedir']
	take.aperture    = cam['Aperture']
	take.iso         = cam['ISO']
	take.shutter     = cam['Shutter Speed']
	take.image_quality = cam['Image Quality']

	#if not take.id and take.length_real > 0:
	if take.length_real > 0:
		#import qshot.gui.thumbnail.filmstrip as strip
		#strip.Version__create_thumbnail_and_filmstrip(take, 'Shot', None, f, fit='width')
		# oh dear god, this is such an absolute horrible mess
		import qshot.entities.version.scan_folders4 as scan
		file_versions = scan.find_versions_on_disk('step',
			                                       render_subdirs = takedata['takedir'],
			                                       metadata = None,
			                                       cut_in = 1,
			                                       cut_out = take.length_real,
			                                       proper_versions_only=False,
			                                       minimum_length = 1,
			                                       get_dates = True,
			                                       get_size = True,
			                                       prnt = True)

		# save versions on current shot
		db_versions_new, db_versions_updated =\
			scan.save_versions(projectdir = 'H:/hakkebakke_pilot',
			                   versions_on_disk = file_versions,
			                   name = take.name+'_shoot',
			                   code = take.code+'_shoot',
			                   layer = take.layer,
			                   step = 'shoot',
			                   db_versions = take.versions,
			                   project = project,
			                   take = take,
			                   commit=False)
		db_versions = db_versions_new + db_versions_updated

	if not take.id:
		take.add_to_session()
	if db_versions_new:
		for v in db_versions_new:
			v.add_to_session()

	take.commit()

	import qshot.gui.thumbnail.filmstrip as filmstrip
	if db_versions and not db_versions[0]._thumbnail:
		filmstrip.do_filmstrip_lalala(project, print_=False,
			                          versions = db_versions)

if __name__=='__main__':
	TM = time.time()
	#takedata = resolve_take_from_path_HAKKEBAKKE(r'H:\hakkebakke_pilot\HBS_001.dgn\HBS_001_Take_01\HBS_001_01_X1')
	#do_take_doodah(takedata)
	#print round(time.time()-tm, 3)
	HAKKE_ROOT = Path(r'H:\hakkebakke_pilot\HBS_001.dgn\HBS_001_Take_01\HBS_001_01_X1')
	HAKKE_ROOT = Path(r'H:/hakkebakke_pilot')
	for shotdir in HAKKE_ROOT.dirs('*.dgn'):
		for takedir in shotdir.dirs('*_Take_*'):
			for exposure in takedir.dirs('*_X*'):
				tm = time.time()
				takedata = resolve_take_from_path_HAKKEBAKKE(exposure)
				do_take_doodah(takedata)
				print round(time.time()-tm, 3), exposure
	print 'DONE', round(time.time()-TM, 3)
