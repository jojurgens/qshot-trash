




#def highlight_existing_file(row)

##	return
##
##	f_dir = self.gui.field_output_dir
##	#f_name = self.gui.field_output_name
##
##	#shotname = self.shots[0]['name']
##	output_message = ''
##	#first_shot = imseq.splitnum()[0].stem.replace('-beauty','')
##
##	moviepath = self.getValue(self.gui.field_output_dir)
##	moviename = 'anal'#self.getValue(self.gui.field_output_name)
##	highlight_dir = ''
##	highlight_name = ''
##
##	if not DATA:
##		self.VIEW.clear()
##	else:
##		self.updateView(DATA)
##
##	self.setValue(f_dir, moviepath)
##	if moviename:
##		#self.setValue(f_name, moviename)
##		pass
##
##	if output_message:
##		self.gui.output_message.show()
##		self.gui.output_message.setText(output_message)
##	else:
##		self.gui.output_message.hide()
##
##	if output_custom:
####		f_dir.setStyleSheet(highlight_dir)
####		f_name.setStyleSheet(highlight_name)
####		f_dir.setReadOnly(False)
####		f_name.setReadOnly(False)
##		self.gui.browseFolder.setEnabled(True)
##	else:
####		f_dir.setStyleSheet(highlight_dir   and highlight_dir  or 'color: rgb(160,160,160);')
####		f_name.setStyleSheet(highlight_name and highlight_name or 'color: rgb(160,160,160);')
####		f_dir.setReadOnly(True)
####		f_name.setReadOnly(True)
##		self.gui.browseFolder.setDisabled(True)


	#f_dir.textChanged.connect(lambda  x: f_dir.setStyleSheet(''))
	#f_name.textChanged.connect(lambda x: f_name.setStyleSheet(''))

import qshot.config as CONFIG
from qshot.lib.qpath import Path

def get_output_pathsX(self, **kwargs):
##		if kwargs['single_file'] or len(kwargs['shots'])==1:
##			self.getWidget('self.output_same').setEnabled(False)
##			self.getWidget('self.output_parent').setEnabled(False)
##			if self.output_same or self.output_parent:
##				self.output_same = False
##				self.output_parent = False
##				self.output_common = True
##				self.setValue(self.getWidget('self.output_common'), True)
##		#else:
##		#	self.getWidget('self.output_same').setEnabled(True)
##		#	self.getWidget('self.output_parent').setEnabled(True)

	import qshot.programs.rv.gui_output_paths as xpaths
	reload(xpaths)
	kwargs.update({'shots': self.shots})
	kwargs.update({'projectname': self.projectname})
	return xpaths.OutputPaths(**kwargs).data

def get_output_paths(self,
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

                     run_local=False
                     ):
	import qshot.projectpaths.projectpaths as prp
	if CONFIG.reload_scripts: reload(prp)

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

	paths = prp.GetImageSequence(self.projectname)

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
		DATA.append({
            'source': get_source(s),
            'name': s['imseq_name'],
            })

	if output_default:
		if single_file:
			for i, s in enumerate(self.shots):
				args = {'seqname': s['seqname'],
				        'shotname': s.get('shotname', s.get('name')),
				        'step': s['step']}
				if export_audio:
					path = paths.get('audio_sequence', **args)
				else:
					path = paths.get('movie_sequence', **args)

				DATA[i].update({
		            'output_dir': path.parent + subdir,
		            'output_name': prefix + path.name
			        })
		else:
			for i, s in enumerate(self.shots):
				args = {'seqname': s['seqname'],
				        'shotname': s.get('shotname', s.get('name')),
				        'step': s['step']}
				if export_audio:
					path = paths.get_audio_shot(head=head, tail=tail, **args)
				else:
					path = paths.get('movie_shot', **args)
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
				'source': seget_source(s),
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
			datestr = row['_outputfile'].created().format('%A, %B %d, %Y, %H:%M')
			row.update({
			    'output_name_display': '<font color=red>%s</font>' % row['output_name'],
			    'output_name_tooltip': ('A file with the same name already exists.\n'
			                            'It was created on %s\n'
			                            'It will be overwritten unless you move it.')\
			                            % datestr})
		else:
			row.update({'output_name_display': row['output_name'], 'output_name_tooltip':''})

	return DATA