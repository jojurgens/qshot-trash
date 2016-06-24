import qshot
import qshot.api as api
import qshot.sql.model as m
from qshot import Path, sdict
if qshot.EXECUTABLE=='maya':
	import pymel.all as p
	import qshot.programs.maya.commands as qmc
	import qshot.programs.maya.sequencer_setup as sequencer_setup


def save_activity(self):
	project, seq, x = self.db_project, self.db_seq, self.db_shots
	#dbshots = dict((x.code,x) for x in shots)
	#shots_in_scene = [x.shotName.get() for x in qmc.getShotNodes()]
	shotdata = []
	for shotName, entry in self.shots.items(): # s = self.shots.values()[0]
		shot_entry = dict((k,entry['data'][k]) for k in ['audio_offset',
		                                                 'audio_path',
		                                                 'endFrame',
		                                                 'currentCamera',
		                                                 'mute',
		                                                 'postHold',
		                                                 'preHold',
		                                                 'scale',
		                                                 'sequenceEndFrame',
		                                                 'sequenceStartFrame',
		                                                 'startFrame',
		                                                 'track',
		                                                 'trackState',
		                                                 'transitionInLength',
		                                                 'transitionInType',
		                                                 'transitionOutLength',
		                                                 'transitionOutType'])
		shot_entry['shot_id'] = entry['entity'].id
		shot_entry['currentCamera'] = str(shot_entry['currentCamera'])
		shotdata.append(shot_entry)

	scenepath = Path(p.sceneName())

	args = dict(code=('Created Maya anim-file for %s/%s'
	                  % (project.code, seq.code)),
	            name          = 'Create Maya anim file',
	            text = ("Created %i shots in %s"
	                    % (len(self.shots), scenepath.str)),
	            group = 'maya_scene_setup',
	            project_id    = project.id,
	            projectname   = project.code,
	            entity_type   = 'Sequence',
	            entity_code   = seq.code,
	            entity_id     = seq.id,
	            sequence_id   = seq.id,
	            sequence_code = seq.code,
	            data = {'filepath': scenepath.str,
	                    'file_saved': scenepath.modified().datetime,
	                    'file_size': scenepath.size_bytes(),
	                    'file_size_kb': scenepath.size_kb(),
	                    'file_size_str': scenepath.size_pretty(),
	                    'shots': shotdata})
	activities = []
	activities.append(m.Activity(**args))

	for shotName, entry in self.shots.items():
		s = entry['entity']
		args.update({
	        'entity_type': 'Shot',
	        'entity_code': s.code,
	        'entity_id': s.id,
	        'shotName': s.code,
	        'shot_code': s.code,
	        'shot_id': s.id})
		activities.append(m.Activity(**args))
	[x.add_to_session() for x in activities]
	m.Activity.commit()
	activities