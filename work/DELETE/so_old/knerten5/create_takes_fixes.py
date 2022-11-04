from __future__ import print_function
##from  create_takes import COMMON_DATA, EXISTING_TAKES, SHOTS
##from qshot.sql.model import Project, Sequence, Shot, Take, Version
##from qshot.editorial import f2t
##
##for take in EXISTING_TAKES.values():
##	take.master = take.tagstr=='anim'
##	#version = take.versions[0]
##	#take.cut_in = version.source_in
##	#take.cut_in = version.source_out
##	take.length_full = version.length
##	take.length_real = version.length
##	take.length_xsheet = version.length
##
####	shot = SHOTS[take.tagstr]
####	take.shot_id = shot['id']
####	take.shotname = shot['code']
####	version = take.versions[0]
####	version.shot_id = shot['id']
####	version.shotname = shot['code']
##
##take.commit()


##from qshot.sql.model import Sequence, Project
##KNARKEN = Project.find_one(Project.code=='knerten5')
##for i in range(1, 21):
##	name1 = 'q%03d.0'
##	seq = Sequence('q%03d.0' % i, project=KNARKEN)
##	seq.add_to_session()
##	seq = Sequence('q%03d.5' % i, project=KNARKEN)
##	seq.add_to_session()
##	print(seq)
##seq.commit()

from qshot import Path
def fix_fucking_paths():
	from qshot import api
	versions = api._fnd('Version', [['project_id', 'is', 1006]])
	versions
	for v in versions:
		if ('KnertenogSjoormen_v35_20190405_softlock_v01' in v['path_base']
		    or 'knerten/plate' in v['path_base']
		    or 'knerten/plate' in v['path_root']):
			continue
		old_path = v['path_fullres']
		new_base = v['path_base'].replace('animasjon', 'anim')\
		                         .replace('cleanplates', 'clean')\
								 .replace('cleanplate', 'clean')
		new_path = 	Path('N:/knerten5/plate', new_base).parent
		if not new_path.exists():
			print('\nFUCK:\n\t%s\n\t%s' % (old_path, new_path))
		else:
			#print('\n%s' % v)
			v.setattr('comment', 'Moved from '+old_path)
			v.setattr('path_root', 'N:/knerten5/plate')
			v.setattr('path_base', new_base)
	versions[0].commit()


##def match_versions_to_shots():
##	from qshot.sql.model import Take, Version
##	takes = Take.find(Take.project_id==1006, joinedload=['shots'])
##	versions = Version.find(Version.project_id==1006, joinedload=['shot'])
##
##	for column, links in (('takes', takes), ('versions', versions)):
##		column_cut_in  = 'cut_in'  if column=='takes' else 'source_in'
##		column_cut_out = 'cut_out' if column=='takes' else 'source_out'
##		column_step    = 'tagstr'  if column=='takes' else 'layer'
##		for x in links:
##			if x[column_step] in ('ball', 'clean'):
##				match_name = x.name==cut.reel
##				match_in  = x[column_cut_in] == cut.source_in
##				match_out = x[column_cut_out] == cut.source_out-1
##				if int(cut.number) in (53,54,55):
##					cut
##
##				if all([match_name, match_in, match_out]):
##					LOG.debug('Add {x} to {shot}'.format(**locals()))
##					shot[column].append(x)
##					changes[column] = (None, qshot._entity_hash(x, include_name=False,
##						                                        include_projectname=False))
##				else:
##					match_out += 1
##					if all([match_name, match_in, match_out]):
##						LOG.debug('Add {x} to {shot}'.format(**locals()))
##						LOG.warn('Check length of {x}'.format(**locals()))
##						shot[column].append(x)
##						changes[column] = (None, qshot._entity_hash(x, include_name=False,
##							                                    include_projectname=False))
##						if x.tagstr:
##							x.tagstr += '#Check Length'
##						else:
##							x.tagstr = 'Check Length'

##from qshot.sql.model import Shot, Take, Version
##allshots = Shot.find(Shot.project_id==1006,
##                     Shot.sequence_id.in_([3476, 3486, 3490, 3492, 3470, 3458, 3464, 3466, 3468, 3474, 3482, 3456, 3460, 3462, 3472, 3488, 3478, 3480, 3484, 3494]),
##                                          joinedload=['versions'])
##fuckshots = Shot.find(Shot.project_id==1006,
##                      Shot.sequence_id.in_([3448, 3449]),
##                      joinedload=['versions'])
##
##changes = {}
##orphans = []
##for plateshot in fuckshots:
##	start, end = plateshot.edit_in, plateshot.edit_out
##	plate_range = range(start, end)
##
##	for s in allshots:
##		shot_range = range(s.edit_in, s.edit_out)
##		shot_range
##		if any([x in shot_range for x in plate_range]):
##			if plateshot.versions:
##				changes.setdefault(s.code, [])
##				changes[s.code].append(plateshot.versions[0])
##				s.versions.append(plateshot.versions[0])
##
##s.commit()
##s


from qshot.sql.model import Cutlist, CutItem
CUTS = Cutlist.find(Cutlist.project_id==1006)

for cutlist in CUTS:
	cuts = cutlist.cut_items
	for cut in cuts:
		print(cut.code, cut.shotname, cut.shot.code)
		cut.shotname = cut.shot.code
Cutlist.commit()
