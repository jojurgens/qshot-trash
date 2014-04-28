##import qshot.programs.rv.rv as rv
##import qshot.config as CONFIG
##from qshot.lib.qpath import Path
##
### skips shots where no image sequence have been specified. If not, we'll show
### a grey solid for half a sec
##SKIP_MISSING_SHOTS = True
##
### not implemented - ensure that footage actually exists on disk. If not, skip
### or show solid, depending on SKIP_MISSING_SHOTS
##CHECK_EXISTS = False
##
####class PlayList(object):
####	def __init__(self, projectname, shots,
####	             playback_format='proxy',
####	             rvpush_operation = None,
####	             rvpush_tag = None,
####	             play_audio=True):
####		self.projectname = projectname
####		self.shots = shots
####		self.playback_format = playback_format
####		self.play_audio = play_audio
####		self.data = self._get_playlist_data()
####
####	def _get_playlist_data(self):
####		'''Extract required data from shots for playback in Rv'''
####		shotlist = []
####		for s in self.shots:
####			data = {}
####			keys = ['name', 'image_sequence', 'image_sequence_info',
####			        'cut_in', 'cut_out', 'edit_in', 'edit_out']
####			if self.play_audio:
####				keys.extend(['audio', 'audio_offset_frames',
####				             'audio_offset_seconds'])
####
####			for k in keys:
####				data[k] = s.get(k)
####
####			data['image_sequence_info'] = {
####		        'missing': s.get('image_sequence_info', {}).get('missing')}
####
####			self._switch_playback_format(s, data)
####
####			if data.get('image_sequence') \
####			   and '#' not in data['image_sequence'] and '%' not in data['image_sequence']:
####				data['image_sequence'] = Path(data['image_sequence']).splitnum('#', join=True)
####
####			if not data.get('image_sequence'):
####				if SKIP_MISSING_SHOTS:
####					continue
####				#  todo, option to use placeholder here
####				data['image_sequence'] = 'solid'
####
####			shotlist.append(data)
####
####		if all([d['image_sequence_info']['missing'] for d in shotlist]):
####			raise OSError('No footage found')
####		return shotlist
####
####	# DECREPATED UGLY SOLAN HACK
####	# def _fallback_to_plate(self, s, data, shotlist):
####
####	def _switch_playback_format(self, s, data):
####		if self.playback_format == 'fullres'\
####		   and any([s['image_sequence'].lower().endswith(x) \
####		            for x in ('png','jpg','jpeg')]):
####			# check the list of files to see if dpx, exr or tiff exists
####			for f in s['image_sequence_info']['files']:
####				if any ([f.lower().endswith(x) \
####			               for x in ('dpx','exr','tif','tiff')]):
####					data['image_sequence'] = f
####					break
####
####
####	def play(self, outfps=24):
####		if self.data:
####			1
####		return play(self.data, outfps)
##
##
##def play(shots, outfps=24, rvpush_operation='', rvpush_tag=None, argstring=''):
##	RV = rv.Rv(shots, rvpush_operation=rvpush_operation, rvpush_tag=rvpush_tag, outfps=outfps).play(argstring=argstring)
##	return RV
##
##
####def solan_play(self, slectedOnly=False, takes=None, versions=False, stack_options=''):
####	import qshot.qt.qthelpers as qth
####	if slectedOnly and not self.get_selected_entities():
####		self.show_error('Nothing selected')
####		return
####
####	imformat = qth.getValue(self.toolBar.field_playback_format)
####
####	if versions:
####		slectedOnly = True
####
####	takes = slectedOnly and self.get_selected_entities() or self.get_enabled_entities()
####
####	if versions:
####		takes = [takes[0]]
####
####
####	data = []
####	HACK = False
####	for take in takes:
####		data.append(take.data.extract())
####		if imformat=='jpeg':
####			imseq = data[-1]['image_sequence']
####			if 'exr2k' in imseq:
####				# butt ugly hackshit
####				HACK = True
####				imseq = unicode(imseq).replace('exr2k', 'jpegNoCrop').replace('.exr', '.jpeg')
####			else:
####				imseq = imseq.replace('.exr', '.jpeg')
####
####			#if not os.path.exists(imseq):
####			#	imseq =  imseq.replace('.jpeg', '.jpg')
####
####			data[-1]['image_sequence'] = imseq
####
####	try:
####		if HACK:
####			self.__debug('butt ugly jpeg hack')
####	except:
####		pass
####
####	if all([d['image_sequence']=='...' for d in data]):
####		message = 'Cannot play until image sequences have been loaded.'
####		if not self.has_filters():
####			message += ('\n\nImage sequences are not auto loaded when showing all takes.\n'
####						'Click the \'Show Paths\' button to scan for image sequences.')
####		self.show_error(message)
####		return
####
####
####	argstring = ''
####	if versions:
####		pth = data[0]['image_sequence']
####		versions = [v for v in Path(pth).parent.parent.listdir('v*') if v.isdir()]
####		data = []
####		for v in versions:
####			files = v.files('*jpeg')
####			first_file = files[0].splitnum('%04d', join=True)
####			data.append({'image_sequence': first_file})
####
####
######Default Wipe:
######	First and last
######	Last two
####
####
####		if stack_options:
####			if len(data)>2 and stack_options == 'First and Last':
####				# solan hack - take specific: we want the first and last to
####				# come at the top of the stack, so that we can wipe between them
####				if stack_options == 'First and Last':
####					ddata = [data[0], data[-1]]
####					ddata.extend(data[1:-1])
####					data = ddata
####			elif stack_options=='Last to First':
####				data.reverse()
####		argstring += ' -wipe '
####
####		#for i in
####		#if 'v002' in data[0]
####	play(data, argstring=argstring)
####
####'''
####First and Last
####Last and First
####First to Last
####Last to First
####'''
##
##def export_shot__get_command(shot, output, **rv_options):
##	import qshot.programs.rv.rv as rv
##
##	RV = rv.Rv(INPUT=[shot], **rv_options)
##	rvio_command = RV.get_command(output)
##
##	return rvio_command
##
##def export_sequence(shots, output, execute=True, qube=False):
##	rvc = export_movie__rv_control(shots)
##	rvio_command = rvc.convert(output, execute=execute)
##
##	if qube:
##		1
##
##
##def export_movie__rv_control(shotdata=None, rv_options=None):
##	import qshot.cutlist_rv2
##	reload(qshot.cutlist_rv2)
##
##	if not isinstance(shotdata, (list, tuple)):
##		shots = shots,
##
##	#shotdata = [s.copy() for s in shotdata]
##	#shotdata = []
##	for s in shotdata:
##		s['image_sequence'] = s.get('source', s.get('image_sequence', s.get('source')))
##		#del(s['_row__DATA_shitalooba'])
####		shotdata.append({
####	        'name': s['name'],
####	        'cut_in': s['cut_in'],
####	        'cut_out': s['cut_out'],
####	        'edit_in': s['edit_in'],
####	        'edit_out': s['edit_out'],
####	        'image_sequence': s.get('source', s.get('image_sequence', s.get('source'))),
####	        'audio': s.get('audio'),
####	        'audio_offset': s.get('audio_offset'),
####	        'audio_offset_frames': s.get('audio_offset_frames'),
####	        #'shotname': '',
####	        #'seqname': '',
####	        'step': ''
####		})
##
####	for k,v in rv_options.items():
####		if v==-1:
####			del(rv_options[k])
##
##	return qshot.cutlist_rv2.RvControl(**args)
##
##
##
####def ShotList__play_takes(self, shotnames, takenames):
####	if shotnames:
####		if not isinstance(shotnames, (list, tuple)):
####			shotnames = shotnames,
####		shotnames = map(unicode, shotnames)
####
####	if takenames:
####		if not isinstance(takenames, (list, tuple)):
####			takenames = takenames,
####		takenames = map(unicode, takenames)
####
####	from qshot.solan.solan_takelist import TakeList
####	takes =  TakeList(
####		get_image_sequence = True,
####		filters = {
####		    'shotnames': shotnames,
####		    'takenames': takenames
####		})
####	#takes.play()
####
####	playlist = []
####
####	for take in takes:
####		data = take.data.extract()
####		if data['image_sequence'] and 'exr2k' in data['image_sequence']:
####			data['image_sequence'] = unicode(data['image_sequence'])\
####				.replace('exr2k', 'jpegNoCrop').replace('.exr', '.jpeg')
####		playlist.append(data)
####
####	if not len(playlist)>333:
####		play(playlist)
##
##
##
####	takes = []
####	nott = []
####	for s in self:
####		for t in s.takes:
####			if t.name in takenames:
####				takenames.append(t)
####			else:
####				nott.append(t.name)