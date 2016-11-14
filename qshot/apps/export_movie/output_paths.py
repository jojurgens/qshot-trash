import os
from qshot.lib.qpath import Path
from qshot.lib.helpers import str_safe
from qshot.loggers import get_logname, register_logger
_LOGNAME = 'mov.output_paths'

import qshot.projectpaths.projectpaths as prp
import qshot.projectpaths._deprecated

def get_output_name(prefix, item, ext=''):
	name = item['imseq_name']
	for x in ('.','_','-'):
		i = 0
		while name.endswith(x) and i < 10:
			name = name[:-1]
			i += 1
		while name.startswith(x) and i < 10:
			name = name[:-1]
			i += 1
	return prefix + name + ext


class OutputPaths(object):
	__debug = register_logger(_LOGNAME+'.OutputPaths').debug
	def __init__(self,
	             shots = None,
	             shots_selected = None,
	             projectname = '',
	             single_file       = None,
	             individual_files  = None,
	             output_default    = None,
	             output_custom     = None,
	             output_same       = None,
	             output_parent     = None,
	             output_common     = None,
	             output_dailies    = None,
	             prefix            = None,
	             prefix_parentdir = None,
	             export_movie      = None,
	             export_audio      = None,
	             audio_gaps        = None,
	             head              = None,
	             tail              = None,
	             subdir            = None,
	             #sequence_output   = None,
	             #sequence_filename = None,
	             output_custom_path = 'Custom output path not set',
	             run_local=False,
	             ):
		self.__debug('')
		prefix = prefix or ''
		self.__dict__= locals().copy()
		del(self.self)

		self.subdir = self.subdir and '/'+self.subdir or ''

		"""# this makes no sense, man
		if self.single_file or len(self.shots)==1:
			# todo: this should be in gui
			if self.output_same or self.output_parent:
				self.output_same = False
				self.output_parent = False
				self.output_common = True
		"""
		if self.single_file or len(self.shots)==1:
			# todo: this should be in gui
			if self.output_common:
				self.output_parent = True

##		self.paths = prp.GetImageSequence(self.projectname)
		if self.projectname != 'PROJECT':
			self.paths = prp.ProjectPaths(self.projectname)

		for s in self.shots:
			s['image_sequence'] = Path(s.get('imseq_path', s.get('image_sequence')))

		self.set_imseq_name()

		self.data = []

		# todo: how to figure out name when drag dropping
		self.data = []
##		keys = ['_full_path', 'output_dir', 'output_name_display',
##		        'output_name_tooltip', 'output_name', '_outputfile']
##		for s in self.shots:
##			self.data.append(dict((k, 'MY ASS IS BLEEDING') for k in keys))

		if self.export_audio:
			self.set_audio_paths()
		else:
			self.set_shot_paths()

		if self.single_file and self.data:
			self._set_sequence_shitbang()
		else:
			self.set_display_data()


	def set_imseq_name(self):
		self.__debug('')
		for s in self.shots:
			imseq = s['image_sequence']
			if imseq.ext[1:].lower() in ('mov','mp4','m4v','avi'):
				name = imseq.stem
			elif '.%' in s['image_sequence']:
				name = s['image_sequence'].name.split('.%')[0].split('%')[0]
			elif '#' in s['image_sequence']:
				name = s['image_sequence'].name.split('#')[0]
				#name = s['image_sequence']
			else:
				name = imseq.splitnum()[0].name
				if name.endswith('.'):
					name = name[:-1]

			# qshot specific
			if s.get('step') and s['step'] not in name:
				name += '_' + s['step']

			if self.prefix_parentdir:
				name = imseq.parent.name + '_' + name

			s['imseq_name'] = name.replace('-beauty','')


	def set_audio_paths(self):
		self.__debug('')

		for i, s in enumerate(self.shots):
			args = {'seqname': s['seqname'],
			        'shotname': s.get('shotname', s.get('name')),
			        'step': s['step']}

			if self.single_file:
				path = self.paths.get('audio_sequence', **args)
				if i>1:
					# already added to first one
					break
			else:
				path = self.paths.get_audio_shot(head=self.head, tail=self.tail, **args)

			self.data[i].update({
		            'output_dir': path.parent + self.subdir,
		            'output_name': self.prefix + path.name
		            })


	def set_shot_paths(self):
		self.__debug('')

		if self.output_default:
			self._set_default_path()

		elif self.output_same or self.output_parent:
			self._set_same_or_parent_path()

		elif self.output_common:
			self._set_common_path()

		elif self.output_dailies:
			self._set_dailies_path()

		elif self.output_custom:
			self._set_custom_path()


	def _set_default_path(self):
		if self.single_file:
##			self.data = {}
			for i, s in enumerate(self.shots):
				self.data.append({})
			return
		else:
			for i, s in enumerate(self.shots):
				if 'step' not in s:
					self.data.append({
						    'output_dir': 'Step not specified',
						    'output_name': 'Step not specified'})
				else:
					args = {'what':    'movie_shot',
						    'seqname':  s['seqname'],
						    'shotname': s['code'],
						    #'version':  s['version'],
						    'step':     s['step']}
					if s['step'] in ('resize','denoise','cleanup'):
						args['step'] = 'comp'

					path = self.paths.get(**args)
					path_name = path.name
					if s['step'] not in ('resize','denoise','cleanup'):
						# solan what the fuckbang
						path_name = path_name.replace('.mov', '_%s.mov'%s['version'])

					self.data.append({
						    'output_dir': path.parent + self.subdir,
						    'output_name': self.prefix + path_name})

	def _set_same_or_parent_path(self):
		for i, s in enumerate(self.shots):
			imseq = s['image_sequence']
			imseq_parent = self.output_same and Path(imseq).parent or Path(imseq).parent.parent
			self.data.append({
		        'output_dir': imseq_parent + self.subdir,
		        'output_name': get_output_name(self.prefix, s, '.mov')
		        })

	def _set_common_path(self):
		for i, s in enumerate(self.shots):
			imseqs_server = [self.get_server_path(s['image_sequence']).lower() for s in self.shots]
			if len(imseqs_server)==1:
				# just one file - save in same dir as source footage
				common_path = imseqs_server[0].parent
			else:
				# first common parent
				common_path = Path(os.path.commonprefix(imseqs_server))
			if not common_path.exists(): # hack; stops in middle of shotname
				common_path = Path(common_path).parent

			self.data.append({
		        'output_dir': common_path + self.subdir,
		        'output_name': get_output_name(self.prefix, s, '.mov')
		        })

	def _set_dailies_path(self):
		dailies = self.paths.get_dailies(today=True)
		for i, s in enumerate(self.shots):
			name = s.get('name', s['imseq_name'])
			self.data.append({
		        'output_dir': dailies + self.subdir,
		        'output_name': get_output_name(self.prefix, s, '.mov')
		        })

	def _set_custom_path(self):
		for i, s in enumerate(self.shots):
			name = s.get('name', s['imseq_name'])
			self.data.append({
		        'output_dir': self.output_custom_path or 'Custom output path not set',
		        'output_name': get_output_name(self.prefix, s, '.mov')
		        })


	def get_server_path(self, pth):
		self.__debug('')
		if pth.lower().startswith('c:/qvisten_sync'):
			pth = pth.replace('c:/qvisten_sync/', '') # todo: move to config
			pth = pth[0] + ':' + pth[1:]
		return Path(pth)


	def set_display_data(self):
		self.__debug('')
		for row in self.data:
##			if row['output_name']=='...':
##				continue
			## replace any output self.paths to local sync folder with server version
			#row['output_dir'] = self.get_server_path(row['output_dir'])

			row['_outputfile'] = row['_full_path'] = Path(row['output_dir'], row['output_name'])
			if row['_outputfile'].exists():
				datestr = row['_outputfile'].created().format('%A, %B %d, %Y, %H:%M')
				row.update({
					'output_name_display': '<font color=red>%s</font>' % row['output_name'],
					'output_name_tooltip': ('A file with the same name already exists.\n'
					                        'It was created on %s\n'
					                        'It will be overwritten unless you move it.')\
					                        % datestr})
			else:
				row.update({'output_name_display': row['output_name'], 'output_name_tooltip':''})


	# --------------------------------------------------------------------------

	def get_step_from_filename(self, data):
		for step in ('block','anim','light','render'):
			if all([step in d['output_name'] for d in data]):
				return step


	def get_sequence_from_filename(self, data):
		names = [d['output_name'] for d in data if d['output_name'].startswith('q')]
		seqnames = []
		for name in names:
			splat = Path(name).stem.split('_')
			if len(splat)>2 and splat[0].startswith('q'):
				seqnames.append(splat[0])
		seqnames = list(set(seqnames))
		if len(seqnames)==1:
			return seqnames[0]


	def _set_sequence_shitbang(self):
		common_path, name = '', ''

		if self.output_default:
			if all(s['seqname']==self.shots[0]['seqname'] for s in self.shots):
				args = {'what':    'movie_sequence',
				        'seqname': self.shots[0]['seqname'],
				        'step':    self.shots[0]['step']}
				path = self.paths.get(**args)
				common_path = path.parent
				name = path.name

		if not common_path:
			shots = self.shots_selected or self.shots
			#filenames = [s['
			for i, d in enumerate(self.data):
				d['shot'] = self.shots[i]
				d['selected'] = self.shots[i] in self.shots_selected

			data = self.data
			if self.shots_selected:
				data = [d for d in self.data if d['selected']]


			try:
				common_path = os.path.commonprefix([d['output_dir'] for d in data])
				common_name = os.path.commonprefix([d['output_name'] for d in data])
			except:
				common_path = 'PATH'
				common_name = 'NAME'

			try:
				seqname = self.get_sequence_from_filename(data)
			except:
				seqname = ''

			try:
				step    = self.get_step_from_filename(data)
			except:
				seqname = ''


			if seqname and step:
				name = '%s_%s' % (seqname, step)
			elif seqname:
				name = seqname
			else:
				name = common_name

		for i, d in enumerate(self.data):
			self.data[i] = {
		        'output_dir': '...',
		        'output_name': '...'
		    }
		self.data[0].update({'output_dir': common_path,
	                        'output_name':name})
		self.sequence_path = common_path
		self.sequence_filename = name
