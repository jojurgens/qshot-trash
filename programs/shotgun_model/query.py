import apps.shotgun.query as q
from entities_all import CLASSES

class Query(q.Query):
	def find(self, entity_type, fields=None, **kwargs):
		entity_cls = CLASSES['entity'][entity_type]
		pjatt = entity_cls.find(self.extract(), fields, **kwargs)
		pjatt.__dict__['query'] = self
		return pjatt

def And(*args):
	return q._and_or('and', args, _Query=Query, )

def Or(*args):
	return q._and_or('or', args, _Query=Query)


if __name__=='__main__':
	projectname = 'big_buck_bunny'
	shotnames = [('08_a-team_%03d' % (i+1)) for i in range(20)]

	query = And(('project.Project.code',projectname),
		        Or('entity.Shot.code', 'in', shotnames))
	versions = query.find('Version', all_fields=True)
	1
