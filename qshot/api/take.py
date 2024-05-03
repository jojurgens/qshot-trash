from __future__ import print_function, absolute_import
from qshot.qsix import basestring

__all__ = ['create_take', 'update_take']

import socket, os
import qshot
import qshot.sql.model as m
if qshot._FEED:
	from qshot.sql.model import Feed as FEEDTABLE
else:
	from qshot.sql.model import Activity as FEEDTABLE

from . import _base as base
from .find import find_one

def get_code(shotname, layer, takenum=1, exposure=1, **swallow):
	return '%s_%s_t%s' % (shotname, layer, takenum)#, exposure)


def _update_or_create_take(take, project=None, shots=None, layer=None, takenum=None,
						   hostname=socket.gethostname().capitalize(),
						   commit=True, **kwargs):
	"""Create a single take if it doesn't exist. If it does, just return it."""
	qshot.RAISE_HELL('_update_or_create_take')
	kwargs.update(locals())
	kwargs.pop('kwargs')
	kwargs.pop('take')

	if isinstance(take, basestring):
		if not project:
			raise qshot.ArgumentError('Need project in order to resolve take by name')
		else:
			project = base.resolve('Project', project)
			take = m.Take.find_by(code=take, project_id=project.id)
	else:
		take = m.Take.find(m.Take.code==take, m.Take.project_id==project.id)

	if take:
		return _update_or_create_take(take, **kwargs)
	else:
		create_take(**kwargs)

def create_take(project, code, slate, shots, layer, takenum,
				hostname=socket.gethostname().capitalize(),
				add_to_session=True, commit=True, return_entity=True,
				**kwargs):

	project = base.resolve('Project', project)
	take = m.Take.find_by(code=code, project_id=project.id)
	if take:
		import qshot
		raise qshot.exc.UniqueNameError('A take named %s already exists' % code)

	if shots:
		shots = base.resolve('Shot', shots, project=project)
		if not isinstance(shots, list):
			shots = [shots]
	else:
		shots = []

	take = m.Take(code, project,
				  shots = shots,
				  layer = layer,
				  takenum = takenum,
				  local_shoot = True, # always True?
				  machine = hostname)
	if add_to_session:
		take.add_to_session()
	update_take(take, commit=False, **kwargs)

	if slate:
		from .slate import _set_name_and_count_columns
		slate = base.resolve('Slate', slate)
		slate._API_UPDATE_SLATE = True
		slate.takes.append(take)
		_set_name_and_count_columns(slate, 'takes', commit=False)
		del slate._API_UPDATE_SLATE

	if commit:
		take.commit()

	# Add 'take_created' activity
	_take_created_activity(hostname, layer, takenum, kwargs, code, project, take, shots, commit=commit)

	if return_entity:
		return find_one('Take', id=take.id)

	return take


def update_take(take, commit=True, **kwargs):
	if not isinstance(take, m.Take):
		take = base.resolve('Take', take)

	changed = []
	for k, v in kwargs.items():
		if not hasattr(take, k):
			qshot.RAISE_HELL('Unknown column on Take: %s' % k)
		current_value = getattr(take, k)
		if v != qshot.NULL and v != current_value:
			if v in ('', None) and current_value in ('', None):
				continue
			##try:
			##	if v != getattr(take, k):
			##		print 'Update %s' % take, " > %s = '%s' (was '%s')" % (k, v, getattr(take, k))
			##except:
			##	pass
			changed.append([take, k, v])
			setattr(take, k, v)

	if take.shots:
		take.shotname = take.shots[0].code
	else:
		take.shotname = ''

	if commit:
		take.commit()

	return take

def _take_created_activity(hostname, layer, takenum, kwargs, code, project, take, shots, commit=True):
	username = qshot.LoggedInUser.name
	if not username:
		activity.created_by_str = hostname
		username = hostname
		text = 'Created on %s' % hostname
	else:
		text = 'Created by %s on %s' % (username, hostname)

	data = {'layer': layer, 'takenum': takenum, 'lens': kwargs.get('lens'), 'machine': hostname}
	data['qshot_environment'] = qshot.get_environment(sys_path=False)

	activity = FEEDTABLE('Created Take: %s/%s/%i' % (project.code, code, shots[0].id),
						name = 'Created Take: %s, take %s' % (data['layer'],data['takenum']),
						project_id = project.id,
						projectname = project.code,
						shotname = shots[0].code,
						shot_id = shots[0].id,
						take_code = take.code,
						take_id = take.id,
						entity_code = take.code,
						entity_type = 'Take',
						entity_id = take.id,
						group = 'take_created',
						text = text,
						data = data)
	activity.created_by_str = username
	activity.add_to_session()
	if commit:
		activity.commit()
	return activity


def get_master_version(take):
	master_versions = [x for x in take.versions  if x.master]
	return api.version.sort_by_step(master_versions)[-1]