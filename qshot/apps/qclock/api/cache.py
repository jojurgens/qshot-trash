from __future__ import print_function

from .filemaker import execute_fm_query

class Cache(object):
	_fm_activities = None
	_fm_users = None
	_fm_projects = None
	_qs_users = None
	_qs_projects = None

	@classmethod
	def get(cls, what, id_):
		if not what.endswith('s'):
			what += 's'
		data = {x['id']: x for x in getattr(cls, what)()}
		return data[id_]

	@classmethod
	def refresh(cls):
		for k in dir(cls):
			if k.startswith('_qs') or k.startswith('_qs'):
				setattr(cls, k, None)

	@classmethod
	def fm_activities(cls):
		if not cls._fm_activities:
			from . import qore_activities
	#querystr = ('SELECT id, Name, label, number, ended_task, project_id,'
	#            ' category_label, qs_entity_type, qs_asset_type, qs_step'
	#            ' FROM qa_activities ORDER BY Name')
			cls._fm_activities = qore_activities.get_fm_activity_hours()
		return cls._fm_activities

	@classmethod
	def fm_qshot_activities(cls):
		activity_dict = {}
		for ac in cls.fm_activities():
			if ac['qs_entity_type'] and ac['qs_step']:
				key = (ac['qs_entity_type'].lower(),
				       ac['qs_step'].lower(),
				       (ac['qs_asset_type'] or '').lower(),
				       ac['project_id'])
				if ac['qs_entity_type']:
					activity_dict[key] = ac
		return activity_dict

CACHE = Cache()


