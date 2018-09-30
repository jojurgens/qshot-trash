import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
import qshot._shameful_hacks as shame
from qshot import Path
from qshot.lib.helpers import str_safe
import qshot.sql.model as m

OLD_DIR = 'S:/pipeline/qshot_storage'
NEW_THUMBNAILS = 'S:/pipeline/qshot_storage2/thumbnails/%s/%s'
NEW_THUMBNAIL_SOURCE = 'S:/pipeline/qshot_storage2/thumbnail_source/%s/%s'
MOVE = False
ERRORS = []

# WHAT:
{'moved': True,
 'movie': {'height': 585,
           'path': u'S:/pipeline/qshot_storage/misc/turnarounds/castle_lab_proxy_model.mov',
           'width': 1040},
 'thumbnail_date': '2014-01-21 15:17:45',
 'thumbnail_fit': u'height',
 'thumbnail_path': 'S:/pipeline/qshot_storage2/thumbnails/knutsen/Asset/4267/thumbnail_320.png',
 'thumbnail_sizes': [(320, 320)],
 'thumbnail_source_date': '2013-12-03 14:51:54',
 'thumbnail_source_dimensions': (4000, 2548),
 'thumbnail_source_filesize': 827.09,
 'thumbnail_source_origin': 'N:/knutsen/asset/set/castle_int/design/castle_int_labCorner.jpg',
 'thumbnail_source_path': 'N:/knutsen/asset/set/castle_int/design/castle_int_labCorner.jpg'}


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
		return _do_move_file(dest, source)
		ass.path = dest.str
		move_thumbnail(ass)
		Assetfile.commit()


def move_thumbnail(entity, commit=False):
	if not entity._thumbnail:
		return
	if entity._thumbnail == '{}':
		entity._thumbnail = None
		return

	##target_dir_thumbnails = NEW_THUMBNAILS % (entity.projectname, entity.entity_type) # eg 'S:/pipeline/qshot_storage2/thumbnails/solan2/Version'
	##target_dir_sourcefiles = NEW_THUMBNAIL_SOURCE % (entity.projectname, entity.entity_type)

	thumbpaths = shame.thumbnail_path_2015(entity.entity_type, entity.projectname,
	                                       123456789, 'HAXCK', 'HAXCK')
	target_dir_thumbnails  = thumbpaths['path'].split('/123456789')[0]
##	target_dir_sourcefiles = thumbpaths['cache'].split('/123456789')[0]
##	print '%s\n%s' %
	thumb = entity.thumbnail
	del(thumb['thumbnail'], thumb['filmstrip'])

	#---------------------------------------------------------------------------
	# FIX ORIGIN/SOURCE PATH
	if entity.entity_type not in ('Sequence', 'Version'):
		_fix_origin_source_paths(entity, thumb)
	#---------------------------------------------------------------------------

	# THUMBNAIL
	moved = False
	# old thumbnail path - eg /qshot_storage/thumbnails/Version/22298//q002.0_s007.0_thumbnail_%i.jpg
	thumb_source = Path(thumb['thumbnail_path']).replace('//','/')
	if not thumb_source:
		return

	# MOVE THUMBNAILS
	if 0:
		if 'qshot_storage2' not in thumb_source \
		   or ('elias' in entity.projectname and 'animando' not in thumb_source) \
		   or 'thumbnails/Asset' in thumb_source \
		   or 'thumbnails/Assetfile' in thumb_source:
			if not(entity.entity_type=='Sequence'\
				   and 'thumbnails/Version' in thumb_source):
				# new thumbnail path - eg /qshot_storage2/thumbnails/solan2/Version/22298/q002.0_s007.0_thumbnail_%i.jpg
				thumb_dest = Path(target_dir_thumbnails, entity.id, thumb_source.name)
				thumbpaths2 = shame.thumbnail_path_2015(entity.entity_type, entity.projectname,
					                                    entity.id, thumb_source, thumb_source.name)
				thumb_dest2 = thumbpaths2['path'].parent / thumb_source.name
				assert thumbpaths2['path'].parent == thumbpaths2['path'].parent
				assert thumb_dest == thumb_dest2

				if thumb_source != thumb_dest:
					# MOVE THUMBNAIL
					if '%' in thumb_source:
						for size in thumb['thumbnail_sizes']:
							if isinstance(size, (list, tuple)):
								size = size[0]
							result = _do_move_file(thumb_source%size, thumb_dest%size)
							if result:
								moved = True
					else:
						print entity,
						moved = _do_move_file(thumb_source, thumb_dest)
						if moved:
							print

					if moved and not DRY_RUN:
						#thumb['old_thumbnail_path'] = str(thumb['thumbnail_path']).replace('//','/')
						thumb['thumbnail_path']	    = str(thumb_dest).replace('//','/')

	#---------------------------------------------------------------------------
	# MOVE THUMBNAIL SOURCE

	if 'thumbnail_source' in thumb \
	   and entity.entity_type != 'Version' \
	   and 'qshot_storage2' not in thumb['thumbnail_source'] \
	   or ('thumbnail_source' in thumb
	       and entity.projectname=='elias'
	       and 'animando' not in thumb_source):
		thumbpaths2 = shame.thumbnail_path_2015(entity.entity_type, entity.projectname,
		                                        entity.id, thumb['thumbnail_source'],
		                                        "thumb_source.name")
		assert Path(thumbpaths2['cache']).name == thumbpaths2['cache'].name

		if thumb['thumbnail_source'] != thumbpaths2['cache']: # print thumb['thumbnail_source'],'\n',thumbpaths2['cache']
			if thumbpaths2['cache'].exists():
				if Path(thumb['thumbnail_source']).name == thumbpaths2['cache'].name:
					# guess it has already been moved
					print 'pisspunk', thumb['thumbnail_source'], '  ---  ', thumbpaths2['cache']
					thumb['thumbnail_source'] = thumbpaths2['cache'].str
					thumb.pop('thumbnail_source_missing', None)
					entity._thumbnail = str(thumb)
				else:
					return
			else:
				moved = _do_move_file(thumb['thumbnail_source'], thumbpaths2['cache'])
				if moved is False and not DRY_RUN:
					thumb['thumbnail_source_missing'] = True
				elif moved and not DRY_RUN:
					thumb['thumbnail_source'] = thumbpaths2['cache'].str
					#print thumb_source,' >\n',thumb['thumbnail_source'],'\n',thumbpaths2['cache'],'\n'
					thumb.pop('thumbnail_source_missing', None)
					entity._thumbnail = str(thumb)
	#---------------------------------------------------------------------------

	# MOVE FILMSTRIP
	if 0:
		if 'filmstrip_path' in thumb:
			if entity.entity_type=='Sequence':
				pass
		if 'thumbnails/Version' in thumb_source \
		   or (entity.projectname=='elias'
		       and 'animando' not in thumb_source):
				moved = False
				# old filmstrip path - eg /qshot_storage/thumbnails/Version/22298//q002.0_s007.0_filmstrip_%i.jpg
				strip_source = Path(thumb['filmstrip_path']).replace('//','/')

				if strip_source and 'qshot_storage2' not in strip_source\
				   or ('elias' in entity.projectname and 'animando' not in thumb_source):
					# new filmstrip path - eg /thumbnails/Version/22298/q002.0_s007.0_filmstrip_%i.jpg
					strip_dest = Path(target_dir_thumbnails, entity.id, strip_source.name)
					thumbpaths2 = shame.thumbnail_path_2015(entity.entity_type, entity.projectname,
								                            entity.id, thumb_source, thumb_source.name)
					strip_dest2 = thumbpaths2['path'].parent / strip_source.name
					assert strip_dest == strip_dest2 # print strip_dest+'\n'+strip_dest2
					if '%' in strip_source:
						sizes = []
						if isinstance(thumb['filmstrip_sizes'], basestring):
							sizes = [int(thumb['filmstrip_sizes'])]
						elif thumb['filmstrip_sizes']:
							sizes = thumb['filmstrip_sizes']
						for size in sizes:
							result = _do_move_file(strip_source%size, strip_dest%size)
							if result:
								moved = True
					else:
						moved = _do_move_file(strip_source, strip_dest)

					if moved and not DRY_RUN:
						#thumb['old_filmstrip_path'] = thumb['filmstrip_path']
						thumb['filmstrip_path']	    = strip_dest.str.replace('//','/')
						thumb['filmtrip_moved'] = True

	entity._thumbnail = str(thumb)
	if commit and not DRY_RUN:
		entity.commit()
	return moved

##	# copy source; not on versions, tasks, shots
##	if 'thumbnail_source' in thumb:
##		source_path = Path(thumb['thumbnail_source'])
##		if OLD_DIR in source_path:
##			source_new = source_path.replace(OLD_DIR, target_dir_source)
##
##			moved = _do_move_file(source_path, source_new)
##			if moved:
##				thumb['old_thumbnail_source'] = thumb['thumbnail_source']
##				thumb['thumbnail_source']	= source_new.str.replace('//','/')

##	print thumb['thumbnail_path']
##	if 'filmstrip_path' in thumb:
##		print thumb['filmstrip_path']
##	print thumb['thumbnail_source']

def _fix_origin_source_paths(entity, thumb):
	if 'thumbnail_origin' not in thumb:
		return
	if '/qshot_storage/' in thumb['thumbnail_origin']\
	   and '/qshot_storage2/' in thumb['thumbnail_source']:
		thumbnail_origin = Path(thumb['thumbnail_origin'])
		thumbnail_origin_name = str_safe(thumbnail_origin.name)
		thumbnail_source = Path(thumb['thumbnail_source'])
		if thumbnail_origin_name == thumbnail_source.name:
			if thumbnail_source.exists():
				thumb['thumbnail_origin'] = thumb['thumbnail_source']
				print '\ncopy origin source\n', '   ', Path(thumb['thumbnail_origin']).name,'\n',\
				      '   ', Path(thumb['thumbnail_source']).name
				entity._thumbnail = str(thumb)

		else:
			print '\nnomatch origin source\n', '   ', thumbnail_origin.name,'/',thumbnail_origin_name,'\n',\
			      '   ', Path(thumb['thumbnail_source']).name
			#if thumbnail_source.exists():
			#	thumb['thumbnail_origin'] = thumb['thumbnail_source']
			#	entity._thumbnail = str(thumb)
            #


def _do_move_file(source, dest): # print source,'\n',dest
	if not Path(source).exists():
		#print 'Source file does not exist',source
		return False
	if DRY_RUN:
		print source,' > ',dest
	else:
		try:
			if MOVE:
				Path(source).rename(dest)
				return dest
			else:
				#if Path(dest).exists():
				#	Path(dest).remove()
				ddest = Path(source).copy(dest, overwrite=True)
				print '    %s  >  %s' % (source, dest)
				return dest
		except Exception as err:
			if '_720' not in str(err):
				ERRORS.append([source, dest, repr(err)])
				print source, '\n', dest, '\n', repr(err)
			return None


def move_thumbnails(entity_type, projectname=''):
	table = m.TABLES[entity_type]
	#if projectname: # find entities where thumbnail dict string does not contain qshot_staorage2
	if 1:
		query = table.query(precommit=qshot._NOCOMMIT).filter(table.retired==0)
		if projectname:
			query = query.filter(table.projectname==projectname,
			                     table.retired==0)
		if projectname=='elias':
			query = query.filter(table._thumbnail.notlike('%qshot_storage2/animando%'))
		else:
			if entity_type not in ('Project', 'User'):
				query = query.filter(table.projectname.notlike('kongsberg%'))
			query = query.filter(m.or_(table._thumbnail.like('%qshot_storage/%'),
			                           table._thumbnail.like('%qshot_storage2/thumbnails/Assetfile%')))
		query = query.filter(table._thumbnail != '', table._thumbnail != None)
		entities = query.all()

	#m.sqh.print_query(query)
	print 'DO %i %ss' % (len(entities), entity_type)
	if entities:
		for i, e in enumerate(entities):
			moved = move_thumbnail(e)
			if not DRY_RUN:
				try:
					if moved:
						print 'Moved %i/%i: %s' % (i+1, len(entities), e.__repr__())
		##			else:
		##				print 'Skip %i/%i: %s' % (i+1, len(entities), e.__repr__())
				except:
					print 'UNICODE ERROR', e.id
				if not DRY_RUN and i in (500,1000,1500,2000,2500,3000,3500):
					table.commit()

		if not DRY_RUN:
			table.commit()

DRY_RUN = False
if __name__=='__main__':
	# Do not have projectname: 'Project','User',
	move_thumbnails(qshot.constants.GALLERY)
	for etype in ('Asset', qshot.constants.GALLERY, 'Sequence', 'Version'):
		move_thumbnails(etype, 'pelle2')
	#for etype in ('PublishEvent', 'ProjectFile'):
		#move_thumbnails(etype, '')
##	for pname in ['odd', 'elias','hakkebakke','solan3']:
##		for etype in ('Asset', qshot.constants.GALLERY, 'Sequence', 'Version'):
##			print '-'*150
##			print etype, pname
##			move_thumbnails(etype, pname)
##	move_thumbnails('User')#, 'big_buck_bunny')
####	for pname in ['elias', 'odd', 'hakkebakke']:#,'knutsen','solan2']:
##	for pname in ['odd']:
##		#for pname in ['elias']:
##		for etype in ('Version',):#,'Version','Sequence'):#,'Assetfile'):
##			print '-'*150
##			print etype, pname
##			move_thumbnails(etype, pname)
