from maintenance import *
from qshot.projectpaths import ProjectPaths
import qshot.projectpaths.resolve_path as res
import qshot.projectpaths.assetpath as assp

@timing
def solan_puppet_count():
	print 'solan_puppet_count'
	all_shots = sqh.execute('SELECT id,projectname FROM Shot where projectname="solan3" and retired=0')
	all_shots = [x['id'] for x in all_shots]
	puppet_count = sqh.execute(
		"""SELECT Shot.id AS shot_id, COUNT(Asset_1.id) AS puppet_count
	       FROM Shot
	       LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
	                        JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id) ON Shot.id = x_Shot_Asset_1.Shot_id
	       WHERE Shot.project_id = 1000
	         AND Shot.retired = 0
	         AND Asset_1.retired = 0
	         AND Asset_1.type = 'char'
	       GROUP BY Shot.id""")
	shots_w_puppets = {}
	for i, pupp in enumerate(puppet_count):
		print ('Puppet Count %i of %i: Shot %i > %i'%((i+1), len(puppet_count),
		                                 pupp['shot_id'],pupp['puppet_count']))
		shots_w_puppets[pupp['shot_id']] = \
			('UPDATE Shot SET sm_puppet_count={puppet_count} '
			 'WHERE id={shot_id}').format(**pupp)

	no_pupp_for_you = []
	for shot_id in all_shots:
		if shot_id not in shots_w_puppets:
			no_pupp_for_you.append('UPDATE Shot SET sm_puppet_count=0 '
						           'WHERE id=%i' % shot_id)

	print sqh.execute(';\n'.join(shots_w_puppets.values()))
	print sqh.execute(';\n'.join(no_pupp_for_you))
	print 'done puppy'


##def take_seqname(projectname):
##	takes = m.Take.find(m.Take.projectname==projectname, joinedload=['sequence','shots'])
##	for t in takes:
##		if not t.sequence:
##			if t.seqname:
##				if not t.shots:
##					print 'NO SHOT', t, t.seqname
##				elif t.shots[0].code[:6] != t.seqname:
##					print 'FUCK',t, t.seqname
##				else:
##					print '%s.seqname=%s' % (t, t.shots[0].seqname)
##		elif t.seqname != t.sequence.code:
##			print t, t.seqname, t.sequence
##		else:
##			if t.seqname!=t.sequence.code\
##			   or t.seqname!=t.shots[0].code[:6]\
##			   or t.seqname!=t.shots[0].seqname:
##				print '\nNOW WHAT THE FUCK'
##				print '  take',t
##				print '  t.seqname',t.seqname
##				print '  t.shot',t.shots[0]
##				print '  t.shot.seqname',t.shots[0].seqname
##				print '  t.shot.sequence',t.shots[0].sequence.code
####			else:
####				print 'ok', t.seqname==t.sequence.code==t.shots[0].code[:6], t,t.seqname,t.sequence
##
##if __name__=='__main__':
##	take_seqname('solan2')
##	print 'boo'



def check_assetpaths(projectname, asset_ids=None, commit=True, events=False):
	qshot.sql.events.NO_EVENTS2 = not events

	if asset_ids:
		assets = m.Asset.find(m.Asset.projectname==projectname,
		                      m.Asset.id.in_(asset_ids),
		                      order_by=[m.Asset.type, m.Asset.code])
	else:
		assets = m.Asset.find(m.Asset.projectname==projectname,
		                  order_by=[m.Asset.type, m.Asset.code])

	ass_by_code = dict((a.code, a) for a in assets)
	MISS = []
	PATHS = []
	#prinxt '\n'.join([a.path_root for a in assets if a.path_root])

	for ass in assets:
		isinstance(ass, m.Asset)
		if projectname=='knutsen' and ass.code.endswith('_props'):
			continue
		if 'EXTW' in ass.code:
			ass

		meta = ass.path_meta

		# get template path
		from qshot.projectpaths.resolve_path import expand_basepath
		default_root = expand_basepath(ass.project.path_root, ass.path_root)
		if not ass.path_root and default_root and default_root.exists():
			ass.path_root = default_root
			#prinxt 'DEFAULT ROOT', ass.path_root
			meta['root_exists'] = True
			path_root = default_root
		elif ass.path_root:
			ass.path_root = ass.path_root.replace('\\','/')
			path_root = expand_basepath(ass.project.path_root, ass.path_root)
			meta['root_exists'] = Path(path_root).exists()
		else:
			path_root = ''

		default_ref  = ass.ppaths().ref
		if projectname in ('elias','olsenbanden_2017','kutoppen'):
			default_ref = 'rig/%s_rig.mb' % ass.code
			#if 'rig/' not in ass.path_ref:
			ass.path_ref = default_ref


		#if ass.path_root and ass.path_ref:
		#	ass.path_ref = ass.path_ref.replace('\\','/')
		#	ass.path_ref = ass.path_ref.replace(ass.path_root+'/', '')
		#	ass.path_ref = ass.path_ref.replace(ass.path_root, '')

		if not ass.path_ref and default_ref and Path(path_root, default_ref).exists():
			ass.path_ref = default_ref
			meta['ref_exists'] = True
		elif ass.path_ref:
			meta['ref_exists'] = Path(ass.path_root, ass.path_ref).exists()

		ass._path_meta = str(meta)
		print ass, ass._path_meta


##	for ass in assets:
##		isinstance(ass, m.Asset)
##		if ass.code.endswith('_props'):
##			daddy = ass.code.replace('_props', '')
##			daddy = ass_by_code[daddy]
##			daddy_root = daddy.ppaths().root
##
##			if daddy_root.exists():
##				meta['root_exists'] = True
##
##			ass._path_meta = str(meta)

##	for ass in assets:
##		if ass.path_meta['root_exists'] is False:
##			prinxt 'MISS ROOT', ass.code, ass.path_root
##		if ass.path_meta['ref_exists'] is False:
##			prinxt 'MISS REF ',ass.code, ass.path_ref
	if commit:
		ass.commit()
	qshot.sql.events.NO_EVENTS2 = False
	
"""


def check_assetpaths(projectname, asset_ids=None, commit=True, events=False):
	#qshot.sql.events.NO_EVENTS2 = not events

	if asset_ids:
		assets = m.Asset.find(m.Asset.projectname==projectname,
		                      m.Asset.id.in_(asset_ids),
		                      order_by=[m.Asset.type, m.Asset.code])
	else:
		assets = m.Asset.find(m.Asset.projectname==projectname,
		                      m.Asset.type!='setdress',
		                      order_by=[m.Asset.type, m.Asset.code])

	ass_by_code = dict((a.code, a) for a in assets)
	MISS = []
	PATHS = []
	#prinxt '\n'.join([a.path_root for a in assets if a.path_root])

	for ass in assets:
		isinstance(ass, m.Asset)
		if projectname=='knutsen' and ass.code.endswith('_props'):
			continue
		if 'EXTW' in ass.code:
			ass

##		#meta = ass.path_meta
##		#if not ass.path_root:
##		assdir = assp.assetdir(projectname, ass.code, db=False)
##		rigfile = assdir.rig.public#.replace(assdir+'/', '').str
##		meta = {
##		    'root_exists': assdir.exists(),
##		    'ref_exists': rigfile.exists()}
##		ass.path_root = assdir
##		ass.path_ref = rigfile.replace(assdir+'/', '')

##			prp = ProjectPaths(project=projectname, assetname=ass.code, step='rig',
##			                   asset_type=ass.type, projectdir=ass.project.path_root)
##			path = prp.get('rig')
##			import qshot.projectpaths.assetpath as assp
##
##		# get template path
##		from qshot.projectpaths.resolve_path import expand_basepath
##		default_root = expand_basepath(ass.project.path_root, ass.path_root)
##		if not ass.path_root and default_root and default_root.exists():
##			ass.path_root = default_root
##			#prinxt 'DEFAULT ROOT', ass.path_root
##			meta['root_exists'] = True
##			path_root = default_root
##		elif ass.path_root:
##			ass.path_root = ass.path_root.replace('\\','/')
##			path_root = expand_basepath(ass.project.path_root, ass.path_root)
##			meta['root_exists'] = Path(path_root).exists()
##		else:
##			ass.path_root
##			path_root = ''

		if ':' not in ass.path_root:
			ass.path_root = ass.project.path_root + '/' + ass.path_root
		if ass.path_root.endswith('/'):
			ass.path_root = ass.path_root[:-1]

		meta = {
		    'root_exists': Path(ass.path_root).exists(),
		    'ref_exists': Path(ass.path_root, ass.path_ref).exists()}

####		default_ref  = ass.ppaths().ref
####		if projectname in ('elias','olsenbanden_2017','kutoppen'):
####			default_ref = 'rig/%s_rig.mb' % ass.code
####			#if 'rig/' not in ass.path_ref:
####			ass.path_ref = default_ref
##
##
##		#if ass.path_root and ass.path_ref:
##		#	ass.path_ref = ass.path_ref.replace('\\','/')
##		#	ass.path_ref = ass.path_ref.replace(ass.path_root+'/', '')
##		#	ass.path_ref = ass.path_ref.replace(ass.path_root, '')
##
##		if not ass.path_ref and default_ref and Path(path_root, default_ref).exists():
##			ass.path_ref = default_ref
##			meta['ref_exists'] = True
##		elif ass.path_ref:
##			meta['ref_exists'] = Path(ass.path_root, ass.path_ref).exists()

		ass._path_meta = str(meta)
		print ass.path_root, ass._path_meta
		ass.commit()


##	for ass in assets:
##		isinstance(ass, m.Asset)
##		if ass.code.endswith('_props'):
##			daddy = ass.code.replace('_props', '')
##			daddy = ass_by_code[daddy]
##			daddy_root = daddy.ppaths().root
##
##			if daddy_root.exists():
##				meta['root_exists'] = True
##
##			ass._path_meta = str(meta)

##	for ass in assets:
##		if ass.path_meta['root_exists'] is False:
##			prinxt 'MISS ROOT', ass.code, ass.path_root
##		if ass.path_meta['ref_exists'] is False:
##			prinxt 'MISS REF ',ass.code, ass.path_ref
	if commit:
		ass.commit()
	qshot.sql.events.NO_EVENTS2 = False
"""

if __name__=='__main__':
	#check_assetpaths('elias')
	solan_puppet_count()