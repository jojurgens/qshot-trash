from __future__ import print_function, absolute_import
__all__ = ['clear_thumbnails', 'refresh_thumbnails2']
import time, os
import subprocess
import warnings
import qshot
from qshot import Path
from qshot.thumbnail import extract_thumbnail
import qshot.config as CONFIG
import qshot.api as api
from qshot import loggers
from qshot.thumbnail import create_thumbnail as cr_thumb
from qshot.thumbnail import create_filmstrip as cr_strip
from qshot.thumbnail import config_thumbnail as thumb_config
LOG = loggers.getLogger(__name__)

def refresh_thumbnails2(entity_type, entities, fit=None, rotate=None,
                        refresh_thumbnail=True, refresh_filmstrip=True,
                        ignore_final_purge_omit=False, thumbnail_callback=None):
	LOG.debug('refresh_thumbnails2')
	import qshot
	tm = time.time()
	RESULT, ERRORS = [], []

	# Update versions when calling from shotlist.
	versions = []
	shots_wo_versions = []

	if entity_type == 'Version':
		versions = entities
	elif entity_type == 'Shot':
		# sooo...
		# Shots CAN have their own thumbnails, though usually they just use the Version thumbnail
		# Do we want to support shot specific thumbnails at all?
		versions = []
		for x in entities:
			if x.get('version_latest'):
				versions.append(x['version_latest'])
			else:
				shots_wo_versions.append(x)
	elif entity_type=='Slate':
		slates = api.resolve('Slate', entities)
		for sl in slates:
			versions = []
			for t in sl.takes:
				versions.extend(t.versions)
			#for v in versions:
			#	v.rotate = t.rotate
			#refresh_thumbnails2('Version', versions)
			#dummryref = [v for v in versions if v.layer.lower()=='dummyref'] # Ugly hack to set thumbnail on slates. Fix this when Kardemomme is done
			#if dummryref:
			#	sl.set_thumbnail(dummryref[0]._thumbnail)
			#else:
			#	beauties = [v for v in versions if v.layer.lower()=='dummyref']
			#	if beauties:
			#		sl.set_thumbnail(beauties[0]._thumbnail)
			#	else:
			#		any_versions = [v for v in versions if v._thumbnail]
			#		if any_versions:
			#			sl.set_thumbnail(any_versions[0]._thumbnail)
		#if slates:
		#	slates[0].commit()
		#return

	elif entity_type=='Take':
		# fuckit twice over
		takes = api.resolve('Take', entities)
		for t in takes:
			versions.extend(t.versions)
		for v in versions:
			v.rotate = t.rotate

	#versions = [v for v in versions \
	#            if v['status'] not in ('purge','purged','omt','fin')]
	if versions:
		args = {'versions': versions,
		        'refresh':  True,
		        'rotate':  rotate,
		        'create_thumbnail': refresh_thumbnail,
		        'create_filmstrip': refresh_filmstrip,
				'thumbnail_callback': thumbnail_callback}
		cr_strip.create(**args)

		if shots_wo_versions:
			# continue with the shots that have no versions
			entities = shots_wo_versions
		else:
			print('refresh_thumbnails2: %s sec' % round(time.time()-tm, 3))
			return

	if entity_type=='TaskWorkPivot':
		entity_type = 'TaskGroupDefault'

	entities = api.resolve(entity_type, entities)

	for i, ent in enumerate(entities):
		thumb_db = ent['thumbnail']
		if thumb_db:
			# entity's thumbnail dict has extra data. This shouldn't be
			# included when resaving thumbnail data, so get rid of it right away
			thumb_db = thumb_db.copy()
			thumb_db.pop('thumbnail', None)
			thumb_db.pop('filmstrip', None)
			if not fit:
				# Presumably we're just refreshing a thumbnail, so reuse the fit
				# that was used previously
				fit = thumb_db.get('thumbnail_fit')
		else:
			# No thumbnail exists - conversion may have failed. Try to figure
			# out what the source is and run create_thumbnail
			if ent['entity_type'] == 'Assetfile':
				source = ent['path_origin'] or ent['path']
				if source:
					from qshot.thumbnail import create_thumbnail as cr
					args = {'entity_type': qshot.constants.GALLERY,
					        'projectname': ent['projectname'],
					        'entity_id':   ent['id'],
					        'source':      source,
					        'fit':         fit,
					        'save_to_database': True}
					RESULT.append(cr_thumb.create(**args))
				continue
		# ---------------------------------------------------------------------

		# source origin is the original file; source_path is Qshot's copy of the
		# original. This is for Assets; not Versions - not sure about other types
		if not thumb_db \
		   or( not thumb_db.get('thumbnail_origin') \
		       and not thumb_db.get('thumbnail_source')):
			# 2015-08-24 This was failing on shots with no versions
			continue
		source_origin = Path(thumb_db['thumbnail_origin'])
		source_path   = Path(thumb_db['thumbnail_source'])

		ext = os.path.splitext(source_path)[1][1:].lower()
		if ext in thumb_config.FILEICONS_HACK:
			x = cr_thumb.apply_file_icon(entity_type, ent, None, ext)
			RESULT.append(x)
			continue

		if ent['entity_type'] == 'Assetfile':
			source = Path(ent['path'])
			if not source.exists():
				source = Path(ent['path_origin'])
				if not source.exists():
					continue
		elif fit:
			source = source_path
		else:
			if '%' in source_origin and 'thumbnail_sourceframe' in thumb_db:
				source_origin = Path(source_origin % (thumb_db['thumbnail_sourceframe'],
			                                          thumb_db['ext']))
			if source_origin.exists():
				source = source_origin
			else:
				if not source_path.exists():
					continue
				source = source_path

		if not fit:
			if 'thumbnail_fit' in thumb_db:
				fit = thumb_db['thumbnail_fit']
			else:
				fit = ('','square')[entity_type in ('Asset','User')]# move to config
				if entity_type=='Project':
					fit = '16:9'

		if ent['entity_type'] == 'Assetfile' and ent.format=='movie':
			# Hack: Preserve existing thumhnail
			thumbnail_data = ent.thumbnail
			if thumbnail_data:
				thumbnail_data.pop('thumbnail',None)
				[thumbnail_data.pop(k)
				 for k in thumbnail_data.keys() if k.startswith('filmstrip')]

			args = {'entity_type': 'Assetfile',
		            'entity':       ent['id'],
		            'path':         source,
		            'fit':          fit,
		            'commit':       False,
		            'create_thumbnail': False,
		            'create_filmstrip': True}
			strip = cr_strip.CreateThumbnailFilmstrip(**args)
			strip
		else:
			# /2.6.6 gfs
			args = {'entity_type':  entity_type,
			        'entity_id':  ent['id'],
			        'source':  source,
			        'fit':  fit,
			        'rotate':  rotate,
			        'thumbnail_data':  thumb_db}
			thumbnail_data = cr_thumb.create(**args)

		RESULT.append(thumbnail_data)# breakpoint 2015-08-14

	return RESULT

def clear_thumbnails(entities, thumbnail=True, filmstrip=True, delete_files=True):
	entity_type = list(set([e['entity_type'] for e in entities]))
	if len(entity_type) != 1:
		raise Exception(str(entity_type))
	ids = [e['id'] for e in entities]

	import qshot.sql.model as m
	import datetime
	from qshot import Path
	table = m.TABLES[entity_type[0]]
	records = table.find(table.id.in_(ids))
	for rec in records:
		thumbnail = extract_thumbnail(rec)
		if not thumbnail:
			continue

		thumbdir = Path(thumbnail['thumbnail_path']).parent
		if thumbdir.exists():
			thumbfiles = thumbdir.parent.files()
			if delete_files and thumbnail:
				[f.remove() for f in thumbfiles if 'thumbnail' in f]
			if delete_files and filmstrip:
				[f.remove() for f in thumbfiles if 'filmstrip' in f]

		if thumbnail and filmstrip:
			rec.set_thumbnail(None)
		else:
			what = (['thumbnail', 'filmstrip']
					if (filmstrip and thumbnail)\
					else (['thumbnail'] if 'thumbnail' else 'filmstrip'))
			for k in thumbnail.keys():
				for thing in what:
					if k.startswith(thing):
						del(thumbnail[k])
			rec.set_thumbnail(thumbnail)
	table.commit()