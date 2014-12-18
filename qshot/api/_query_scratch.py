from qshot.sql.model import *
import qshot.sql.model as m

def duplicate(link_to_type, link_to_id, record):
	#if link_to_type == record['link_type']:
	#	raise Exception('Item is already linked to )
	record = base.resolve_entity('Assetfile', record)
	link_to = base.resolve(link_to_type, link_to_id)
	new_record = Assetfile()
	data = {}
	for c in record.columns().keys():
		if c in ('id', 'link_type') or c.startswith('created_'):
			continue
		data[c] = getattr(record, c)
		setattr(new_record, c, getattr(record, c))
	new_record.link_type = link_to_type
	if link_to_type == 'Project': # just to be on the safe side
		new_record.project = link_to
	if link_to_type == 'Asset': # ditto
		new_record.asset = link_to
	if link_to_type == 'Sequence': # etc
		new_record.sequence = link_to
	if link_to_type == 'Shot': # ibid
		new_record.shot = link_to # SHOT NOT IMPLEMENTED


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
# shot.Shot.retired==1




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
import sqlalchemy.orm
import qshot.sql.model as m
import qshot.api._base as base

def retire(entity_type, ids):
	table = n.TABLES[entity_type]
	if entity_type=='Asset':
		joinedload = ['tasks', 'notes']
"""




##query_shots = Task.query(joinedload=['shot','asset'])\
##    .join(Shot).filter(Shot.retired==True)
##tasks_w_retired_shots = query_shots.all()
##query_assets = Task.query(joinedload=['asset']).join(Asset).filter(Asset.retired==True)
##tasks_w_retired_assets = query_assets.all()

##for t in tasks_w_retired_shots:
##	print 'retire shot task', t.projectname, t.code, t.shot
##	t.code = t.code + ' RETIRED SHOT'
##for t in tasks_w_retired_assets:
##	print 'retire asset task', t.projectname, t.code, t.asset
##	t.code = t.code + ' RETIRED ASSET'
##
##Task.commit()
