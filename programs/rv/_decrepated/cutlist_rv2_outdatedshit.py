import os
from _dependencies.qpath import Path
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG

class RvControl(object):
	def __init__(self,
	             projectname='',
	             seqname='',
	             shots=None,
	             outfps=24,
	             playback_source='server',
	             step='',
	             FUCK_YEAH = False,
	             **rv_args
	             ):
		self.projectname = projectname
		self.seqname = seqname
		self.shotdata = shots
		self.outfps = outfps
		self.playback_source = playback_source # server, local
		self.step = step # only metadata
		self.rv_args = rv_args # outfps, gamma, width, quality, threads
		# fake
		self.FUCK_YEAH = FUCK_YEAH
		self.HEAD = 0

		self.get()

	def get(self):
		if self.FUCK_YEAH:
			self.audiofile = 'NADA'
		else:
			# Get the audio file. This will be used with *all* shots, unless 'audio' is specified on each individual shot
			try:
				self.audiofile = self.get_audio_file() # refator: don't just do that here. Alternative pass from outside, global and per shot
			except:
				# todo: solan audio
				self.audiofile = ''
		# get source footage, audio offset and in/out for each shot that will be played
		self.shots = self.get_rv_shotdata(self.audiofile)

	@property
	def rv(self):
		import _dependencies.rv.rv as rv
		if CONFIG.reload_scripts: reload(rv)

		return rv.Rv(
	        INPUT = self.shots,
	        #UGLY = False,
		    **self.rv_args)

	def play(self):
		self.rv.play()

	def convert(self, output='', callback=None, **kwargs):
		rv = self.rv
		return rv.convert(output, callback=callback, **kwargs)

	def get_paths(self):
		# Figure out the paths to the image sequences. This is done by the
		# ProjectPaths class, which uses the project_templates config to figure out
		# the path, when given data such as seq name, shot name, pipeline step and
		# version
		# TODO: This shouldn't happen here
		import qshot.projectpaths
		if CONFIG.reload_scripts: reload(qshot.projectpaths)

		return qshot.projectpaths.ProjectPaths(self.projectname, self.seqname,
		                                       step=self.step)

	def get_audio_file(self):
		file_paths = self.get_paths()
		audio_file = file_paths.get('audio_sequence')

		if not audio_file.exists():
			name = audio_file.stem.splitstr('.')
			audio_file = Path(audio_file.parent, ('_'.join(name) + audio_file.ext))
			if not audio_file.exists():
				return 'AUDIO NOT FOUND'

		if self.playback_source=='local':
			audio_file = file_paths.get_local_path(audio_file, check_exists=True)

		return audio_file

	def get_rv_shotdata(self, audiofile=''):
		shots = []
		for s in self.shotdata:
			# export gui temp hack - not sure what happened
			if isinstance(s, dict):
				shots.append(s.copy())
			else:
				try:
					shots.append(s.extract())
				except:
					shots.append(s.data.extract())
		#shots = [s.extract() for s in self.shotdata] # too deep
		rv = []
		if self.FUCK_YEAH: # no sound, hmm, do we need?
			for s in shots:
				rv.append({})
				for k in ('image_sequence', 'cut_in', 'cut_out',
					      'audio_offset', 'audio_offset_frames'):
					rv[-1][k] = s.get(k)
			return rv

		for s in shots:
			rv.append({
				'metadata': {'shotname': unicode(s['name']), # exportgui - why is this Path?
				             'seqname': self.seqname,
				             'step': self.step},
				'image_sequence': s['image_sequence'],
			# use default seq auidio unless another file is specified for this hot
			#'audio': s.get('audio') or audiofile
			})

			if self.FUCK_YEAH: # do we need?
				continue
			if s.get('audio'):
				rv[-1]['audio'] = s['audio']
				rv[-1]['audio_offset'] = s.get('audio_offset')
			elif s.get('edit_in'):
				rv[-1]['audio'] = audiofile
				rv[-1]['audio_offset'] = s['edit_in']
			else:
				rv[-1]['audio'] = ''
				rv[-1]['audio_offset'] = None

			if s.get('edit_in') is None:
				print s['name'], 'edit error'

			# solan shot fuck - we don't actually need in/out as long as we wanna play whole thing
			rv[-1]['cut_in']  = s.get('cut_in')
			rv[-1]['cut_out'] = s.get('cut_out')

		return rv

def setPaths(self, run_local=False):
	import qshot.projectpaths.projectpaths as prp
	if CONFIG.reload_scripts: reload(prp)

	single_file      = self.getValue('single_file')
	individual_files = self.getValue('individual_files')
	output_default   = self.getValue('output_default')
	output_custom    = self.getValue('output_custom')
	output_same      = self.getValue('output_same')
	output_parent    = self.getValue('output_parent')
	output_common    = self.getValue('output_common')
	output_dailies   = self.getValue('output_dailies')
	prefix           = self.getValue('prefix')
	export_movie     = self.getValue('export_movie')
	export_audio     = self.getValue('export_audio')
	audio_gaps       = self.getValue('audio_gaps')
	head             = self.getValue('head')
	tail             = self.getValue('tail')

	subdir = self.getValue('subdir')
	subdir = subdir and '/'+subdir or ''

	if single_file or len(self.shots)==1:
		self.getWidget('output_same').setEnabled(False)
		self.getWidget('output_parent').setEnabled(False)
		if output_same or output_parent:
			output_same = False
			output_parent = False
			output_common = True
			self.setValue(self.getWidget('output_common'), True)
	else:
		self.getWidget('output_same').setEnabled(True)
		self.getWidget('output_parent').setEnabled(True)

	paths = prp.GetImageSequence(self.projectname, self.seqname, '', self.step)

	def get_server_path(pth):
		if pth.lower().startswith('c:/qvisten_sync'):
			pth = pth.replace('c:/qvisten_sync/', '') # todo: move to config
			pth = pth[0] + ':' + pth[1:]
		return Path(pth)

	if not run_local:
		'''If submitting to Qube, replace any locally mirrored files with server version'''
		for s in self.shots:
			s['image_sequence'] = get_server_path(s['image_sequence'])
	else:
		for s in self.shots:
			s['image_sequence'] = Path(s['image_sequence'])

	for s in self.shots:
		s['imseq_name'] = Path(s['image_sequence']).splitnum()[0].stem.replace('-beauty','')

	def get_source(shot):
		source = shot['image_sequence']
		if shot['image_sequence_info']['missing']:
			source = 'solid,red=.5,green=.5,blue=.5,'
		return source

	DATA = []
	for s in self.shots:
		# TODO: MUST test if all data is here, don't just do s.get()
		#path = paths.get('movie_sequence', shotname=s['name'])
		DATA.append({
            'audio': s.get('audio'),
		    'audio_offset': s.get('audio_offset'),
            'source': get_source(s),
            'name': s['imseq_name'],
		    'thumbnail': s['thumbnail'],
            'duration': s.get('duration'),
            'cut_in': s.get('cut_in'),
		    'cut_out': s.get('cut_out'),
            'edit_in': s.get('edit_in'),
		    'edit_out': s.get('edit_out'),
		    'image_sequence_info': s['image_sequence_info']
            })

	if output_default:
		if single_file:
			for i, s in enumerate(self.shots):
				if export_audio:
					path = paths.get('audio_sequence', shotname=s['name'])
				else:
					path = paths.get('movie_sequence', shotname=s['name'])

				DATA[i].update({
		            'output_dir': path.parent + subdir,
		            'output_name': prefix + path.name
			        })
		else:
			for i, s in enumerate(self.shots):
				if export_audio:
					path = paths.get_audio_shot(shotname=s['name'],
					                            head=head, tail=tail)
				else:
					path = paths.get('movie_shot', shotname=s['name'])
				DATA[i].update({
			        'output_dir': path.parent + subdir,
			        'output_name': prefix + path.name
			        })

	elif output_same or output_parent:
		for i, s in enumerate(self.shots):
			imseq = s['image_sequence']
			#imseqname = s['image_sequence'].stem + '.mov'
			#imseqname = imseq.splitnum()[0].stem.replace('-beauty','') + '.mov'
			imseq_parent = output_same and Path(imseq).parent or Path(imseq).parent.parent
			DATA[i].update({
				'source': get_source(s),
				'output_dir': imseq_parent + subdir,
				'output_name': prefix + s['imseq_name']+'.mov'
				})

	elif output_common:
		imseqs_server = [get_server_path(s['image_sequence']).lower() for s in self.shots]
		if len(imseqs_server)==1:
			# just one file - save in same dir as source footage
			common_path = imseqs_server[0].parent
		else:
			# first common parent
			common_path = Path(os.path.commonprefix(imseqs_server))
		if not common_path.exists(): # hack; stops in middle of shotname
			common_path = Path(common_path).parent

		for i, s in enumerate(self.shots):
			DATA[i].update({
				'output_dir': common_path + subdir,
				'output_name': prefix + s['imseq_name']+'.mov'
				})

	elif output_dailies:
		dailies = paths.get_dailies(today=True)

		for i, s in enumerate(self.shots):
			DATA[i].update({
			    'output_dir': dailies + subdir,
			    'output_name': prefix + s['imseq_name']+'.mov'
			    })


	if single_file and DATA:
		common_name = os.path.commonprefix([d['output_name'] for d in DATA])
		if not output_default:
			if self.seqname:
				if self.step:
					DATA[0]['output_name'] = prefix + self.seqname + '_' + self.step + '.mov'
				else:
					DATA[0]['output_name'] = prefix + self.seqname + '.mov'
			else:
				DATA[0]['output_name'] = prefix + common_name + '.mov'
		for i in range(1, len(DATA)):
			DATA[i].update({
		        'output_dir': '...',
		        'output_name': '...'})

	for row in DATA:
		if row['output_name']=='...':
			continue
		## replace any output paths to local sync folder with server version
		#row['output_dir'] = get_server_path(row['output_dir'])

		row['_outputfile'] = row['_full_path'] = Path(row['output_dir'], row['output_name'])
		if row['_outputfile'].exists():
			row['output_name'] = {
			    #'value': '<font color=red>%s</font>' % row['output_name'],
			    'value': row['output_name'],
			    'value_display': '<font color=red>%s</font>' % row['output_name'],
			    'tooltip': ('A file with the same name already exists.\n'
			                'It was created on %s\n'
			                'It will be overwritten unless you move it.')\
			                % row['_outputfile'].created().format('%A, %B %d, %Y, %H:%M')}

	return DATA