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


"""
{'entity_type': 'Version',
	'filters': {'conditions': [{'conditions': [{'active': 'true',
												'path': 'entity',
												'relation': 'is',
												'values': [{'id': 0,
															'name': 'Current Shot',
															'type': 'Shot',
															'valid': 'parent_entity_token'}]}],
								'logical_operator': 'and'},
							   {'conditions': [{'active': 'false',
												'path': 'code',
												'relation': 'contains',
												'values': ['animation']}],
								'logical_operator': 'or'}],
				'logical_operator': 'and'}},
"""
'''
https://support.shotgunsoftware.com/entries/24836-matching-any-and-all-filter-operations

# Fields to Return
fields = ['id', 'code', 'sg_status_list']

# Condition Group 1
condition_1_1 = { 'path' : 'sg_status_list' , 'relation' : 'is', 'values' : ['hld'] }
condition_group_1 = { 'logical_operator' : 'and' , 'conditions' : [condition_1_1] }

# Condition Group 2
condition_2_1 = { 'path' : "sg_status_list" , 'relation' : "is" , 'values' : ["ip"] }
condition_2_2 = { 'path' : "code" , 'relation' : 'contains' , 'values' : ["shot"] }
condition_2_3 = { 'path' : 'code' , 'relation' : 'contains' , 'values' : ['Test'] }
condition_group_2 = { 'logical_operator' : 'and' , 'conditions' : [ condition_2_1 , condition_2_2, condition_group_2 ] }

# Adding the Groups together using 'or'
filters = { 'logical_operator' : 'or' , 'conditions' : [ condition_group_1, condition_group_2 ] }

# Running the find
shots = sg.find('Shot',filters,fields)

********************************************************************************

https://support.shotgunsoftware.com/entries/23427-linked-fields

In API3, you can now do queries like this to get all of the Tasks for a Shot and include the Shot's delivery date in the results:

result = sg.find('Task', [ ['entity', 'is', {'type':'Shot', 'id':123}] ], ['content', 'entity.Shot.sg_delivery_date'])
You can also use the same deep linking syntax in the filters:



result = sg.find('Task', [ ['entity.Shot.sg_delivery_date', 'is', '2010-07-14'] ],
                           ['content', 'user', 'entity.Shot.sg_delivery_date'])


Right now you can only link through 1 step away so you can't do something like entity.Shot.sg_sequence.Sequence.sg_delivery_date, but that will come...

'''

from entity_core_shotgun import Shotgun
sg = Shotgun()

FILTH = {u'conditions': [{u'conditions': [{
                                   u'path': u'project',
                                   u'relation': u'is',
                                   u'top_level_project_filter': True,
                                   u'values': [{u'id': 213,
                                                u'name': u'solan_animatic1',
                                                u'type': u'Project',
                                                u'uuid': u'19448910-e438-11e0-aeff-00259000559e',
                                                u'valid': u'valid'}]}],
                  u'logical_operator': u'and',
                  u'top_level_project_filter': True},
                 {u'conditions': [{u'conditions': [{
                                                    u'path': u'code',
                                                    u'relation': u'not_contains',
                                                    u'values': [u'animatic1']}],
                                   u'logical_operator': u'and'}],
                  u'logical_operator': u'and'},
                 {u'conditions': [{u'conditions': [],
                                   u'logical_operator': u'and'},
                                  {u'conditions': [{u'conditions': [{u'active': u'false',
                                                                     u'path': u'project',
                                                                     u'relation': u'is',
                                                                     u'values': [None]}],
                                                    u'logical_operator': u'and',
                                                    u'top_level_project_filter': True},
                                                   {u'conditions': [{u'conditions': [{
                                                                                      u'conditions': [{
                                                                                                       u'path': u'step_41.Task.sg_status_list',
                                                                                                       u'relation': u'is',
                                                                                                       u'values': [u'ip']},
                                                                                                      {
                                                                                                       u'path': u'step_41.Task.sg_status_list',
                                                                                                       u'relation': u'is',
                                                                                                       u'values': [u'rev']},
                                                                                                      {
                                                                                                       u'path': u'step_41.Task.sg_status_list',
                                                                                                       u'relation': u'is',
                                                                                                       u'values': [u'apr']}],
                                                                                      u'logical_operator': u'or',
                                                                                      u'qb_multivalued_condition_subgroup': True}],
                                                                     u'logical_operator': u'and'}],
                                                    u'logical_operator': u'and'}],
                                   u'logical_operator': u'and'}],
                  u'logical_operator': u'and'}],
 u'logical_operator': u'and'}

#shots = sg.find('Sequence', FILTH, ['code'])



##fields = ['id', 'code']
##filthy = [['code', 'is', 'rabbit'], ['code', 'is', 'butterfly']]
##find_standard = e.Asset.find(filthy, filter_operator='any')
##filter_operator = 'any'
##find_standard = e.Asset.find(filthy, filter_operator='any')
##
####def make_condition(key, relation, value):
####	return {'path' : key , 'relation' : relation, 'values' : [value]
##
##project_condition = {
##	'logical_operator' : 'and' ,
##	'conditions' : make_condition('project.Project.name', 'is', 'big_buck_bunny'
##	                  {'path' : 'project' , 'relation' : 'is',
##                                      'values' : [{'type': 'Project', 'id': 98}] } }

condition__project = {
    'logical_operator': 'and' ,
    'conditions': [{'path': 'project.Project.name', 'relation' : 'is',
                   'values' : ['pelle2']}]
}

condition_group_1 ={'logical_operator' :'or',
                    'conditions': [{
                        u'path': u'step_41.Task.sg_status_list',
                        u'relation': u'is',
                        u'values': [u'ip']
                    },{
                        u'path': u'step_41.Task.sg_status_list',
                        u'relation': u'is',
                        u'values': [u'rev']
                    },{
                        u'path': u'step_41.Task.sg_status_list',
                        u'relation': u'is',
                        u'values': [u'apr']
                }]}

filters = { 'logical_operator': 'and' , 'conditions': [ condition__project, condition_group_1 ] }

#sex = sg.find('Sequence', filters, ['code'])





1
##
##condition_group = []
##for f in filters:
##	condition_group.append({'path' : f[0] , 'relation' : f[1] , 'values' : [f[2]]})
##
##condition_group_2 = { 'logical_operator' : filter_operator, 'conditions' : conditions2 }
##
##
##
##
##
### Condition Group 1
##condition_1_1 = { 'path' : 'project.Project.name' , 'relation' : 'is',
##                  'values' : ['big_buck_bunny'] }
##condition_group_1 = { 'logical_operator' : 'and' , 'conditions' : [condition_1_1] }
##
### Condition Group 2
##conditions2 = [
##    {'path' : "code" , 'relation' : "is" , 'values' : ['rabbit']},
##    {'path' : "code" , 'relation' : "is" , 'values' : ['butterfly']},
##    {'path' : "id" , 'relation' : "is" , 'values' : [1381]}]
##
###condition_2_1 = { 'path' : "id" , 'relation' : "is" , 'values' : [1381, 1417] }
###condition_2_1 = { 'path' : "id" , 'relation' : "is" , 'values' : [1381, 1417] }
####condition_2_2 = { 'path' : "code" , 'relation' : 'contains' , 'values' : ["shot"] }
####condition_2_3 = { 'path' : 'code' , 'relation' : 'contains' , 'values' : ['Test'] }
##condition_group_2 = { 'logical_operator' : 'or' , 'conditions' : conditions2 }
##
### Adding the Groups together using 'or'
##filters = { 'logical_operator' : 'and' , 'conditions' : [ condition_group_1, condition_group_2 ] }
##
### Running the find
##shots = sg.find('Asset', filters, fields)
##
##
##test_data__resolve_entity()
##test_find__single_argument()