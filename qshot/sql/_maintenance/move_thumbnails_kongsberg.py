from qshot import Path
from qshot.sql.model import Asset, Assetfile

def kongsberg_security_thumbnail_hack_banana():

	def move_thumbnail(entity, commit=False):
		thumb = entity.thumbnail
		if not thumb:
			return
		del(thumb['thumbnail'], thumb['filmstrip'])

		thumb_path = Path(thumb['thumbnail_path'])
		if 'S:/pipeline/qshot_storage/' not in thumb_path:
			return
		thumb_new = thumb_path.replace('S:/pipeline/qshot_storage/', 'P:/kongsberg_UAE/qshot/')
		#if not thumb_new.exists():
		thumb_new = thumb_path.rename(thumb_new, remove_existing=True)
		thumb['thumbnail_path']	= thumb_new.str

		source_path = Path(thumb['thumbnail_source'])
		if 'S:/pipeline/qshot_storage/' in source_path:
			source_new = source_path.replace('S:/pipeline/qshot_storage/',
				                             'P:/kongsberg_UAE/qshot/')
			thumb['thumbnail_source']	= source_new.str
			#if not source_new.exists():
			source_new = source_path.rename(source_new, remove_existing=True)
		entity._thumbnail = str(thumb)

	##assets = Asset.find(Asset.projectname=='kongsberg_uae',
	##                    joinedload=['files'])
	THUMBS = []
	ASSFILES = []
	for ass in assets:
		move_thumbnail(ass)
	Asset.commit()

	assfiles = Assetfile.find(Assetfile.projectname=='kongsberg_uae')

	for ass in assfiles:
		if 'S:/pipeline/qshot_storage/' not in ass.path:
			continue
		source = Path(ass.path)
		dest = source.replace('S:/pipeline/qshot_storage/',
			                   'P:/kongsberg_UAE/qshot/')
		source.rename(dest)
		ass.path = dest.str
		move_thumbnail(ass)
		Assetfile.commit()

if __name__=='__main__':
	kongsberg_security_thumbnail_hack_banana