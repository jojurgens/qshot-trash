import os
from qshot.lib.qpath import Path
from qshot import loggers
import qshot.projectpaths.projectpaths as prp
#if CONFIG.reload_scripts: reload(prp)

def output_name(prefix, name, ext=''):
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
	__logname = 'apps.export_movie.gui.ExportMovieWindow'
	__debug = loggers.register_logger(__logname).debug
	def __init__(self,
	             shots = '',
	             projectname = '',
	             single_file      = None,
	             individual_files = None,
	             output_default   = None,
	             output_custom    = None,
	             output_same      = None,
	             output_parent    = None,
	             output_common    = None,
	             output_dailies   = None,
	             prefix           = None,
	             export_movie     = None,
	             export_audio     = None,
	             audio_gaps       = None,
	             head             = None,
	             tail             = None,
	             subdir           = None,

	             output_custom_path = 'Custom output path not set',

	             run_local=False,
	             ):
		self.__debug('')
		self.__dict__= locals().copy()
		del(self.self)

		self.subdir = self.subdir and '/'+self.subdir or ''

		if self.single_file or len(self.shots)==1:
			# todo: this should be in gui
			if self.output_same or self.output_parent:
				self.output_same = False
				self.output_parent = False
				self.output_common = True

		self.paths = prp.GetImageSequence(self.projectname)

		for s in self.shots:
			s['image_sequence'] = Path(s.get('imseq_path', s.get('image_sequence')))

		self.set_imseq_name()

		self.data = []

		# todo: how to figure out name when drag dropping
		self.data = []
		keys = ['_full_path', 'output_dir', 'output_name_display',
		        'output_name_tooltip', 'output_name', '_outputfile']
		for s in self.shots:
			self.data.append(dict((k, 'ERROR') for k in keys))

		if self.export_audio:
			self.set_audio_paths()
		else:
			self.set_shot_paths()

		if self.single_file and self.data:
			common_name = os.path.commonprefix([d['output_name'] for d in self.data])
			if not self.output_default:
				seqname, step = self.shots[0]['seqname'], self.shots[0]['step']
				if seqname:
					if step:
						name = self.prefix + seqname + '_' + step + '.mov'
						self.__debug('output_name: '+name)
						self.data[0]['output_name'] = name
					else:
						name = output_name(self.prefix, seqname, '.mov')
						self.__debug('output_name: '+name)
						self.data[0]['output_name'] = name
				else:
					name = self.prefix + common_name + '.mov'
					self.__debug('output_name: '+name)
					self.data[0]['output_name'] = name
			# don't show output path for remaining shots when only outputting one
			for i in range(1, len(self.data)):
				self.data[i].update({
					'output_dir': '...',
					'output_name': '...',
				})


		self.set_display_data()

	def set_imseq_name(self):
		self.__debug('')
		for s in self.shots:
			imseq = s['image_sequence'].split('.%')[0].split('%')[0]
##			if '#' in imseq:
##				imseq = Path(imseq.split('#')[0])
##			elif '#' in imseq:
##				imseq = Path(imseq.split('#')[0])
##			else:
##				imseq = Path(imseq).splitnum()[0]
##				#s['imseq_name'] Path(imseq).stem
			#else:
			s['imseq_name'] = os.path.basename(imseq).replace('-beauty','')
			#if self.prefix_parentdir:
			#s['imseq_name'] = imseq.stem.replace('-beauty','')

			# qshot specific
			if s.get('step') and s['step'] not in s['imseq_name']:
				s['imseq_name'] += '_' + s['step']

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
			for i, s in enumerate(self.shots):
				self.__debug('(output_default): %s/%s' \
				             % (s['output_dir'], s['name']+'.mov'))
				self.data[i].update({
					'output_dir': s['output_dir'],
					'output_name': s['name']+'.mov'})
				if self.data[i]['output_name'].endswith('.mov.mov'):
					raise ValueError('.mov.mov')
##							})
##			if self.single_file:
##				for i, s in enumerate(self.shots):
##					args = {'seqname': s['seqname'],
##						    'shotname': s.get('shotname', s.get('name')),
##						    'step': s['step']}
##					path = self.paths.get('movie_sequence', **args)
##
##					self.data[i].update({
##						'output_dir': path.parent + self.subdir,
##						'output_name': self.prefix + path.name
##						})
##			else:
##
##					if s.get('output_dir'):
##						self.data[i]['output_dir'] = s['output_dir']
##					else:
##						args = {'seqname': s.get('seqname'),
##							    'shotname': s.get('shotname', s.get('name')),
##							    'step': s.get('step')}
##
##						path = self.paths.get('movie_shot', **args)
##						self.data[i].update({
##							'output_dir': path.parent + self.subdir,
##							'output_name': self.prefix + s['name'] or path.name
##							})

		elif self.output_same or self.output_parent:
			for i, s in enumerate(self.shots):
				imseq = s['image_sequence']
				#imseqname = s['image_sequence'].stem + '.mov'
				#imseqname = imseq.splitnum()[0].stem.replace('-beauty','') + '.mov'
				imseq_parent = self.output_same and Path(imseq).parent or Path(imseq).parent.parent
				self.data[i].update({
					#'source': self.get_source(s),
					'output_dir': imseq_parent + self.subdir,
					'output_name': output_name(self.prefix, s['imseq_name'], '.mov')
					})

		elif self.output_common:
			imseqs_server = [self.get_server_path(s['image_sequence']).lower() for s in self.shots]
			if len(imseqs_server)==1:
				# just one file - save in same dir as source footage
				common_path = imseqs_server[0].parent
			else:
				# first common parent
				common_path = Path(os.path.commonprefix(imseqs_server))
			if not common_path.exists(): # hack; stops in middle of shotname
				common_path = Path(common_path).parent

			for i, s in enumerate(self.shots):
				self.data[i].update({
					'output_dir': common_path + self.subdir,
					'output_name': output_name(self.prefix, s['imseq_name'], '.mov')
					})

		elif self.output_dailies:
			dailies = self.paths.get_dailies(today=True)

			for i, s in enumerate(self.shots):
				name = s.get('name', s['imseq_name'])
				self.data[i].update({
					'output_dir': dailies + self.subdir,
					'output_name': output_name(self.prefix, name, '.mov')
					})
		elif self.output_custom:
			for i, s in enumerate(self.shots):
				name = s.get('name', s['imseq_name'])
				self.data[i].update({
					'output_dir': self.output_custom_path or 'Custom output path not set',
					'output_name': output_name(self.prefix, name, '.mov')
					})



##	def get_source(self, shot):
##		source = shot['image_sequence']
##		if shot['image_sequence_info']['missing']:
##			source = 'solid,red=.5,green=.5,blue=.5,'
##		return source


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