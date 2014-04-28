from qshot.gui.thumbnail.thumbnail import thumbnail_path2, thumbnail_path, \
     Thumbnail, save_thumbnail, convert_thumbnail, get_dimensions, refresh_thumbnails


def photoshop_jalla_balla(entities):
	from qshot.sql.model import Assetfile
	entities = Assetfile.find(Assetfile.id.in_([e['id'] for e in entities]))
	for entity in entities:
		entity.path_thumbnail = 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/fileicons/photoshop_file_%i.png|320'
	Assetfile.commit()
