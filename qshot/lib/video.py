from __future__ import print_function
from six import viewkeys, viewvalues, viewitems

import os
import time, datetime
import subprocess
import pprint
from qshot import Path
from qshot.lib.dicts import sdict
import qshot.config.environment as qenv
#FFMPEG = qenv.getenv('ffmpeg') + '/bin/ffmpeg.exe'
FFMPEG = r"C:\qvisten_pipeline\programfiles\video\ffmpeg\ffmpeg-2015-08-13-win64-static\bin\ffmpeg.exe"
MEDIAINFO = r"S:\pipeline\programfiles\video\MediaInfo_CLI_0.7.67\MediaInfo.exe"
# Failed to convert time to seconds/frames: 750ms


# ffmpeg -y -loop 1 -r 10 -i image.jpg -i audio.flac -c:v libx264 -crf 22 -profile:v high -c:a aac -strict experimental -b:a 192k -shortest video.mp4

class MediaInfo(sdict):
	'''Returns dict of info about video file.

	Requires ``mediainfo``. http://mediainfo.sourceforge.net/en/Download

	Example output (abbreviated): ::

	   {'aspect_ratio': '16/9',
	   'bit_rate': 4.243,
	   'bits': 1.199,
	   'container': 'QuickTime',
	   'date_encoded': datetime.datetime(2011, 1, 17, 23, 59, 40),
	   'date_tagged': datetime.datetime(2011, 1, 17, 23, 59, 40),
	   'duration': 41,
	   'file_size': '21.9 KiB',
	   'format': 'M-JPEG',
	   'frame_rate': 24.0,
	   'frame_rate_mode': 'Constant',
	   'height': 288,
	   'library': 'Apple QuickTime',
	   'path': u'N:/blast.mov',
	   'stream_size': '21.2 KiB (97%)',
	   'video': '',
	   'width': 512}

	* The ``bits`` entry represents ``Bits/(Pixel*Frame)``.
	* The ``path`` entry is a qshot.Path object.
	* Duration is given in milliseconds.
	* Frames may not be entirely precise all the time. Not sure.
	'''
	def __init__(self, path):
		mediainfo = subprocess.Popen('"%s" "%s"' %(MEDIAINFO, path),
		                             stdout=subprocess.PIPE,
		                             stderr=subprocess.STDOUT,
		                             creationflags=0x08000000)
		mediainfos = mediainfo.communicate()
		mediainfo = mediainfos[0]

		#result = popen.communicate()[0]
		info = {}
		for line in mediainfo.split('\r'):
			splat = line.strip().split(':')
			if splat[0]:
				info[splat[0].strip()] = ':'.join([r.strip() for r in splat[1:]])
		#prinxt '\n'.join([k.lower().replace(' ', '_').ljust(25)+info[k] for k in sorted(info.keys())])#" = info['%s'],"%k

		for k in (#('bit_rate', 'bitrate'),
		          #('duration', 'duration_ms'),
		          ('Encoded date', 'Date encoded'),
		          ('Tagged date', 'Date_tagged'),
		          ('Display aspect ratio','Aspect ratio'),
		          ('Bits/(Pixel*Frame)','Bits'),
		          ('Format profile', 'Container'),
		          ('Overall bit rate', 'Bit rate overall'),
		          ('File size', 'Size'),
		          ('Writing library', 'Library'),
		          #('frame_rate', 'framerate'),
		          #('tagged_date', 'date')
		          #('tagged_date', 'date')
		          ):
			if k in info:
				info[k[1]] = info.pop(k[0])

		rekeyed = {}
		for k in info.keys():
			kk = k.lower().replace(' ', '_').replace('*', '_')
			kk = kk.replace('/','_').replace(',','').replace('(','').replace(')','')
			rekeyed[kk] = info[k]

		#for k in ('frame_rate',

		#try:
		#rekeyed['bit_rate'] = rekeyed['bit_rate']
		try:
			rekeyed['bit_rate_value'] = bitrate_to_float(rekeyed, 'bit_rate')
		except:
			rekeyed['bit_rate_value'] = 'error'

		# prinxt 'Converting bit_rate failed', rekeyed['bit_rate']
		# 22.9.Mbps
		if 'bit_rate_overall' in rekeyed:
			rekeyed['bit_rate_overall_value'] = bitrate_to_float(rekeyed, 'bit_rate_overall')
		rekeyed['bits'] = bitrate_to_float(rekeyed, 'bits')
		if 'frame_rate' in rekeyed:
			rekeyed['frame_rate'] = rekeyed['frame_rate'].split(' ')[0]
			rekeyed['frame_rate'] = bitrate_to_float(rekeyed, 'frame_rate')
		else:
			rekeyed['frame_rate'] = ''

		#if 'codec_id' in rekeyed:
		rekeyed['codec_name'] = rekeyed.get('codec_id')
		if rekeyed.get('codec_id_hint', '').startswith('DNx'):
			rekeyed['codec_name'] = rekeyed['codec_id_hint']
		elif rekeyed['codec_name'] in ('avc1', 'sowt'):
			rekeyed['codec_name'] = 'h264'
		elif info.get('Format')=='MPEG-4':
			rekeyed['codec_name']='MPEG-4'

		for k in ('height', 'width'):
			if k in rekeyed:
				rekeyed[k] = int(rekeyed[k].replace(' pixels','').replace(' ',''))
			else:
				rekeyed[k] = '?'

		if 'duration' in rekeyed:
			if rekeyed['duration'].endswith('ms') and ' ' not in rekeyed['duration']:
				dur = float(rekeyed['duration'][:-2])
				rekeyed['frames'] = int(24 * (dur / 1000))
			else:
				try:
					minutes, seconds = 0, 0
					rekeyed['frames'] = (minutes*60*24) + (seconds*24)
					if 'mn' in rekeyed['duration']:
						splat = rekeyed['duration'].split('mn')
						minutes = int(splat[0])
						if 's' in splat[1]:
							seconds = int(splat[1].strip().split('s')[0])
					elif 's' in rekeyed['duration']:
						seconds = int(rekeyed['duration'].split('s')[0])

					rekeyed['frames'] = (minutes*60*24) + (seconds*24)
				except:
					print('Failed to convert time to seconds/frames: %s' % rekeyed['duration'])
					rekeyed['duration_sec'] = 'error'
					rekeyed['frames'] = 'error'
		else:
			rekeyed['duration'] = '?'
			rekeyed['duration_sec'] = '?'
			rekeyed['frames'] = '?'


		time_format = "UTC %Y-%m-%d %H:%M:%S"
		for k in 'date_encoded', 'date_tagged':
			if k in rekeyed:
				mktime = time.mktime(time.strptime(rekeyed[k], time_format))
				rekeyed[k] = datetime.datetime.fromtimestamp(mktime)

		rekeyed['path'] = Path(rekeyed.pop('complete_name', ''))

		self.__dict__ = rekeyed
		self._info = info


	#def _set_value(self, key,
	def __iter__(self):
		keys = [f for f in sorted(self.__dict__.keys()) if f!='_info']# if f[0] != '_'
		for k in keys:
			yield k

	def iterkeys(self):
		'''An iterator over sorted keys.'''
		keys = [f for f in sorted(self.__dict__.keys()) if f!='_info']# if f[0] != '_'
		return iter(keys)

	def pprint(self):
		#keys = [f for f in sorted(self.__dict__.keys())) if f!='_info']
		#prinxt pprint.pformat(self)
		for k, v in self.iteritems():
			print('%s%s' % (k.ljust(20, '.'), v))



def bitrate_to_float(dct, key):
	if key not in dct:
		return None
	text = dct[key]
	if  'Kbps' in text: # '6 583 Kbps'
		value = text.split(' ')
		assert value[0][0].isdigit() and value[1][0] and value[2]=='Kbps'
		value = value[0] + '.' + value[1]
	elif '.' in text:
		value = text.split(' ')[0]
		value = '.'.join(value.split('.')[:2]) # 22.9.Mbps
	return float(value)
vals = {
    'a': '6 583 Kbps',
    'b': '22.9.Mbps',
    'c': '24.000 fps'
}


def create_video_thumbnail(video, imagePath=None, imageFileName=None,
                           appendDate_created=False, appendDate_now=False,
                           overwrite=False, timecode='00:00:01'):
	'''
	Builds and executes ffmpeg command to make single png file from an avi or mov file.

	:param ``path`` video:
	   Path to video file to extract thumbnail for.
	:param ``path`` imagePath:
	   Path to folder to save image in. Uses video file's folder if None (default).
	:param  ``str`` imageFileName:
	   Name of image that will be generated. Uses video file's name if None (default).
	:param ``bool`` appendDate_created:
	   Append video's creation date to image file name. Default False.
	:param ``bool`` appendDate_now:
	   Append image creation date to image file name. Default False.
	:param ``bool`` overwrite:
	   Overwrite existing image file. Default False. Note that when using video's
	   creation date in file name and overwrite is False, this helps us only create
	   thumbnails for videos that are newer than the existing thumbnails.

	Returns dict:

	* *image*: Path to image. None if failed to create.
	* *created* None if already existed. False if creating failed.
	* *video* Path to video (same as what's passed in the first place)
	* *command*: ffmpeg command

	:todo: This doesnt actually create any thumbnails; only full size preview stills. Oh well.
	'''

	if isinstance(video, str):
		video = Path(video)

	if imagePath is None:
		imagePath = video.parent

	if imageFileName is None:
		imageFileName = Path(video.name).splitext()[0] + '.png'

	if appendDate_created:
		if appendDate_now:
			print('Warning: appendDate_created and appendDate_now can\'t both be True. Ignoring appendDate_now')
		imageFileName = imageFileName.appendDate(currentTime=False, creationDateOf=video)

	elif appendDate_now:
		imageFileName = imageFileName.appendDate()

	image = Path(imagePath, imageFileName)

	command = ' '.join((FFMPEG,
						'-i "' + video + '"',   # input file
						'-ss %s',         # framegrab time
						'-vframes 1',           # no idea
						'-vcodec png',          # output format
						'-an',                  # disable audio (ha ha)
						'-f rawvideo',          # format
						#'-s '+self.width+'x'+self.height+' ' # dimensions
						'"%s"' % image # output file
						))

	'''
	image:    Path to image. None if failed to create.
	created:  None if already existed. False if creating failed.
	video:    Path to video (same as what's passed in the first place)
	command:  ffmpeg command
	'''
	# if image exists, remove it or return
	if image.exists():
		if overwrite:
			image.remove()
		else:
			return image

	# run command
	print(command)
	created = os.system(command % timecode)

	if image.exists() and image.size_bytes() == 0:
		if image.exists():
			image.remove()
		created = os.system(command % '00:00:00')
		if image.size_bytes() == 0:
			if image.exists():
				image.remove()
			return ''
	return image

if __name__=='__main__':
	assert bitrate_to_float(vals, 'a') == float(6.583)
	assert bitrate_to_float(vals, 'b') == float(22.9)
	assert bitrate_to_float(vals, 'c') == float(24.0)