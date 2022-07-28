from __future__ import print_function
from __future__ import division
import os,sys

import qshot
import qshot.thumbnail_party as thumbnail
from qshot import Path
from qshot.lib.helpers import str_safe
import qshot.sql.model as m
from qshot.qsix import basestring

OLD_DIR = qshot.STORAGE_OLD
NEW_THUMBNAILS = qshot.STORAGE + '/thumbnails/%s/%s'
NEW_THUMBNAIL_SOURCE = qshot.STORAGE + '/thumbnail_source/%s/%s'
MOVE = False
ERRORS = []


def __move_thumbnail(entity, commit=False):
	if not entity._thumbnail:
		return
	if entity._thumbnail == '{}':
		entity._thumbnail = None
		return

	##target_dir_thumbnails = NEW_THUMBNAILS % (entity.projectname, entity.entity_type) # eg qshot.STORAGE + '/thumbnails/solan2/Version'
	##target_dir_sourcefiles = NEW_THUMBNAIL_SOURCE % (entity.projectname, entity.entity_type)

	thumbpaths = thumbnail.thumbnail_path_2015(entity.entity_type, entity.projectname,
	                                       123456789, 'HAXCK', 'HAXCK')
	target_dir_thumbnails  = thumbpaths['path'].split('/123456789')[0]
##	target_dir_sourcefiles = thumbpaths['cache'].split('/123456789')[0]
##	print '%s\n%s' %
	thumb = entity.thumbnail
	del(thumb['thumbnail'], thumb['filmstrip'])

	#---------------------------------------------------------------------------
	# FIX ORIGIN/SOURCE PATH
	if entity.entity_type not in ('Sequence', 'Version'):
		__fix_origin_source_paths(entity, thumb)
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
				thumbpaths2 = thumbnail.thumbnail_path_2015(entity.entity_type, entity.projectname,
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
						print(entity, end=' ')
						moved = _do_move_file(thumb_source, thumb_dest)
						if moved:
							print()

					if moved and not DRY_RUN:
						#thumb['old_thumbnail_path'] = str(thumb['thumbnail_path']).replace('//','/')
						thumb['thumbnail_path']	    = str(thumb_dest).replace('//','/')

	#---------------------------------------------------------------------------
	# MOVE THUMBNAIL SOURCE deleted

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
					thumbpaths2 = thumbnail.thumbnail_path_2015(entity.entity_type, entity.projectname,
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



def __fix_origin_source_paths(entity, thumb):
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
				print('\ncopy origin source\n', '   ', Path(thumb['thumbnail_origin']).name,'\n',\
				      '   ', Path(thumb['thumbnail_source']).name)
				entity._thumbnail = str(thumb)

		else:
			print('\nnomatch origin source\n', '   ', thumbnail_origin.name,'/',thumbnail_origin_name,'\n',\
			      '   ', Path(thumb['thumbnail_source']).name)
			#if thumbnail_source.exists():
			#	thumb['thumbnail_origin'] = thumb['thumbnail_source']
			#	entity._thumbnail = str(thumb)
            #


import qshot.thumbnail as thumbnail
from qshot.core.support import get_entity_thumbnail, get_entity_filmstrip, extract_thumbnail
def move_thumbnails(entity_type, projectname='', move_cache=False):
	table = m.TABLES[entity_type]
	#if projectname: # find entities where thumbnail dict string does not contain qshot_staorage2
	if 1:
		query = table.query(precommit=False).filter(table.retired==0)
		if projectname:
			query = query.filter(table.projectname==projectname,
			                     table.retired==0)
		if projectname=='elias':
			query = query.filter(table._thumbnail.notlike('%qshot_storage2/animando%'))
		else:
			if entity_type not in ('Project', 'User', 'Candidate'):
				query = query.filter(table.projectname.notlike('kongsberg%'))
			query = query.filter(m.or_(table._thumbnail.like('%qshot_storage/%'),
			                           table._thumbnail.like('%qshot_storage2/thumbnails/Assetfile%')))
		query = query.filter(table._thumbnail != '', table._thumbnail != None)
		entities = query.all()
	print('Found %i %s records with wrong path' % (len(entities), entity_type))
	if not entities:
		return
	for e in entities:
		source = extract_thumbnail(e)
		full_thumb_path = get_entity_thumbnail(e, transparent_if_missing=False, return_qpath=True)
		full_strip_path = get_entity_filmstrip(e, return_qpath=True)

		target =  thumbnail.thumbnail_path_2015(e['entity_type'],
		                                        e.get('projectname', '_NO_PROJECT'),
		                                        e['id'],
		                                        "source['thumbnail_source']")


		#source_thumb = source.get('filmstrip_path') or ''
		#source_strip = source.get('thumbnail_path') or ''
		if 'qshot_storage/' in full_thumb_path:
			print('\n',e)
			print(' source:', full_thumb_path)
			print(' target:', target['path'])

		# just get rid of missing source files
		if move_cache:
			moved_cache = move_cache(e, source)
			if moved_cache and not DRY_RUN:
				e._thumbnail = moved_cache

		#if ((full_thumb_path=='' or 'qshot_storage2' in full_thumb_path)
		#    or (full_strip_path=='' or 'qshot_storage2' in full_strip_path))
        #
		#if full_thumb_path.exists():
        #
		#if entity_type=='Shot':
		#	e._thumbnail = '' # fuckit
		#thumb_path = thumb['thumbnail_path']
        #
		#thumb
		## avoid circular
		#thumbpaths = thumbnail.thumbnail_path_2015(entity_type, projectname, entity_id, source)
		#target = thumbpaths['path'] % sizes['target_width']
	if not DRY_RUN:
		e.commit()

def move_cache(entity, source):
	if 'qshot_storage/' in (source.get('thumbnail_source', '') or ''):
		target =  thumbnail.thumbnail_path_2015(entity['entity_type'],
		                                        entity.get('projectname', '_NO_PROJECT'),
		                                        entity['id'],
		                                        source['thumbnail_source'])
		thumbdata = entity.thumbnail
		if Path(target['cache']).exists():
			print('thumbnail_source - target exists',target['cache'])
			if not DRY_RUN:
				thumbdata['thumbnail_source'] = target['cache']
		elif Path(source['thumbnail_source']).exists():
			if not target['cache']:
				target['cache']
			print('thumbnail_source - need copy    ', source['thumbnail_source'])
			print('                             -->', target['cache'])
			if not DRY_RUN:
				_do_move_file(source['thumbnail_source'], target['cache'])
				thumbdata['thumbnail_source'] = target['cache']
		else:
			print('thumbnail_source - MISSING      ', source['thumbnail_source'])
			if not DRY_RUN:
				thumbdata['thumbnail_source'] = None
		if not DRY_RUN:
			return thumbdata
	return False


def _do_move_file(source, dest): # print source,'\n',dest
	if not Path(source).exists():
		#print 'Source file does not exist',source
		return False
	if DRY_RUN:
		print(source,' > ',dest)
	else:
		try:
			if MOVE:
				Path(source).rename(dest)
				return dest
			else:
				##if Path(dest).exists():
				##	Path(dest).remove()
				ddest = Path(source).copy(dest, overwrite=True)
				##print '    %s  >  %s' % (source, dest)
				return dest
		except Exception as err:
			if '_720' not in str(err):
				ERRORS.append([source, dest, repr(err)])
				print(source, '\n', dest, '\n', repr(err))
			return None



DRY_RUN = True
if __name__=='__main__':
	for etype in sorted(m._HAS_THUMBNAIL.keys()):
		if etype in ('Task','Note','Movie','Shot','Take'):
			continue
		print(etype)
		move_thumbnails(etype)