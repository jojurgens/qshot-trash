if 1:
	def _fetch_many_to_many_OLD_FUCKER(self, other_type='Shot', JUST_REDO_THIS_FUCKING_HACK=False):#, return_class=None, back_merge=False):
		if JUST_REDO_THIS_FUCKING_HACK:
			return self._fetch_many_to_many_REFACTOR(other_type)
		# ShotList.fetch_takes()

		# 2016-02-16 - BIGGY: put underscore first, ie ShotEntity._assets
		TM = tm = time.time()

		if isinstance(self, EntityList):
			this_by_id = dict((s.id,s) for s in self)
		else:
			this_by_id = {self.id: self}
		this_ids = this_by_id.keys()

		if not this_ids:
			return return_class(empty=True)

		#----------------------- GET LINKED ENTITIES ---------------------------
		tm = time.time()

		there_backref = self.entity_type.lower()+'s'  # eg '_assets' (ShotEntity._assets)
		here_backref  = other_type.lower()+'s'        # eg '_shots'  (AssetEntity._shots)

		all_linked_entities_filters = [there_backref+'>#>'+self.entity_type+'.id',
	                                   'is', this_ids] # join2
		all_linked_entities = _find(other_type, all_linked_entities_filters,
	                                query_name='q::fetch_many_to_many')
		print '    _fetch_many_to_many() - QUERY: %s sec' % (round(time.time()-tm, 3))
		del(there_backref, all_linked_entities_filters)


		#-------------------------- JOIN TABLE QUERY ---------------------------
		# todo 2016-02-16: Using raw sql query to get relatives - should use api for that
		tm = time.time()

		# join-table and columns on it
		# eg `x_Shot_Asset`, `x_Shot_Asset.Asset_id`, `x_Shot_Asset.Shot_id`
		rel_jointable     = _TABLES_JOIN[(self.entity_type, other_type)]
		rel_here_id       = self.entity_type+'_id'
		rel_there_id      = other_type+'_id'
		querystr = ('SELECT * FROM {rel_jointable} WHERE {rel_here_id} in ({ids})' \
	                .format(rel_jointable = rel_jointable,
	                        rel_here_id=rel_here_id,
	                        ids = ','.join(map(str, this_ids))))
		relations = _db.execute(querystr)
		print '    _fetch_many_to_many() - RELATIONS: %s sec' % (round(time.time()-tm))
		del(rel_jointable, querystr)

		if isinstance(self, EntityList):
			for s in self:
				s.set_relationship_attr(here_backref, []) # breakpoint 2015-12-01
		else:
			self.set_relationship_attr(here_backref, [])

		#------------------ I HAVE NO IDEA WHAT I DID THIS FOR -----------------

		# 2016-03-16 - Im sure this can be removed, but keep it for a while just in case
		# 2016-08-31 - Well, I am getting an error here, so should figure that out first
		TAKES = []
		WHAT_THE_FUCK = []
		y,x,u = 0,0,0
		linked_by_id = dict((t.id, t) for t in all_linked_entities)
		for rel in relations: # relations is pairs of id from m2m relational table
			x += 1
			this_id, other_id = rel[rel_here_id], rel[rel_there_id]
			if other_id in linked_by_id:
				TAKES.append(linked_by_id[other_id])
				here_backref_list = getattr(this_by_id[this_id], '_'+here_backref) # eg Asset.shots
				here_backref_list.append(linked_by_id[other_id])
			else:
				WHAT_THE_FUCK.append(rel)

# old stuff that is just way to too stupid to even think of
##		# Getting m2ms just by querying the relational table is stupid if there
##		# are cases where one side is retired.
##		# This happens when running set_sm_animator_dop() on solan2
##		if len(TAKES) != len(all_linked_entities):
##			if WHAT_THE_FUCK==[{'Shot_id': 22056L, 'Take_id': 2706L}]:
##				pass
####				#import qshot.sql.model as m
####				shots = m.Shot.query_include_retired()\
####					.filter(m.Shot.id.in_([x['Shot_id'] for x in WHAT_THE_FUCK])).all()
####				takes = m.Take.query_include_retired()\
####					.filter(m.Take.id.in_([x['Take_id'] for x in WHAT_THE_FUCK])).all()
####				#[x.retired for x in shots]
####				assert all([x.retired for x in takes])
####
####				for t in takes:
####					t.shots = []
####				m.commit()
####
####				"""
####				for t in takes:
####				print t, t.retired, t.shots
####
####				Take(code='q200.0_s013.0_test_t1', id=3344) True [Shot(code='q200.0_s013.0', id=23949)]
####				Take(code='q126.0_s001.0_clean1_t1(RETIRED)', id=3519) True [Shot(code='q126.0_s001.0', id=23256)]
####				"""
##			else:
##				raise _qshot.QueryError("I have no idea what Im doing")

		print '    _fetch_many_to_many() - %s in %s sec' % (other_type, round(time.time()-TM, 3))
		return all_linked_entities



	def _fetch_many_to_many(self, other_type,
	                                 JUST_REDO_THIS_FUCKING_HACK=True):#, return_class=None, back_merge=False):
		# ShotList.fetch_takes()

		# 2016-02-16 - BIGGY: put underscore first, ie ShotEntity._assets
		TM = tm = time.time()
		#self.execute()
		print '    PISSPUNK 0: %s sec' % (round(time.time()-TM, 3))
		if isinstance(self, EntityList):
			this_by_id = dict((s.id,s) for s in self)
		else:
			this_by_id = {self.id: self}
		this_ids = this_by_id.keys()

		if not this_ids:
			return return_class(empty=True)

		#----------------------- GET LINKED ENTITIES ---------------------------
		# todo: could use linked entities here
		tm = time.time()
		print '    PISSPUNK 1: %s sec' % (round(time.time()-TM, 3))

		there_backref = self.entity_type.lower()+'s'  # eg 'assets' (ShotEntity._assets)
		here_backref  = other_type.lower()+'s'        # eg 'shots'  (AssetEntity._shots)

		all_linked_entities_filters = [there_backref+'>#>'+self.entity_type+'.id',
		                               'is', this_ids] # join2
		all_linked_entities = _find(other_type, all_linked_entities_filters,
		                            query_name='q::fetch_many_to_many')
		print '    _fetch_many_to_many_REFACTOR() - get linked query %s sec' % (round(time.time()-tm, 3))
		print '    PISSPUNK 2: %s sec' % (round(time.time()-TM, 3))
		#del(there_backref, all_linked_entities_filters)


		if 1:
			# the old and ugly way
			#-------------------------- JOIN TABLE QUERY ---------------------------
			# todo 2016-02-16: Using raw sql query to get relatives - should use api for that
			tm = time.time()
			# Querying on the join table, what a travesty!
			# join-table and columns on it - # eg SELECT * FROM x_Task_User WHERE Task_id in (65536,65537,6
			# eg `x_Shot_Asset`, `x_Shot_Asset.Asset_id`, `x_Shot_Asset.Shot_id`
			jointable      = _TABLES_JOIN[(self.entity_type, other_type)]
			jointable_this_col = self.entity_type+'_id'
			jointable_othr_col = other_type+'_id'

			# the old ugly way: Do query on jointable
			querystr = ('SELECT * FROM {jointable} WHERE {jointable_this_col} in ({ids})' \
			            .format(jointable = jointable,
			                    jointable_this_col = jointable_this_col,
			                    ids = ','.join(map(str, this_ids))))
			relations = _db.execute(querystr)
			print '    _fetch_many_to_many_REFACTOR() - stupid jointable query: %s sec' % (round(time.time()-tm))
			#del(jointable, querystr)
			print '    PISSPUNK: %s sec' % (round(time.time()-TM, 3))

		if JUST_REDO_THIS_FUCKING_HACK:
			_debug = {}
##			NEW_QUERY1 = (
##				'SELECT Task.id, User.id'
##				'\n       FROM `User`'
##				'\n           INNER JOIN `x_Task_User` AS `x_Task_User_1` ON `User`.id = `x_Task_User_1`.`User_id`'
##				'\n           INNER JOIN  `Task` ON `Task`.id = `x_Task_User_1`.`Task_id`'
##				'\n       WHERE (`User`.retired != 1 OR `User`.retired IS NULL)'
##				'\n           AND `Task`.id IN (%s)'
##				'\n           ORDER BY `Task`.code') % ','.join(map(str, this_ids))
##			NEW_RESULT1 = _db.execute(NEW_QUERY1)

			NEW_QUERY2 = (
			    '\nSELECT `{this}`.id, `{other}`.id'
			    '\n       FROM `{other}`'
			    '\n           INNER JOIN `{jointable}` ON `{other}`.id = `{jointable}`.`{jointable_othr_col}`'
			    '\n           INNER JOIN  `{this}` ON `{this}`.id = `{jointable}`.`{jointable_this_col}`'
			    '\n       WHERE (`{other}`.retired != 1 OR `{other}`.retired IS NULL)'
			    '\n           AND `{this}`.id IN ({this_side_ids})').format(this = self.entity_type,
			                                                                other = other_type,
			                                                                jointable = jointable,
			                                                                jointable_this_col = jointable_this_col,
			                                                                jointable_othr_col = jointable_othr_col,
			                                                                this_side_ids = ','.join(map(str, this_ids)))
			tm = time.time()
			NEW_RESULT2 = _db.execute(NEW_QUERY2)
			print '    _fetch_many_to_many_REFACTOR() - funky new query: %s sec' % (round(time.time()-tm))

			assert len(relations) == len(NEW_RESULT2)#, (len(relations), len(NEW_RESULT2))
##			assert len(NEW_RESULT1) == len(NEW_RESULT2), ( len(NEW_RESULT1), len(NEW_RESULT2))
##			print NEW_QUERY2

			if isinstance(self, EntityList):
				this_by_id  = dict((x.id, x) for x in self) # all linked users, keyed by id
			else:
				this_by_id = {self.id: self}
			other_by_id = dict((x.id, x) for x in all_linked_entities) # all linked users, keyed by id
			connect_other_to_this = {}

			for rel in relations: # relations is pairs of id from m2m relational table
				this_id, other_id = rel[jointable_this_col], rel[jointable_othr_col] # this_id=Task.id; other_id=User.id
				#this_entity = this_by_id[this_id]
				#other_entity = other_by_id[other_id]
				connect_other_to_this.setdefault(this_id, [])
				connect_other_to_this[this_id].append(other_id)
			print '    PISSPUNK 2: %s sec' % (round(time.time()-TM, 3))

			for this_id, other_ids in connect_other_to_this.items():
				if not other_id:
					raise Exception('no, dudeman')
				# if isinstance(self, EntityList):
				other_entities = []
				for other_id in other_ids:
					other_entities.append(other_by_id[other_id])

				this_entity = this_by_id[this_id]
				this_entity.set_relationship_attr(here_backref, other_entities)
			print '    PISSPUNK 3: %s sec' % (round(time.time()-TM, 3))

##			# Task.users debug
##			for this_entity in self:
##				if '_'+here_backref not in this_entity.__dict__:
##					this_entity.set_relationship_attr(here_backref, [])
##					if this_entity.usernames:
##						print 'fuck no', this_entity, this_entity.usernames
##				else:
##					print this_entity.usernames, this_entity._users
##			self
##
##
##	##				if other_id in other_by_id:
##	##					_debug['_found_match'].append(other_by_id[other_id])
##	##					here_backref_list = getattr(this_by_id[this_id], '_'+here_backref) # eg Asset.shots
##	##					here_backref_list.append(other_by_id[other_id])
##	##				else:
##	##					_debug['_no_match'].append(rel)

		else:
			if isinstance(self, EntityList):
				for s in self:
					s.set_relationship_attr(here_backref, []) # breakpoint 2015-12-01
			else:
				self.set_relationship_attr(here_backref, [])

			#------------------ I HAVE NO IDEA WHAT I DID THIS FOR -----------------

			## 2016-03-16 - Im sure this can be removed, but keep it for a while just in case
			## 2016-08-31 - Well, I am getting an error here, so should figure that out first
			_found_match = []
			_no_match = []
			y,x,u = 0,0,0
			other_by_id = dict((t.id, t) for t in all_linked_entities) # all linked users, keyed by id
			for rel in relations: # relations is pairs of id from m2m relational table
				x += 1
				this_id, other_id = rel[jointable_othr_col], rel[jointable_othr_col] # this_id=Task.id; other_id=User.id
				if other_id in other_by_id:
					_found_match.append(other_by_id[other_id])
					here_backref_list = getattr(this_by_id[this_id], '_'+here_backref) # eg Asset.shots
					here_backref_list.append(other_by_id[other_id])
				else:
					_no_match.append(rel)

			# Getting m2ms just by querying the relational table is stupid if there
			# are cases where one side is retired.
			# This happens when running set_sm_animator_dop() on solan2
			if len(_found_match) != len(all_linked_entities):
				if _no_match==[{'Shot_id': 22056L, 'Take_id': 2706L}]:
					pass
##					#import qshot.sql.model as m
##					shots = m.Shot.query_include_retired()\
##						.filter(m.Shot.id.in_([x['Shot_id'] for x in _no_match])).all()
##					takes = m.Take.query_include_retired()\
##						.filter(m.Take.id.in_([x['Take_id'] for x in _no_match])).all()
##					#[x.retired for x in shots]
##					assert all([x.retired for x in takes])
##
##					for t in takes:
##						t.shots = []
##					m.commit()
##
##					"""
##					for t in takes:
##					print t, t.retired, t.shots
##
##					Take(code='q200.0_s013.0_test_t1', id=3344) True [Shot(code='q200.0_s013.0', id=23949)]
##					Take(code='q126.0_s001.0_clean1_t1(RETIRED)', id=3519) True [Shot(code='q126.0_s001.0', id=23256)]
##					"""
				else:
					raise _qshot.QueryError("I have no idea what Im doing")

		print '    _fetch_many_to_many_REFACTOR() - total %s in %s sec' % (other_type, round(time.time()-TM, 3))
		return all_linked_entities