# set sys.path
# ------------------------------------------------------------------------------
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------
from random import randint
import datetime as dt
#import sqlalchemy as sq
import qshot.sql._sqlalchemy_imports as sq
import qshot.sql.api as api
import qshot.sql.helpers as sqh
from qshot.sql.model import Project, WorkEntry, WorkDay, User, set_sqlite_session
import qshot.sql.config as config

SQLITE = True
config.UNITTEST_SQLITE = 1

##Project.work
##user.workdays
##user.work = 23-030


def test1():
	name = '%04d' % randint(0,9999)

	if config.UNITTEST_SQLITE:
		set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

	project = api.create_project('prj_'+name)
	user1   = api.create_user('billy', name)
	user2   = api.create_user('bobby', name+'_1')

	date1 = dt.date(2012, 6, 1)
	day_entries1 = [
	    WorkEntry(date=date1, user=user1, project=project, taskname='design', seconds= 3600),
	    WorkEntry(date=date1, user=user1, project=project, taskname='anim',   seconds= 7200),
	    WorkEntry(date=date1, user=user1, project=project, taskname='comp',   seconds=14400)]
	day1 = WorkDay(date=date1, user=user1, day_entries=day_entries1)


	date2 = dt.date(2012, 6, 2)
	day_entries2 = [
	    WorkEntry(date=date2, user=user2, project=project, taskname='design', seconds= 3600),
	    WorkEntry(date=date2, user=user2, project=project, taskname='anim',   seconds= 3600),
	    WorkEntry(date=date2, user=user2, project=project, taskname='comp',   seconds=3600)]
	day2 = WorkDay(date=date2, user=user2, day_entries=day_entries2)

	WorkDay.session.add_all([day1, day2])
	WorkDay.session.commit()

	# --------------------------------------------------------------------------
	# fails if multiple MySQL runs (identical date)
	q_day1 = WorkDay.query().filter(WorkDay.date==date1).all()
	q_dayEntry1 = WorkEntry.query().filter(WorkEntry.date==date1).all()

	assert q_day1 == [day1]
	assert q_dayEntry1 == day_entries1

	# --------------------------------------------------------------------------

	query_by_user_1a = WorkDay.query().filter(WorkDay.user==user1).all()
	query_by_user_1b = WorkEntry.query().filter(WorkEntry.user==user1).all()
	assert query_by_user_1a == [day1]
	assert query_by_user_1b == day_entries1
	assert user1.workdays == [day1]

	query_by_user_2a = WorkDay.query().filter(WorkDay.user==user2).all()
	query_by_user_2b = WorkEntry.query().filter(WorkEntry.user==user2).all()
	assert query_by_user_2a == [day2]
	assert query_by_user_2b == day_entries2
	assert user2.workdays == [day2]

	assert len(project.work) == 6

# --------------------------------------------------------------------------

def setup_db1():
	name = '%04d' % randint(0,9999)
	if config.UNITTEST_SQLITE:
		set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

	# setting work on project
	date1 = dt.date(2012, 6, 3)
	date2 = dt.date(2012, 6, 4)
	date3 = dt.date(2012, 6, 5)
	project1 = api.create_project('prj_1_'+name)
	project2 = api.create_project('prj_2_'+name)
	project3 = api.create_project('prj_3_'+name)
	user1   = api.create_user('silly', name)
	user2   = api.create_user('willy', name)
	user3   = api.create_user('nilly', name)

	work_entries1 = [WorkEntry(date=date1, user=user1, project=project1,
	                           taskname='design', seconds=123600),
	                 WorkEntry(date=date2, user=user1, project=project1,
	                           taskname='comp', seconds=438600),
	                 WorkEntry(date=date2, user=user2, project=project1,
	                           taskname='anim', seconds=763600)]
	project1.work = work_entries1

	work_entries2 = [WorkEntry(date=date1, user=user1,
	                           taskname='design', seconds= 37878),
	                 WorkEntry(date=date2, user=user1,
	                           taskname='anim', seconds= 51234)]
	project2.work = work_entries2

	work_entries3 = [WorkEntry(date=date2, user=user3, project=project3,
	                           taskname='anim', seconds= 381600),
	                 WorkEntry(date=date3, user=user3, project=project3,
	                           taskname='comp', seconds= 213600)]
	project3.work = work_entries3 # huh, is this really added


	Project.session.commit()
	return dict(date1=date1, date2=date2, date3=date3,
	            project1=project1, project2=project2, project3=project3,
	            user1=user1, user2=user2, user3=user3)



def test_set_work_on_project():
	q = setup_db1()

	"""
	https://groups.google.com/forum/#!topic/sqlalchemy/mMgSrPof3EA
	in this case the syntactically easiest method is to use any().
	Document.tags.any(Tag.id.in_([t.id for t in tag_list])).

	A join could be more performant, which would be:

	query.join(Document.tags).filter(Tag.id.in_([t.id for t in tag_list]))
	"""
	prj_w_work_date1 = Project.query()\
	    .join(Project.work).filter(WorkEntry.date==q['date1'])
	prj_w_work_date2 = Project.query()\
	    .join(Project.work).filter(WorkEntry.date==q['date2'])
	prj_w_work_date3 = Project.query()\
	    .join(Project.work).filter(WorkEntry.date==q['date3'])
	try:
		sqh.print_query(prj_w_work_date3)
	except:
		print prj_w_work_date3

	assert prj_w_work_date1.all() == [q['project1'], q['project2']]
	assert prj_w_work_date2.all() == [q['project1'], q['project2'], q['project3']]
	assert prj_w_work_date3.all() == [q['project3']]

def test_sum_project():
	q = setup_db1()

	sum1 = sum([w.seconds for w in q['project1'].work])
	sum2 = WorkEntry.session.query(
	    sq.func.sum(WorkEntry.seconds).label('sum')
	    ).filter(WorkEntry.project==q['project1']).one()

	assert (123600 + 438600 + 763600) == sum1 == sum2.sum == 1325800
	assert q['project1'].days_worked() == 15.3

	sum_usr1 = q['project1'].days_worked(WorkEntry.user==q['user1'])
	sum_usr2 = q['project1'].days_worked(WorkEntry.user==q['user2'])
	sum_usr2 = q['project1'].days_worked(WorkEntry.user==q['user3'])





if __name__=='__main__':
	test1()
	test_set_work_on_project()
	test_sum_project()