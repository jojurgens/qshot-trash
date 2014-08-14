from qshot.sql.model import Shot, Asset
import time
shots = Shot.query(Shot.id, Shot.code, Shot.sm_puppet).filter(Shot.projectname=='solan2_animatic35')
assets = Asset.query(Asset.code, Asset.id).filter(Asset.projectname=='solan2').all()
assets = dict((a.code.lower(), a) for a in assets)
assets['shop lady'] = assets['coffeseller/shop lady']

for s in shots:
	if s.sm_puppet:
		pupp1 = s.sm_puppet.split('\n')
		pupp2 = [p.split(' - ')[0]\
		                    .split(' no ')[0]\
		                    .split(' on ')[0]\
		                    .split(' (on ')[0]\
		                    .split('backpack')[0]\
		                    .split('bouncingboots')[0]\
		                    .split('bouncingboots')[0]\
		                    .split('bouncingboots')[0]\
		                    .strip() for p in pupp1 if p]
		for p in pupp2:
			if p.lower() not in assets:
				print s.code, p
##		print s.code
##		try:
##			print s.sm_puppet
##		except:
##			print 'UNICODE'
##		print '-'*80