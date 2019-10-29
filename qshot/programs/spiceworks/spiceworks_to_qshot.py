# -*- coding: utf-8-*-

import datetime as dt
import qshot
import qshot.programs.spiceworks as sp
from qshot.sql.model import Computer


def main():
	db_computers = Computer.find()
	db_computers = dict((dc.code.lower(), dc) for dc in db_computers)
	users, spice_cmps = sp.main()

	for spice_cmp in spice_cmps:
		code = spice_cmp.code
		if code not in db_computers:
			db_cmp = Computer(code)
			db_cmp.add_to_session()
		else:
			db_cmp = db_computers[code]
		# 'location',
		for k in ('name', 'primary_owner_name', 'ip_address', 'last_boot_up_time',
	              'manufacturer', 'processor_type', 'raw_model',
		          'human_readable_memory', 'device_type'):
			old, new = getattr(db_cmp, k), spice_cmp[k]
			if old != new\
			   and not (old,new)==('',None):
				#if k != 'last_boot_up_time':
				qshot.PRINT('%s %s: %s > %s' % (code, k, old, new),
				            '%s %s: ? > ?' % (code, k))
				setattr(db_cmp, k, spice_cmp[k])

		if spice_cmp['current_user']:
			print('primary_owner_name =',  spice_cmp['current_user'].replace('QVISTEN\\',''))
			db_cmp.primary_owner_name = spice_cmp['current_user'].replace('QVISTEN\\','')
		else:
			db_cmp.primary_owner_name = 'None'

		db_cmp.spiceworks_id = spice_cmp.id
		#if code in PRODUCTION_MACHINES:
		#	db_cmp.production = True
		##db_cmp.comment = COMMENTS.get(code, u'')

	Computer.commit()

##COMMENTS = {
##    'stasjon68': 'Qbrick (meting room)'
##}

##PRODUCTION_MACHINES = [u'qlap02', u'stasjon10', u'qfile01', u'rb01', u'rb02', u'rb03', u'rb04', u'rb05', u'rb06', u'rb07',
##    u'rb08', u'rb09', u'rb10', u'rb11', u'rb12', u'rb13', u'rb14', u'rb15', u'rb16', u'rb17', u'rb18', u'rb19', u'rb20',
##    u'rb21', u'rb22', u'rb23', u'rb24', u'rb25', u'rb26', u'rb27', u'rb28', u'rws01', u'rws02', u'rws03', u'rws04', u'rws05',
##    u'rws06', u'rws07', u'rws08', u'sm01', u'sm02', u'sm03', u'sm04', u'sm05', u'sm06', u'smroom', u'smunit01', u'smunit02',
##    u'smunit03', u'smunit04', u'smunit05', u'smunit06', u'smunit07', u'smunit08', u'smunit09', u'smunit10', u'smunit11',
##    u'smunit12', u'smunit13', u'smunit14', u'stasjon09', u'stasjon34', u'stasjon39', u'stasjon40', u'stasjon42', u'stasjon43',
##    u'stasjon44', u'stasjon46', u'stasjon48', u'stasjon49', u'stasjon50', u'stasjon51', u'stasjon52', u'stasjon53', u'stasjon54', u'stasjon55',
##    u'stasjon56', u'stasjon57', u'stasjon58', u'stasjon60', u'stasjon61', u'stasjon62', u'stasjon63', u'stasjon64', u'stasjon65', u'stasjon66',
##    u'stasjon67', u'stasjon68', u'stasjon69', u'stasjon70', u'stasjon71', u'stasjon72', u'stasjon73', u'stasjon74', u'stasjon75', u'stasjon76',
##    u'stasjon77', u'stasjon78', u'stasjon79', u'stasjon80', u'stasjon81', u'stasjon82', u'stasjon83', u'stasjon84', u'stasjon85', u'laptop12',
##    u'laptop15', u'hallofframe']


if __name__=='__main__':
	# Use  spiceworks_sync.py to both read from Spice and the sync to Qshot
	# using pickles saved by spiceworks_sync
	main()


