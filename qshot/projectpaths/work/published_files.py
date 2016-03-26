from __future__ import division
import os
import datetime as dt
import qshot
from qshot import Path
import socket
from qshot.api._base import resolve
from qshot.sql.model import Asset, PublishFile, PublishEvent


data = {
	'assets': [6246], # AHO1
    'step': 'final',
    'tags':  ['fk_maya'],
    'qpublish_version': '1.0',
    'date': dt.datetime.now(),
    'path': 'N:/elias/preproduction/Elias Assets/Assets Norway Filmkameratene/assets/03_season02/model/props/AHO1',
    'comments': '',
    'audit': {'maya_version': '2016',
              'hostname':         socket.gethostname(),
              'user':             os.getenv('USERNAME', os.getenv('USER')),
              'pyblish_version':  '42',
              'qpublish_version': '666',
              'qshot_version':    qshot.__detailed_version__},
	'files': [{'master':    None,
               'thumbnail': '',
               'category':  'high',
               'path':      r'N:/elias/preproduction/Elias Assets/Assets Norway Filmkameratene/assets/03_season02/model/props/AHO1/AHO1_HI.ma'},
              {'master':    None,
               'thumbnail': '',
               'category':  'render',
               'path':     r'N:/elias/preproduction/Elias Assets/Assets Norway Filmkameratene/assets/03_season02/model/props/AHO1/AHO1_RN.ma'
               }]
}

assets = resolve('Asset', data['assets'])
asset = assets[0]
isinstance(asset, Asset)
#published_files = asset.published_files

def encode_dict(dct):
	text = []
	for k,v in dct.items():
		text.append('%s>%s' % (k,v))
	return '#'.join(text)


publishevent = PublishEvent(code      = '%s/%s-%s' % (asset.code, data['step'],
                                                      data['date'].strftime('%Y-%m-%d %H.%M.%S')),
                            name      = '%s %s' % (asset.code, data['step']),
                            step      = data['step'],
                            link_type = 'Asset',
                            tagstr    = '#'.join(data['tags']),
                            comments  = data['comments'],
                            asset     = asset,
                            link_code = asset.code,
                            release   = True,
                            anim_release= True,
                            render_release= True,
                            path_base = 'preproduction/Elias Assets/Assets Norway Filmkameratene/assets/03_season02/model/props/AHO1'
    )


published_files = []
for entry in data['files']:
	f = Path(entry['path']).fslash
	isinstance(f, Path)
	path_base = f.replace(asset.project.path_root, '')
	if path_base.startswith('/'):
		path_base = path_base[1:]

	pub = PublishFile(code      = '%s/%s/%s' % (asset.projectname, asset.code, f.name) ,
	                  name      = f.name,
	                  path_base = path_base,
	                  link_type = 'Asset',
	                  tagstr    = '#'.join(data['tags']),
	                  link_code = asset.code,
	                  assets    = [asset],
	                  project   = asset.project,
	                  filetype  = f.ext.lower(),
	                  audit     = encode_dict(data['audit']),
	                  anim_master   = 'HI' in f.name,
	                  render_master = 'RN' in f.name)
	pub.publish_events.append(publishevent)
	if f.exists():
		size            = f.size_bytes()
		pub.file_exists = True
		pub.created     = f.created().datetime
		pub.modified    = f.modified().datetime
		pub.size_bytes  = size
		pub.size_mb     = size / 1024
		pub.last_seen   = dt.datetime.now()
	published_files.append(pub)

for x in published_files:
	print '\n',x
	for k in sorted(x.__dict__):
		if k in ('DATA','retired','_sa_instance_state'):
			continue
		print '   %s%s' % (k.ljust(20,'.'),x[k])

publishevent.add_to_session()
publishevent.commit()
publishevent

##fa = []
##for f in Path(r'N:\Odd\asset\char\odd\model\dev\work_Christer').files():
##	fa.append(f.fslash.str)
##
##
##data = {
##	'assets': [6246], # AHO1
##	'files': [{'master':   True,
##               'path':     'N:/Odd/asset/char/odd/model/dev/odd_model.ma',
##
##               'children': ['N:/Odd/asset/char/odd/model/odd_model.abc',
##                            'N:/Odd/asset/char/odd/model/odd_model.fbx',
##                            'N:/Odd/asset/char/odd/model/odd_model.mb',
##                            'N:/Odd/asset/char/odd/model/odd_model.mtl',
##                            'N:/Odd/asset/char/odd/model/odd_model.obj',
##                            'N:/Odd/asset/char/odd/model/Odd_newUVs_allsubtools_assembled.ZTL'],
##
##               'previews': ['N:/Odd/asset/char/odd/model/dev/capture/odd_sculpt_002.mpg',
##                            'N:/Odd/asset/char/odd/model/dev/capture/odd_turntable_001.mpg',
##                            'N:/Odd/asset/char/odd/model/dev/work_Christer/3dmodel_Odd_wip_006.jpg',
##                            'N:/Odd/asset/char/odd/model/dev/work_Christer/3dmodel_Odd_wip_007.jpg',
##                            'N:/Odd/asset/char/odd/model/dev/work_Christer/Odd_3D.JPG',
##                            'N:/Odd/asset/char/odd/model/dev/work_yaprak/facialANimation_test2.mov'],
##
##               'export': ['N:/Odd/asset/char/odd/model/dev/work_Christer/odd_allmodels_01.FBX',
##                          'N:/Odd/asset/char/odd/model/dev/work_Christer/odd_allmodels_01.obj',
##                          'N:/Odd/asset/char/odd/model/dev/odd_model.mtl',
##                          'N:/Odd/asset/char/odd/model/dev/odd_model.obj',
##                          'N:/Odd/asset/char/odd/model/dev/odd_model.fbx',
##                          'N:/Odd/asset/char/odd/model/dev/work_nicolas/ref.obj'],
##
##			   'snapshots': [
##                             'N:/Odd/asset/char/odd/model/dev/odd_model-78.ma',
##                             'N:/Odd/asset/char/odd/model/dev/odd_model-81.ma',
##                             'N:/Odd/asset/char/odd/model/dev/odd_model-89.ma',
##                             'N:/Odd/asset/char/odd/model/dev/odd_model.ma',
##                             'N:/Odd/asset/char/odd/model/dev/odd_model_nicolas.ma',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_001.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_002.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_003.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_004.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_005.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_006.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_007.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_008.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_009.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_010.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_011.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_012.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_013.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_014.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_015.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_016+.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_017.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_018.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_019.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_020.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_021.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_022.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_023.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_024.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_025.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_026_deletingOldHeads.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_027.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_028.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_029.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_030.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_031.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_032.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_033.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_034.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_035.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_036.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_037.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_038.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_039.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_040.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_041.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_042.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_043.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/odd_sculpt_0454.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/work_Christer/odd_displacement_maps.rar',
##                             'N:/Odd/asset/char/odd/model/dev/work_Christer/zsculpt_Odd_16.ZTL',
##                             'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V01.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V02.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V03.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V04.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V05.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V06.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V07.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V09.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V10.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V11.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V12.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_yaprak/Odd_Facial_Nicolas_V09_movement_test.ma'
##                             'N:/Odd/asset/char/odd/model/dev/work_yaprak/Odd_body_test.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_yaprak/facialAnimation_test.ma',
##                             'N:/Odd/asset/char/odd/model/dev/work_yaprak/facialAnimation_test.mb',
##                             'N:/Odd/asset/char/odd/model/dev/work_yaprak/facialAnimation_test2.ma',
##
##]