import qshot.sql.model as m


def filter_project(cls, project):
	condition = None # breakpoint
	cls__project_id = getattr(cls, 'project_id')

	if isinstance(project, (int,long)):
		condition = cls__project_id==project
	elif isinstance(project, (basestring)):
		project = m.Project.query().filter(m.Project.code==project).one()
		condition = cls__project_id==project.id
	elif isinstance(project, m.Project):
		condition = cls__project_id==project.id
	else:
		raise TypeError('project argument must be id, code or Project instance')

	return condition



def get_query_fields(entity_class, fields):
	from sqlalchemy.orm.attributes import InstrumentedAttribute # breakpoint
	c = entity_class
	def get_field(f):
		if isinstance(f, InstrumentedAttribute):
			return f
		elif isinstance(f, basestring):
			return getattr(c, f)
		else:
			raise TypeError(f)

	if isinstance(fields, InstrumentedAttribute):
		return fields
	if isinstance(fields, basestring):
		fields = get_field(fields)
	elif isinstance(fields, (list, tuple)):
		fields = map(get_field, fields)
	else:
		raise TypeError('fields:%s'%fields)
	return fields


def test_filter_project():
	m.set_sqlite_session('sqlite', in_memory=True)
	pr1 = m.Project('prj1', id=9392)
	pr2 = m.Project('prj2', id=3929)

	m.Project.session.add_all([pr1,pr2])
	m.Project.session.commit()

	a = filter_project(pr1)
	b = filter_project(pr1.id)
	c = filter_project(pr1.code)
	d = filter_project(pr2)
	e = filter_project(pr2.id)
	f = filter_project(pr2.code)

	a.right.value == b.right.value == c.right.value == 9329
	d.right.value == e.right.value == f.right.value == 3929
	a

def test_get_query_fields():
	a = get_query_fields(m.Shot, 'code')
	assert a.key == 'code'

	b = get_query_fields(m.Shot, ['code','id', m.Shot.sg])
	assert [b[0].key,b[1].key,b[2].key] == ['code','id','sg']

	c = get_query_fields(m.Shot, m.Shot.code)
	assert c.key=='code'

if __name__=='__main__':
	test_filter_project()
	test_get_query_fields()