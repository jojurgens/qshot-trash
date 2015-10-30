import time
import subprocess
import warnings
import qshot
from qshot import Path
import qshot.config as CONFIG
import qshot.api._base as api
if CONFIG.THUMBNAILS_REFACTOR_2_5:
	import qshot.gui.thumbnail.thumbnail3 as thumbnail3
else:
	import qshot.gui.thumbnail.filmstrip as filmstrip
	
import qshot.gui.thumbnail.thumbnail as thumbnail
import qshot.api.thumbnail as api_thumbnail

FILMSTRIP_REFACTOR = False


def refresh_thumbnails2(entity_type, entities, fit=None, rotate=None,
                        refresh_thumbnail=True, refresh_filmstrip=True):
	# get entities from database
	tm = time.time()
	RESULT = []
	# Update versions when calling from shotlist.
	versions = None
	#if entity_type in ('Shot','Version'):
	#	qshot.log(3, 'Shot is probably using Version thumbnail')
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

	if versions:
		# haha, incompetent shithack - dont know why
		versions = api.resolve('Version', versions)
		for v in versions:
			if CONFIG.THUMBNAILS_REFACTOR_2_5:
				thumbnail3.MakeThumbnail(v,
				                         refresh = True,
				                         rotate = rotate,
				                         create_thumbnail=refresh_thumbnail,
				                         create_filmstrip=refresh_filmstrip)
			else:
				filmstrip.Version__create_thumbnail_and_filmstrip(v,
					                                              refresh = True,
					                                              rotate = rotate,
					                                              create_thumbnail=refresh_thumbnail,
					                                              create_filmstrip=refresh_filmstrip)

		if shots_wo_versions:
			# continue with the shots that have no versions
			entities = shots_wo_versions
		else:
			print 'refresh_thumbnails2: %s sec' % round(time.time()-tm, 3)
			return
	entities = api.resolve(entity_type, entities)

	for i, ent in enumerate(entities):
##		target = ent['path_thumbnail']
##		if not target:
##			target = thumbnail_path(ent['entity_type'], ent['id'], [300])
##		if not ent['_thumbnail']\
##		   or not Path(ent['path_thumb_db']).exists():
##			continue
		try:
			print "Doing %i of %i: %s" % (i+1, len(entities), ent)
		except:
			pass

		thumb_db = ent['thumbnail']
		if ent['entity_type'] == 'Assetfile':
			source = Path(ent['path'])
			if not source.exists():
				source = Path(ent['path_origin'])
			api_thumbnail.create(entity_type = 'Assetfile', 
			                     projectname = ent['projectname'],
			                     entity_id = ent['id'],
			                     source = source,
			                     fit = fit,
			                     save_to_database = True)

			if FILMSTRIP_REFACTOR:
				filmstrip.Version__create_thumbnail_and_filmstrip(ent,
				                                                  refresh = True,
				                                                  rotate = rotate,
				                                                  create_thumbnail = refresh_thumbnail,
				                                                  create_filmstrip = refresh_filmstrip,
				                                                  entity_type = 'Assetfile')
			#from qshot.sql.model import Assetfile
			#record = Assetfile.find(Assetfile.id==ent['id'])

		# source origin is the original file; source_path is Qshot's copy of the
		# original. This is for Assets; not Versions - not sure about other types
		if not thumb_db \
		   or( not thumb_db.get('thumbnail_origin') \
		       and not thumb_db.get('thumbnail_source')):
			# 2015-08-24 This was failing on shots with no versions
			continue
		source_origin = Path(thumb_db['thumbnail_origin'])
		source_path   = Path(thumb_db['thumbnail_source'])

		if fit:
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
			#source = thumbnail

		#import qshot.gui.thumbnail.thumbnail as qthumb
		#reload(qthumb)

		from qshot.api.thumbnail import create
		thumbnail_data = create(None,
		                        entity_type = entity_type,
		                        entity_id = ent['id'],
		                        source = source,
		                        fit = fit,
		                        rotate = rotate,
		                        thumbnail_data = thumb_db)

		# breakpoint 2015-08-14
		RESULT.append(thumbnail_data)
	return RESULT


def refresh_thumbnails_command(entity_type, entities, fit=None, rotate=None):
	args = locals().copy()
	if CONFIG.THUMBNAILS_SUBPROCESS:
		args['entities'] = [e['id'] for e in entities]
		this = __file__.replace('.pyc','.py')
		cmd = 'c:/python26/python.exe %s refresh_thumbnails2 "%s"' % (this, args)
		print cmd
		process = subprocess.Popen(cmd, shell=True)
	else:
		refresh_thumbnails2(**args)

# check:
"""
q046.0_s004.0_anim1_t1

"""
if __name__=='__main__':
	if len(sys.argv)>1:
		if sys.argv[1] == 'refresh_thumbnails2':
			args = eval(sys.argv[2])
			print args
			refresh_thumbnails2(**args)