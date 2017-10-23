from maintenance import *

@timing
def solan_puppet_count():
	print 'solan_puppet_count'
	all_shots = api.execute('SELECT id,sm_puppet_count'
	                        ' FROM Shot WHERE project_id=1000 AND retired=0'
	                        ' AND sm_puppet_count!=0 AND sm_puppet_count IS NOT NULL')
	#all_shots = [x['id'] for x in all_shots]
	puppet_count = api.execute(
	    """SELECT Shot.id AS shot_id, COUNT(Asset_1.id) AS puppet_count, Shot.sm_puppet_count
	       FROM Shot
	       LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
	                        JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id) ON Shot.id = x_Shot_Asset_1.Shot_id
	       WHERE Shot.project_id = 1000
	         AND Shot.retired = 0
	         AND Asset_1.retired = 0
	         AND Asset_1.type = 'char'
	       GROUP BY Shot.id""")
	all_shots_w_puppets = [x['shot_id'] for x in puppet_count]

	changes = {}
	for i, pupp in enumerate(puppet_count):
		if pupp['puppet_count'] != pupp['sm_puppet_count']:
			print ('Puppet Count %i of %i: Shot %i > %i'%((i+1), len(puppet_count),
				                             pupp['shot_id'],pupp['puppet_count']))
			changes[pupp['shot_id']] = \
				('UPDATE Shot SET sm_puppet_count={puppet_count} '
				 'WHERE id={shot_id}').format(**pupp)

	no_pupp_for_you = []
	for shot in all_shots:
		if shot['id'] not in all_shots_w_puppets:
			print 'no puppet', shot['id'], shot['sm_puppet_count']
			no_pupp_for_you.append('UPDATE Shot SET sm_puppet_count=0 '
						           'WHERE id=%i' % shot['id'])

	#connection = api.db.connect()
	for c in changes.values():
		api.execute(c)#, connection=connection, commit=False)
	for c in no_pupp_for_you:
		api.execute(c)#, connection=connection, commit=False)
	#connection.commit()
	print 'done puppy'

if __name__=='__main__':
	solan_puppet_count()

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




def stupid_path_function(asset):
	"""
	This RIDICULOUS method existed on model.Asset. Removed it from there, and
	don't think it's used anywhere else. We'll keep it here for a while until
	we've figured out something better"""
	from qshot import Path
	class AssetPath(object):
		def __init__(self, asset):
			##if asset.project.code!='WHAT HACK IS THIS, MAN':
			if asset.path_root:
				self.root = Path(asset.path_root)
			else:
				if asset['type']:
					self.root = Path('%s/asset/%s/%s' \
				                     % (asset.project.path_root, asset['type'].lower(), asset['code']))
				else:
					self.root = ''
			if asset.path_ref:
				self.ref = Path(asset.path_ref)
			else:
				self.ref = Path(asset.code+'.mb')
			##else:
			##	if asset.path_root:
			##		self.root = Path(asset.path_root)
			##	if asset.path_root:
			##		self.ref = Path(asset.path_ref)

			if asset._path_meta:
				self._meta = eval(asset._path_meta)
			else:
				self._meta = {'root_exists': None,
			                  #'root_is_default': None,
			                  'ref_exists': None,
			                  #'ref_is_default': None
			                  }
			self.path_root_exists = self._meta.get('root_exists')
			self.path_ref_exists = self._meta.get('ref_exists')

			if self.root=='-1':
				self.root = None
			if self.ref=='-1':
				self.ref = None
	try:
		return AssetPath(asset)
	except:
		return ''


def check_assetpaths(projectname, asset_ids=None, commit=True, events=True):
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

		default_ref  = stupid_path_function(ass).ref
		if projectname in ('elias', 'olsenbanden_2017', 'kutoppen'):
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

if __name__=='__main__':
	check_assetpaths('elias')
	solan_puppet_count()
