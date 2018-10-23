import qshot
from qshot.editorial import export_audio as export_audio
from qshot.sql.model import Project, Sequence, Shot

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))


class ExportAudio(object):
	def __init__(self, app, project=None, sequence=None, shots=None, paths=None):
		self.app = app
		self.paths = paths or app.paths

		from app import ImportEdlApp
		isinstance(app, ImportEdlApp)

		self.result = None
		assert isinstance(project, Project)
		assert isinstance(sequence, Sequence)
		assert isinstance(shots[0], Shot)
		self.project, self.sequence, self.shots = project, sequence, shots
##		if isinstance(project, basestring):
##			self.project = Project.find_one(Project.code==project)
##
##			self.sequence = Sequence.find_one(Sequence.project==self.project,
##						                      Sequence.code==sequence)
##
##			self.shots = Shot.find(Shot.sequence==self.sequence)
##			#self.shots = dict((s.code,s) for s in self.shots)
##		elif all([project, sequence, shots]):
##			self.project, self.sequence, self.shots = project, sequence, shots
##		else:
##			self.project, self.sequence, self.shots = app.importer.project, app.importer.sequence, app.importer.shots_all


##		self.import_dir = import_dir
##
##		self.paths = self.app.get_editpaths(self.project.code, self.sequence.code,
##				                            import_dir,
##				                            custom_edit_name=False,
##				                            path_overrides = {'mov': path_movie,
##				                                              'wav': path_audio,
##				                                              'edl': path_edl},
##				                            version = version)
##

	def _repr_html_(self, data=None):
		if not self.result:
			return repr(self)
		return self._AudioExportResult(self.result)._repr_html_()

	def preview(self):
		result = self.execute(skip_existing=True, overwrite=False,
				              dry_run=True, verbosity=0)
		self.result = []
		return result

	def execute(self, skip_existing=True, overwrite=False, dry_run=False, verbosity=1, save_db=True):
		print('Exporting audio from %s' % self.paths.audio)
		self.result = []
		fps = self.project.fps or qshot.constants.FPS_DEFAULT
		for s in self.shots: # s= se
			args = {
			    'audio_seq':     self.paths.audio,
			    'audio_shot':    self.paths.audio_output.replace('SHOTNAME', s.code),
			    'shot_start':    s.edit_in,
			    'shot_end':      s.edit_out+1,
			    #'length_audio':  s.cut_duration,
			    'fps':           fps,
			    'audio_offset':  (float(s.edit_in) / fps * -1) if s.edit_in else 0,
			    'overwrite':     overwrite,
			    'skip_existing': skip_existing,
			    'dry_run':       dry_run
			}

			##if verbosity==1:
			print("Export audio for %s to '%s'" % (s.code, args['audio_shot']))
			LOG.info("Export audio for %s to '%s'" % (s.code, args['audio_shot']))
			LOG.debug('    Source: %s' % args['audio_seq'])
			LOG.debug('    Dest: "{audio_shot}", {shot_start}-{shot_end}'.format(**args))
			LOG.debug('    Length: %s, Audio offset: %s' % (s.cut_duration, args['audio_offset']))
			##elif verbosity==2:
			##	LOG.info(('EXPORTING "{audio_shot}" - {shot_start}-{shot_end}'
			##	          ' (length: {length} - audio_offset: {audio_offset}').format(length=s.cut_durationm **args))
			##	args['print_'] = True

			export_result = self.export_shot(**args)

			if dry_run:
				export_result['id'] = None
			elif save_db and export_result['result']:
				audio_record, activity = \
				    export_audio._create_audiofile_db_record(s, export_result, commit=True)
				export_result['id'] = audio_record.id
				self.result.append(audio_record)
		if dry_run:
			LOG.warn('`dry_run` is True. Nothing has been changed')
		return self._AudioExportResult(self.result)

	def export_shot(self, audio_seq='', audio_shot='',
		            shot_start=None, shot_end=None, audio_offset=None, fps=None,
		            skip_existing=True, overwrite=False,
		            callback=None, dry_run=False):
		args = locals().copy(); del(args['self'])
		return export_audio.export_shot_audio(**args)

	class _AudioExportResult(object):
		def __init__(self, data):
			self.data = data

		def _repr_html_(self):
			import jinja2
			#headers = ['id','shotname','start','end','fps','audio_offset',
			#		   'result','result_message','audio_shot']
			headers = ['id','shot_id','length','offset_microseconds', 'path_base']

			#data = data or self.result
			data = [[row[k] for k in headers] for row in self.data]

			html = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
			html = html.render(headers=headers, rows=data)
			return html

"""
**`projectname, seqname, shots`**: The stuff.

**`sequence_audio`**: Path to the wav file. If not specified, uses whatever has been set on the shot records - either by `ImportSequence`, or manually in Qshot.

**`overwrite`**: Overwrite existing wav files. If both `skip_existing` and ``overwrite`` are `False`, an Exception will be raised.

**`callback`**: A callable that will be executed for each wav that is created.

**`opendir`**: Open the folder that we're exporting to.
"""