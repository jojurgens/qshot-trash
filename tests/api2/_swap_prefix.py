import sys
sys.path.append(r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev')
from qshot import Path

files = Path(__file__).parent.files('*.py')
api2 = any(['api2' in f.name for f in files])

if api2:
	for f in files:
		f.rename(f.replace('api2_', 'api_'))
else:
	for f in files:
		f.rename(f.replace('api_', 'api2_'))


files2 = (Path(__file__).parent / 'api_relationships').files('*.py')

if api2:
	for f in files2:
		f.rename(f.replace('rel2', 'rel'))
else:
	for f in files:
		f.rename(f.replace('rel', 'rel2'))