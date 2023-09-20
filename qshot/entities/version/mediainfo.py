from __future__ import print_function, absolute_import, division
from qshot import api, Path
from qshot.lib.qpath import FILETYPES_MOVIE
import qshot.sql.events
import qshot.lib.video as vid
from PIL import Image
from qshot.thumbnail.image import ImageInfo

def basj(projectname, versions=None, events=False, commit=True):
	event_state = qshot.sql.events.NO_EVENTS2
	qshot.sql.events.NO_EVENTS2 = not events
	if not versions:
		versions = api.find(
			'Version', [
			['projectname', 'is', projectname],
			['width', 'is', 0]]
		)
	result = []
	count = 0
	info = None
	for i, v in enumerate(versions):
		path = v._path2022(insert_framenumber=True)
		if path.exists():
			info = set_version_info(v, path)
			count += 1

			if count % 25 == 0:
				print('%s - %i of %i: %s' % (projectname, i+1, len(versions), v.code))
			if count > 0 and count % 100 == 0:
				v.commit()
			result.append((v, info))

	if result:
		v.commit()

	##for k in sorted(ImageInfo._timing.keys()):
	##	print('{name:<12}: count: {count:>4}, average: {average}'
	##		  .format(name=k, **info._timing[k]))

	qshot.sql.events.NO_EVENTS2 = event_state
	return result

def set_version_info(v, path='' # type: Path
					 ):
	# type: (Version, Path|str) -> None
	if path:
		path = Path(path)
	else:
		# Call Version.path > version_path.get_path()
		path = v._path2022(insert_framenumber=True)

	if path.ext2 in FILETYPES_MOVIE:
		print('Check mov: %s' % path)
		meta = v._version_get_metadata() # version._metadata

		info = vid.MediaInfo(path)
		meta['media'] = {
			'bit_rate': getattr(info, 'bit_rate', None),
			'codec':    info.codec_name,
			'fps':      int(info.frame_rate) if info.frame_rate else '?',
			'frames':   info.frames
		}
		if isinstance(info['width'], int) and isinstance(info['height'], int):
			_setattr(v, 'width', info.width)
			_setattr(v, 'height', info.height)
		else:
			_setattr(v, 'width', -1)
			_setattr(v, 'height', -1)
			meta['media']['width'] = info.width
			meta['media']['heght'] = info.width
		v._version_set_metadata(meta) # version._metadata
	else:
		try:
			print('Check img: %s' % path)
			info = ImageInfo(path)
		except IOError:
			_setattr(v, 'width', -1)
			_setattr(v, 'height', -1)
			return
		except Exception as err:
			print(err)
			return

		_setattr(v, 'width', info.width)
		_setattr(v, 'height', info.height)
		_setattr(v, 'deep', info.deep)
	return info

def _setattr(v, col, value):
	if isinstance(v, api.VersionEntity):
		v.setattr(col, value)
	else:
		v[col] = value

if __name__=='__main__':
	basj('kardemommeby')
	print('Done')
	# C:\Python27\lib\site-packages\PIL\Image.py:2731: DecompressionBombWarning: Image size (97653348 pixels) exceeds limit of 89478485 pixels, could be decompression bomb DOS attack.
