import qshot.sql.config as config
import qshot.sql.model as m
if config.UNITTEST_SQLITE:
	m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

def test_validator_notnull():
	tsk = m.Task('s1_anim', step='anim')
	tsk.add_to_session()
	tsk.commit()
	assert tsk.usernames == ''
	assert tsk.status == ''
test_validator_notnull()

##if __name__=='__main__':
##	E = m.Task
##
##	fisken = E._query_include_retired().filter(
##	    or_(E.status=='ANUS', and_(E.project_id==22, E.comment=='aa')))
##	sqh.print_query(fisken)
##
##	args1 = {'operator': 'any',
##	         'conditions': [{
##	             'operator': 'and',
##	             'conditions': [['status', 'is', ['ANUS']],
##	                            #['project_id', 'is', 213],
##	                            #['link_type', 'is', 'Shot']
##	                            ]},{
##	             'operator': 'and',
##	             'conditions': [['status', 'is', ['KUK']],
##	                            ['project_id', 'is', 213],
##	                            #['comments', 'is', 'Shot']
##	                            ]}]}
##	KAKE = do_condition(E, args1)
##	query = E._query_include_retired().filter(KAKE)
##
##	try:
##		sqh.print_query(KAKE)
##	except:
##		prinxt '\n',query
##	query


from random import randint
import qshot.sql.api as api
import qshot.sql.model as m
import qshot.sql.config as config
import qshot.sql._find.find_tasks as find

SQLITE = True

#def test1():
#config.AUTO_ADD = False
#config.AUTO_COMMIT = False
name = 'unittest_%04d' % randint(0,9999)



project = api.create_project('prj_'+name)
seq     = api.create_seq('sq_'+name, project=project)
shot1   = api.create_shot('sh_'+name, sequence=seq)
shot2   = api.create_shot('sh_'+name, sequence=seq)

tasks = [
        m.Task('s1_anim', step='anim', status='ip',  shot=shot1),
        m.Task('s1_comp', step='comp', status='ip',  shot=shot1),
        m.Task('s2_comp', step='anim', status='fin', shot=shot2),
        m.Task('s2_comp', step='comp', status='fin', shot=shot2),
        m.Task('s2_comp', step='anim', status='rej', shot=shot2),
        m.Task('s2_comp', step='comp', status='rej', shot=shot2)]

project.session.commit()

# ------------------------------------------------------------------------------

q1 = find.do_condition(m.Task, {'operator': 'any',
                                'conditions': [{
                                    'operator': 'and',
                                    'conditions': [['status', 'is', ['ip']]]}]})
q1 = m.Task._query_include_retired().filter(q1).all()

assert q1 == [tasks[0], tasks[1]]


q2f = find.do_condition(m.Task, {'operator': 'any',
                                 'conditions': [{
                                     'operator': 'and',
                                     'conditions': [['status', 'is', ['ip']],
                                                    ['step', 'is', ['anim']]]}]})
q2 = m.Task._query_include_retired().filter(q2f).all()


q3f = find.do_condition(m.Task, {'operator': 'any',
                                 'conditions': [{
                                     'operator': 'and',
                                     'conditions': [['status', 'is', ['ip']],
                                                    ['step', 'is', ['anim']]]
                                    },{
                                     'operator': 'and',
                                     'conditions': [['status', 'is', ['fin']],
                                                    ['step', 'is', ['comp']]]}]})
q3 = m.Task._query_include_retired().filter(q3f).all()

assert q3 == [tasks[0], tasks[3]]
q2