from fnmatch import fnmatch
import sys
sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
import qb
jobs = qb.jobinfo(status=['blocked', 'pending','running'])

jobs1 = [j for j in jobs if fnmatch(j['name'], 'elias*main*arnold*')]
print 'elias main pending ', sum([job['todotally']['pending']  for job in jobs1])
print 'elias main blocked ', sum([job['todotally']['blocked']  for job in jobs1])
print 'elias main waiting ', sum([job['todotally']['waiting']  for job in jobs1])
print 'elias main running ', sum([job['todotally']['running']  for job in jobs1])
print 'elias main failed  ', sum([job['todotally']['failed']   for job in jobs1])
print 'elias main killed  ', sum([job['todotally']['killed']   for job in jobs1])
print 'elias main complete', sum([job['todotally']['complete'] for job in jobs1])
print

jobs2 = [j for j in jobs if fnmatch(j['name'], 'elias*arnold*') and 'main' not in j['name']]
print 'elias extra pending ', sum([job['todotally']['pending']  for job in jobs2])
print 'elias extra blocked ', sum([job['todotally']['blocked']  for job in jobs2])
print 'elias extra waiting ', sum([job['todotally']['waiting']  for job in jobs2])
print 'elias extra running ', sum([job['todotally']['running']  for job in jobs2])
print 'elias extra failed  ', sum([job['todotally']['failed']   for job in jobs2])
print 'elias extra killed  ', sum([job['todotally']['killed']   for job in jobs2])
print 'elias extra complete', sum([job['todotally']['complete'] for job in jobs2])
print


jobs3 = [j for j in jobs if fnmatch(j['name'].lower(), 'olsen*arnold*')]
print 'olsen pending ', sum([job['todotally']['pending']  for job in jobs3])
print 'olsen blocked ', sum([job['todotally']['blocked']  for job in jobs3])
print 'olsen waiting ', sum([job['todotally']['waiting']  for job in jobs3])
print 'olsen running ', sum([job['todotally']['running']  for job in jobs3])
print 'olsen failed  ', sum([job['todotally']['failed']   for job in jobs3])
print 'olsen killed  ', sum([job['todotally']['killed']   for job in jobs3])
print 'olsen complete', sum([job['todotally']['complete'] for job in jobs3])

raw_input('')