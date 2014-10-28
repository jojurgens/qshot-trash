import subprocess
import warnings
import qshot
from qshot import Path
import qshot.config as CONFIG
import qshot.api._base as api
import qshot.gui.thumbnail.filmstrip as filmstrip
import qshot.gui.thumbnail.thumbnail as thumbnail

"""
##def refresh_thumbnails(SELF, entities, fit=None, rotate=0):
##	die = False
##	#if entities[0]['entity_type'] == 'Shot':
##	#	entities
##	if not len(set([e['entity_type'] for e in entities])) == 1:
##		entities
##	if not len(set([e['projectname'] for e in entities])) == 1:
##		entities
##	if entities[0]['entity_type'] == 'Version': # haha, incompetent
##		import qshot.gui.thumbnail.filmstrip as filmstrip
##		reload(filmstrip)
##		filmstrip.do_filmstrip_lalala(entities[0]['entity_type'],
##		                              refresh = True,
##		                              rotate = rotate,
##		                              versions = entities)
##		return
##
##	for ent in entities:
####		target = ent['path_thumbnail']
####		if not target:
####			target = thumbnail_path(ent['entity_type'], ent['id'], [300])
####		if not ent['_thumbnail']\
####		   or not Path(ent['path_thumbnail_source']).exists():
####			continue
##		thumbnail = ent['thumbnail']
##		if ent['entity_type'] == 'Assetfile':
##			thumbnail_source = Path(ent['path'])
##			if not thumbnail_source.exists():
##				thumbnail_source = Path(ent['path_origin'])
##			import qshot.gui.thumbnail.thumbnail as thumbnail
##			thumbnail.create(None, 'Assetfile', ent['id'],
##			                         source = thumbnail_source,
##			                         fit = fit,
##			                         save_to_database = True)
##			return
##			#from qshot.sql.model import Assetfile
##			#record = Assetfile.find(Assetfile.id==ent['id'])
##
##		source_origin = Path(thumbnail.get('thumbnail_origin',
##		                                   thumbnail.get('thumbnail_origin',
##		                                                 thumbnail.get('source'))))
##		source_path   = Path(thumbnail.get('thumbnail_source',
##		                                   thumbnail.get('thumbnail_source',
##		                                                 thumbnail.get('thumbnail_path'))))
##
##		if fit:
##			source = source_path
##		else:
##			if '%' in source_origin and 'thumbnail_sourceframe' in thumbnail:
##				source_origin = Path(source_origin % (thumbnail['thumbnail_sourceframe'],
##				                                      thumbnail['ext']))
##			if source_origin.exists():
##				source = source_origin
##			else:
##				if not source_path.exists():
##					continue
##				source = source_path
##
##		if not fit:
##			if 'thumbnail_fit' in thumbnail:
##				fit = thumbnail['thumbnail_fit']
##			elif SELF:
##				fit = ('','square')[SELF.page_type in ('Asset','User')]# move to config
##				if SELF.page_type=='Project':
##					fit = '16:9'
##			#source = thumbnail
##
##		#import qshot.gui.thumbnail.thumbnail as qthumb
##		#reload(qthumb)
##
##		create(SELF,
##		       entity_type = ent['entity_type'],
##		       entity_id = ent['id'],
##		       source = source,
##		       fit = fit,
##		       rotate = rotate,
##		       thumbnail_data = thumbnail)
####		except OSError as err:
####			prinxt err
##		if die:
##			break
"""


def refresh_thumbnails2(entity_type, entities, fit=None, rotate=None,
                        refresh_thumbnail=True, refresh_filmstrip=True):
	# get entities from database
	entities = api.resolve(entity_type, entities)

	#if entity_type in ('Shot','Version'):
	#	qshot.log(3, 'Shot is probably using Version thumbnail')

	if entity_type == 'Version':
		# haha, incompetent shithack - dont know why
		reload(filmstrip)
		filmstrip.do_filmstrip_lalala('Version',
		                              refresh = True,
		                              rotate = rotate,
		                              create_thumbnail=refresh_thumbnail,
		                              create_filmstrip=refresh_filmstrip,
		                              versions = entities)
		return

	for i, ent in enumerate(entities):
##		target = ent['path_thumbnail']
##		if not target:
##			target = thumbnail_path(ent['entity_type'], ent['id'], [300])
##		if not ent['_thumbnail']\
##		   or not Path(ent['path_thumbnail_source']).exists():
##			continue
		try:
			print "Doing %i of %i: %s" % (i+1, len(entities), ent)
		except:
			pass

		thumbnail = ent['thumbnail']
		if ent['entity_type'] == 'Assetfile':
			thumbnail_source = Path(ent['path'])
			if not thumbnail_source.exists():
				thumbnail_source = Path(ent['path_origin'])
			thumbnail.create(None, 'Assetfile', ent['id'],
			                         source = thumbnail_source,
			                         fit = fit,
			                         save_to_database = True)
			return
			#from qshot.sql.model import Assetfile
			#record = Assetfile.find(Assetfile.id==ent['id'])

		source_origin = Path(thumbnail.get('thumbnail_origin',
		                                   thumbnail.get('thumbnail_origin',
		                                                 thumbnail.get('source'))))
		source_path   = Path(thumbnail.get('thumbnail_source',
		                                   thumbnail.get('thumbnail_source',
		                                                 thumbnail.get('thumbnail_path'))))

		if fit:
			source = source_path
		else:
			if '%' in source_origin and 'thumbnail_sourceframe' in thumbnail:
				source_origin = Path(source_origin % (thumbnail['thumbnail_sourceframe'],
				                                      thumbnail['ext']))
			if source_origin.exists():
				source = source_origin
			else:
				if not source_path.exists():
					continue
				source = source_path

		if not fit:
			if 'thumbnail_fit' in thumbnail:
				fit = thumbnail['thumbnail_fit']
			else:
				fit = ('','square')[entity_type in ('Asset','User')]# move to config
				if entity_type=='Project':
					fit = '16:9'
			#source = thumbnail

		#import qshot.gui.thumbnail.thumbnail as qthumb
		#reload(qthumb)

		from qshot.api.thumbnail import create
		create(None,
		       entity_type = entity_type,
		       entity_id = ent['id'],
		       source = source,
		       fit = fit,
		       rotate = rotate,
		       thumbnail_data = thumbnail)
##		except OSError as err:
##			prinxt err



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