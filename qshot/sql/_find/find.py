import time
import pprint
from qshot.loggers import register_logger
__debug = register_logger('qshot.sql.find').debug
__critical = register_logger('qshot.sql.find').critical

from sqlalchemy import or_, and_
import qshot.lib.helpers as h
import qshot.sql.helpers as sqh
import qshot.sql.model as m
from qshot.sql.session import SESSION


# ------------------------------------------------------------------------------






# ------------------------------------------------------------------------------



def find_takes(
             sequence='',
             shotname='',
             shotnames=None,
             takenames=None,
             animator='',
             layer='',
             all=True,
             this_week=False,
             today=False,
             has_comments=None,
             x2=None,
             join_imseq = True,
             imseq_status=None,
             extract=True,
             abandoned = 'Skip Abandoned',
             _dates_as_str=False):

	"""
	MEGA GLITCH: Takes must have corresponding Imseq row! Should merge data, not do join query"""


	if shotname: # breakpoint
		if shotnames:
			raise ValueError('shotnames and shotnames')
			pass
		shotnames = shotname
		print "Decrepated argument: 'shotname'"
		del(shotname)

	if isinstance(shotnames, basestring):
		shotnames = shotnames,
	if isinstance(takenames, basestring):
		takenames = takenames,

	args = locals().copy()
	del(args['extract'], args['_dates_as_str'])

	if join_imseq:
		query = SESSION.query(m.Take, m.TakeImseq)
	else:
		query = SESSION.query(m.Take)

	# add default filters
	query = query.filter(not_(m.Take.layer.in_(['test','rehearsal','setup',
                                    'xsheet','xsheets','block', 'animblock',
                                    'testchmod', 'testpurge', 'testslate'])))\
                 .filter(m.Take.omit!=1)
	#.filter(m.Take.status!='ABANDONED')\
	#.filter(m.Take.omit!=1)

	if abandoned=='Skip Abandoned':
		query = query.filter(m.Take.status!='ABANDONED')
	elif abandoned=='Abandoned Only':
		query = query.filter(m.Take.status=='ABANDONED')


	# add remaining filters on m.Take
	query = _find_takes__build_filters(query, _dates_as_str, **args)

	# join with ImSeq table
	if join_imseq:
		query = query.join(m.TakeImseq, m.TakeImseq.take_id==m.Take.id)
		if imseq_status not in ('', ['']):
			query = class_._find_takes__build_imseq_filters(query, imseq_status)
	elif imseq_status not in ('', ['']):
		raise ValueError("Cannot filter by 'm.TakeImseq' unless 'join_imseq' is True")

	# ----------------------------------------------------------------------

	query = query.order_by(m.Take.sequence, m.Take.shot, m.Take.layer, m.Take.take)

	result = TakesResult(args, query, extract)
	#except:
	#	self.session.rollback()
	#class_._queries.append({'query': query, 'filters': args, 'result': result})

##	if PRINT_SQL:
##		oh_yeah = class_.print_query(query)
##		if oh_yeah is False:
##			# hacky: print failed, so try again with datetime object converted to str
##			query_hack = m.Take.find(_dates_as_str=True,
##		                           extract=False, **args)
##	# ----------------------------------------------------------------------

	return result


def _find_takes__build_filters(class_, query, _dates_as_str=False, **filters):
	f = filters # breakpoint

	today, yesterday, monday, sunday = _dates()
	if _dates_as_str:
		today, yesterday, monday, sunday = map(str, _dates())

	if f['sequence']:
		query = query.filter(m.Take.sequence==f['sequence'])

	if f['takenames']:
		query = query.filter(m.Take.name.in_(f['takenames']))

	if f['shotnames']:
		query = query.filter(m.Take.shot.in_(f['shotnames']))

	if f['animator']:
		animator = f['animator'].split(' ')[0] # first name only
		query = query.filter(m.Take.animator.like(animator+'%'))

	if f['layer']:
		query = query.filter(m.Take.layer==f['layer'])

	if f['has_comments']:
		query = query.filter(and_(m.Take.notes!=None,m.Take.notes!=''))

	if f['x2']:
		query = query.filter(or_(m.Take.name.like('%X2%'), m.Take.name.like('%X3%')))

	if f['today']:
		query = query.filter(or_(m.Take.started == today,
	                             m.Take.finished == today,
	                             and_(m.Take.started >= monday, m.Take.status == 'ip')))
	elif f['this_week']:
		query = query.filter(m.Take.started >= monday)

	return query


def _find_takes__build_imseq_filters(query, imseq_status):

	if isinstance(imseq_status, basestring): # breakpoint
		imseq_status = imseq_status,

	if imseq_status is None:
		query = query.filter(and_(m.TakeImseq.take_id == m.Take.id))

	elif len(imseq_status)==1:
		# filter on ImSeq.status (single)
		query = query.filter(or_(and_(m.TakeImseq.take_id == m.Take.id,
	                                  m.TakeImseq.status==imseq_status[0])))
	else:
		# filter on ImSeq.status (multiple)
		status_clauses = []
		for stat in imseq_status:
			status_clauses.append(and_(m.TakeImseq.take_id == m.Take.id,
		                               m.TakeImseq.status==stat))
		query = query.filter(or_(*status_clauses))
	return query

if __name__=='__main__':
	find_shots_by_task('pelle2', [{'assignee': 'Raymond',
		                           'status': '',
		                           'step': 'light'}])
##	find_tasks('Shot', 324,
##	           [{'assignee': 'Raymond',
##	             'status': '',
##	             'step': 'light'},
##	            {'assignee': '', 'status': '', 'step': 'comp'},
##	            {'assignee': ['Dani','Yaprak'],
##	             'status': 'fin',
##	             'step': 'anim'},
##	            {'assignee': '', 'status': '', 'step': 'render'},
##	            {'assignee': '', 'status': '', 'step': 'vfx'}],
##	           fields=['shot_id'])
##
####	_FIND_SEQ_SHOT(**{
####	    'db_filters': {'all_seqs': False,
####	                   'comments': '',
####	                   'seqnames': [],
####	                   'tasks': [{'assignee': 'Raymond',
####	                              'status': '',
####	                              'step': 'light'},
####	                             {'assignee': '', 'status': '', 'step': 'comp'},
####	                             {'assignee': 'Dani',
####	                              'status': 'fin',
####	                              'step': 'anim'},
####	                             {'assignee': '', 'status': '', 'step': 'render'},
####	                             {'assignee': '', 'status': '', 'step': 'vfx'}]},
####	    'entity_type': 'Shot',
####	    'exclude_omitted': True,
####	    'print_query': True,
####	    'projectname': 'pelle2'})