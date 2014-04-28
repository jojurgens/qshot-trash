import os
from qshot.lib.qpath import Path

IMAGEMAGICK = 'S:/pipeline/programfiles/graphics/ImageMagick/convert.exe'
MONTAGE = 'S:/pipeline/programfiles/graphics/ImageMagick/montage.exe'




class _Thumbnail_mixin(object):

	def thumbnail_add(self, frame_path, errors='warn', check_exists=True, queue=True):
		# Do hollabaloo with thumbnail here

		if check_exists and not Path(frame_path).exists():
			message =('Thumbnail error: %s does not exist' % frame_path)
			if errors=='strict':
				raise OSError(message)
			elif errors=='warn':
				print message
			return

		if Path(frame_path).ext.lower() not in ('.png', '.jpg'):
			message =('Thumbnail for %s %s has wrong format. Only PNG and JPG allowed (%s).'\
		              % (self.type, self._code, frame_path))
			if errors=='strict':
				raise OSError(message)
			elif errors=='warn':
				print message
			return

		# disabled for now:
		##		if self.custom_data and '{' in self.custom_data:
		##			custom_data = eval(self.custom_data)
		##			thumb_create_date = Path(frame_path).created().str
		##		else:
		##			custom_data = {}

		custom_data = {}

		thumb_create_date = Path(frame_path).created().str

		if custom_data.get('thumbnail_date') == thumb_create_date:
			return False

		if queue:
			# only queuing thumbnails for upload at this point. Add to pending and returm
			self.__pending_thumbnails__.append((self, frame_path))
			return

		#def thumbnail_upload(self, frame_path, errors='warn', check_exists=True):
		# do the upload
		# upload thumbnail right away
		# Note that we should use thumbnail_batchupload when we have a lot of thumbs
		#return self._do_upload_thumbnail
		return self._do_upload_thumbnail(self.type, self.id, frame_path, thumb_create_date, commit=True)

	def _upload_thumbnail(self, frame_path, commit=False, prnt=True):
		tm = time.time()
		if prnt:
			print 'Uploading "%s"' % frame_path

		# do shotgun upload
		upload_id = self.shotgun.upload_thumbnail(self.type, self.id, str(frame_path))

#thumb_create_date = Path(frame_path).created().str
##		custom_data = {}
##		custom_data.update({
##				'thumbnail': unicode(frame_path),
##				'thumbnail_date': thumb_create_date or Path(frame_path).created().str,
##				'thumb_id': upload_id
##			})
##		#self.data.set_value('custom_data', str(custom_data))

		if commit:
			self.commit()

		if prnt:
			print 'Uploaded %s to %s in %s seconds' % (Path(frame_path).name,
		                                               self._code, round(time.time()-tm, 5))
		return upload_id

	def thumbnail_batch_upload(self):
		tm = time.time()
		pending = self.__pending_thumbnails__
		if not pending:
			# Nothing to do here
			return []
		#queue = [(entity, path) for (entity, path, filedate) in self.__pending_thumbnails__]

		import apps.shotgun.upload_thumbnails as thmb
		uppers = thmb.batch_upload(pending)
		self.__class__.__pending_thumbnails__ = []

		print '\nUploaded %s thumbnails in %s seconds' % (len(uppers), round(time.time()-tm, 3))

		# DO COMMIT CUSTOM DATA HERE
		return uppers

"""
class PublishThumbnails(QbrainProject):

	def __init__(self, projectname, seqname=None, upload=True, resize=True):
		'''
		param str projectname: Name of project
		param str seqname: Name of sequence to publish thumbnails for.
		  Will publish for all sequences if None.
		param bool upload: Upload to Shotgun
		param bool resize: Resize to 720 before uploading. Not implemented.
		'''
		QbrainProject
		#self.projectname = projectname
		#self.seqname = seqname
		self.upload = upload
		self.rezise = resize

		QbrainProject.__init__(self, projectname, seqname)

	def main(self):
		pp = self.get_project()

		# todo:
		# get seq > shots
		# fast get seqs with shots (sum)

		seqs = self.get_sg_seqs()
		#seqs = [q for q in seqs
		shots = self.get_sg_shots(columns=['sg_sequence', 'sg_cut_in',
		                                   'sg_cut_out', 'sg_custom_data'])
		#shots = [shots[s] for s in sorted(shots.keys())]

		seq_shots = {}
		for s in sorted(shots.keys()):
			seqname = shots[s]['sg_sequence']['name']
			seq_shots.setdefault(seqname, [])
			seq_shots[seqname].append(shots[s])

		imroot = Path('N:/solan/edit/footage/imseq/')
		filetypes = ('.png','.jpg','.tif', '.tiff', '.tga')

		# hook up sequencx

##		# GET SEQUENCES WITH SHOTS
##		sequences = sdict()
##		for s in shots:	# s = shots[0]
##			# limit to specific seq only if seqname is given
##			if self.seqname and seqname != s.seqname:
##				continue
##
##			sequences.setdefault(s.seqname, {'shots':[]})
##			sequences[s.seqname]['shots'].append(s)

##		for k, seq in sequences.items():
##			# Searhing folder for imseqs, UGLY
##			imdir = imroot / k
##			if not imdir.exists():
##				continue
##
##			images = [f for f in imdir.files() if f.ext.lower() in filetypes]
##			if not images:
##				continue
##
##			images_by_num = {}
##			for im in images:
##				splat = im.splitnum()
##				images_by_num[int(splat[1])] = im
##			seq['images'] = images_by_num

		# debug only

		#shotthumbs = []
		for seq in sequences.values():
			for s in seq['shots']:
				if not seq.get('images'):
					continue
				cut_in = s.cut_in
				if s.cut_in in seq['images']:
					s.thumbnail_add(seq['images'][cut_in], check_exists=False, queue=True)

		thumb_queue = pp.project.__pending_thumbnails__[:]
		if upload:
			return pp.project.thumbnail_batch_upload()
		return thumb_queue


#
"""
def thumbnails_upload(entity_type, entities):
	commands = []#
	for s in entities:
		thumb = str(s['thumbnail']).replace('/69/', '/256/')
		if Path(thumb).exists():
			commands.append("print 'Uploading %s'\nsg.upload_thumbnail('%s', %s, '%s')" \
			                % (entity_type, entity_type, s['sg'], thumb))
			#thumbnails.append(('Shot', s.id, str(s.thumbnail)))

	import apps.shotgun.config as sgconfig
	SHOTGUN_ID = sgconfig.qcut()
	command = '''
print "Uploading thumbnails"
import apps.shotgun
sg = apps.shotgun.Shotgun(script_name='%s', api_key='%s')
%s''' % (SHOTGUN_ID['api_key'], SHOTGUN_ID['script_name'], '\n'.join(commands))

	upload_script = Path().tempfile(suffix='.py')
	print upload_script
	upload_script.write(command)
	os.system(upload_script)

def convert(source_dest=None, callback=None, threaded=True):
	commands = []
	for source, dest in source_dest:
		for size in (64, 240): # 128, 512
			destXXX = dest.replace('/SIZE/', '/%s/' % size)# HACK HACKHACK
			Path(destXXX).parent.mkdir()
			#prinxt source, destXXX
			commands.append('%s %s -resize %sx%s %s' % (IMAGEMAGICK, source, size, size, destXXX))
			#result.append(convert(source, destXXX, resize=size,
			#                      overwrite=False, errors='warn'))
	print '\n'.join(commands)
	if threaded:
		convert_threaded(commands, callback_after_each=callback)

	bat = Path().tempfile(suffix='.bat').write('\n'.join(commands))
	import os
	os.startfile(bat)
	return commands

def convert_threaded(commands,
                     callback_before=None,
                     callback_before_each=None,
                     callback_after_each=None,
                     callback_finish=None):

	from Queue import Queue

	class Convert(threading.Thread):
		def __init__(self, command, num, total_count, total_time):
			self.command = command
			self.num = num
			self.total_count = total_count
			self.total_time = total_time
			threading.Thread.__init__(self)

		def run(self):
			tm = time.time()
			if callback_before_each:
				callback_before_each(self)
			try:
				os.system(cmd)
			except Exception as err:
				print err.__class__.__name__, err

			self.excecution_time = time.time()-tm

			if self.callback_after_each:
				self.callback_after_each(self)

	def go_baby_go(files, queue_size=10):
		total_time = time.time()
		iteration=1

		def producer():
			for i, cmd in enumerate(self.commands):
				thread = Convert(cmd,
				                total_count=len(self.commands),
				                total_time=total_time)
				thread.start()
				q.put(thread, True)

		finished = []
		def consumer(q, total_files):
			while len(finished) < len(commands):
				thread = q.get(True)
				thread.join()
				finished.append(thread.get_result())

		q = Queue(queue_size)
		prod_thread = threading.Thread(target=producer, args=(q, files))
		cons_thread = threading.Thread(target=consumer, args=(q, len(files)))
		prod_thread.start()
		cons_thread.start()
		prod_thread.join()
		cons_thread.join()




##import apps.shotgun.api_json.shotgun_api3 as sg_api
##sg = sg_api.Shotgun(
##    'https://electricputty.shotgunstudio.com/',
##    'qCut_1.2-joju',
##    '76dad013a83d6fa8484765b68848290a81155aaf')
##project = sg.find_one('Project', [['name', 'is', 'pelle2']])
### {'type': 'Project', 'id': 324}
##versions = sg.find('Version', [['project', 'is', project]],
##                   ['sg_path_to_frames', 'sg_first_frame', 'sg_last_frame', 'sg_filmstrip'])

1

##for v in versions:
##	pth, start, end = v['sg_path_to_frames'], v['sg_first_frame'], v['sg_last_frame']
##
##	files = []
##	for i in range(start, end)[0::12]:
##		files.append(pth.replace('#','%04d'%i))
##
##	output = files[0].replace('.jpg', '_filmstrip.jpg')
##	if os.path.exists(output) or not all([os.path.exists(f) for f in files]):
##		continue
##
##	cmd = '%s %s -geometry 240x135>+4+300 -tile x1 -quality 80  %s' \
##	    % (MONTAGE, ' '.join(files), output)
##	os.system(cmd)
##
##	sg.upload_filmstrip_thumbnail('Version', v['id'], output)
##
##	os.system('%s %s +append -geometry 240x240>+4+300 -tile 4x1 -quality 80  N:/filmStripName.jpg' % (IMAGEMAGICK, ' '.join(files)))


##files = Path(r'N:\pelle2\edit\animatic\image_sequence\q018.0').files('*.jpg')
##pth = r'N:/pelle2/edit/animatic/image_sequence/q018.0/q018.0.#.jpg'
##files = []
##version_id = 4159
##start, end = 0, 62
##for i in range(start, end)[0::12]:
##	files.append(pth.replace('#','%04d'%i))
##
##size =
##os.system('%s %s +append -geometry 240x240>+4+300 -tile 4x1 -quality 80  N:/filmStripName.jpg' % (IMAGEMAGICK, ' '.join(files)))
##
##os.system('%s %s -geometry 240x13>+4+300 -tile x1 -quality 80  N:/filmStripName2.jpg' % (MONTAGE, ' '.join(files)))
##
##sg.upload_filmstrip_thumbnail('Version', 4159, 'N:/filmStripName2.jpg')
##
##		# convert  image.0001.png image.0002.png  image.003.png image.0005.png image.006.png  +append  -quality 80   filmStripName.jpg
##
##
##if __name__=='__main__':
##	PublishThumbnails('solan').main()