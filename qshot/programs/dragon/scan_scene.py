from pprint import pformat
from qshot import Path

SOLAN_ROOT = Path(r'N:\solan2\footage\q004.0\takes\q004.0_s004.0.dgn\q004.0_s004.0_Take_anim_t1')
HAKKE_ROOT = Path(r'D:\FoxMousePilot\q001.0\takes\HBS_001.dgn\HBS_001_Take_01\HBS_001_01_X1')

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

takedata = resolve_take_from_path_HAKKEBAKKE(HAKKE_ROOT)
take_print = takedata.copy()
take_print['files_proxy'] = take_print['files_proxy'][0].str
take_print['files_fullres'] = take_print['files_fullres'][0].str
take_print['xml'] = takedata['xml']['xml']['path']
print pformat(take_print)
del(take_print)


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
take
take.length_full = shot.cut_duration + HEAD + tail
take.length_real = len(takedata['files_fullres'])
take.status = ['created','shooting'][take.length_real > 0]
take.path_root = takedata['takedir']
cam = takedata['camera']
take.aperture = cam['Aperture']
take.iso = cam['ISO']
take.shutter = cam['Shutter Speed']
take.image_quality = cam['Image Quality']



#X = takedata['xml']['X%i'%



##	take.head = head
##	take.tail = tail
##	take.status = 'created'
##	take.pathSOLAN_ROOT = files[-1].parent
##	take.add_to_session()
##	take._thumbnail = tpl.THUMBNAIL
##	take.commit()
