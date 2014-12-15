import qshot.sql.model as m
from qshot import odict

SET_VALUE = True

# q019.0_s003.0
# q2 s16 TAKES NOT SHOWING
# q010.0_s001.6 gonna have newer denoise, wriong payback
# ORPHAN: q011.0_s009.0_anim1_t2
def set_main_take_all(shotname=None):
	return
	take_query = m.Take.query(joinedload=['versions', 'shots'])\
                        .filter(m.Take.projectname=='solan2',
	                            m.Take.seqname != 'q200.0',
                                m.not_(m.Take.status.in_(['rdy','wtg',''])),
                                m.Take.status != None)
	if shotname:
		take_query = take_query.filter(m.Take.code.like(shotname+'%'))

	take_query = take_query.all()
	from qshot import odict
	takes = odict()
	orphans = []

	for t in take_query:
		if t.description=='main_take' and not t.overrides:
			t.overrides = 'main_take'

	for t in take_query:
		# LOOK FOR ERRORS
		if ' - x1' in t.code or ' - x2' in t.code: # q002.0_s001.0_anim1_t2
			continue
		if not t.shots:
# error checking
			if shotname: # shotname='q016.0_s001.0'
				shot = m.Shot.find_one(m.Shot.code==shotname,
				                       m.Shot.projectname=='solan2')
				t.shots = [shot]
				t.shotname = shot.code
				t.seqname = shot.seqname
				t.sequence = shot.sequence
				t.projectname = 'solan2'
				t.project_id = shot.project_id
			orphans.append(t)
		else:
			shotname = t.shots[0].code
			takes.setdefault(shotname, {'layers':{}, 'takes': []})
			takes[shotname]['layers'].setdefault(t.layer, [])
			takes[shotname]['layers'][t.layer].append(t)
			takes[shotname]['takes'].append(t)

# error checking
			shot = t.shots[0]
			if shot.retired:
				shot
			elif shot.project_id!=409:
				shot
			if 'deleted' in shot.code.lower():
				shot
##			# Take(code='q002.0_s001.0_anim1_t2', id=2387)
##			# Shot(code='q035.0_s009.0', id=7154)

	CHANGES, TEXT = [], []
	for shotname, shot_takes in takes.items():
		for t in shot_takes['takes']:
			if t.status in ('omt','rej') and t.main:
				set_value(t, False, 'Unset %s take'%t.status)

		# Check if user has manually set which take should be main
		shot_takes['main_take'] = [t for t in shot_takes['takes'] if t.description=='main_take']
		if shot_takes['main_take']:
			# user override; just make sure the take in question is in fact set to main
			#print 'user override:', shot_takes['main_take']
			for t in shot_takes['takes']:
				if t.main != (t.description == 'main_take'):
					set_value(t, (t.description == 'main_take'), 'User override')
					#set_value(t, (t.description == 'main_take'), 'User override')
			continue

		shot_takes['main_take'] = [t for t in shot_takes['takes'] if t.main]
		if len(shot_takes['main_take'])>1:
			print 'Too many main takes on ' + shotname

		if not shot_takes['main_take']:
			# auto set which take is main - usually it'll be anim1
			if 'anim1' in shot_takes['layers']\
			   and not all([t.status in ('omt','rej','Planned')\
			                for t in shot_takes['layers']['anim1']]):
				# main take not set; use anim1
				anim1_take = [t for t in shot_takes['layers']['anim1'] \
				              if t.status not in ('omt','rej','Planned')]
				anim1_take = anim1_take[-1]
				shot_takes['main_take'] = anim1_take

				if not anim1_take.main:
					set_value(anim1_take, True, 'Use anim1 as main layer')

			elif 'anim2' in shot_takes['layers']:
				# main take not set; and anim1 does not exist. Use anim2
				anim2_take = [t for t in shot_takes['layers']['anim2'] \
				              if t.status not in ('omt','rej','Planned')]

				if anim2_take and not anim2_take[-1].main:
					set_value(anim2_take[-1], True, 'Use anim2 as main layer')
			else:
				print 'Found no main take', shotname, shot_takes
		else:
			# For whichever layer is main, make sure the last take is set to main.
			# For example, if anim1_t1 has previously been set to main, and we've
			# added an anim2, we will change t2 to main. If we still want to use
			# t1 even if t2 exists, the user needs to sepcify this manually
			current_main_take = shot_takes['main_take'][0]
			main_layer_takes = shot_takes['layers'][current_main_take.layer]
			main_layer_takes = sorted(main_layer_takes, key=lambda t: t.takenum)

			main_layer_takes = [t for t in shot_takes['layers'][current_main_take.layer] \
			                    if t.status not in ('omt','rej')]

			if main_layer_takes:
				if current_main_take is not main_layer_takes[-1]:
					# When actually setting main, first set of all to main=False,
					# then set the last one that isnt omit to main
					for t in main_layer_takes[:-1]:
						if t.main:
							set_value(t, False, 'Set main')
					set_value(main_layer_takes[-1], True, 'Set main')
			else:
				print 'ERROR setting main take on', shotname

	if CHANGES:
		import datetime as dt
		count = [c[2] for c in CHANGES]
		count = len(set(count))
		activity = m.Activity(code = 'set_solan_main_takes-'+dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S'),
		                      name = 'Set Solan main takes (%i takes changed)' % count,
		                      project_id = 409,
		                      projectname = 'solan2',
		                      text = '\n'.join(TEXT),
		                      data = CHANGES)
		activity.add_to_session()
		m.Take.commit()

	return CHANGES


def set_main_take(take):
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
	return
	import qshot.sql.model as m
	take.main
	siblings = m.Take.find(
	    m.Take.id != take.id,
	    m.Take.shots.any(id=take.shots[0].id),
	    joinedload = ['versions'])

	all_takes = [take] + siblings
	all_versions = take.versions[:]

	take.main = True
	for v in take.versions:
		v.master = True
	for sibling in siblings:
		sibling.main = False
		for v in sibling.versions:
			v.master = False



def set_value(take, value, text):
	CHANGES.append((text, take.code, take.id, value))
	TEXT.append(text + ': %s.main = %s' % (take, value))
	print TEXT[-1]
	if SET_VALUE:
		setattr(take, 'main', value)

##		for layer, takes_by_num in shot_takes['layers'].items():
##
##			#takes_by_layer[layer] = sorted(takes_by_num, key=lambda t: t.takenum)
##			if len(takes_by_layer[layer])>1:
##				print shotname, layer, [t.code for t in takes_by_layer[layer]]
##	take



##	versions = m.Version.query().filter(m.Version.projectname=='solan2',
##	                          m.Version.layer!='anim1',
##	                          m.Version.master==True,
##	                          m.Version.step!='animatic').order_by(m.Version.code)
##	versions = dict((v.shot_id, v) for v in versions.all())
##	for shot_id, shot_versions in versions.items():
##		if any([v.master for v in shot_versions]):
##			continue
##		anim1 = [v for v in shot_versions if v.layer=='anim1']
##		anim2 = [v for v in shot_versions if v.layer=='anim2']
##		anim_1_is_master = any([v.master for v in anim1])
##		anim_2_is_master = any([v.master for v in anim1])
##		if not anim_1_is_master and not anim_2_is_master:
##			if anim1:
##				anim1[0].master = True
##			elif anim2:


##	for v in versions.all():
##		if v.master:
##			if v.comment in ('main','master'):
##				print 'master',v.code, v.step, v.layer
##			elif v.master:
##				print v.code, v.step, v.layer
##				v.master = False
	m.Take.commit()

if __name__=='__main__':
	set_main_take()#'q002.0_s001.0