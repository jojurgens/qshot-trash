import time
from pprint import pformat
from qshot import Path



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
	from qshot.programs.dragon import paths
	TM = time.time()
	pth = r'D:\solan2\footage\q004.0\takes\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim-t1\q004-0_s001-0_anim-t1_X1'
	takedata = resolve_take_from_path(pth)
##	#do_take_doodah(takedata)
##	#print round(time.time()-tm, 3)
##	HAKKE_ROOT = Path(r'H:\hakkebakke_pilot\HBS_001.dgn\HBS_001_Take_01\HBS_001_01_X1')
##	HAKKE_ROOT = Path(r'H:/hakkebakke_pilot')
##	for shotdir in HAKKE_ROOT.dirs('*.dgn'):
##		for takedir in shotdir.dirs('*_Take_*'):
##			for exposure in takedir.dirs('*_X*'):
##				tm = time.time()
##				takedata = resolve_take_from_path_HAKKEBAKKE(exposure)
##				do_take_doodah(takedata)
##				print round(time.time()-tm, 3), exposure
##	print 'DONE', round(time.time()-TM, 3)
