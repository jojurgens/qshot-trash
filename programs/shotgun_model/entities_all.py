from entity_core_shotgun import ShotgunEntity, ShotgunEntityList
import entities_shared as shared


class _ProjectLinkedMixin(object):

	def get_asset(self, code=None, fields=None, **kwargs):
		'''Returns a single ``Asset`` with name ``code``. The asset must
        be linked to current project.'''
		return self.get_linked_entity('Asset', code, fields, **kwargs)

	def get_assets(self, filters=None, fields=None, **kwargs):
		'''Returns ``AssetList`` of assets linked to this project.'''
		return self.get_linked_entities('Asset', '', 'project', filters, fields, **kwargs)

	def get_attachment(self, code=None, fields=None, **kwargs):
		'''Returns a single ``Attachment`` with name ``code``. The attachment must
        be linked to current project.'''
		return self.get_linked_entity('Attachment', code, fields, **kwargs)

	def get_attachments(self, filters=None, fields=None, **kwargs):
		'''Returns ``AttachmentList`` of attachments linked to this project.'''
		return self.get_linked_entities('Attachment', '', 'project', filters, fields, **kwargs)

	def get_cut(self, code=None, fields=None, **kwargs):
		'''Returns a single ``Cut`` with name ``code``. The cut must
        be linked to current project.'''
		return self.get_linked_entity('Cut', code, fields, **kwargs)

	def get_cuts(self, filters=None, fields=None, **kwargs):
		'''Returns ``CutList`` of cuts linked to this project.'''
		return self.get_linked_entities('Cut', '', 'project', filters, fields, **kwargs)

	def get_element(self, code=None, fields=None, **kwargs):
		'''Returns a single ``Element`` with name ``code``. The element must
        be linked to current project.'''
		return self.get_linked_entity('Element', code, fields, **kwargs)

	def get_elements(self, filters=None, fields=None, **kwargs):
		'''Returns ``ElementList`` of elements linked to this project.'''
		return self.get_linked_entities('Element', '', 'project', filters, fields, **kwargs)

	def get_note(self, code=None, fields=None, **kwargs):
		'''Returns a single ``Note`` with name ``code``. The note must
        be linked to current project.'''
		return self.get_linked_entity('Note', code, fields, **kwargs)

	def get_notes(self, filters=None, fields=None, **kwargs):
		'''Returns ``NoteList`` of notes linked to this project.'''
		return self.get_linked_entities('Note', '', 'project', filters, fields, **kwargs)

	def get_physicalasset(self, code=None, fields=None, **kwargs):
		'''Returns a single ``PhysicalAsset`` with name ``code``. The physicalasset must
        be linked to current project.'''
		return self.get_linked_entity('PhysicalAsset', code, fields, **kwargs)

	def get_physicalassets(self, filters=None, fields=None, **kwargs):
		'''Returns ``PhysicalAssetList`` of physicalassets linked to this project.'''
		return self.get_linked_entities('PhysicalAsset', '', 'project', filters, fields, **kwargs)

	def get_performer(self, code=None, fields=None, **kwargs):
		'''Returns a single ``Performer`` with name ``code``. The performer must
        be linked to current project.'''
		return self.get_linked_entity('Performer', code, fields, **kwargs)

	def get_performers(self, filters=None, fields=None, **kwargs):
		'''Returns ``PerformerList`` of performers linked to this project.'''
		return self.get_linked_entities('Performer', '', 'project', filters, fields, **kwargs)

	def get_scene(self, code=None, fields=None, **kwargs):
		'''Returns a single ``Scene`` with name ``code``. The scene must
        be linked to current project.'''
		return self.get_linked_entity('Scene', code, fields, **kwargs)

	def get_scenes(self, filters=None, fields=None, **kwargs):
		'''Returns ``SceneList`` of scenes linked to this project.'''
		return self.get_linked_entities('Scene', '', 'project', filters, fields, **kwargs)

	def get_sequence(self, code=None, fields=None, **kwargs):
		'''Returns a single ``Sequence`` with name ``code``. The sequence must
        be linked to current project.'''
		return self.get_linked_entity('Sequence', code, fields, **kwargs)

	def get_sequences(self, filters=None, fields=None, **kwargs):
		'''Returns ``SequenceList`` of sequences linked to this project.'''
		return self.get_linked_entities('Sequence', '', 'project', filters, fields, **kwargs)

	def get_slate(self, code=None, fields=None, **kwargs):
		'''Returns a single ``Slate`` with name ``code``. The slate must
        be linked to current project.'''
		return self.get_linked_entity('Slate', code, fields, **kwargs)

	def get_slates(self, filters=None, fields=None, **kwargs):
		'''Returns ``SlateList`` of slates linked to this project.'''
		return self.get_linked_entities('Slate', '', 'project', filters, fields, **kwargs)

	def get_shot(self, code=None, fields=None, **kwargs):
		'''Returns a single ``Shot`` with name ``code``. The shot must
        be linked to current project.'''
		return self.get_linked_entity('Shot', code, fields, **kwargs)

	def get_shots(self, filters=None, fields=None, **kwargs):
		'''Returns ``ShotList`` of shots linked to this project.'''
		return self.get_linked_entities('Shot', '', 'project', filters, fields, **kwargs)

	def get_task(self, code=None, fields=None, **kwargs):
		'''Returns a single ``Task`` with name ``code``. The task must
        be linked to current project.'''
		return self.get_linked_entity('Task', code, fields, **kwargs)

	def get_tasks(self, filters=None, fields=None, **kwargs):
		'''Returns ``TaskList`` of tasks linked to this project.'''
		return self.get_linked_entities('Task', '', 'project', filters, fields, **kwargs)

	def get_version(self, code=None, fields=None, **kwargs):
		'''Returns a single ``Version`` with name ``code``. The version must
        be linked to current project.'''
		return self.get_linked_entity('Version', code, fields, **kwargs)

	def get_versions(self, filters=None, fields=None, **kwargs):
		'''Returns ``VersionList`` of versions linked to this project.'''
		return self.get_linked_entities('Version', '', 'project', filters, fields, **kwargs)

class ApiUser(ShotgunEntity):
	type = 'ApiUser'

class ApiUserList(ShotgunEntityList):
	type = 'ApiUser'
	entity_class = ApiUser

class Asset(ShotgunEntity):
	type = 'Asset'

class AssetList(ShotgunEntityList):
	type = 'Asset'
	entity_class = Asset
	get_shots = shared.get_shots
	get_assets = shared.get_assets
	get_tasks = shared.get_tasks
	get_notes = shared.get_notes

class Attachment(ShotgunEntity):
	type = 'Attachment'

class AttachmentList(ShotgunEntityList):
	type = 'Attachment'
	entity_class = Attachment
	get_tasks = shared.get_tasks
	get_notes = shared.get_notes

class Cut(ShotgunEntity):
	type = 'Cut'

class CutList(ShotgunEntityList):
	type = 'Cut'
	entity_class = Cut

class Element(ShotgunEntity):
	type = 'Element'

class ElementList(ShotgunEntityList):
	type = 'Element'
	entity_class = Element
	get_shots = shared.get_shots
	get_assets = shared.get_assets
	get_tasks = shared.get_tasks
	get_notes = shared.get_notes

class Group(ShotgunEntity):
	type = 'Group'

class GroupList(ShotgunEntityList):
	type = 'Group'
	entity_class = Group

class HumanUser(ShotgunEntity):
	type = 'HumanUser'

class HumanUserList(ShotgunEntityList):
	type = 'HumanUser'
	entity_class = HumanUser

class LocalStorage(ShotgunEntity):
	type = 'LocalStorage'

class LocalStorageList(ShotgunEntityList):
	type = 'LocalStorage'
	entity_class = LocalStorage

class Note(ShotgunEntity):
	type = 'Note'

class NoteList(ShotgunEntityList):
	type = 'Note'
	entity_class = Note
	get_tasks = shared.get_tasks

class PhysicalAsset(ShotgunEntity):
	type = 'PhysicalAsset'

class PhysicalAssetList(ShotgunEntityList):
	type = 'PhysicalAsset'
	entity_class = PhysicalAsset

class Performer(ShotgunEntity):
	type = 'Performer'

class PerformerList(ShotgunEntityList):
	type = 'Performer'
	entity_class = Performer
	get_tasks = shared.get_tasks
	get_notes = shared.get_notes

class Project(ShotgunEntity):
	type = 'Project'

class ProjectList(ShotgunEntityList):
	type = 'Project'
	entity_class = Project
	get_tasks = shared.get_tasks

class Scene(ShotgunEntity):
	type = 'Scene'

class SceneList(ShotgunEntityList):
	type = 'Scene'
	entity_class = Scene
	get_shots = shared.get_shots
	get_assets = shared.get_assets
	get_tasks = shared.get_tasks
	get_notes = shared.get_notes

class Sequence(ShotgunEntity):
	type = 'Sequence'

class SequenceList(ShotgunEntityList):
	type = 'Sequence'
	entity_class = Sequence
	get_shots = shared.get_shots
	get_assets = shared.get_assets
	get_tasks = shared.get_tasks
	get_notes = shared.get_notes

class Slate(ShotgunEntity):
	type = 'Slate'

class SlateList(ShotgunEntityList):
	type = 'Slate'
	entity_class = Slate

class Shot(ShotgunEntity):
	type = 'Shot'

class ShotList(ShotgunEntityList):
	type = 'Shot'
	entity_class = Shot
	get_shots = shared.get_shots
	get_assets = shared.get_assets
	get_tasks = shared.get_tasks
	get_notes = shared.get_notes

class Status(ShotgunEntity):
	type = 'Status'

class StatusList(ShotgunEntityList):
	type = 'Status'
	entity_class = Status

class Step(ShotgunEntity):
	type = 'Step'

class StepList(ShotgunEntityList):
	type = 'Step'
	entity_class = Step

class Task(ShotgunEntity):
	type = 'Task'

class TaskList(ShotgunEntityList):
	type = 'Task'
	entity_class = Task
	get_notes = shared.get_notes

class Version(ShotgunEntity):
	type = 'Version'

class VersionList(ShotgunEntityList):
	type = 'Version'
	entity_class = Version
	get_tasks = shared.get_tasks
	get_notes = shared.get_notes

CLASSES = {
	'entity': {
		'ApiUser': ApiUser,
		'Asset': Asset,
		'Attachment': Attachment,
		'Cut': Cut,
		'Element': Element,
		'Group': Group,
		'HumanUser': HumanUser,
		'LocalStorage': LocalStorage,
		'Note': Note,
		'PhysicalAsset': PhysicalAsset,
		'Performer': Performer,
		'Project': Project,
		'Scene': Scene,
		'Sequence': Sequence,
		'Slate': Slate,
		'Shot': Shot,
		'Status': Status,
		'Step': Step,
		'Task': Task,
		'Version': Version,
		},
	'entity_list': {
		'ApiUser': ApiUserList,
		'Asset': AssetList,
		'Attachment': AttachmentList,
		'Cut': CutList,
		'Element': ElementList,
		'Group': GroupList,
		'HumanUser': HumanUserList,
		'LocalStorage': LocalStorageList,
		'Note': NoteList,
		'PhysicalAsset': PhysicalAssetList,
		'Performer': PerformerList,
		'Project': ProjectList,
		'Scene': SceneList,
		'Sequence': SequenceList,
		'Slate': SlateList,
		'Shot': ShotList,
		'Status': StatusList,
		'Step': StepList,
		'Task': TaskList,
		'Version': VersionList,
		}
}