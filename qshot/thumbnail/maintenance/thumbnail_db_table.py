import datetime
from qshot import Path
from qshot.sql.helpers import execute
import ujson

keys = [
    'MISSING',
    'created_at',
    'ext',
    'f-rev',
    'filmstrip',
    'filmstrip_created_at',
    'filmstrip_error',
    'filmstrip_framenums',
    'filmstrip_frames',
    'filmstrip_gapsize',
    'filmstrip_path',
    'filmstrip_sizes',
    'filmtrip_moved',
    'moved',
    'movie',
    'shot_id',
    'source',
    'source_in',
    'source_out',
    'step',
    't-rev',
    'thumbnail',
    'thumbnail_created_at',
    'thumbnail_date',
    'thumbnail_fit',
    'thumbnail_origin',
    'thumbnail_path',
    'thumbnail_sizes',
    'thumbnail_source',
    'thumbnail_source_date',
    'thumbnail_source_dimensions',
    'thumbnail_source_filesize',
    'thumbnail_sourceframe',
    'time_convert',
    'version_id']
keys = dict((k,[0,0]) for k in keys)
keys['_unknown'] = {}


from qshot.sql.model import Thumbnail
import qshot.sql.events as ev
ev.NO_EVENTS2 = True


def get_columns():
	##for s in shots:
	##	try:
	##		thumbnail = eval(s['_thumbnail'])
	##	except:
	##		#print s['id'], s['_thumbnail']
	##		continue
	##	if thumbnail.get('thumbnail_source_filesize'):
	##		print thumbnail.get('thumbnail_source_filesize')
	##	for k in thumbnail.keys():
	##		if k not in keys:
	##			keys['_unknown'].setdefault(k, 0)
	##			keys['_unknown'][k] += 1
	##		elif thumbnail[k] not in ('',None):
	##			keys[k][0] += 1
	##			txt = str(thumbnail[k])
	##			if len(txt) > keys[k][1]:
	##				keys[k][1] = len(txt)
	pass

def sync_versions():
	entities = execute('SELECT code, projectname, project_id, id, shot_id, _thumbnail, retired'
	                   ' FROM Version WHERE _thumbnail IS NOT NULL ORDER BY CODE LIMIT 10')

	for ent in entities:
		try:
			thumbdata = eval(ent['_thumbnail'])
		except:
			print ent['id'], ent['_thumbnail']

		thumb = Thumbnail(code='Version/%s/%s' % (ent['projectname'],ent['code']),
			              version_id=ent['id'],
			              retired=ent['retired'],
			              parent_project_id = ent['project_id'],
			              entity_type = 'Version')

		for k, v in thumbdata.items():
			extra_data = {}
			if k.startswith('thumbnail_'):
				k = k.replace('thumbnail_','t_')
			if k.startswith('filmstrip_'):
				k = k.replace('filmstrip_','t_')

			if hasattr(thumb, k) \
			   and not k.endswith('_id'):
				if isinstanc2e(v, (list,tuple,dict)):
					v = ','.join(map(str, v))
				elif isinstance(v, dict):
					v = str(v)
				elif v and not isinstance(v, (basestring, datetime.date, datetime.date, int, long, float)):
					raise TypeError(k)
				setattr(thumb, k, v)
			elif v not in (0,None,''):
				extra_data[k] = v
		if extra_data:
			print extra_data
			thumb.data = extra_data

		thumb.add_to_session()
		thumb.commit()

##from qshot.sql.model import Assetfile
##files = Assetfile.find(Assetfile.name==None)
##
##for f in files:
##	print f.name,
##	f.name = Path(f.code).stem
##	print f.name
##Assetfile.commit()


def sync_gallery():
	entities = execute('SELECT code, projectname, project_id, id, _thumbnail, retired'
	                   ' FROM Assetfile WHERE _thumbnail IS NOT NULL ORDER BY id')

	for ent in entities:
		try:
			thumbdata = eval(ent['_thumbnail'])
		except:
			print ent['id'], ent['_thumbnail']

		thumb = Thumbnail(code='Gallery/%s/%s' % (ent['projectname'],ent['code']),
			              gallery_id = ent['id'],
			              retired = ent['retired'],
			              parent_project_id = ent['project_id'],
			              entity_type = 'Assetfile')

		for k, v in thumbdata.items():
			extra_data = {}
			if k.startswith('thumbnail_'):
				k = k.replace('thumbnail_','t_')
			if k.startswith('filmstrip_'):
				k = k.replace('filmstrip_','t_')

			if hasattr(thumb, k) \
			   and not k.endswith('_id'):
				if v and isinstance(v, (list,tuple, dict)):
					v = ujson.dumps(v)
				elif isinstance(v, dict):
					v = str(v)
				elif v and not isinstance(v, (basestring, datetime.date, datetime.date, int, long, float)):
					raise TypeError(k)
				setattr(thumb, k, v)
			elif v not in (0,None,'') and k not in ('filmstrip','thumbnail'):
				extra_data[k] = v
		if extra_data:
			print extra_data
			thumb.data = extra_data

		thumb.add_to_session()
		thumb.commit()

if __name__=='__main__':
	sync_gallery()

# GALLERY ISSUES:
"""
{'t_source_missing': True}
{'t_source_missing': True}
{'t_source_missing': True}
{'t_source_missing': True}
{'t_source_missing': True}
{'t_source_missing': True}
{'t_source_missing': True}
{'t_source_missing': True}
{'t_source_missing': True}
{'t_source_missing': True}
{'t_source_missing': True}
{'t_source_missing': True}
{'t_source_missing': True}
{'t_source_path': 'N:/knutsen/asset/char/bergenser/design/bergensen03a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/bergenser/design/bergensen02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse06a.jpg'}
{'thumb_template': 'S:/pipeline/qshot_storage/thumbnails/Assetfile/2139/thumbnail_%i.png|320'}
{'thumb_template': 'S:/pipeline/qshot_storage/thumbnails/Assetfile/2140/thumbnail_%i.png|320'}
{'thumb_template': 'S:/pipeline/qshot_storage/thumbnails/Assetfile/2141/thumbnail_%i.png|320'}
{'thumb_template': 'S:/pipeline/qshot_storage/thumbnails/Assetfile/2142/thumbnail_%i.png|320'}
{'thumb_template': 'S:/pipeline/qshot_storage/thumbnails/Assetfile/2143/thumbnail_%i.jpg|320'}
{'thumb_template': 'S:/pipeline/qshot_storage/thumbnails/Assetfile/2147/thumbnail_%i.png|320'}
{'t_source_path': 'N:/knutsen_animatic/asset/char/.config/thumbnails/skeleton_rig-MV.png'}
{'t_source_path': 'N:/knutsen_animatic/asset/char/.config/thumbnails/badger.png'}
{'t_source_path': 'N:/knutsen_animatic/asset/char/.config/thumbnails/bergenser.png'}
{'t_source_path': 'N:/knutsen_animatic/asset/char/.config/thumbnails/knutsen.png'}
{'t_source_path': 'N:/knutsen_animatic/asset/char/.config/thumbnails/large_rat_with_a_coat_and_a_hat.png'}
{'t_source_path': 'N:/knutsen_animatic/asset/char/.config/thumbnails/ludvigsen.png'}
{'t_source_path': 'N:/knutsen_animatic/asset/char/.config/thumbnails/pig_muddy-IN_PIECES.png'}
{'t_source_path': 'N:/knutsen_animatic/asset/char/.config/thumbnails/sheet_ghost.png'}
{'t_source_path': 'N:/knutsen_animatic/asset/char/.config/thumbnails/hai.png'}
{'t_source_path': 'N:/knutsen_animatic/asset/char/.config/thumbnails/honefisk.png'}
{'t_source_path': 'N:/knutsen_animatic/asset/char/.config/thumbnails/tangentfisk.png'}
{'t_source_path': 'N:/knutsen_animatic/asset/char/.config/thumbnails/gold_fish.png'}
{'t_source_path': 'R:/commercial_2003-10/Elkjop/jul_2010/footage/final/c001_s004_assembly_line_extended/c004_assembly_line_extended_final_1029.png'}
{'t_source_path': 'R:/commercial_2003-10/Elkjop/jul_2010/footage/c004_assembly_line_extended/output_comp/c004_assembly_line_extended_1090.png'}
{'t_source_path': 'R:/commercial_2003-10/Elkjop/jul_2010/tmp/ElJul_Nisseverksted.jpg'}
{'t_source_path': 'R:/commercial_2003-10/Elkjop/jul_2010/preProduction/Testrenders/ElJul10_Nisse_RoughModel.jpg'}
{'t_source_path': 'R:/commercial_2003-10/Elkjop/jul_2010/footage/fix_poses/jpg_poses/02_sittingA.jpg'}
{'t_source_path': 'R:/commercial_2003-10/Elkjop/jul_2010/footage/fix_poses/jpg_poses/05_sittingD.jpg'}
{'t_source_path': 'R:/commercial_2003-10/Elkjop/jul_2010/footage/fix_poses/jpg_poses/07_hanging.jpg'}
{'t_source_path': 'R:/commercial_2003-10/Elkjop/jul_2010/footage/c001_wish_list/s001/renderTest/WishList_fr1086_231010.jpg'}
{'t_source_path': 'R:/commercial_2003-10/Elkjop/jul_2010/tmp/ElJul_NisseOppdatering.jpg'}
{'t_source_path': 'N:/knutsen/asset/vehicle/train/design/APPROVED_godsvogn_final_01.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/tunnel_home/design/APPROVED_tunnel_home_bedcorner.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/pizzatrynet/design/APPROVED_pizzatrynet_faces_olve01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/pizzatrynet/design/APPROVED_pizzatrynet_design_olve01b.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/roret/design/APPROVED_roret_design_olve01b.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/roret/design/APPROVED_roret_og_pizza01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/roret/design/APPROVED_roret_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/APPROVED_rasputin_design07a.jpg'}
{'t_source_path': 'N:/knutsen/asset/vehicle/train/design/APPROVED_godsvogn_final_01.jpg'}
{'t_source_path': 'N:/knutsen/asset/vehicle/train/design/APPROVED_godsvogn_final_02.jpg'}
{'t_source_path': 'N:/knutsen/asset/vehicle/train/design/APPROVED_vanligvogn_final_large.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/_lineup/design/lineup01_Approved.jpg'}
{'t_source_path': 'N:/knutsen/asset/vehicle/draisine/design/APPROVED_draisine_final_info.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/hvaltivoli_kjeften/design/history/APPROVED_hval_tivoli_final02_large.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/tunnel_entrance/design/APPROVED_knutsen_tunnel_final_large.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/tunnel_home/design/APPROVED_tunnel_home_sofaCorner.jpg'}
{'t_source_path': 'N:/knutsen/asset/vehicle/train/design/APPROVED_tog_final_large_v1.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/APPROVED_rasputin_design05a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/pizzatrynet/design/APPROVED_pizzatrynet_model_olve01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/vehicle/train/design/APPROVED_godsvogn_final_01.jpg'}
{'t_source_path': 'N:/knutsen/asset/vehicle/train/design/APPROVED_godsvogn_final_02.jpg'}
{'t_source_path': 'N:/knutsen/asset/vehicle/train/design/APPROVED_tog_final_large_v1.jpg'}
{'t_source_path': 'N:/knutsen/asset/vehicle/train/design/APPROVED_vanligvogn_final_large.jpg'}
{'t_source_path': 'N:/knutsen/asset/prop/torture_device/design/references/Titan-II-Missile-Museum-Control-Room-113622-8901.jpg'}
{'t_source_path': 'N:/knutsen/asset/prop/torture_device/design/references/121101072306-military-titan-morris-horizontal-gallery.jpg'}
{'t_source_path': 'N:/knutsen/asset/prop/torture_device/design/references/af3cd1f0c0be0326b27d9520b80b3763.jpg'}
{'t_source_path': 'N:/knutsen/asset/prop/torture_device/design/references/Control1.jpg'}
{'t_source_path': 'N:/knutsen/asset/prop/torture_device/design/references/hqdefault.jpg'}
{'t_source_path': 'N:/knutsen/asset/prop/torture_device/design/references/nuclear-reactor-control-panel-for-manual-operation-of-control-rods-to-regulate-temperatures-in-core.jpg'}
{'t_source_path': 'N:/knutsen/asset/prop/torture_device/design/references/titan_0001.JPG'}
{'t_source_path': 'N:/knutsen/asset/prop/torture_device/design/references/titan_0002.JPG'}
{'t_source_path': 'N:/knutsen/asset/prop/torture_device/design/references/titan03.jpg'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/Hvaltivoli_3.JPG'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/Hvaltivoli_1.JPG'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/Hvaltivoli_2.JPG'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/hvaltivoli_kjeften_2.JPG'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/hvaltivoli_kjeften_1.JPG'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/Ratcolony.JPG'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/Train 03.JPG'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/Train 01.JPG'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/Train 02.JPG'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/Train 04.JPG'}
{'t_source_path': 'N:/knutsen/asset/char/alfred/design/alfred_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/alfred/design/alfred_skisse02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/alfred/design/alfred_skisse02b.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/alfred/design/rottermain_design01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/alfred/design/rottermain_design02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/amanda/design/amanda_skisse06a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/amanda/design/APPROVED_amanda.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/bergenser/design/bergensen01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/bergenser/design/bergensen02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/bergenser/design/bergensen03a.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/castle_ext/design/bergen_overview01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/castle_ext/design/castle_ext.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/castle_ext/design/castle_ext.psd'}
{'t_source_path': 'N:/knutsen/asset/set/castle_int/design/castle_int_entrance.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/castle_int/design/castle_int_labCorner.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/castle_int/design/castle_int_tortureCorner.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/castle_rat_prison/design/rottefengsel01_olve.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/castle_stairs/design/rasputintrapp01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/castle_stairs/design/rasputintrapp_detalj_01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/vehicle/draisine/design/APPROVED_draisine_final_info.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/felle/design/felle_design01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/felle/design/felle_design02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/felle/design/felle_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/felle/design/felle_skisse02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/felle/design/felle_skisse03a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/felle/design/felle_skisse04a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/APPROVED_grevling_turnaround01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/g20081002_kogl_grevling.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse03a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse04a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse05a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse06a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse07a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse08a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse09a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse10a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse11a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse11b_bigass.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/grevling/design/grevling_skisse12a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/gris/design/gris_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/helga/design/helga_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/helga/design/helga_skisse02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/helga/design/rottermain_design01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/helga/design/rottermain_design02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/hvaltivoli_kanal/design/fordoyelseskanalen_layout01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/hvaltivoli_kanal/design/fordoyelseskanalen_olve03a.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/hvaltivoli_kanal/design/fordoyelseskanalen_olve04a.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/hvaltivoli_kjeften/design/hval_tivoli_final02_large.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/hvaltivoli_kjeften/design/hval_tivoli_final_large.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/hvaltivoli_kjeften/design/hvalmunn_int01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/jendor/design/jendor_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/jendor/design/jendor_skisse02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/jendor/design/rottermain_design01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/jendor/design/rottermain_design02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/image.tga'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/knutsen_concept_match.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/knutsen_faces01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/knutsen_faces02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/Knutsen_front.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/knutsen_front_2.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/Knutsen_side.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/Knutsen_side_2.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/knutsen_skisse01.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/knutsen_skisse01.tga'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/Knutsen_turnaround.psd'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/Knutsen_turnaround_2.psd'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/KogL_av_dolmen.psd'}
{'t_source_path': 'N:/knutsen/asset/char/knutsen/design/Oystein_knutsen_front.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/ludvigsen/design/ludvigsen_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/ludvigsen/design/ludvigsen_skisse01a.tga'}
{'t_source_path': 'N:/knutsen/asset/char/pizzatrynet/design/APPROVED_pizzatrynet_design_olve01b.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/pizzatrynet/design/APPROVED_pizzatrynet_faces_olve01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/pizzatrynet/design/APPROVED_pizzatrynet_model_olve01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/pizzatrynet/design/pizzatrynet_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/pizzatrynet/design/pizzatrynet_skisse01b.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/pizzatrynet/design/pizzatrynet_skisse02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/pizzatrynet/design/pizzatrynet_skisse03a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/pizzatrynet/design/roret_og_pizza01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/APPROVED_rasputin_design05a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/APPROVED_rasputin_design07a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_design01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_design02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_design02b.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_design03a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_design03b.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_design04a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_design06a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_khim.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_skisse02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_skisse03a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_skisse04a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_skisse05a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_skisse06b.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_skisse07a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rasputin/design/rasputin_turnaround01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/roret/design/APPROVED_roret_design_olve01b.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/roret/design/APPROVED_roret_og_pizza01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/roret/design/APPROVED_roret_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/roret/design/roret_skisse02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rotte/design/rottegenerisk_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rotte/design/rotter_are.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rotte/design/rotter_are.psd'}
{'t_source_path': 'N:/knutsen/asset/char/rotte/design/rotter_design01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rotte/design/rotter_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/rotte/design/rottermain_design02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/scenery/design/APPROVED_knutsen_tunnel_final_large.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/scenery/design/APPROVED_Pine_trees_v1.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/scenery/design/APPROVED_Stones_small.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/scenery/design/APPROVED_trees_furu_v1.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/scenery/design/tree_olve01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/scenery/design/trees_conceptual.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/sewage/design/ratcolony_final_large.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/skjelettet/design/skjelett_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/skjelettet/design/skjelett_skisse02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/spokelse/design/spokelse_skisse01a.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/spokelse/design/spokelse_skisse01b.jpg'}
{'t_source_path': 'N:/knutsen/asset/char/spokelse/design/spokelse_skisse02a.jpg'}
{'t_source_path': 'N:/knutsen/asset/prop/torture_device/design/APPROVED_torture_device.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/tunnel_entrance/design/APPROVED_knutsen_tunnel_final_large.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/tunnel_home/design/APPROVED_tunnel_home_bedcorner.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/tunnel_home/design/APPROVED_tunnel_home_sofaCorner.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/tunnel_home/design/tunnel_home_grevlingStige_v01 copy.jpg'}
{'t_source_path': 'N:/knutsen/asset/set/tunnel_home/design/tunnel_home_kommode.jpg'}
{'t_source_path': 'N:/knutsen/dailies/2014-01-20/gris_khim01a.jpg'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/Tree_V3.JPG'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/Tree_V4.JPG'}
{'t_source_path': 'N:/knutsen_animatic/proxy_screengrabs/Tunnel_entrance.JPG'}
8192
10590
10705
10885
12003
12714
13957
13961
13962
14135 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(0, 0)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/Assetfile/14135/q005.0_animatic4_v001.png', 'thumbnail_source_date': '2017-01-06 17:50:12', 'f-rev': '2.6.6-beta1', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/14135/q005.0_animatic4_v001.png', 'filmstrip_framenums': [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360, 390, 420, 450, 480, 510, 540, 570, 600, 630, 660, 690, 720, 750, 780, 810, 840, 870, 900, 930, 960, 990, 1020, 1050, 1080, 1110, 1140, 1170, 1200, 1230, 1260, 1290, 1320, 1350, 1380, 1410, 1440, 1470, 1500, 1530, 1560, 1590, 1620, 1650, 1680, 1710, 1740, 1770, 1800, 1830, 1860, 1890, 1920, 1950, 1980, 2010, 2040, 2070, 2100, 2130, 2160, 2190, 2220, 2250, 2280, 2310, 2340, 2370, 2400, 2430, 2460, 2490, 2520, 2550, 2580, 2610, 2640, 2670, 2700, 2730, 2760, 2790, 2820, 2850, 2880, 2910, 2940, 2970, 3000, 3030, 3060, 3090, 3120, 3150, 3180, 3210, 3240, 3270, 3300, 3330, 3360, 3390, 3420, 3450, 3480, 3510, 3540, 3570, 3600, 3630, 3660, 3690, 3720, 3750, 3780, 3810, 3840, 3870, 3900, 3930, 3960, 3990, 4020, 4050, 4080, 4110, 4140, 4170, 4200, 4230, 4260, 4290, 4320, 4350, 4380, 4410, 4440, 4470, 4500, 4530, 4560, 4590, 4620, 4650, 4680, 4710, 4740, 4770, 4800, 4830, 4860, 4890, 4920, 4950, 4980, 5010, 5040, 5070, 5100, 5130, 5160, 5190, 5220, 5250, 5280, 5310, 5340, 5370, 5400, 5430, 5460], 'thumbnail_source_filesize': 240.29, 'thumbnail_fit': 'square', 'filmstrip_created_at': datetime.datetime(2017, 1, 8, 1, 31, 51, 262000), 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails//Assetfile/14135/q005.0_animatic4_v001_320.png', 'thumbnail_source_dimensions': (1280, 692), 'filmstrip_path': Path(u'S:/pipeline/qshot_storage2/thumbnails/solan3/Assetfile/14135/q005.0_animatic4_v001_filmstrip_%i.jpg'), 'source': Path(u'G:/solan3/editorial/qshot_import/animatic4/q005.0_animatic4_v001/q005.0_animatic4_v001.mov'), 'ext': u'mov', 'filmstrip_gapsize': 30, 'filmstrip_frames': 183, 'thumbnail_date': '2017-01-07 00:05
14137
14138
14143 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(0, 0)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/solan3/Assetfile/14143/q007.0_animatic4_v001.jpg', 'thumbnail_source_date': '2017-01-06 17:51:05', 'f-rev': '2.6.6-beta1', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/14143/q007.0_animatic4_v001.jpg', 'filmstrip_framenums': [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360, 390, 420, 450, 480, 510, 540, 570, 600, 630, 660, 690, 720, 750, 780, 810, 840, 870, 900, 930, 960, 990, 1020, 1050, 1080, 1110, 1140, 1170, 1200, 1230, 1260, 1290, 1320, 1350, 1380, 1410, 1440, 1470, 1500, 1530, 1560, 1590, 1620, 1650, 1680, 1710, 1740, 1770, 1800, 1830, 1860, 1890, 1920, 1950, 1980, 2010, 2040, 2070, 2100, 2130, 2160, 2190, 2220, 2250, 2280, 2310, 2340, 2370, 2400, 2430, 2460, 2490, 2520, 2550, 2580, 2610, 2640, 2670, 2700, 2730, 2760, 2790, 2820, 2850, 2880, 2910, 2940, 2970, 3000, 3030, 3060, 3090, 3120, 3150, 3180, 3210, 3240, 3270, 3300, 3330, 3360, 3390, 3420, 3450, 3480, 3510, 3540, 3570, 3600, 3630, 3660, 3690, 3720, 3750, 3780, 3810, 3840, 3870, 3900, 3930, 3960, 3990, 4020, 4050, 4080, 4110, 4140, 4170, 4200, 4230, 4260, 4290, 4320, 4350, 4380, 4410, 4440, 4470, 4500, 4530, 4560, 4590, 4620, 4650, 4680, 4710, 4740, 4770, 4800, 4830, 4860, 4890, 4920, 4950, 4980, 5010, 5040, 5070, 5100, 5130, 5160, 5190, 5220, 5250, 5280, 5310, 5340, 5370, 5400, 5430, 5460, 5490, 5520, 5550, 5580, 5610, 5640, 5670, 5700, 5730, 5760, 5790, 5820], 'thumbnail_source_filesize': 339.92, 'thumbnail_fit': 'square', 'filmstrip_created_at': datetime.datetime(2017, 1, 8, 1, 32, 26, 460000), 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails//Assetfile/14143/q007.0_animatic4_v001_320.png', 'thumbnail_source_dimensions': (1280, 692), 'filmstrip_path': Path(u'S:/pipeline/qshot_storage2/thumbnails/solan3/Assetfile/14143/q007.0_animatic4_v001_filmstrip_%i.jpg'), 'source': Path(u'G:/solan3/editorial/qshot_import/animatic4/q007.0_animatic4_v001/q007.0_animatic4_v001.mov'), 'ext': u'mov', 'films
14144
14147 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(0, 0)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/solan3/Assetfile/14147/q009.0_animatic4_v001.jpg', 'thumbnail_source_date': '2017-01-06 17:52:15', 'f-rev': '2.6.6-beta1', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/14147/q009.0_animatic4_v001.jpg', 'filmstrip_framenums': [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360, 390, 420, 450, 480, 510, 540, 570, 600, 630, 660, 690, 720, 750, 780, 810, 840, 870, 900, 930, 960, 990, 1020, 1050, 1080, 1110, 1140, 1170, 1200, 1230, 1260, 1290, 1320, 1350, 1380, 1410, 1440, 1470, 1500, 1530, 1560, 1590, 1620, 1650, 1680, 1710, 1740, 1770, 1800, 1830, 1860, 1890, 1920, 1950, 1980, 2010, 2040, 2070, 2100, 2130, 2160, 2190, 2220, 2250, 2280, 2310, 2340, 2370, 2400, 2430, 2460, 2490, 2520, 2550, 2580, 2610, 2640, 2670, 2700, 2730, 2760, 2790, 2820, 2850, 2880, 2910, 2940, 2970, 3000, 3030, 3060, 3090, 3120, 3150, 3180, 3210, 3240, 3270, 3300, 3330, 3360, 3390, 3420, 3450, 3480, 3510, 3540, 3570, 3600, 3630, 3660, 3690, 3720, 3750, 3780, 3810, 3840, 3870, 3900, 3930, 3960, 3990, 4020, 4050, 4080, 4110, 4140, 4170, 4200, 4230, 4260, 4290, 4320, 4350, 4380, 4410, 4440, 4470, 4500, 4530, 4560, 4590, 4620, 4650, 4680, 4710, 4740, 4770, 4800, 4830, 4860, 4890, 4920, 4950, 4980, 5010, 5040, 5070, 5100, 5130, 5160, 5190, 5220, 5250, 5280, 5310, 5340, 5370, 5400, 5430, 5460, 5490, 5520, 5550, 5580, 5610, 5640, 5670, 5700, 5730], 'thumbnail_source_filesize': 134.14, 'thumbnail_fit': 'square', 'filmstrip_created_at': datetime.datetime(2017, 1, 8, 1, 32, 52, 708000), 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails//Assetfile/14147/q009.0_animatic4_v001_320.png', 'thumbnail_source_dimensions': (1280, 692), 'filmstrip_path': Path(u'S:/pipeline/qshot_storage2/thumbnails/solan3/Assetfile/14147/q009.0_animatic4_v001_filmstrip_%i.jpg'), 'source': Path(u'G:/solan3/editorial/qshot_import/animatic4/q009.0_animatic4_v001/q009.0_animatic4_v001.mov'), 'ext': u'mov', 'filmstrip_gapsize': 30,
14151 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(0, 0)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/Assetfile/14151/q011.0_animatic4_v001.jpg', 'thumbnail_source_date': '2017-01-06 17:52:35', 'f-rev': '2.6.6-beta1', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/14151/q011.0_animatic4_v001.jpg', 'filmstrip_framenums': [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360, 390, 420, 450, 480, 510, 540, 570, 600, 630, 660, 690, 720, 750, 780, 810, 840, 870, 900, 930, 960, 990, 1020, 1050, 1080, 1110, 1140, 1170, 1200, 1230, 1260, 1290, 1320, 1350, 1380, 1410, 1440, 1470, 1500, 1530, 1560, 1590, 1620, 1650, 1680, 1710, 1740, 1770, 1800, 1830, 1860, 1890, 1920, 1950, 1980, 2010, 2040, 2070, 2100, 2130, 2160, 2190, 2220, 2250, 2280, 2310, 2340, 2370, 2400, 2430, 2460, 2490, 2520, 2550, 2580, 2610, 2640, 2670, 2700, 2730, 2760, 2790, 2820, 2850, 2880, 2910, 2940, 2970, 3000, 3030, 3060, 3090, 3120, 3150, 3180, 3210, 3240, 3270, 3300, 3330, 3360, 3390, 3420, 3450, 3480, 3510, 3540, 3570, 3600, 3630, 3660, 3690, 3720, 3750, 3780, 3810, 3840, 3870, 3900, 3930, 3960, 3990, 4020, 4050, 4080, 4110, 4140, 4170, 4200, 4230, 4260, 4290, 4320, 4350, 4380, 4410, 4440, 4470, 4500, 4530, 4560, 4590, 4620, 4650, 4680, 4710, 4740, 4770, 4800, 4830, 4860, 4890, 4920, 4950, 4980, 5010, 5040, 5070, 5100, 5130, 5160, 5190, 5220, 5250, 5280, 5310, 5340, 5370, 5400, 5430, 5460, 5490, 5520, 5550, 5580, 5610, 5640, 5670, 5700, 5730, 5760, 5790, 5820, 5850, 5880, 5910, 5940, 5970, 6000, 6030, 6060, 6090, 6120, 6150, 6180, 6210, 6240, 6270, 6300, 6330, 6360, 6390, 6420, 6450, 6480, 6510, 6540, 6570, 6600, 6630, 6660, 6690, 6720, 6750, 6780, 6810, 6840, 6870, 6900, 6930, 6960, 6990, 7020, 7050, 7080, 7110, 7140, 7170, 7200, 7230, 7260, 7290, 7320, 7350, 7380, 7410, 7440, 7470, 7500, 7530, 7560, 7590, 7620, 7650, 7680, 7710, 7740, 7770, 7800, 7830, 7860, 7890, 7920, 7950, 7980, 8010, 8040, 8070, 8100, 8130, 8160, 8190, 8220, 8250, 8280, 8310, 8340, 8370, 8400, 8430, 8460, 8490, 8520, 8550, 8580, 8610,
14153
14155
14160
14295 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\users\\jo\\appdata\\local\\temp\\MVI_9909-Prores.jpg', 'thumbnail_source_date': '2017-02-16 20:19:25', 'f-rev': '2.6.6f', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/knutsen/Assetfile/14295/MVI_9909_Prores.jpg'), 'filmstrip_framenums': [0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 260, 280, 300, 320, 340, 360, 380, 400, 420, 440, 460, 480, 500, 520, 540, 560, 580, 600, 620, 640, 660, 680, 700, 720, 740, 760, 780, 800, 820, 840, 860, 880, 900, 920, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1120, 1140, 1160, 1180, 1200, 1220, 1240, 1260, 1280, 1300, 1320, 1340, 1360, 1380, 1400, 1420, 1440, 1460, 1480, 1500, 1520, 1540, 1560, 1580, 1600, 1620, 1640, 1660, 1680, 1700, 1720, 1740, 1760, 1780, 1800, 1820, 1840, 1860, 1880, 1900, 1920, 1940, 1960, 1980, 2000, 2020, 2040, 2060, 2080, 2100, 2120, 2140, 2160, 2180, 2200, 2220, 2240, 2260, 2280, 2300, 2320, 2340, 2360, 2380, 2400, 2420, 2440, 2460, 2480, 2500, 2520, 2540, 2560, 2580, 2600, 2620, 2640, 2660, 2680, 2700, 2720, 2740, 2760, 2780, 2800, 2820, 2840, 2860, 2880, 2900, 2920, 2940, 2960, 2980, 3000, 3020, 3040, 3060, 3080, 3100, 3120, 3140, 3160, 3180, 3200, 3220, 3240, 3260, 3280, 3300, 3320, 3340, 3360, 3380, 3400, 3420, 3440, 3460, 3480, 3500, 3520, 3540, 3560, 3580, 3600, 3620, 3640, 3660, 3680, 3700, 3720, 3740, 3760, 3780, 3800, 3820, 3840, 3860, 3880, 3900, 3920, 3940, 3960, 3980, 4000, 4020, 4040, 4060, 4080, 4100, 4120, 4140, 4160, 4180, 4200, 4220, 4240, 4260, 4280, 4300, 4320, 4340, 4360, 4380, 4400, 4420, 4440, 4460, 4480, 4500, 4520, 4540, 4560, 4580, 4600, 4620, 4640, 4660, 4680, 4700, 4720, 4740, 4760, 4780, 4800, 4820, 4840, 4860, 4880, 4900, 4920, 4940, 4960, 4980, 5000, 5020, 5040, 5060, 5080, 5100, 5120, 5140, 5160, 5180, 5200, 5220, 5240, 5260, 5280, 5300, 5320, 5340, 5360, 5380, 5400, 5420, 5440, 5460, 5480, 5500, 5520, 5540, 5560, 5580, 5600, 5620, 5640, 5660, 5680, 5700, 5720, 5740, 5760, 5780, 5800, 5820, 5840, 58
14299 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\users\\jo\\appdata\\local\\temp\\rasputin_cocky_confident_05.jpg', 'thumbnail_source_date': '2017-02-16 20:19:57', 'f-rev': '2.6.6f', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/knutsen/Assetfile/14299/rasputin_cocky_confident_05.jpg'), 'filmstrip_framenums': [0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 260, 280, 300, 320, 340, 360, 380, 400, 420, 440, 460, 480, 500, 520, 540, 560, 580, 600, 620, 640, 660, 680, 700, 720, 740, 760, 780, 800, 820, 840, 860, 880, 900, 920, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1120, 1140, 1160, 1180, 1200, 1220, 1240, 1260, 1280, 1300, 1320, 1340, 1360, 1380, 1400, 1420, 1440, 1460, 1480, 1500, 1520, 1540, 1560, 1580, 1600, 1620, 1640, 1660, 1680, 1700, 1720, 1740, 1760, 1780, 1800, 1820, 1840, 1860, 1880, 1900, 1920, 1940, 1960, 1980, 2000, 2020, 2040, 2060, 2080, 2100, 2120, 2140, 2160, 2180, 2200, 2220, 2240, 2260, 2280, 2300, 2320, 2340, 2360, 2380, 2400, 2420, 2440, 2460, 2480, 2500, 2520, 2540, 2560, 2580, 2600, 2620, 2640, 2660, 2680, 2700, 2720, 2740, 2760, 2780, 2800, 2820, 2840, 2860, 2880, 2900, 2920, 2940, 2960, 2980, 3000, 3020, 3040, 3060, 3080, 3100, 3120, 3140, 3160, 3180, 3200, 3220, 3240, 3260, 3280, 3300, 3320, 3340, 3360, 3380, 3400, 3420, 3440, 3460, 3480, 3500, 3520, 3540, 3560], 'thumbnail_source_filesize': 10427.28, 'thumbnail_fit': 'square', 'filmstrip_created_at': datetime.datetime(2017, 2, 16, 22, 12, 4, 542000), 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/knutsen/Assetfile/14299/rasputin_cocky_confident_05_320.png', 'thumbnail_source_dimensions': (1920, 1080), 'filmstrip_path': Path(u'S:/pipeline/qshot_storage2/thumbnails/knutsen/Assetfile/14299/rasputin_cocky_confident_05_filmstrip_%i.jpg'), 'source': Path(u'R:/feature/knutsen/promotion_presentation/kl_klippefiler/kl_bts/kl_dansertest/rasputin_cocky_confident_05.mov'), 'ext': u'mov', 'filmstrip_gapsize': 20, 'filmstrip_frames': 179, 'thumbnail_date': '2017-0
14310 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\users\\jo\\appdata\\local\\temp\\MVI_9914-Prores.jpg', 'thumbnail_source_date': '2017-02-16 20:21:21', 'f-rev': '2.6.6f', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/knutsen/Assetfile/14310/MVI_9914_Prores.jpg'), 'filmstrip_framenums': [0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 260, 280, 300, 320, 340, 360, 380, 400, 420, 440, 460, 480, 500, 520, 540, 560, 580, 600, 620, 640, 660, 680, 700, 720, 740, 760, 780, 800, 820, 840, 860, 880, 900, 920, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1120, 1140, 1160, 1180, 1200, 1220, 1240, 1260, 1280, 1300, 1320, 1340, 1360, 1380, 1400, 1420, 1440, 1460, 1480, 1500, 1520, 1540, 1560, 1580, 1600, 1620, 1640, 1660, 1680, 1700, 1720, 1740, 1760, 1780, 1800, 1820, 1840, 1860, 1880, 1900, 1920, 1940, 1960, 1980, 2000, 2020, 2040, 2060, 2080, 2100, 2120, 2140, 2160, 2180, 2200, 2220, 2240, 2260, 2280, 2300, 2320, 2340, 2360, 2380, 2400, 2420, 2440, 2460, 2480, 2500, 2520, 2540, 2560, 2580, 2600, 2620, 2640, 2660, 2680, 2700, 2720, 2740, 2760, 2780, 2800, 2820, 2840, 2860, 2880, 2900, 2920, 2940, 2960, 2980, 3000, 3020, 3040, 3060, 3080, 3100, 3120, 3140, 3160, 3180, 3200, 3220, 3240, 3260, 3280, 3300, 3320, 3340, 3360, 3380, 3400, 3420, 3440, 3460, 3480, 3500, 3520, 3540, 3560, 3580, 3600, 3620, 3640, 3660, 3680, 3700, 3720, 3740, 3760, 3780, 3800, 3820, 3840, 3860, 3880, 3900, 3920, 3940, 3960, 3980, 4000, 4020, 4040, 4060, 4080, 4100, 4120, 4140, 4160, 4180, 4200, 4220, 4240, 4260, 4280, 4300, 4320, 4340, 4360, 4380, 4400, 4420, 4440, 4460, 4480, 4500, 4520, 4540, 4560, 4580, 4600, 4620, 4640, 4660, 4680, 4700, 4720, 4740, 4760, 4780, 4800, 4820, 4840, 4860, 4880, 4900, 4920, 4940, 4960, 4980, 5000, 5020, 5040, 5060, 5080, 5100, 5120, 5140, 5160, 5180, 5200, 5220, 5240, 5260, 5280, 5300, 5320, 5340, 5360, 5380, 5400, 5420, 5440, 5460, 5480, 5500, 5520, 5540, 5560, 5580, 5600, 5620, 5640, 5660, 5680, 5700, 5720, 5740, 5760, 5780, 5800, 5820, 5840, 58
14312 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\users\\jo\\appdata\\local\\temp\\MVI_9916-Prores.jpg', 'thumbnail_source_date': '2017-02-16 20:21:31', 'f-rev': '2.6.6f', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/knutsen/Assetfile/14312/MVI_9916_Prores.jpg'), 'filmstrip_framenums': [0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 260, 280, 300, 320, 340, 360, 380, 400, 420, 440, 460, 480, 500, 520, 540, 560, 580, 600, 620, 640, 660, 680, 700, 720, 740, 760, 780, 800, 820, 840, 860, 880, 900, 920, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1120, 1140, 1160, 1180, 1200, 1220, 1240, 1260, 1280, 1300, 1320, 1340, 1360, 1380, 1400, 1420, 1440, 1460, 1480, 1500, 1520, 1540, 1560, 1580, 1600, 1620, 1640, 1660, 1680, 1700, 1720, 1740, 1760, 1780, 1800, 1820, 1840, 1860, 1880, 1900, 1920, 1940, 1960, 1980, 2000, 2020, 2040, 2060, 2080, 2100, 2120, 2140, 2160, 2180, 2200, 2220, 2240, 2260, 2280, 2300, 2320, 2340, 2360, 2380, 2400, 2420, 2440, 2460, 2480, 2500, 2520, 2540, 2560, 2580, 2600, 2620, 2640, 2660, 2680, 2700, 2720, 2740, 2760, 2780, 2800, 2820, 2840, 2860, 2880, 2900, 2920, 2940, 2960, 2980, 3000, 3020, 3040, 3060, 3080, 3100, 3120, 3140, 3160, 3180, 3200, 3220, 3240, 3260, 3280, 3300, 3320, 3340, 3360, 3380, 3400, 3420, 3440, 3460, 3480, 3500, 3520, 3540, 3560, 3580, 3600, 3620, 3640, 3660, 3680, 3700, 3720, 3740, 3760, 3780, 3800], 'thumbnail_source_filesize': 9989.15, 'thumbnail_fit': 'square', 'filmstrip_created_at': datetime.datetime(2017, 2, 16, 22, 8, 9, 737000), 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/knutsen/Assetfile/14312/MVI_9916_Prores_320.png', 'thumbnail_source_dimensions': (1920, 1080), 'filmstrip_path': Path(u'S:/pipeline/qshot_storage2/thumbnails/knutsen/Assetfile/14312/MVI_9916_Prores_filmstrip_%i.jpg'), 'source': Path(u'R:/feature/knutsen/promotion_presentation/kl_klippefiler/kl_bts/kl_design/MVI_9916-Prores.mov'), 'ext': u'mov', 'filmstrip_gapsize': 20, 'filmstrip_frames': 191, 'thumbnail_date': '
14313 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\users\\jo\\appdata\\local\\temp\\MVI_9917-Prores.jpg', 'thumbnail_source_date': '2017-02-16 20:21:35', 'f-rev': '2.6.6f', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/knutsen/Assetfile/14313/MVI_9917_Prores.jpg'), 'filmstrip_framenums': [0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 260, 280, 300, 320, 340, 360, 380, 400, 420, 440, 460, 480, 500, 520, 540, 560, 580, 600, 620, 640, 660, 680, 700, 720, 740, 760, 780, 800, 820, 840, 860, 880, 900, 920, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1120, 1140, 1160, 1180, 1200, 1220, 1240, 1260, 1280, 1300, 1320, 1340, 1360, 1380, 1400, 1420, 1440, 1460, 1480, 1500, 1520, 1540, 1560, 1580, 1600, 1620, 1640, 1660, 1680, 1700, 1720, 1740, 1760, 1780, 1800, 1820, 1840, 1860, 1880, 1900, 1920, 1940, 1960, 1980, 2000, 2020, 2040, 2060, 2080, 2100, 2120, 2140, 2160, 2180, 2200, 2220, 2240, 2260, 2280, 2300, 2320, 2340, 2360, 2380, 2400, 2420, 2440, 2460, 2480, 2500, 2520, 2540, 2560, 2580, 2600, 2620, 2640, 2660, 2680, 2700, 2720, 2740, 2760, 2780, 2800, 2820, 2840, 2860, 2880, 2900, 2920, 2940, 2960, 2980, 3000, 3020, 3040, 3060, 3080, 3100, 3120, 3140, 3160, 3180, 3200, 3220, 3240, 3260, 3280, 3300, 3320, 3340, 3360, 3380, 3400, 3420, 3440, 3460, 3480, 3500, 3520, 3540, 3560, 3580, 3600, 3620, 3640, 3660, 3680, 3700, 3720, 3740, 3760, 3780, 3800, 3820, 3840, 3860, 3880, 3900, 3920, 3940, 3960, 3980, 4000, 4020, 4040, 4060, 4080, 4100, 4120, 4140, 4160, 4180, 4200, 4220, 4240, 4260, 4280, 4300, 4320, 4340, 4360, 4380, 4400, 4420, 4440, 4460, 4480, 4500, 4520, 4540, 4560, 4580, 4600, 4620, 4640, 4660, 4680, 4700, 4720, 4740, 4760, 4780, 4800, 4820, 4840, 4860, 4880, 4900, 4920, 4940, 4960, 4980, 5000, 5020, 5040, 5060, 5080, 5100, 5120, 5140, 5160, 5180, 5200, 5220, 5240, 5260, 5280, 5300, 5320, 5340, 5360, 5380, 5400, 5420, 5440, 5460, 5480, 5500, 5520, 5540, 5560], 'thumbnail_source_filesize': 9620.07, 'thumbnail_fit': 'square', 'filmstrip_created_a
14315 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\users\\jo\\appdata\\local\\temp\\MVI_9942.jpg', 'thumbnail_source_date': '2017-02-16 20:44:13', 'f-rev': '2.6.6f', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/knutsen/Assetfile/14315/MVI_9942.jpg'), 'filmstrip_framenums': [0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 260, 280, 300, 320, 340, 360, 380, 400, 420, 440, 460, 480, 500, 520, 540, 560, 580, 600, 620, 640, 660, 680, 700, 720, 740, 760, 780, 800, 820, 840, 860, 880, 900, 920, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1120, 1140, 1160, 1180, 1200, 1220, 1240, 1260, 1280, 1300, 1320, 1340, 1360, 1380, 1400, 1420, 1440, 1460, 1480, 1500, 1520, 1540, 1560, 1580, 1600, 1620, 1640, 1660, 1680, 1700, 1720, 1740, 1760, 1780, 1800, 1820, 1840, 1860, 1880, 1900, 1920, 1940, 1960, 1980, 2000, 2020, 2040, 2060, 2080, 2100, 2120, 2140, 2160, 2180, 2200, 2220, 2240, 2260, 2280, 2300, 2320, 2340, 2360, 2380, 2400, 2420, 2440, 2460, 2480, 2500, 2520, 2540, 2560, 2580, 2600, 2620, 2640, 2660, 2680, 2700, 2720, 2740, 2760, 2780, 2800, 2820, 2840, 2860, 2880, 2900, 2920, 2940, 2960, 2980, 3000, 3020, 3040, 3060, 3080, 3100, 3120, 3140, 3160, 3180, 3200, 3220, 3240, 3260, 3280, 3300, 3320, 3340, 3360, 3380, 3400, 3420, 3440, 3460, 3480, 3500, 3520, 3540, 3560, 3580, 3600, 3620, 3640, 3660, 3680, 3700, 3720, 3740, 3760, 3780, 3800, 3820, 3840, 3860, 3880, 3900, 3920, 3940, 3960, 3980, 4000, 4020, 4040, 4060, 4080, 4100, 4120, 4140, 4160, 4180, 4200, 4220, 4240, 4260, 4280, 4300, 4320, 4340, 4360, 4380, 4400, 4420, 4440, 4460, 4480, 4500, 4520, 4540, 4560, 4580, 4600, 4620, 4640, 4660, 4680, 4700, 4720, 4740, 4760, 4780, 4800, 4820, 4840, 4860, 4880, 4900, 4920, 4940, 4960, 4980, 5000, 5020, 5040, 5060, 5080, 5100, 5120, 5140, 5160, 5180], 'thumbnail_source_filesize': 11277.85, 'thumbnail_fit': 'square', 'filmstrip_created_at': datetime.datetime(2017, 2, 16, 20, 57, 13, 91000), 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/knutsen/Assetf
14317 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\users\\jo\\appdata\\local\\temp\\MVI_9944.jpg', 'thumbnail_source_date': '2017-02-16 20:44:22', 'f-rev': '2.6.6f', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/knutsen/Assetfile/14317/MVI_9944.jpg'), 'filmstrip_framenums': [0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 260, 280, 300, 320, 340, 360, 380, 400, 420, 440, 460, 480, 500, 520, 540, 560, 580, 600, 620, 640, 660, 680, 700, 720, 740, 760, 780, 800, 820, 840, 860, 880, 900, 920, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1120, 1140, 1160, 1180, 1200, 1220, 1240, 1260, 1280, 1300, 1320, 1340, 1360, 1380, 1400, 1420, 1440, 1460, 1480, 1500, 1520, 1540, 1560, 1580, 1600, 1620, 1640, 1660, 1680, 1700, 1720, 1740, 1760, 1780, 1800, 1820, 1840, 1860, 1880, 1900, 1920, 1940, 1960, 1980, 2000, 2020, 2040, 2060, 2080, 2100, 2120, 2140, 2160, 2180, 2200, 2220, 2240, 2260, 2280, 2300, 2320, 2340, 2360, 2380, 2400, 2420, 2440, 2460, 2480, 2500, 2520, 2540, 2560, 2580, 2600, 2620, 2640, 2660, 2680, 2700, 2720, 2740, 2760, 2780, 2800, 2820, 2840, 2860, 2880, 2900, 2920, 2940, 2960, 2980, 3000, 3020, 3040, 3060, 3080, 3100, 3120, 3140, 3160, 3180, 3200, 3220, 3240, 3260, 3280, 3300, 3320, 3340, 3360, 3380, 3400, 3420, 3440, 3460, 3480, 3500, 3520, 3540, 3560, 3580, 3600, 3620, 3640, 3660, 3680, 3700, 3720, 3740, 3760, 3780, 3800, 3820, 3840, 3860, 3880, 3900, 3920, 3940, 3960, 3980, 4000, 4020, 4040, 4060, 4080, 4100, 4120, 4140, 4160, 4180, 4200, 4220, 4240, 4260, 4280], 'thumbnail_source_filesize': 11306.26, 'thumbnail_fit': 'square', 'filmstrip_created_at': datetime.datetime(2017, 2, 16, 20, 59, 34, 717000), 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/knutsen/Assetfile/14317/MVI_9944_320.png', 'thumbnail_source_dimensions': (1920, 1080), 'filmstrip_path': Path(u'S:/pipeline/qshot_storage2/thumbnails/knutsen/Assetfile/14317/MVI_9944_filmstrip_%i.jpg'), 'source': Path(u'R:/feature/knutsen/promotion_presentation/kl_klippefiler/kl_bt
14328 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\users\\jo\\appdata\\local\\temp\\MAH07314-Prores.jpg', 'thumbnail_source_date': '2017-02-16 20:49:19', 'f-rev': '2.6.6f', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/knutsen/Assetfile/14328/MAH07314_Prores.jpg'), 'filmstrip_framenums': [0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 260, 280, 300, 320, 340, 360, 380, 400, 420, 440, 460, 480, 500, 520, 540, 560, 580, 600, 620, 640, 660, 680, 700, 720, 740, 760, 780, 800, 820, 840, 860, 880, 900, 920, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1120, 1140, 1160, 1180, 1200, 1220, 1240, 1260, 1280, 1300, 1320, 1340, 1360, 1380, 1400, 1420, 1440, 1460, 1480, 1500, 1520, 1540, 1560, 1580, 1600, 1620, 1640, 1660, 1680, 1700, 1720, 1740, 1760, 1780, 1800, 1820, 1840, 1860, 1880, 1900, 1920, 1940, 1960, 1980, 2000, 2020, 2040, 2060, 2080, 2100, 2120, 2140, 2160, 2180, 2200, 2220, 2240, 2260, 2280, 2300, 2320, 2340, 2360, 2380, 2400, 2420, 2440, 2460, 2480, 2500, 2520, 2540, 2560, 2580, 2600, 2620, 2640, 2660, 2680, 2700, 2720, 2740, 2760, 2780, 2800, 2820, 2840, 2860, 2880, 2900, 2920, 2940, 2960, 2980, 3000, 3020, 3040, 3060, 3080, 3100, 3120, 3140, 3160, 3180, 3200, 3220, 3240, 3260, 3280, 3300, 3320, 3340, 3360, 3380, 3400, 3420, 3440, 3460, 3480, 3500, 3520, 3540, 3560, 3580, 3600, 3620, 3640, 3660, 3680, 3700, 3720, 3740, 3760, 3780, 3800, 3820, 3840, 3860, 3880, 3900, 3920, 3940, 3960, 3980, 4000, 4020, 4040, 4060, 4080, 4100, 4120, 4140, 4160, 4180, 4200, 4220, 4240, 4260, 4280, 4300, 4320, 4340, 4360, 4380, 4400, 4420, 4440, 4460, 4480, 4500, 4520, 4540, 4560, 4580, 4600, 4620, 4640, 4660, 4680, 4700, 4720, 4740, 4760, 4780, 4800, 4820, 4840, 4860, 4880, 4900, 4920, 4940, 4960, 4980, 5000, 5020, 5040, 5060, 5080, 5100, 5120, 5140, 5160, 5180, 5200, 5220, 5240, 5260, 5280, 5300, 5320, 5340, 5360, 5380, 5400, 5420, 5440, 5460, 5480, 5500, 5520, 5540, 5560, 5580, 5600, 5620, 5640, 5660, 5680, 5700, 5720, 5740, 5760, 5780, 5800, 5820, 5840, 58
14330 {'filmstrip_sizes': '320', 'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\users\\jo\\appdata\\local\\temp\\MAH07363-Prores.jpg', 'thumbnail_source_date': '2017-02-16 20:49:25', 'f-rev': '2.6.6f', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/knutsen/Assetfile/14330/MAH07363_Prores.jpg'), 'filmstrip_framenums': [0, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 260, 280, 300, 320, 340, 360, 380, 400, 420, 440, 460, 480, 500, 520, 540, 560, 580, 600, 620, 640, 660, 680, 700, 720, 740, 760, 780, 800, 820, 840, 860, 880, 900, 920, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1120, 1140, 1160, 1180, 1200, 1220, 1240, 1260, 1280, 1300, 1320, 1340, 1360, 1380, 1400, 1420, 1440, 1460, 1480, 1500, 1520, 1540, 1560, 1580, 1600, 1620, 1640, 1660, 1680, 1700, 1720, 1740, 1760, 1780, 1800, 1820, 1840, 1860, 1880, 1900, 1920, 1940, 1960, 1980, 2000, 2020, 2040, 2060, 2080, 2100, 2120, 2140, 2160, 2180, 2200, 2220, 2240, 2260, 2280, 2300, 2320, 2340, 2360, 2380, 2400, 2420, 2440, 2460, 2480, 2500, 2520, 2540, 2560, 2580, 2600, 2620, 2640, 2660, 2680, 2700, 2720, 2740, 2760, 2780, 2800, 2820, 2840, 2860, 2880, 2900, 2920, 2940, 2960, 2980, 3000, 3020, 3040, 3060, 3080, 3100, 3120, 3140, 3160, 3180, 3200, 3220, 3240, 3260, 3280, 3300, 3320, 3340, 3360, 3380, 3400, 3420, 3440, 3460, 3480, 3500, 3520, 3540, 3560, 3580, 3600, 3620, 3640, 3660, 3680, 3700, 3720, 3740, 3760, 3780, 3800, 3820, 3840, 3860, 3880, 3900, 3920, 3940, 3960, 3980, 4000, 4020, 4040, 4060, 4080, 4100, 4120, 4140, 4160, 4180, 4200, 4220, 4240, 4260, 4280, 4300, 4320, 4340, 4360, 4380, 4400, 4420, 4440, 4460, 4480, 4500, 4520, 4540, 4560, 4580, 4600, 4620, 4640, 4660, 4680, 4700, 4720, 4740, 4760, 4780, 4800, 4820, 4840, 4860, 4880, 4900, 4920, 4940, 4960, 4980, 5000, 5020, 5040, 5060, 5080, 5100, 5120, 5140, 5160, 5180, 5200, 5220, 5240, 5260, 5280, 5300, 5320, 5340, 5360, 5380, 5400, 5420, 5440, 5460, 5480, 5500, 5520, 5540, 5560, 5580, 5600, 5620, 5640, 5660, 5680, 5700, 5720, 5740, 5760, 5780, 5800, 5820, 5840, 58

"""

# def sync_versions():
# ugly bugly trash version:
####shot_ids = [x['id'] for x in execute('SELECT id FROM Shot')]
####seq_ids = [x['id'] for x in execute('SELECT id FROM Shot')]
##versions = execute('SELECT code, projectname, project_id, id, shot_id, _thumbnail, retired FROM Version WHERE _thumbnail IS NOT NULL ORDER BY CODE')
##
##for ent in versions:
##	try:
##		thumbdata = eval(ent['_thumbnail'])
##	except:
##		print ent['id'], ent['_thumbnail']
####	if not ent['retired']:
####		if thumbdata.get('shot_id'):
####			if thumbdata['shot_id'] in shot_ids:
####				#print 'shot_id 1', thumbdata['shot_id']
####				if thumbdata['shot_id'] == ent['shot_id']:
####					#print 'shot_id 2', thumbdata['shot_id'], ent['shot_id'], ent['retired']
####					thumb.shot_id = thumbdata['shot_id']
####		# thumb.version_id seems broken
####		#if thumbdata.get('version_id'):
####			if thumbdata['version_id'] != ent['id']:
####				print 'version_id', thumbdata['version_id'], ent['id']
####versions
##	thumb = Thumbnail(code='Version/%s/%s' % (ent['projectname'],ent['code']),
##	                  version_id=ent['id'],
##	                  retired=ent['retired'],
##	                  parent_project_id = ent['project_id'],
##	                  entity_type = 'Version')
##
##	for k, v in thumbdata.items():
##		extra_data = {}
##		if k.startswith('thumbnail_'):
##			k = k.replace('thumbnail_','t_')
##		if k.startswith('filmstrip_'):
##			k = k.replace('filmstrip_','t_')
##
##		if hasattr(thumb, k) \
##		   and not k.endswith('_id'):
##			if isinstance(v, (list,tuple)):
##				v = ','.join(map(str, v))
##			elif isinstance(v, dict):
##				v = str(v)
##			elif v and not isinstance(v, (basestring, datetime.date, datetime.date, int, long, float)):
##				raise TypeError(k)
##			setattr(thumb, k, v)
##		elif v not in (0,None,''):
##			extra_data[k] = v
##	if extra_data:
##		print extra_data
##		thumb.data = extra_data
##
##	thumb.add_to_session()
##	thumb.commit()
####for s in shots:
####	try:
####		thumbnail = eval(s['_thumbnail'])
####	except:
####		#print s['id'], s['_thumbnail']
####		continue
####	if thumbnail.get('thumbnail_source_filesize'):
####		print thumbnail.get('thumbnail_source_filesize')
####	for k in thumbnail.keys():
####		if k not in keys:
####			keys['_unknown'].setdefault(k, 0)
####			keys['_unknown'][k] += 1
####		elif thumbnail[k] not in ('',None):
####			keys[k][0] += 1
####			txt = str(thumbnail[k])
####			if len(txt) > keys[k][1]:
####				keys[k][1] = len(txt)