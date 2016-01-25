##from qshot.sql.model import Project,Asset
##eliasold = Project.find(Project.code=='elias_filmkam')
##assets = Asset.find(Asset.projectname=='elias', Asset.description!=None)
##
##for ass in assets:
##	ass.project = eliasold
##
##
from __future__ import division
import os, sys
import datetime as dt
import qshot
from qshot import Path
import socket
from qshot.api import resolve
from qshot.sql.model import Asset, PublishFile, PublishEvent

try:
	sys.path.insert(0, r'S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qpublish\vendor\pyblish_1_2_1\pyblish')
	from version import version as PYBLISH_VERSION
	sys.path.pop(0)
except:
	PYBLISH_VERSION = ''

try:
	# QPublish version - just use svn commit number for now
	import subprocess
	process = subprocess.Popen((r'svn info "S:\pipeline\qscripts\qScripts_beta'
	                            r'\qscripts\packages\qpublish"'),
	                           stdout=subprocess.PIPE,
	                           stderr=subprocess.STDOUT,
	                           creationflags=0x08000000)
	QPUBLISH_VERSION = process.communicate()[0]
	QPUBLISH_VERSION = QPUBLISH_VERSION.split('Revision: ')[-1].split('\r')[0]
except:
	QPUBLISH_VERSION = ''


def encode_dict(dct):
	text = []
	for k,v in dct.items():
		text.append('%s>%s' % (k,v))
	return '#'.join(text)

"""
data = {
	'assets': [6246], # AHO1
    'step': 'final',
    'tags':  ['fk_maya'],
    'qpublish_version': QPUBLISH_VERSION,
    'date': dt.datetime.now(),
    'asset_root': 'N:/elias/preproduction/Elias Assets/Assets Norway Filmkameratene/assets/03_season02/model/props/AHO1',
    'comments': '',
    'audit': {'maya_version': '2016',
              'hostname':         socket.gethostname(),
              'user':             os.getenv('USERNAME', os.getenv('USER')),
              'pyblish_version':  PYBLISH_VERSION,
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
"""
elias_assets = Asset.find(Asset.projectname=='elias')
elias_thumbnails = Path(r'C:\qvisten_pipeline\elias2').files('*.png')
elias_thumbnails = dict((f.stem, f) for f in elias_thumbnails)

data = []
for ass in elias_assets:
	if not ass.description:
		continue
	fk_files = []
	audit = {'maya_version':    '2016', # ha ha hardcoded
	         'hostname':         socket.gethostname(),
	         'user':             os.getenv('USERNAME', os.getenv('USER')),
	         'pyblish_version':  PYBLISH_VERSION,
	         'qpublish_version': QPUBLISH_VERSION,
	         'qshot_version':    qshot.__detailed_version__}
	audit = encode_dict(audit)

	for f in ass.description.strip().split('\n'):
		f = Path(f).fslash
		isinstance(f, Path)
		path_base = f.parent.replace(ass.project.path_root, '')
		if path_base.startswith('/'):
			path_base = path_base[1:]

		category = ''
		if f.stem.endswith('_HI'):
			category = u'fk_high'
		elif f.stem.endswith('_LO'):
			category = u'fk_low'
		elif f.stem.endswith('_RN'):
			category = u'fk_render'

		step = 'fk_asset'
		file_entry = {'code':       u'%s/%s/%s' % (ass.code, step, f.name),
		              'master':     False,
		              'comments':   u'thumbnail:'+elias_thumbnails.get(f.name, ''),
		              'category':   category,
		              'path':       f.parent,
	                  'name':       f.name,
	                  'path_base':  path_base,
	                  'link_type':  u'Asset',
	                  'tagstr':     u'fk_asset',
	                  'link_code':  ass.code,
	                  'assets':     [ass],
	                  'project':    ass.project,
	                  'filetype':   f.ext.lower(),
	                  'audit':      audit,
		              'step':       step,
	                  'anim_master':   u'HI' in f.name,
	                  'render_master': u'RN' in f.name}
		if f.exists():
			size = f.size_bytes()
			file_entry.update({
			    'file_exists': True,
			    'created':     f.created().datetime,
			    'modified':    f.modified().datetime,
			    'size_bytes':  size,
			    'size_mb':     size / 1024,
			    'last_seen':   dt.datetime.now()})

		fk_files.append(file_entry)

	publishevent = {
	    'code':       u'%s/%s/%s' % (ass.code, step,
	                                 dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')),
	    'name':       u'%s %s' % (ass.code, step),
	    'link_type':  u'Asset',
	    'link_code':  ass.code,
	    'assets':     [ass], # AHO1
	    'project':    ass.project,
	    'step':       step,
	    'tagstr':     u'fk_asset',
	    'path_base':  path_base,
	    #'date':       dt.datetime.now(),
	    #'asset_root': f.parent,
	    'comments': u'Old files from Filmkameratene\'s Elias',
	    'audit':     audit,
	    'published_files': fk_files
	}
	data.append(publishevent)




ufor entry in data:
	ass = entry['assets']
	for i, f in enumerate(entry['published_files']):
		f = PublishFile(**f)
		entry['published_files'][i] = f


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