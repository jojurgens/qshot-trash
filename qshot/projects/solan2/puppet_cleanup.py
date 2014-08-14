from qshot.sql.model import Shot, Asset
import time
SHOTS = Shot.query(Shot.id, Shot.code, Shot.sm_puppet).filter(Shot.projectname=='solan2_animatic35')
ASSETS = Asset.query(Asset.code, Asset.id).filter(Asset.projectname=='solan2').all()


SHOTS = Shot.find(Shot.projectname=='solan2_animatic35')
ASSETS = Asset.find(Asset.projectname=='solan2')


ASSETS = dict((a.code.lower(), a) for a in ASSETS)
ASSETS['shop lady']   = ASSETS['coffeseller/shop lady']
ASSETS['slappen']     = ASSETS['olram slaapen']
ASSETS['plosen']      = ASSETS['frimand plosen']
ASSETS['postman']     = ASSETS['postmann']
ASSETS['extra man']   = ASSETS['felleskjop mann']
ASSETS['extra man 1'] = ASSETS['felleskjop mann']
ASSETS['extra man 2'] = ASSETS['junkie']
ASSETS['felleskjop man'] = ASSETS['felleskjop mann']
ASSETS['reodor']      = ASSETS['reodor felgen']
ASSETS['post man']    = ASSETS['postmann']
ASSETS['melvin']      = ASSETS['melvind snerken']

for s in SHOTS:
	if s.sm_puppet:
		pupp1 = s.sm_puppet.split('\n')
		pupp2 = [p.split(' - ')[0]\
		                    .split(' no ')[0]\
		                    .split(' on ')[0]\
		                    .split('?')[0]\
		                    .split(' (')[0]\
		                    .split(' not')[0]\
		                    .split(' scarf')[0]\
		                    .split('backpack')[0]\
		                    .split('bouncingboots')[0]\
		                    .split('cheeseharness')[0]\
		                    .split(' skates')[0]\
		                    .strip() for p in pupp1 if p]
		for p in sorted(pupp2):
			if p.lower() not in ASSETS:
				print s.code, p
			else:
				asset = ASSETS[p.lower()]
				if asset not in s.assets:
					s.assets.append(asset)

Shot.commit()

##		print s.code
##		try:
##			print s.sm_puppet
##		except:
##			print 'UNICODE'
##		print '-'*80