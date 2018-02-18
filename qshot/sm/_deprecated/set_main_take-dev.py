import qshot.sql.model as m
from qshot import odict
from qshot.api._base import resolve

SET_VALUE = True

# q019.0_s003.0
# q2 s16 TAKES NOT SHOWING
# q010.0_s001.6 gonna have newer denoise, wriong payback
# ORPHAN: q011.0_s009.0_anim1_t2

def error_checking(shotname=None):
	take_query = m.Take.query(joinedload=['versions', 'shots'])\
                        .filter(m.Take.projectname=='solan2',
	                            m.Take.seqname != 'q200.0',
                                m.not_(m.Take.status.in_(['rdy','wtg',''])),
                                m.Take.status != None)
	if shotname:
		take_query = take_query.filter(m.Take.code.like(shotname+'%'))
	take_query = take_query.all()

	orphans = []
	for t in take_query:
		# LOOK FOR ERRORS
		if ' - x1' in t.code or ' - x2' in t.code: # q002.0_s001.0_anim1_t2
			continue
		if not t.shots:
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
			shot = t.shots[0]
			if shot.retired:
				shot
			elif shot.project_id!=409:
				shot
			if 'deleted' in shot.code.lower():
				shot
##			# Take(code='q002.0_s001.0_anim1_t2', id=2387)
##			# Shot(code='q035.0_s009.0', id=7154)


def auto_set_main_take(shotname=None):

	CHANGES, TEXT, orphans = [], [], []
	def set_value(take, value, text):
		if take.main == value:
			return
		CHANGES.append((text, take.code, take.id, value))
		TEXT.append(text + ': %s.main = %s' % (take, value))
		print TEXT[-1]
		if SET_VALUE:
			setattr(take, 'main', value)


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

	for t in take_query:
		if t.description=='main_take' and not t._overrides:
			t._overrides = 'main_take'

	for t in take_query:
		if ' - x1' in t.code or ' - x2' in t.code: # q002.0_s001.0_anim1_t2
			continue
		if not t.shots:
			print 'Orphan take',t
			orphans.append(t)
		else:
			shotname = t.shots[0].code
			takes.setdefault(shotname, {'layers':{}, 'takes': []})
			takes[shotname]['layers'].setdefault(t.layer, [])
			takes[shotname]['layers'][t.layer].append(t)
			takes[shotname]['takes'].append(t)
	# sort by code, just to be on the safe side
	takes[shotname]['takes'] = sorted(takes[shotname]['takes'], key=lambda x: x.code)

	for shotname, shot_takes in takes.items():
		for t in shot_takes['takes']:
			# omitted and rejected takes should never be main
			if t.status in ('omt','rej') and t.main:
				set_value(t, False, 'Unset %s take'%t.status)

		# Check if user has manually set which take should be main.
		# If so, just make sure the take in question is in fact set to main
		shot_takes['main_take'] = [t for t in shot_takes['takes'] \
		                           if t._overrides and 'main_take' in t._overrides]
		if shot_takes['main_take']:
			# Set all other takes to not main. This is already done by
			# set_main_take(), so maybe shouldnt do that
			for t in shot_takes['takes']:
				set_value(t, t is shot_takes['main_take'], 'User override')
			# go on to next shot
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
				shot_takes['main_take'] = [t for t in shot_takes['layers']['anim1'] \
				                           if t.status not in ('omt','rej','Planned')][0]
				#anim1_take = anim1_take[-1]
				#shot_takes['main_take'] = anim1_take

				if shot_takes['main_take']:
					set_value(shot_takes['main_take'], True, 'Use anim1 as main layer')

			elif 'anim2' in shot_takes['layers']:
				# main take not set; and anim1 does not exist. Use anim2
				anim2_take = [t for t in shot_takes['layers']['anim2'] \
				              if t.status not in ('omt','rej','Planned')]

				if anim2_take:# and not anim2_take[-1].main:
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



def set_main_take(take, commit=True):
	take = resolve('Take', take)
	siblings = m.Take.find(
	    m.Take.id != take.id,
	    m.Take.shots.any(id=take.shots[0].id),
	    joinedload = ['versions'])

	changes = []
	if not take.main:
		take.main = True
		take._overrides = 'main_take'
		changes.append([take, 'Set %s as main take' % take])

	for sibling in siblings:
		if sibling.main:
			sibling.main = False
			sibling._overrides = ''
			changes.append([take, 'Unset %s as main' % sibling])

	version_changes = set_master_versions([take] + siblings)
	changes.extend(version_changes)
	if commit:
		m.Take.commit()
	return [c[0] for c in changes]


def set_master_versions(takes, commit=False):
	changes = []
	for take in takes:
		for version in take.versions:
			if version.master != take.main:
				version.master = take.main
				changes.append([version, 'Set Version.main to %s on %s' % (version.master, version)])
	if commit:
		m.Take.commit()
	return changes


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
	#set_main_take(2545)#'q002.0_s001.0
	auto_set_main_take('q002.0_s001.0')