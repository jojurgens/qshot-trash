import qshot

DELETE_EXISTING = """

def delete_existing_files(entry):
    files = Path(entry['parent_dir']).files(entry['match'])
    for f in files:
        try:
            f.remove()
            print 'Delete', f
        except Exception as err:
            print 'ERROR deleting', f
"""

BATCH_TEMPLATE_QUBE = ("""# -*- coding: utf-8-*-
# Written by THIS_FILE (BATCH_TEMPLATE_QUBE)
# Qshot QSHOT_VERSION

import sys, subprocess, pprint, datetime, time, os
sys.path.append(r'C:\qvisten_pipeline\qshot')
from qshot import Path

print('[QSHOT] Running %s' % __file__)

DEFAULTS = {
    'RV_CODEC': 'libx264',
    'RV_OUTPARAMS': 'pix_fmt=yuv420p vcc:b=2000000 acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0',
    'RV_QUALITY': '0.9',
    'RV_OUTFPS': '78',#str(entry.get('fps', qshot.constants.FPS_DEFAULT)),
    'RV_OUTGAMMA': '0.8'
}
FLAGS = {'RVIO': os.getenv('RVIO', 'C:/qvisten_pipeline/programfiles/rv/bin/rvio_hw.exe')}

for k in DEFAULTS.keys():
    env = os.getenv(k)
    name = k.replace('RV_', '')
    value = env if env else DEFAULTS[k]
    #if ' ' in value:
    #        value = '"%s"' % value

    flagstr = '-%s %s' % (name.lower(), value)
    if env:
        print('[QSHOT] Set flag to environment variable: %s' % flagstr)
    else:
        print('[QSHOT] Set flag to default value: %s' % flagstr)
    FLAGS[name] = flagstr

# -----------------------------------------------------------------------------

BATCH_COMMANDS = <<<BATCH_COMMANDS>>>
DELETE_EXISTING

def run_job(entry):
    if entry.get('delete_existing'):
        delete_existing_files(entry['delete_existing'])
    print 'Writing '+entry['output']

    parentdir = os.path.dirname(entry['output'])
    if not os.path.exists(parentdir):
        print("[QSHOT] Create output folder '%s'" % parentdir)
        os.mkdir(parentdir)

    print('-'*100)
    print('[QSHOT] Execute Rvio command: %s' % entry['command'])
    print('-'*100)
    print('')
    sys.stdout.flush()

    process = subprocess.Popen(entry['command'])
    print 'RESULT:', process.communicate()

    print('-'*100)
    print('[QSHOT] Executed Rvio command: %s' % entry['command'])
    print('[QSHOT] Output: %s' % entry['output'])


if __name__=='__main__':
    print('[QSHOT] sys.argv: %s' % sys.argv)
    print('[QSHOT] flags: %s' % FLAGS)

    if len(sys.argv)==1:
        # Run all jobs
        for index, entry in enumerate(BATCH_COMMANDS):
            run_job(entry)
            print 'Finished %i of %i' % (index+1, len(BATCH_COMMANDS))
    else:
        # When this is called with a number (usually when running in Qube),
        # execute the corresponding job in the BATCH_COMMANDS list.
        index = int(sys.argv[1])
        print('[QSHOT] Run job %i of %i' % (index+1, len(BATCH_COMMANDS)))
        run_job(BATCH_COMMANDS[index])
        print('[QSHOT] Finished %i of %i' % (index+1, len(BATCH_COMMANDS)))

    sys.exit(0)""".replace('DELETE_EXISTING', DELETE_EXISTING)
                  .replace('QSHOT_VERSION', qshot.__version__))

##__BATCH_TEMPLATE_STANDALONE = ("""# -*- coding: utf-8-*-
### Written by THIS_FILE (BATCH_TEMPLATE_STANDALONE)
##
##import sys, subprocess, pprint, datetime, time, os
##sys.path.append(r'C:\qvisten_pipeline\qshot')
##from qshot import Path
##FLAGS = {}
##for k in ('codec', 'outparams', 'outgamma', 'quality', 'outfps'):
##    if os.getenv(k):
##        FLAGS[k.upper()] = '-%s %s' %  (k, os.getenv(k))
##    else:
##        FLAGS[k.upper()] = ''
##
##BATCH_COMMANDS = {0}
##DELETE_EXISTING
##
##if __name__=='__main__':
##    tm = time.time()
##    for i, entry in enumerate(BATCH_COMMANDS):
##        output = Path(entry['output'])
##        if not entry.get('overwrite') and output.exists(): # this gonna fail on imseq %04d etc
##            print 'Skip job %i of %i - %s' % (i+1, len(BATCH_COMMANDS), output)
##        else:
##            if entry.get('delete_existing'):
##                delete_existing_files(entry['delete_existing'])
##            output.parent.mkdir()
##            #output.parent.startfile()
##            print '-'*80
##            pprint.pprint(entry)
##            print '-'*80
##            print 'Writing '+entry['output']
##            process = subprocess.Popen(entry['command'])
##            print 'RESULT:', process.communicate()
##            print '-'*80
##            print 'Finished %i of %i' % (i+1, len(BATCH_COMMANDS))
##            print entry['command']
##            print entry['output']
##    print 'Finished all in %s seconds/%s minutes' % (round(time.time()-tm, 1),
##                                                     round((time.time()-tm)/60, 1))
##""".replace('DELETE_EXISTING', DELETE_EXISTING)
##   .replace('THIS_FILE', __file__))