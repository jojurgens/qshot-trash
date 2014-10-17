from qshot import Path
import qshot.sql.model as m

OLD_DIR = 'S:/pipeline/qshot_storage'
NEW_THUMBNAILS = 'S:/pipeline/qshot_storage2/thumbnails/%s/%s'
NEW_THUMBNAIL_SOURCE = 'S:/pipeline/qshot_storage2/thumbnail_source/%s/%s'
MOVE = False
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
	target_dir_thumbnails = NEW_THUMBNAILS % (entity.projectname, entity.entity_type)
	target_dir_sourcefiles = NEW_THUMBNAIL_SOURCE % (entity.projectname, entity.entity_type)

	thumb = entity.thumbnail
	del(thumb['thumbnail'], thumb['filmstrip'])

# THUMBNAIL
	moved = False
	thumb_source = Path(thumb['thumbnail_path'])
	if OLD_DIR in thumb_source:
		thumb_dest = Path(target_dir_thumbnails, entity.id, thumb_source.name)
		if '%' in thumb_source:
			for size in thumb['thumbnail_sizes']:
				if isinstance(size, (list, tuple)):
					size = size[0]
				result = _do_move(thumb_source%size, thumb_dest%size)
				if result:
					moved = True
		else:
			moved = _do_move(thumb_source%size, thumb_dest%size)

		if moved:
			#thumb['old_thumbnail_path'] = str(thumb['thumbnail_path']).replace('//','/')
			thumb['thumbnail_path']	    = str(thumb_dest).replace('//','/')
			thumb['moved'] = True

# FILMSTRIP
	if 'filmstrip_path' in thumb:
		moved = False
		strip_source = Path(thumb['filmstrip_path'])
		if OLD_DIR in strip_source:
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
				moved = _do_move(strip_source%size, strip_dest%size)

			if moved:
				#thumb['old_filmstrip_path'] = thumb['filmstrip_path']
				thumb['filmstrip_path']	    = strip_dest.str.replace('//','/')
				thumb['moved'] = True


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

	if commit:
		entity.commit()
	return True



def _do_move(source, dest):
	try:
		if MOVE:
			Path(source).rename(dest)
			return dest
		else:
			CHECK_EXISTS = False
			ddest = Path(source).copy(dest, skip_existing=True)
			return dest
	except Exception as err:
		if '_720' not in str(err):
			ERRORS.append([source, dest, repr(err)])
			print source, '\n', dest, '\n', repr(err)
		return False


def move_thumbnails(entity_type, projectname=''):
	table = m.TABLES[entity_type]
	if projectname:
		entities = table.find(table.projectname==projectname)
	else:
		entities = table.find(table._thumbnail!=None)

	for i, e in enumerate(entities):
		moved = move_thumbnail(e)
		try:
			if moved:
				print 'Move %i/%i: %s' % (i+1, len(entities), e.__repr__())
			else:
				print 'Skip %i/%i: %s' % (i+1, len(entities), e.__repr__())
		except:
			print 'UNICODE ERROR', e.id

	table.commit()

if __name__=='__main__':
	move_thumbnails('Version', 'knerten_01')
	move_thumbnails('Version', 'knerten_02')
	move_thumbnails('Version', 'knerten_03')
	move_thumbnails('Version', 'solan2_animatic2')
	move_thumbnails('Version', 'solan2_animatic3')
	move_thumbnails('Version', 'solan2_animatic35')
	move_thumbnails('Version', 'solan')
	move_thumbnails('Version', 'pelle2')