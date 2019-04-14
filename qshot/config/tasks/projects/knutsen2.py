from sabeltann import *


if __name__=='__main__':
    print 'STATUS_ASSET'
    print(STATUS_ASSET)

    print '\nTASK_STATUS (not including steps with default statuses)'
    for k,v in TASK_STATUS.items():
        print k.ljust(10), v

    print '\nPIPELINE_STEPS - shot'
    print PIPELINE_STEPS['steps']['Shot']

    print '\nPIPELINE_STEPS - asset'
    print PIPELINE_STEPS['steps']['Asset']