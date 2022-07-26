"""::

import qshot
import pymel.all as p
import qshot.programs.maya.commands as qmc
import qshot.programs.maya.sequencer_setup as sequencer_setup
import qshot.projects.elias.setup_maya_scene_01 as setup_maya_scene_01
print 'mysql_hostname: %s:%s - user: %s' % (qshot.database_config.hostname,
											qshot.database_config._mysql_port,
                                            qshot.database_config._mysql_user)

reload(setup_maya_scene_01) # ok
setup = setup_maya_scene_01.SetupScene('elias','q002.0')
setup.import_shot_audio(1)
setup.add_qshot_info()
setup.save_activity()

"""
from __future__ import print_function
import os
import qshot
from qshot.qsix import reload
qshot._QGRID_ENTITY = True
import qshot.api as api
from qshot import Path, sdict
print('mysql_hostname: %s:%s - user: %s' % (qshot.database_config.hostname,
											qshot.database_config._mysql_port,
                                            qshot.database_config._mysql_user))
if qshot.EXECUTABLE=='maya':
	import pymel.all as p
	import qshot.programs.maya.commands as qmc
	import qshot.programs.maya.sequencer_setup as sequencer_setup

class SetupScene(object):
	def __init__(self, projectname, seqname, lazy=False):
		self.projectname = projectname
		self.seqname = seqname
		self.shots = sdict(dict((x['shotName'], {'data':   x,
		                                         'entity': None,
		                                         'audio': None,
		                                         'node':   x.pop('shotNode')})
		                        for x in qmc.getAllShotData()))
		if not lazy:
			self.db_project, self.db_seq, self.db_shots = self._get_entities(projectname, seqname)
			for s in self.db_shots:
				shotdata = self.shots.get(s.code)
				if shotdata:
					shotdata['entity'] = s
		for s in self.shots.values():
			print(s['entity'], s['node'])

	def _get_entities(self, projectname, seqname):
		qshot._QGRID_ENTITY = True
		project  = api.find_one('Project', code=projectname)
		seq      = api.find_one('Sequence', code=seqname, project=projectname)
		shots    = seq.shots
		return project, seq, shots

	def import_shot_audio(self, audio_version, delete_audio=False):
		if delete_audio:
			p.delete(p.ls(type='audio'))
		for shotName, shotdata in self.shots.items():
			# Oh man, the utter stupidity of this. Should use Qshot's qaudio data,
			# or at least the standard template
			audio_path = ('%s/footage/%s/audio/%s_v%03d.wav'
			            % (os.getenv('PROJECTDIR'), self.db_seq.code, shotName, audio_version))
			audio_exists = Path(audio_path).exists()

			if audio_exists:
				audioNode = p.importFile(audio_path, returnNewNodes=True)
				if not audioNode:
					# probably exists in scene already, deal with it later
					continue
				audioNode = audioNode[0]
				audioNode.rename(shotName.replace('.0','').replace('.','_')+'_audio')
				p.connectAttr(shotdata['node'].startFrame, audioNode.offset)
				shotdata['audio'] = audioNode
			else:
				print('Could not find',audio_path)
				shotdata['audio'] = None

		new_shotdata = dict((x['shotName'], x) for x in qmc.getAllShotData())
		for shotName, shotData in self.shots.items():
			shotData['data'] = new_shotdata[shotName]

		#p.fileInfo['audio_pipeline'] = 3
		#self._addInfo('audio_pipeline', 3, 'long')

	def _addInfo(self, key, value, dataType):
		def addAttr(node, **kwargs):
			if not p.attributeQuery(key, n=node, ex=True):
				p.addAttr(node, **kwargs)
			else:
				p.setAttr(node+'.'+key, lock=False)


		if dataType=='string':
			addAttr(self.qshotNode, ln=key, dt=dataType)
		else:
			addAttr(self.qshotNode, ln=key, at=dataType)
			p.setAttr(self.qshotNode+'.'+key, channelBox=True)

		p.setAttr(self.qshotNode+'.'+key, value)
		p.setAttr(self.qshotNode+'.'+key, lock=True)
		p.fileInfo['qs_'+key] = value


	def add_qshot_info(self):
		project, seq, shots = self.db_project, self.db_seq, self.db_shots
		shots_in_scene = [x.shotName.get() for x in qmc.getShotNodes()]

		if p.objExists('_qshot'):
			self.qshotNode = p.PyNode('_qshot')
		else:
			self.qshotNode = p.createNode('transform', n='_qshot')

		self._addInfo('qshot_version_scene_setup',
		              qshot.__detailed_version__.strip(), 'string')

		self._addInfo('audio_pipeline', 3, 'long')
		self._addInfo('projectname', project.code, 'string')
		self._addInfo('project_id', project.id, 'long')
		self._addInfo('seqname', seq.code, 'string')
		self._addInfo('sequence_id', seq.id, 'long')
		#p.lockNode(self.qshotNode)
		return self.qshotNode


	def save_activity(self):
		import setup_maya_scene_01_scratch
		reload(setup_maya_scene_01_scratch) # ok
		setup_maya_scene_01_scratch.save_activity(self)