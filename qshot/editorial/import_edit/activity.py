from qshot.sql.model import Activity

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))

class SaveActivities(object):
	def __init__(self, shots, sequence, paths_edl, paths_movie, paths_logfile, changes,
	             shots_new, shots_deleted, versions_new, dry_run, lazy=False):
		activities = []
		self.shots = shots
		self.sequence = sequence
		self.paths_edl = paths_edl
		self.paths_movie = paths_movie
		self.paths_logfile = paths_logfile
		self.changes = changes
		self.shots_new = shots_new
		self.shots_deleted = shots_deleted
		self.versions_new = versions_new
		self.dry_run = dry_run
		if not lazy:
			self.main()

	def main(self):
		if self.shots_deleted:
			shots_deleted = ', removed %i shots' % len(self.shots_deleted)
			for shot in self.shots_deleted:
				# Not sure what this is for
				self.changes[shot.code] = {'remove': True}

##		seq = self.sequence
##		updated = [x for x in self.changes.values() if len(x)>1]
##		shots_created, shots_deleted, create_versions = '','', ''
##		if self.shots_new:
##			shots_created = ', created %i shots' % len(self.shots_new)
##		if self.shots_deleted:
##			shots_deleted = ', removed %i shots' % len(self.shots_deleted)
##			for shot in self.shots_deleted:
##				# fickit
##				self.changes[shot.code] = {'remove': True}
##		if self.versions_new:
##			create_versions = ', created %i versions' % len(self.versions_new)

		# mess mess mess
		for shotname, change in self.changes.items():
			change['shot_id'] = self.shots.get(shotname).id
			if 'version' in change:
				change['version_id'] = change['version']['id']
				del(change['version'])

		self.sequence_activity = self._create_sequence_activity()#updated, create_versions, shots_created, shots_deleted, paths_edl)

		# Bizarre bug: Creating activities for shots appear to sometimes fail
		# the FIRST time but not the second!
		self.shot_activities = []
		try:
			for shotname in sorted(self.changes.keys()):
				shot_activity = self._create_shot_activity(shotname)
				self.shot_activities.append(shot_activity)
		except EOFError:
			activities = []
			for shotname in sorted(self.changes.keys()):
				shot_activity = self._create_shot_activity(shotname)
				self.shot_activities.append(shot_activity)

		if not self.dry_run:
			for ac in self.shot_activities:
				ac.add_to_session()
			Activity.commit()

	def _create_sequence_activity(self):#, updated, create_versions, shots_created, shots_deleted, paths_edl):
		seq = self.sequence
		updated = [x for x in self.changes.values() if len(x)>1]
		shots_created, shots_deleted, create_versions = '','', ''
		did_what = []
		if len(updated)-len(self.shots_new):
			did_what.append('updated %s shots' % (len(updated)-len(self.shots_new)))
		if self.shots_new:
			did_what.append('created %i shots' % len(self.shots_new))
		if self.shots_deleted:
			did_what.append('removed %i shots' % len(self.shots_deleted))
		if self.versions_new:
			did_what.append('created %i versions' % len(self.versions_new))
		did_what = ', '.join(did_what)
		did_what = did_what[0].upper()+did_what[1:]

		text = "%s - using '%s'" % (did_what, self.paths_edl.replace('\\','/'))

		seq_activity = dict(code = ("Imported sequence '%s' into project '%s'"
	                                % (seq.code, seq.projectname)),
	                        name          = 'Import Editorial',
	                        group         = 'import_edl',
	                        project_id    = seq.project_id,
	                        #projectname   = seq.projectname,
	                        entity_type   = 'Sequence',
	                        #entity_code   = seq.code,
	                        entity_id     = seq.id,
	                        sequence_id   = seq.id,
	                        #sequence_code = seq.code,
	                        text          = text,
	                        data          = {
	                            'edl': self.paths_edl,
	                            'mov': self.paths_movie,
		                        'logfile': self.paths_logfile
		                        #'logs': self.paths.
	                            #'changes': self.changes
		                        }
		                    )
		# tried to save all change data on the activity, but sometimes it's
		# too much text, and it's a waste of db space anyway. So just save the logfile path
		##changes = {}
		### TODO: Activity data sanitizer
		##import qshot
		##for code, entry in self.changes.items():
		##	entry2 = entry.copy()
		##	entry2['data'] = entry2['data'].copy()
        ##
		##	for k in ('cut_data',):
		##		entry2['data'].pop(k, None)
        ##
		##	for k in ('project', 'sequence'):
		##		if k in entry2['data']:
		##			before, after = entry2['data'][k]
		##			entry2['data'][k] = ((before['id'] if before else None), after['id'])
		##	changes[code] = entry2
        ##
		##seq_activity['data']['changes'] = changes
		###if len(self.changes) < 300:
		###       seq_activity['data']['changes'] = self.changes
        ##
		record = Activity(**seq_activity)
		#activities.append(record)
		if not self.dry_run:
			record.add_to_session()
			record.commit()
		return record

	def _create_shot_activity(self, shotname):
		changes = self.changes[shotname]
		LOG.nag('Save activity for %s' % shotname)
		if len(changes) > 1:
			data = {
		        'sequence_activity': self.sequence_activity.id,
		        'edl': self.paths_edl,
		        'mov': self.paths_movie,
		        'changes': self.changes[shotname],
		        #'log': '\n'.join([x for x in LOG_TEXT if shotname in x])
			}
			shot = self.shots[shotname]
			text = ''
			if changes.get('create_shot'):
				text = 'Import edl - Create new shot'
			elif 'remove' in changes:
				text = 'Import edl - Remove shot'
			elif 'length' in changes and changes['length'][0] != changes['length'][1]:
				text = 'Import edl - Change shot length'
			else:
				text = 'Import edl'
			#_log('%s -- %s' % (text, text))
			text = '%s\n%s' % (text, self.sequence_activity.text)

			shot_activity = dict(code = ("Imported sequence '%s' into project '%s'"
		                                 % (self.sequence.code, shot.projectname)),
		                         name          = 'Import Editorial',
		                         group         = 'import_edl',
		                         project_id    = shot.project_id,
		                         #projectname   = shot.projectname,
		                         entity_type   = 'Shot',
		                         #entity_code   = shot.code,
		                         entity_id     = shot.id,
		                         shot_id       = shot.id,
		                         #shotname      = shot.code,
		                         #shot_code     = shot.code,
		                         text          = text,
		                         data          = data)
			shot_activity = Activity(**shot_activity)
			return shot_activity
