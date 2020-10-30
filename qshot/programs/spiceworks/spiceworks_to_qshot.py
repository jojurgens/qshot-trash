# -*- coding: utf-8-*-

import datetime as dt
import dateutil.parser
import qshot
import qshot.programs.spiceworks as sp
from qshot.sql.model import Computer
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True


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
		##		print(u'{name} "{location}" "{primary_owner_name}"'.format(**spice_cmp))

		for k in ('name', 'primary_owner_name', 'ip_address',
				  'last_boot_up_time', 'manufacturer',
				  'processor_type', 'raw_model', 'location',
		          'human_readable_memory', 'device_type'):
			value = spice_cmp[k]
			if k=='last_boot_up_time' and value:
				value = dateutil.parser.parse(spice_cmp[k]).strftime('%Y-%m-%d %H:%M:%S')
			if k=='primary_owner_name':
				if value.lower().startswith('hovedkvarteret'):
					value = 'Hovedkvarteret'
				elif value in (None, '', 'Administrator', 'Qvisten Animation AS', 'QvistenInstall'):
					if 'server' in spice_cmp['location'].lower():
						value = 'Server Room'
					elif 'etasje' in spice_cmp['location'].lower() and '@' in value:
						value = value.lower().split('@').strip()
					else:
						value = spice_cmp['location']

			old, new = getattr(db_cmp, k), value
			if old != new\
			   and not (old,new)==('',None):
				if k != 'last_boot_up_time':
					qshot.PRINT('%s %s: %s > %s' % (code, k, old, new),
								'%s %s: ? > ?' % (code, k))
				setattr(db_cmp, k, value)

		db_cmp.spiceworks_id = spice_cmp.id
		db_cmp.updated_at = dt.datetime.now()
	Computer.commit()


if __name__=='__main__':
	# Use  spiceworks_sync.py to both read from Spice and the sync to Qshot
	# using pickles saved by spiceworks_sync
	main()


