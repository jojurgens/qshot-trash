

def sync_google_shots():
	from qshot.reader import pelle_seq_csv_reader
	seqss = pelle_seq_csv_reader()
	seqs = dict((q['Seq'], q) for q in seqss)
	shots = dict((q['Seq'],[]) for q in seqss)
	vomit = {}

	session = model.init(echo=1)

	self.db_entities['Shot'] = session.query(model.Shot)\
	    .filter(model.or_(model.Shot.projectname=='pelle2',
	                      model.Shot.projectname=='pelle2_DELETED')).all()
	y = 0
	for s in self.db_entities['Shot']:
		y += 1
		if y >100:
			session.commit()
			y = 0
		shots.setdefault(s.seqname, [])
		shots[s.seqname].append(s)
		seq = seqs.get(s.seqname)
		if not seq:
			continue

		for step in ('Layout', 'Block', 'Anim', 'Light', 'Render', 'Comp'):
			key = 't_%s' % step.lower()
			assignee = None
			if seq[step]['task_assignees']:
				assignee = seq[step]['task_assignees'][0]['name']
			status   = seq[step]['status_list']

			if assignee or (not assignee and getattr(s, key+'_artist')):
				setattr(s, key+'_artist', assignee)
				vomit.setdefault(s.code, {})
				vomit[s.code][key+'_artist'] = assignee

			if status or (not status and getattr(s, key+'_status')):
				setattr(s, key+'_status', status)
				vomit.setdefault(s.code, {})
				vomit[s.code][key+'_status'] = status

	session.commit()


'''
UPDATE shot SET project_id = 324 WHERE project_id = 395
DELETE   FROM shot WHERE sg = 9535

sg error:
read failed (reason_code 10): Read failed for entity type [Sequence]: PGError: ERROR: invalid input syntax for integer: "1032 intro slides" LINE 1:
...ct_id, a.code FROM sequences a WHERE ( ( ( a.id = '1032 intr... ^ :
SELECT a.id, a.sg_status_list, a.project_id, a.code FROM sequences a WHERE ( ( ( a.id = '1032 intro slides' AND ( a.project_id = 213 ) ) ) )
AND a.retirement_date IS NULL ORDER BY a.id asc NULLS LAST

'''



class ShotgunSync(object):



	def main(self):
		self.sync_users()
		import time
		self.sync_projects()
		#self.sync_seqs(self.projectname)
		#self.sync_scenes(self.projectname)
		self.sync_shots(self.projectname)
		return self

	def _get_db_entities(self, entity_type, shotgun_entities, projectname='', seqname=''):

##		# create any shotgun entity that doesnt exist in db
##		for id, sg_entity in shotgun_entities.items():
##
##			db_entity = entities.get(id)
##			if not db_entity:
##				if hasattr(sg_entity, 'project'):
##					project = self.get_entity('Project', None, sg_entity.project['name'],
##						                      sg_entity.project['id'], create_missing=True)
##
##				sg_name = ''
##				if 'code' in sg_entity.schema:
##					sg_name = sg_entity.code
##				else:
##					sg_name = sg_entity.name
##
##				self.create_entity(entity_class, sg_name, None,
##				                   sg_entity.id, db_entitylist=entities)



##	def get_user(self, sg_id, create_missing=True):
##		if not self.db_entities['User']:
##			entities = self.query(model.User).all()
##			self.db_entities['User'] = dict((e.sg, e) for e in entities)
##		entity = self.db_entities['User'].get(sg_id)
##
##		if not entity:
##			if create_missing:
##				self.__debug('auto create entity')
##				entity = self.create_entity(model.User, sg_id, self.db_entities['Project'])
##			else:
##				raise Exception('missing entity: User(sg=%i)' % sg_id)
##		return entity




	def sync_users(self):
		sg_users = self.sg_entities['User'] = \
			self._get_shotgun_entities(qb.HumanUser,
	                    fields = ['email', 'firstname', 'lastname', 'login', 'projects',
		                          'name', 'working', 'phone', 'email_private', 'status_list'])

		self.db_entities['User'] = self._get_db_entities(model.User, sg_users)

		for id, sg_entity in sg_users.items():
			db_entity = self.db_entities['User'].get(id)

			code = str_safe(sg_entity.name, scandinavian=False).lower()
			db_entity.code      = code
			db_entity.name      = '%s %s' % (sg_entity.firstname, sg_entity.lastname)
			db_entity.email     = ('', sg_entity.email)[sg_entity.working]
			db_entity.firstname = sg_entity.firstname
			db_entity.lastname  = sg_entity.lastname
			db_entity.login     = sg_entity.login
			#db_entity.code      = sg_entity.name
			db_entity.working   = sg_entity.working
			db_entity.phone     = sg_entity.phone
			db_entity.shotgun_status = sg_entity.status_list
			db_entity.email_private = sg_entity.email_private

		# remove retired users
		for ent_id, ent in self.db_entities['User'].items():
			if not ent.sg:
				# no shotgun id saved on db entity; maybe not synced yet
				# todo: fix db entities missing shotgun id
				continue
			if ent.sg not in sg_users.keys() and ent.retired is not True:
				# no longer found in Shotgun; retire
				# todo: how bout status Omit!
				# todo: retire FROM database TO shotgun
				ent.retired = True

		tm = time.time()
		result = self.commit('User')
		self.__critical('commit %i users - %s seconds' \
		                % (len(self.db_entities['User']), round(time.time()-tm, 3)))
		return result


	def sync_projects(self, sync_users=False):
		self.sg_entities['Project'] = \
			self._get_shotgun_entities(qb.Project,
		                fields = ['name', 'shortname', 'agency', 'client',
		                          'status', 'year', 'technique', 'users', 'description'])

		self.db_entities['Project'] = \
		    self._get_db_entities(model.Project, self.sg_entities['Project'])

		for id, sg_entity in self.sg_entities['Project'].items():
			db_entity = self.db_entities['Project'].get(id)

			db_entity.code        = sg_entity.code
			db_entity.code        = sg_entity.name
			db_entity.shortname   = sg_entity.shortname
			db_entity.agency      = sg_entity.agency
			db_entity.client      = sg_entity.client
			db_entity.status      = sg_entity.status
			#db_entity.fps        = sg_entity.fps
			db_entity.year        = sg_entity.year
			db_entity.technique   = sg_entity.technique
			db_entity.description = decode(sg_entity.description)

			project_users_sql = []
			# FAIL: for project_user in sg_entity.data.users:
			for project_user in sg_entity.data.users:
				project_users_sql.append(self.get_entity('User', '', '',
				                            project_user['id'], create_missing=True))
				#elf.get_user(project_user['id']))

			db_entity.users = project_users_sql
			del(project_users_sql)

		self.commit('Project')






##	def sync_shots(self, projectname='', seqname=None):
##		entity_type = 'Shot'
##		fields = ['description', 'project', 'custom_data', 'project',
##		          'cut_in', 'cut_out', 'edit_in', 'edit_out',
##		          'scene', 'sequence', 'status_list']
##		# TODO: First look for new entities, create and commit. Then do the rest
##		# get shotgun shots
##		self.sg_entities['Shot'] = \
##		    self._get_shotgun_entities(qb.Shot, projectname=projectname,
##		                               seqname=seqname, fields=fields)
##
##		# get db shots, auto create shotgun shots that don't exist in db
##		if projectname and seqname:
##			filters = [model.or_(model.Shot.projectname==projectname,
##			                     model.Shot.projectname==projectname+'_deleted'),
##			           model.Shot.seqname==seqname]
##		elif projectname:
##			filters = [model.or_(model.Shot.projectname==projectname,
##			                     model.Shot.projectname==projectname+'_deleted')]
##		elif seqname:
##			filters = [model.Shot.seqname==seqname]
##
##		self.db_entities['Shot'] = self._get_db_entities(model.Shot, self.sg_entities['Shot'], filters)
##
##		a = y = 0
##		for id, sg_entity in self.sg_entities['Shot'].items():
##			y += 1
##			a += 1
##			shotname = sg_entity.code
##			db_entity = self.db_entities['Shot'].get(id)
##
##			if CHANGES:
##				self.changes['Shot'][shotname] = {}
##
##			self.sync_field('Shot', db_entity, 'code', sg_entity, 'code')
##			#self.sync_field('Shot', db_entity, 'comments', sg_entity, 'comments')
##			#self.sync_field('Shot', db_entity, 'comments_cleanup', sg_entity, 'comments_cleanup')
##
##			self.sync_field('Shot', db_entity, 'cut_in', sg_entity, 'cut_in')
##			self.sync_field('Shot', db_entity, 'cut_out', sg_entity, 'cut_out')
##			self.sync_field('Shot', db_entity, 'edit_in', sg_entity, 'edit_in')
##			self.sync_field('Shot', db_entity, 'edit_out', sg_entity, 'edit_out')
##
##			if sg_entity.status_list == 'omt':
##				db_entity.project_id = -1
##				db_entity.projectname = 'pelle2_DELETED'
##				db_entity.seqname = sg_entity['sequence']['name']
##				db_entity.sequence_id = -1
##				if sg_entity['scene']:
##					db_entity.scenename = sg_entity['scene']['name']
##				else:
##					db_entity.scenename = 'x'
##				db_entity.scene_id = -1
##				db_entity.retired = True
##			else:
##				self.set_entity_link('Project', None, sg_entity, db_entity)
##				self.set_entity_link('Sequence', None, sg_entity, db_entity)
##				self.set_entity_link('Scene', None, sg_entity, db_entity)
##
##		self.commit('Shot')
##
##		return self




##	def sync_seqs(self, projectname=''):
##		#self.SYNC(
##		sg_entities = self.sg_entities['Sequence'] = \
##			self._get_shotgun_entities(qb.Sequence, projectname=projectname,
##		                      fields=['project', 'title', 'description', 'project', 'status_list'])
##		prinxt '\n'.join(sorted(['%s (%s)' % (q.code, q.status_list) \
##		                        for q in sg_entities.values()]))
##
##
##
####		self.db_entities['Sequence'] = \
####		    self._get_db_entities(model.Sequence, self.sg_entities['Sequence'])
##
##		for id_ in sorted(sg_entities.keys()):
##			# get the matching entity from database.
##			# It will be created automatically if it doesnt exist
##			sg_entity = sg_entities[id_]
##			db_entity = self.get_entity('Sequence', sg_entity)
##
##			#unicode(sg_entity.title).decode('latin1')
##			#unicode(sg_entity.description).decode('latin1')
##
##			self.sync_field('Sequence', db_entity, 'code',        sg_entity, 'code')
##			self.sync_field('Sequence', db_entity, 'title',       sg_entity, 'title')
##			self.sync_field('Sequence', db_entity, 'description', sg_entity, 'description')
##			self.sync_field('Sequence', db_entity, 'status',      sg_entity, 'status')
##
##			self.set_entity_link('Project', None, sg_entity, db_entity)
##
####			db_entity.code = sg_entity.code
####			db_entity.title = sg_entity.title
####			db_entity.description = sg_entity.description
####			db_entity.status = sg_entity.status_list
##
##			self.set_entity_link('Project', None, sg_entity, db_entity)
##			#db_entity.project = self.get_project(sg_entity.project['id'])
##			#db_entity.project = sg_entity.project['name']
##			123
##
##		self.commit('Sequence')
##		return self


	def sync_scenes(self, projectname='', seqname=None):
		self.sg_entities['Scene'] = \
			self._get_shotgun_entities(qb.Scene,
		            projectname=projectname, seqname=seqname,
		            fields=['sequence', 'description', 'project'])
		self.db_entities['Scene'] = self._get_db_entities(model.Scene, self.sg_entities['Scene'])


		for id, sg_entity in self.sg_entities['Scene'].items():
			db_entity = self.db_entities['Scene'].get(id)

			db_entity.code = unicode(sg_entity.code)
			db_entity.description = sg_entity.description

			self.set_entity_link('Project', None, sg_entity, db_entity)
			self.set_entity_link('Sequence', None, sg_entity, db_entity)

			if sg_entity.sequence:
				linked_entity = self.get_entity('Sequence', projectname,
				                                sg_entity.sequence['name'],
				                                sg_entity.sequence['id'])
				if db_entity.sequence != linked_entity:
					db_entity.sequence = linked_entity
			elif db_entity.sequence is not None:
				db_entity.sequence = None

		self.commit('Scene')