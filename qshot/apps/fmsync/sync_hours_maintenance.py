from __future__ import print_function
from qshot import api
from qshot.apps.fmsync import sync_hours


def check_sync(user_id=None):
	###if not user_ids:
	##taskworks = api.execute_query('SELECT user_id, date FROM TaskWork WHERE retired!=1')
	###dates     = [dt.date(2021, 6, i) for i in range(1, 22)]
	##user_dates = {}
	##for tw in taskworks:
	##	user_dates.setdefault(tw['user_id'], [])
	##	if tw['date'] not in user_dates[tw['user_id']]:
	##		user_dates[tw['user_id']].append(tw['date'])
	##taskworks
	if user_id:
		taskworks = api.execute_query('SELECT * FROM TaskWork'
									  ' WHERE retired!=1 AND user_id=%i' % user_id)
	else:
		taskworks = api.execute_query('SELECT * FROM TaskWork WHERE retired!=1 AND date>2021-09-01')
	#dates     = [dt.date(2021, 6, i) for i in range(1, 22)]
	user_dates = {}
	for tw in taskworks:
		user_id, date = tw['user_id'], tw['date']
		user_dates.setdefault(user_id, {})
		user_dates.setdefault(user_id, {})
		user_dates[user_id].setdefault(date, [])
		user_dates[user_id][date].append(tw)

	happy, sad, angry = [], [], []
	for user_id in user_dates:
		if not user_id:
			continue
		for date in user_dates[user_id]:
			#if user_id==938 and date in (dt.date(2021, 6, 10), dt.date(2021, 6, 11),
			#							 dt.date(2021, 6, 14)):
			#	continue
			try:
				syncer = sync_hours.ShitShakerSync(user_id, date)
			except Exception as err:
				angry.append((repr(err), user_id, date))

			if syncer.qs_hours:
				if syncer.dirty():
					report = unicode(syncer.report())
					lines = report.split('\n')[3:][:-1]
					title = '%s - %s, %s' % (syncer.syncers[0].date, syncer.syncers[0]._qs_projectcode, syncer.syncers[0]._qs_username)
					if 'update hours' in report:
						print('\n%s\n%s' % (title, '\n'.join(lines)))
						sad.append((title, '\n'.join(lines)))
				else:
					happy.append(syncer)

	print('Found %i synced user/days entries' % len(happy))
	print('Found %i user/days entries that need syncing:' % len(sad))

	for fucks_sake in sorted(sad, key=lambda x: (x.syncers[0]._id)):
		#print('\n%s - %s:' % syncer._id)
		for the_love, of_god in fucks_sake.dirty():
			print(the_love)


if __name__=='__main__':
	check_sync()

"""
heltsuper/Bjarmi/model/2021-06-28 - qclock: hedvigsLivingRoomInt, qore: sykdom
heltsuper/Bjarmi/model/2021-07-01 - qclock: hedvigsLivingRoomInt, qore: char model
heltsuper/Bjarmi/model/2021-08-26 - changed schoolBoyGenericA to 1.5h in qclock - same as qore
heltsuper/Frode/rig/2021-08-23 - changed aunt rig to 4.5 h in qclock - same as qore
heltsuper/Frode/rig/2021-09-06 - changed aunt rig to 4.5 h in qclock - same as qore
"""
"""
accellerator/Karl/vfx/2021-06-02
accellerator/William.f/vfx/2021-06-01
accellerator/William.f/vfx/2021-06-02
accellerator/William.f/vfx/2021-06-03
accellerator/William.f/vfx/2021-06-04
accellerator/William.f/vfx/2021-06-08
heltsuper/Andy/anim/2021-09-13
heltsuper/Andy/layout/2021-09-13
heltsuper/Andy/anim/2021-10-07
heltsuper/Arnfinn/anim/2021-10-18
heltsuper/Arnfinn/layout/2021-10-18
heltsuper/Arnfinn/layout/2021-08-17
heltsuper/Arnfinn/layout/2021-09-13
heltsuper/Arnfinn/model/2021-10-20
heltsuper/Bjarmi/model/2021-06-28
heltsuper/Bjarmi/model/2021-07-01
heltsuper/Elisabeth.j/anim/2021-09-23
heltsuper/Felipe B./model/2021-09-11
rekorden/Henrik/groom/2021-06-11
rekorden/Henrik/groom/2021-06-14
rekorden/Henrik/groom/2021-06-16
rekorden/Henrik/groom/2021-06-17
rekorden/Henrik/groom/2021-06-21
rekorden/Henrik/groom/2021-06-23
rekorden/Henrik/groom/2021-06-24
rekorden/Henrik/groom/2021-06-25
rekorden/Henrik/groom/2021-06-29
rekorden/Henrik/groom/2021-07-01
heltsuper/Henrik/assfx/2021-07-02
heltsuper/Henrik/cloth/2021-09-08
rekorden/Henrik/groom/2021-08-25
heltsuper/Jo/look/2021-10-01
heltsuper/Jo/model/2021-06-04
kardemommeby/Jo/look/2021-06-04
accellerator/Jo/vfx/2021-06-04
heltsuper/Julian/look/2021-06-30
heltsuper/Julian/look/2021-08-31
heltsuper/Julian/model/2021-07-09
heltsuper/Julian/model/2021-08-18
heltsuper/Julian/shapes/2021-08-19
heltsuper/Julian/shapes/2021-08-20
rekorden/Julija/groom/2021-06-14
rekorden/Julija/look/2021-06-15
heltsuper/Julija/groom/2021-06-29
heltsuper/Julija/setdress/2021-07-05
heltsuper/Julija/setdress/2021-09-27
heltsuper/Karl/layout/2021-08-27
heltsuper/Karoline E./model/2021-09-22
heltsuper/Karoline E./model/2021-09-23
heltsuper/Karoline E./model/2021-09-30
heltsuper/Karoline L./block/2021-10-14
heltsuper/Karoline L./anim/2021-10-21
kardemommeby/Mads/vfx/2021-08-26
heltsuper/Martina/model/2021-09-30
heltsuper/Randi/cloth/2021-08-19
heltsuper/Randi/cloth/2021-08-20
heltsuper/Randi/cloth/2021-08-23
heltsuper/Randi/model/2021-08-10
heltsuper/Raymond/model/2021-09-22
kardemommeby/Benjamin/anim/2021-09-06
kardemommeby/Benjamin/anim/2021-09-07
likefintsomfor/David.b/anim/2021-06-07
kardemommeby/Jo/anim/2021-06-03
kardemommeby/Joachim B./anim/2021-06-21
kardemommeby/Joachim B./anim/2021-08-11
kardemommeby/Joachim B./anim/2021-09-24
kardemommeby/Joachim B./anim/2021-10-05
kardemommeby/Julian/look/2021-06-28
kardemommeby/Julija/comp/2021-08-03
kardemommeby/Julija/groom/2021-08-19
kardemommeby/Julija/groom/2021-08-23
kardemommeby/Mads/anim/2021-07-09
kardemommeby/Mads/anim/2021-10-11
kardemommeby/Mads/anim/2021-10-13
kardemommeby/Mads/anim/2021-10-13
rekorden/Nimesh/render/2021-09-16
rekorden/Nimesh/render/2021-09-20
kardemommeby/Raymond/look/2021-09-23
kardemommeby/Sondre.j/anim/2021-08-02
kardemommeby/Sondre.j/anim/2021-08-03
kardemommeby/Sondre.j/anim/2021-08-04
kardemommeby/Sondre.j/anim/2021-08-05
kardemommeby/Sondre.j/anim/2021-08-06
kardemommeby/William/anim/2021-09-06
kardemommeby/William/comp/2021-09-13
kardemommeby/William/anim/2021-10-01
kardemommeby/William/anim/2021-10-05
kardemommeby/William/anim/2021-10-08
kardemommeby/William/anim/2021-10-12
kardemommeby/William/anim/2021-10-13
kardemommeby/William/anim/2021-10-14
kardemommeby/William/anim/2021-10-15
kutoppen2/Mads/anim/2021-09-15
kutoppen2/Mads/anim/2021-09-16
kutoppen2/Mads/anim/2021-09-17
rekorden/David.b/layout/2021-06-22
rekorden/David.b/anim/2021-06-24
rekorden/David.b/anim/2021-06-25
rekorden/David.b/anim/2021-06-28
rekorden/David.b/layout/2021-06-10
rekorden/Henrik.Dyrkorn/vfx/2021-06-23
rekorden/Henrik.Dyrkorn/vfx/2021-06-28
rekorden/Henrik/groom/2021-09-27
rekorden/Henrik/groom/2021-09-28
rekorden/Julija/groom/2021-06-10
rekorden/Julija/groom/2021-06-11
rekorden/Karl/layout/2021-06-03
rekorden/Karl/layout/2021-06-04
accellerator/Karl/vfx/2021-06-04
rekorden/Karl/rig/2021-06-01
rekorden/William/anim/2021-06-22
rekorden/William/layout/2021-07-02
rekorden/William/layout/2021-07-07
rekorden/William/layout/2021-07-08
rekorden/William/layout/2021-08-20
rekorden/William/layout/2021-08-23
rekorden/William/anim/2021-08-26
"""

##"""
##3dswril/Jo/model/2021-06-07
##3dswril/Jo/model/2021-06-14
##3dswril/Jo/model/2021-06-20
##3dswril/Randi/model/2021-07-01
##3dswril/Randi/model/2021-07-02
##accellerator/Jo/vfx/2021-06-04
##accellerator/Jo/vfx/2021-06-14
##accellerator/Karl/vfx/2021-06-02
##accellerator/Karl/vfx/2021-06-04
##accellerator/William.f/vfx/2021-06-01
##accellerator/William.f/vfx/2021-06-02
##accellerator/William.f/vfx/2021-06-03
##accellerator/William.f/vfx/2021-06-04
##accellerator/William.f/vfx/2021-06-08
##heltsuper/Andy/anim/2021-09-13
##heltsuper/Andy/anim/2021-10-07
##heltsuper/Andy/layout/2021-09-13
##heltsuper/Arnfinn/anim/2021-10-18
##heltsuper/Arnfinn/layout/2021-08-17
##heltsuper/Arnfinn/layout/2021-09-13
##heltsuper/Arnfinn/layout/2021-10-18
##heltsuper/Arnfinn/model/2021-10-20
##
##heltsuper/Elisabeth.j/anim/2021-09-23
##heltsuper/Felipe B./model/2021-09-11
##
##heltsuper/Henrik/assfx/2021-07-02
##heltsuper/Henrik/cloth/2021-09-08
##heltsuper/Jo/look/2021-10-01
##heltsuper/Jo/model/2021-06-04
##heltsuper/Julian/look/2021-06-30
##heltsuper/Julian/look/2021-08-31
##heltsuper/Julian/model/2021-07-09
##heltsuper/Julian/model/2021-08-18
##heltsuper/Julian/shapes/2021-08-19
##heltsuper/Julian/shapes/2021-08-20
##heltsuper/Julija/groom/2021-06-29
##heltsuper/Julija/setdress/2021-07-05
##heltsuper/Julija/setdress/2021-09-27
##heltsuper/Karl/layout/2021-08-27
##heltsuper/Karl/rig/2021-10-05
##
##heltsuper/Karoline E./model/2021-09-22
##heltsuper/Karoline E./model/2021-09-23
##heltsuper/Karoline E./model/2021-09-30
##heltsuper/Karoline E./model/2021-10-04
##heltsuper/Karoline E./model/2021-10-05
##heltsuper/Karoline E./model/2021-10-12
##heltsuper/Karoline E./model/2021-10-13
##heltsuper/Karoline E./model/2021-10-14
##heltsuper/Karoline E./model/2021-10-21
##heltsuper/Karoline E./model/2021-10-22
##
##heltsuper/Karoline L./anim/2021-10-21
##heltsuper/Karoline L./block/2021-10-14
##heltsuper/Martina/model/2021-09-30
##heltsuper/Randi/cloth/2021-08-19
##heltsuper/Randi/cloth/2021-08-20
##heltsuper/Randi/cloth/2021-08-23
##heltsuper/Randi/model/2021-08-10
##heltsuper/Raymond/model/2021-09-22
##jul21/Roy K./layout/2021-09-06
##kardemommeby/Benjamin/anim/2021-09-06
##kardemommeby/Benjamin/anim/2021-09-07
##kardemommeby/Dmitri/shadow/2021-10-11
##kardemommeby/Dmitri/shadow/2021-10-25
##kardemommeby/Jo/anim/2021-06-03
##kardemommeby/Jo/anim/2021-06-07
##kardemommeby/Jo/anim/2021-06-14
##kardemommeby/Jo/anim/2021-06-20
##kardemommeby/Jo/look/2021-06-04
##kardemommeby/Jo/look/2021-09-24
##kardemommeby/Jo/look/2021-09-28
##kardemommeby/Joachim B./anim/2021-06-21
##kardemommeby/Joachim B./anim/2021-08-11
##kardemommeby/Joachim B./anim/2021-09-24
##kardemommeby/Joachim B./anim/2021-10-05
##kardemommeby/Julian/look/2021-06-28
##kardemommeby/Julija/comp/2021-08-03
##kardemommeby/Julija/groom/2021-08-19
##kardemommeby/Julija/groom/2021-08-23
##kardemommeby/Mads/anim/2021-07-09
##kardemommeby/Mads/anim/2021-10-11
##kardemommeby/Mads/anim/2021-10-13
##kardemommeby/Mads/anim/2021-10-13
##kardemommeby/Mads/vfx/2021-08-26
##kardemommeby/Raymond/look/2021-09-23
##kardemommeby/Sondre.j/anim/2021-08-02
##kardemommeby/Sondre.j/anim/2021-08-03
##kardemommeby/Sondre.j/anim/2021-08-04
##kardemommeby/Sondre.j/anim/2021-08-05
##kardemommeby/Sondre.j/anim/2021-08-06
##kardemommeby/William/anim/2021-09-06
##kardemommeby/William/anim/2021-10-01
##kardemommeby/William/anim/2021-10-05
##kardemommeby/William/anim/2021-10-08
##kardemommeby/William/anim/2021-10-12
##kardemommeby/William/anim/2021-10-13
##kardemommeby/William/anim/2021-10-14
##kardemommeby/William/anim/2021-10-15
##kardemommeby/William/comp/2021-09-13
##kutoppen2/Mads/anim/2021-09-15
##kutoppen2/Mads/anim/2021-09-16
##kutoppen2/Mads/anim/2021-09-17
##likefintsomfor/David.b/anim/2021-06-07
##rekorden/David.b/anim/2021-06-24
##rekorden/David.b/anim/2021-06-25
##rekorden/David.b/anim/2021-06-28
##rekorden/David.b/layout/2021-06-10
##rekorden/David.b/layout/2021-06-22
##rekorden/Henrik.Dyrkorn/vfx/2021-06-23
##rekorden/Henrik.Dyrkorn/vfx/2021-06-28
##rekorden/Henrik/groom/2021-06-11
##rekorden/Henrik/groom/2021-06-14
##rekorden/Henrik/groom/2021-06-16
##rekorden/Henrik/groom/2021-06-17
##rekorden/Henrik/groom/2021-06-21
##rekorden/Henrik/groom/2021-06-23
##rekorden/Henrik/groom/2021-06-24
##rekorden/Henrik/groom/2021-06-25
##rekorden/Henrik/groom/2021-06-29
##rekorden/Henrik/groom/2021-07-01
##rekorden/Henrik/groom/2021-08-25
##rekorden/Henrik/groom/2021-09-27
##rekorden/Henrik/groom/2021-09-28
##rekorden/Julija/groom/2021-06-10
##rekorden/Julija/groom/2021-06-11
##rekorden/Julija/groom/2021-06-14
##rekorden/Julija/look/2021-06-15
##rekorden/Karl/layout/2021-06-03
##rekorden/Karl/layout/2021-06-04
##rekorden/Karl/rig/2021-06-01
##rekorden/Nimesh/render/2021-09-16
##rekorden/Nimesh/render/2021-09-20
##rekorden/William/anim/2021-06-22
##rekorden/William/anim/2021-08-26
##rekorden/William/layout/2021-07-02
##rekorden/William/layout/2021-07-07
##rekorden/William/layout/2021-07-08
##rekorden/William/layout/2021-08-20
##rekorden/William/layout/2021-08-23
##
##"""
