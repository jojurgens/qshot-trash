import os
import time
import run_maintenance
FITTE = __file__.replace('_manual','')
i = 1
while 1:
    TIMES = []
    print 'DO BOINK', i
    i += 1
    for cmd in run_maintenance.COMMANDS:
        print 'Running',cmd
        tm = time.time()
        result = os.system(FITTE+' '+cmd)
        print result, cmd
        TIMES.append([cmd, round(time.time()-tm, 3)])
        print '\n'
        print '*'*80
        print '\n\n'

    for cmd, tm in TIMES:
        print cmd.ljust(20,'.')+str(tm)
    for x in range(100):
        print 'Sleeping', time.time()
        time.sleep(3)