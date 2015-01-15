import os
import time
import run_maintenance

FITTE = __file__.replace('_manual','')
i = 1
while 1:
    print 'DO BOINK', i
    i += 1
    for cmd in run_maintenance.COMMANDS:
        print 'Running',cmd
        result = os.system(FITTE+' '+cmd)
        print result, cmd
        print '\n'
        print '*'*80
        print '\n\n'

    for x in range(100):
        print 'Sleeping', time.time()
        time.sleep(3)