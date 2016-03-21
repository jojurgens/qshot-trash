import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot import Path
import qshot.sql.model as m

OLD_DIR = 'S:/pipeline/qshot_storage'
NEW_THUMBNAILS = 'S:/pipeline/qshot_storage2/thumbnails/%s/%s'
NEW_THUMBNAIL_SOURCE = 'S:/pipeline/qshot_storage2/thumbnail_source/%s/%s'
MOVE = False
DRY_RUN = False
ERRORS = []

def kongsberg_security_thumbnail_hack_banana():
	##assets = Asset.find(Asset.projectname=='kongsberg_uae',
	##                    joinedload=['files'])
	THUMBS = []
	ASSFILES = []
	for ass in assets:
		move_thumbnail(ass)
	Asset.commit()

	assfiles = Assetfile.find(Assetfile.projectname=='kongsberg_uae')

	for ass in assfiles:
		if OLD_DIR not in ass.path:
			continue
		source = Path(ass.path)
		dest = source.replace(OLD_DIR,
		                      NEW_DIR)
		return _do_move(dest, source)
		ass.path = dest.str
		move_thumbnail(ass)
		Assetfile.commit()


def move_thumbnail(entity, commit=False):
	if not entity._thumbnail:
		return
	if entity._thumbnail == '{}':
		entity._thumbnail = None
		return
	target_dir_thumbnails = NEW_THUMBNAILS % (entity.projectname, entity.entity_type) # eg 'S:/pipeline/qshot_storage2/thumbnails/solan2/Version'
	target_dir_sourcefiles = NEW_THUMBNAIL_SOURCE % (entity.projectname, entity.entity_type)
	#print '%s\n%s' %
	thumb = entity.thumbnail
	del(thumb['thumbnail'], thumb['filmstrip'])

# THUMBNAIL
	moved = False
	# old thumbnail path - eg /qshot_storage/thumbnails/Version/22298//q002.0_s007.0_thumbnail_%i.jpg
	thumb_source = Path(thumb['thumbnail_path']).replace('//','/')
	if not thumb_source:
		return

	if 'qshot_storage2' not in thumb_source \
	   or 'thumbnails/Asset' in thumb_source \
	   or 'thumbnails/Assetfile' in thumb_source:
		# new thumbnail path - eg /qshot_storage2/thumbnails/solan2/Version/22298/q002.0_s007.0_thumbnail_%i.jpg
		thumb_dest = Path(target_dir_thumbnails, entity.id, thumb_source.name)
		if '%' in thumb_source:
			for size in thumb['thumbnail_sizes']:
				if isinstance(size, (list, tuple)):
					size = size[0]
				result = _do_move(thumb_source%size, thumb_dest%size)
				if result:
					moved = True
		else:
			print entity,
			moved = _do_move(thumb_source, thumb_dest)
			if moved:
				print

		if moved and not DRY_RUN:
			#thumb['old_thumbnail_path'] = str(thumb['thumbnail_path']).replace('//','/')
			thumb['thumbnail_path']	    = str(thumb_dest).replace('//','/')
	else:
		thumb_source

# FILMSTRIP
	if 'filmstrip_path' in thumb:
		moved = False
		# old filmstrip path - eg /qshot_storage/thumbnails/Version/22298//q002.0_s007.0_filmstrip_%i.jpg
		strip_source = Path(thumb['filmstrip_path']).replace('//','/')

		if strip_source and 'qshot_storage2' not in strip_source:
			# new filmstrip path - eg /qshot_storage/thumbnails/Version/22298/q002.0_s007.0_filmstrip_%i.jpg
			strip_dest = Path(target_dir_thumbnails, entity.id, strip_source.name)

			if '%' in strip_source:
				sizes = []
				if isinstance(thumb['filmstrip_sizes'], basestring):
					sizes = [int(thumb['filmstrip_sizes'])]
				elif thumb['filmstrip_sizes']:
					sizes = thumb['filmstrip_sizes']
				for size in sizes:
					result = _do_move(strip_source%size, strip_dest%size)
					if result:
						moved = True
			else:
				moved = _do_move(strip_source, strip_dest)

			if moved and not DRY_RUN:
				#thumb['old_filmstrip_path'] = thumb['filmstrip_path']
				thumb['filmstrip_path']	    = strip_dest.str.replace('//','/')
				thumb['filmtrip_moved'] = True


##	# copy source; not on versions, tasks, shots
##	if 'thumbnail_source' in thumb:
##		source_path = Path(thumb['thumbnail_source'])
##		if OLD_DIR in source_path:
##			source_new = source_path.replace(OLD_DIR, target_dir_source)
##
##			moved = _do_move(source_path, source_new)
##			if moved:
##				thumb['old_thumbnail_source'] = thumb['thumbnail_source']
##				thumb['thumbnail_source']	= source_new.str.replace('//','/')

	entity._thumbnail = str(thumb)

	if commit and not DRY_RUN:
		entity.commit()
	return moved



def _do_move(source, dest):
	if not Path(source).exists():
		#print 'Source file does not exist',source
		return
	if DRY_RUN:
		print source,' > ',dest
	else:
		##raise Exception('akkar_bob')
		try:
			if MOVE:
				Path(source).rename(dest)
				return dest
			else:
				#if Path(dest).exists():
				#	Path(dest).remove()
				ddest = Path(source).copy(dest, overwrite=True)
				return dest
		except Exception as err:
			if '_720' not in str(err):
				ERRORS.append([source, dest, repr(err)])
				print source, '\n', dest, '\n', repr(err)
			return False


def move_thumbnails(entity_type, projectname=''):
	table = m.TABLES[entity_type]
	if projectname: # find entities where thumbnail dict string does not contain qshot_staorage2
		entities = table.query()#_include_retired()
		entities = entities.filter(table.projectname==projectname,
		                           m.or_(table._thumbnail.like('%qshot_storage/%'),
		                                 table._thumbnail.like('%qshot_storage2/thumbnails/Assetfile%')))
		entities = entities.all()
	else:
		entities = table.find(table._thumbnail!=None)

	for i, e in enumerate(entities):
		moved = move_thumbnail(e)
		if not DRY_RUN:
			try:
				if moved:
					print 'Move %i/%i: %s' % (i+1, len(entities), e.__repr__())
	##			else:
	##				print 'Skip %i/%i: %s' % (i+1, len(entities), e.__repr__())
			except:
				print 'UNICODE ERROR', e.id
			if i in (500,1000,1500,2000,2500,3000,3500):
				table.commit()

	if not DRY_RUN:
		table.commit()

if __name__=='__main__':
	for pname in ['elias', 'odd', 'hakkebakke']:
		for etype in ('Asset','Version','Sequence','Assetfile'):
			print '-'*150
			print etype, pname
			move_thumbnails(etype, pname)
