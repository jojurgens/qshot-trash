"""Exlusive collections of entities. Each entity can belong to ONE group"""

import qshot
import qshot.sql.model as m
import db
import _base as base


##def create_light_setup(project, code, time_of_day='', version=1, unit=1,
##				  assets=None, slates=None,
##				  add_to_session=True, commit=True):
##	pass

def create_light_setup(project, code='', location='', time_of_day='',
					   version=1, unit=1, slates=None, auto_set_path=True,
					   add_to_session=True, commit=True, return_entity=True,):
	entity_type = 'SmLightSetup'
	if commit and not add_to_session:
		raise qshot.ArgumentError('Cannot commit without adding to session')
	if project is None:
		raise qshot.ArgumentError('Project not specified')

	project = base.resolve('Project', project)
	if slates:
		_slates_initial_value = slates
		slates = base.resolve('Slate', slates, force_return_list=True)

	if not code:
		code = get_lightsetup_code(location, time_of_day, version)

	existing_setups = db.execute_query("SELECT code from %s"
									   " WHERE projectname='%s' AND code='%s'"
									   % (entity_type, project.code, code))
	if existing_setups:
		raise qshot.exc.UniqueNameError('A setup named %s already exists' % code)

	setup = m.SmLightSetup(code, project,
						   location = location,
						   time_of_day = time_of_day,
						   unit = unit,
						   version = version)
	if slates:
		add_entities(setup, slates)
		setup.seqnames = slates[0].shots[0].seqname,

	if auto_set_path:
		setup.hdri_path = 'N:/kardemommeby/feature/element/hdri/%s' % code
	if add_to_session or commit:
		setup.add_to_session(commit)

	if return_entity:
		from qshot.api import find_one
		return find_one(entity_type, id=setup.id)

	return setup


def create_unit_setup(project, code='', location='',
					   version=1, unit=1, slates=None, auto_set_path=True,
					   add_to_session=True, commit=True, return_entity=True,):
	entity_type = 'SmUnitSetup'
	if commit and not add_to_session:
		raise qshot.ArgumentError('Cannot commit without adding to session')
	if project is None:
		raise qshot.ArgumentError('Project not specified')

	project = base.resolve('Project', project)
	if slates:
		slates = base.resolve('Slate', slates, force_return_list=True)

	if not code:
		code = get_lightsetup_code(location, unit, version)

	existing_setups = db.execute_query("SELECT code from %s"
									   " WHERE projectname='%s' AND code='%s'"
									   % (entity_type, project.code, code))
	if existing_setups:
		raise qshot.exc.UniqueNameError('A setup named %s already exists' % code)

	setup = m.SmUnitSetup(code, project,
						   location = location,
						   unit = unit,
						   version = version)
	if slates:
		add_entities(setup, slates)
	if auto_set_path:
		setup.path = 'N:/kardemommeby/feature/element/unit_setups/%s' % code
	if add_to_session or commit:
		setup.add_to_session(commit)

	if return_entity:
		from qshot.api import find_one
		return find_one(entity_type, id=setup.id)

	return setup

def add_entities(setup, slates, commit=True, replace=True):
	if not isinstance(setup, m._b.EntityBase):
		setup = base.resolve('SmLightSetup', setup)
	if not isinstance(slates, (list, tuple)):
		slates = [slates]
	if not all([isinstance(sl, m._b.EntityBase) for sl in slates]):
		slates = base.resolve('Slate', slates)
	setup._API_UPDATE_LIGHTSETUP = True

	if replace:
		setup.slates = slates
	else:
		setup.slates.extend(slates)
	setup.slate_count = len(slates)
	setup.slatenames = ','.join(sorted([sl.code for sl in setup.slates]))

	seqnames = []
	for sl in setup.slates:
		seqnames.extend(sl.seqnames.split(','))
	setup.seqnames = ','.join(sorted(set(seqnames)))
	if commit:
		setup.commit()
	del setup._API_UPDATE_LIGHTSETUP


_LEGAL_CHARACTERS = list('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ01234567890')
def get_lightsetup_code(asset, time_of_day, version):
	tod= []
	for x in list(time_of_day):
		if x in _LEGAL_CHARACTERS:
			tod.append(x)
		else:
			tod.append(' ')
	tod = ''.join(tod)
	tod = ''.join([x.capitalize() for x in tod.split(' ')])
	return '{asset}-{tod}-v{version:03}'.format(**locals())

def get_next_available_version(asset, time_of_day):
	from db import execute_query
	querystr = ("SELECT code from SmLightSetup "
				" WHERE projectname='kardemommeby'"
				" AND location='{asset}' AND time_of_day='{time_of_day}'").format(**locals())
	setups = execute_query(querystr)
	return len(setups)+1

def get_unitsetup_code(asset, unit, version):
	return '{asset}-unit{unit:02}-v{version:03}'.format(**locals())