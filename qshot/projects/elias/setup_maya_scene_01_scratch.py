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
		#try:
		shot_entry['shot_id'] = entry['entity']['id']
		#except:
		#	shot_entry['shot_id'] = self.db_shots._by_code_[entry['data']['shotName']]
		shot_entry['currentCamera'] = shot_entry['currentCamera'].name()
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
	            #user_name     = qshot.LoggedInUser.name,
	            created_by_id  = qshot.LoggedInUser.id, # BUGFIX ALERT!
	            data = {'qshot_version': qshot.__detailed_version__,
	                    'file_path':     scenepath.str,
	                    'file_saved':    scenepath.modified().datetime,
	                    'file_size':     scenepath.size_bytes(),
	                    'file_size_kb':  scenepath.size_kb(),
	                    'file_size_str': scenepath.size_pretty(),
	                    'maya_image_format': p.getAttr('defaultRenderGlobals.imageFormat'),
	                    'maya_padding':      p.getAttr('defaultRenderGlobals.extensionPadding'),
	                    'maya_resolution':  (p.getAttr('defaultResolution.width'),
	                                         p.getAttr('defaultResolution.height')),
	                    'shots':         shotdata})

	activities = []
	ac = m.Activity(**args)
	activities.append(ac)

	for shotName, entry in self.shots.items():
		s = entry['entity']
		args.update({
	        'entity_type': 'Shot',
	        'entity_code': s.code,
	        'entity_id':   s.id,
	        'shotname':    s.code,
	        'shot_code':   s.code,
	        'shot_id':     s.id})
		ac = m.Activity(**args)
		activities.append(ac)

	[x.add_to_session() for x in activities]
	m.Activity.commit()
	return activities