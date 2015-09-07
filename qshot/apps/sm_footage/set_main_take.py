import qshot.sql.model as m
from qshot import odict

# q019.0_s003.0
# q2 s16 TAKES NOT SHOWING
# q010.0_s001.6 gonna have newer denoise, wriong payback
# ORPHAN: q011.0_s009.0_anim1_t2

# DEBUG 2015-04-17 - Found no main take q050.0_s001.0

def set_main_take(shotname=None):
	#joinedload=['versions', 'shots'])\ # SKIP: q026.0_s022.0 'q100.0_s003.0' q110.0_s001.0
	take_query = m.Take.query(joinedload=['versions'])\
                        .filter(m.Take.projectname=='solan2',
	                            m.Take.seqname.notin_(['q200.0','q200.0','q201.0','q202.0','q666.6']),
                                m._not(m.Take.status.in_(['rdy','wtg','','Planned'])),
                                m.Take.status != None)
	if shotname:
		take_query = take_query.filter(m.Take.code.like(shotname+'%'))

	take_query = take_query.all()
	from qshot import odict
	takes = odict()
	orphans = []
	for t in take_query:
		# LOOK FOR ERRORS
		if ' - x1' in t.code or ' - x2' in t.code: # skip Hugo's old planned takes
			continue
		if not t.shots:
			orphans.append(t)
		else:
			shotname = t.shotname
			takes.setdefault(shotname, {'layers':{}, 'takes': []})
			takes[shotname]['layers'].setdefault(t.layer, [])
			takes[shotname]['layers'][t.layer].append(t)
			takes[shotname]['takes'].append(t)

	CHANGES, TEXT = [], []

	for shotname, shot_takes in takes.items():
		_do_shot_takes(shot_takes, shotname, CHANGES, TEXT)

	# do Version.master thing
	for shotname, data in takes.items():
		#sibling_takes = [t for t in data['takes'] if t is not data['main_take']]
		CHANGES, TEXT = set_master_versions(data['takes'], CHANGES, TEXT)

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


_DO_SET_VALUE = True
def _do_shot_takes(shot_takes, shotname, CHANGES, TEXT):
	def SET_VALUE(take, value, text):
		CHANGES.append((text, take.code, take.id, value))
		TEXT.append(text + ': %s.main = %s' % (take, value))
		print TEXT[-1]
		if _DO_SET_VALUE:
			setattr(take, 'main', value)

	for t in shot_takes['takes']:
		if t.status in ('omt','rej') and t.main:
			# Take that was previously set as main has been rejected, so unset it.
			SET_VALUE(t, False, 'Unset %s take'%t.status)

	# Check if user has manually set which take should be main
	shot_takes['main_take'] = [t for t in shot_takes['takes'] \
                               if t.description=='main_take']
	if shot_takes['main_take']:
		# user override; just make sure the take in question is in fact set to main
		#print 'user override:', shot_takes['main_take']
		for t in shot_takes['takes']:
			if t.main != (t.description == 'main_take'):
				SET_VALUE(t, (t.description == 'main_take'), 'User override')
		return

	shot_takes['main_take'] = [t for t in shot_takes['takes'] if t.main]
	if len(shot_takes['main_take'])>1:
		print 'Too many main takes on ' + shotname

	if not shot_takes['main_take']:
		if 'anim1' in shot_takes['layers']\
	       and not all([t.status in ('omt','rej','Planned')\
	                    for t in shot_takes['layers']['anim1']]):
			# Use anim1 layer, with highest take number
			anim1_take = [t for t in shot_takes['layers']['anim1'] \
		                  if t.status not in ('omt','rej','Planned')]
			anim1_take = anim1_take[-1]
			shot_takes['main_take'] = anim1_take

			if not anim1_take.main:
				SET_VALUE(anim1_take, True, 'Use anim1 as main layer')

		elif 'anim2' in shot_takes['layers']:
			# main take not set; and anim1 does not exist. Use anim2
			anim2_take = [t for t in shot_takes['layers']['anim2'] \
		                  if t.status not in ('omt','rej','Planned')]

			if anim2_take and not anim2_take[-1].main:
				SET_VALUE(anim2_take[-1], True, 'Use anim2 as main layer')
		else:
			print 'Found no main take', shotname, shot_takes
	else:
		# For whichever layer is main, make sure the last take is set to main
		# eg, if anim1_t1 has previously been set to main, and we've added
		# an anim2, we probably want to set t2 as main
		main_take = shot_takes['main_take'][0]
		main_layer = shot_takes['main_take'][0].layer
		if main_take.layer!='anim1' \
	       and (not main_take.description or 'main_take' not in main_take.description)\
	       and 'anim1' in shot_takes['layers']:
			# hmm... This may be wrong - anim2 is set to main
			# while anim1 exists, and no override is specified
			print 'MAYBE WRONG LAYER:',main_take, main_layer

		main_layer_takes = shot_takes['layers'][main_layer]
		main_layer_takes = sorted(main_layer_takes, key=lambda t: t.takenum)

		main_layer_takes = [t for t in shot_takes['layers'][main_layer] \
	                        if t.status not in ('omt','rej')]

		if main_layer_takes:
			if main_take is not main_layer_takes[-1]:
				# When actually setting main, first set of all to main=False,
				# then set the last one that isnt omit to main
				for t in main_layer_takes[:-1]:
					if t.main:
						SET_VALUE(t, False, 'Set main')
				SET_VALUE(main_layer_takes[-1], True, 'Set main')
		else:
			print 'ERROR setting main take on', shotname

# CHECK q027.0_s019.0 q048.0_s001.0

def set_master_versions(takes, CHANGES=None, TEXT=None, commit=False):
	CHANGES = CHANGES or []
	TEXT = TEXT or []
	for take in takes:
		for version in take.versions:
			if version.master != take.main: #
				version.master = take.main
				TEXT.append('Set Version.master to %s on %s' % (version.master, version))
				print TEXT[-1]
				CHANGES.append([TEXT[-1],version.code, version.id, version.master])
	if commit:
		m.Version.commit()
	return CHANGES, TEXT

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
##	m.Take.commit()

def check_shotname():
	takes = m.Take.find(m.Take.projectname=='solan2',
	                    m.Take.status!='planned',
	                    joinedload=['shots'])
	for t in takes:
		if t.shots[0].retired:
			t.retired = True
		if t.shotname != t.shots[0].code:
			print t.code, t.shotname, t.shots[0].code, t.status
			t
	m.Take.commit()


if __name__=='__main__':
	set_main_take()