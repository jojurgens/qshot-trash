##"""
##LinkedAssetsTab
##get assets by shot or seq
##
##	def load(self, data):
##		from qshot.sql.model import Asset,Shot,Sequence
##		if self.linked_entity_type=='Sequence':
##			if data[0]['entity_type'] == 'Shot':
##				ids = [x['sequence_id'] for x in data]
##				ids = list(set(ids))
##			else:
##				ids = [x['id'] for x in data]
##
##			assets = Asset.query(joinedload=['tasks'])\
##				.filter(Asset.sequences.any(Sequence.id.in_(ids))).all()
##		else:
##			ids = [d['id'] for d in data]
##			assets = Asset.query(joinedload=['tasks'])\
##				.filter(Asset.shots.any(Shot.id.in_(ids))).all()
##
##		# no, you twat
##		##self.content.loadManager.megaLoad(
##		##    [[self.linked_entity_type.lower()+'_id','is',ids]])
##"""



"""
SELECT post.*,
       count(like.id) AS num_likes
FROM post
LEFT JOIN like
ON post.id = like.post_id
GROUP BY post.id;

db.session.query(Post, db.func.count(Like.id)).outerjoin(Like).group_by(Post.id)
"""
"""
SELECT u.user_id, u.user_name, c.country FROM
table_user u , table_country c WHERE u.user_email = 'abc@def.com'

user, country = session.query(User, Country.country).join(Country).filter(User.user_email == 'abc@def.com').first()
"""



""" ANY
SELECT ... FROM `Take`
WHERE (`Take`.retired != 1 OR `Take`.retired IS NULL)
	AND (EXISTS (SELECT 1  FROM `x_Shot_Take`, `Shot`
	WHERE `Take`.id = `x_Shot_Take`.`Take_id`
		AND `Shot`.id = `x_Shot_Take`.`Shot_id`
		AND `Shot`.id = 22042))
"""
""" NULL:
use a blank any() for that.
filter(Reservation.newhosts.any()) /
filter(~Reservation.newhosts.any())
"""



"""
from qshot.sql.model import Shot, Task, sqh, func
from sqlalchemy.orm import aliased
a_task = aliased(Task)
shots = Shot.query(Task.step, Task.status,
                   func.count(Task.step),
                   func.count(Task.status),
                   func.sum(Shot.cut_duration))\
    .join(Task, Shot.tasks)\
    .filter(Shot.projectname=='knutsen')\
    .group_by(Task.step, Task.status)
sqh.print_query(shots)
query_result = shots.all()
result = [dict(zip(['step','status','count_step','count_status','frames'], x)) \
          for x in query_result]

for row in result:
	print row
result
"""

if 1:
	query = Note.query()\
	    .join(table.notes)\
	    .filter(table.id==linked_id)

	"""
	# Every derived table must have its own alias
	aNote = m.sq.orm.aliased(Note)
	aReply = m.sq.orm.aliased(m.Reply)
	query = aNote.query()\
	    .join(table.notes)\
	    .filter(table.id==linked_id)
	rquery = aReply.query().join(query).filter(aReply.note_id==aNote.id)
	m.sqh.print_query(rquery)
	rquery.all()
	if return_query:
		return query
	"""
	if return_query:
		return query