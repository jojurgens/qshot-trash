# -*- coding: utf-8-*-
# Written by {THIS_FILE}
# Qshot {QSHOT_VERSION}

import sys, subprocess, datetime, os
import studio
studio.bootstrap()
from qshot import Path

print('[QSHOT] Running %s' % __file__)

DEFAULTS = {{
{ENVIRONMENT_VARIABLES}
}}
FLAGS = {{'RVIO': os.getenv('RVIO', DEFAULTS['RVIO'])}}


for k in ['OUTFPS', 'OUTGAMMA', 'CODEC', 'QUALITY', 'OUTPARAMS']:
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

BATCH_COMMANDS = {BATCH_COMMANDS}

def delete_existing_files(entry):
    files = Path(entry['parent_dir']).files(entry['match'])
    for f in files:
        try:
            f.remove()
            print('Delete %s' % f)
        except Exception as err:
            print('ERROR deleting %s' % f)

def run_job(entry):
    if entry.get('delete_existing'):
        delete_existing_files(entry['delete_existing'])
    print('Writing '+entry['output'])

    parentdir = os.path.dirname(entry['output'])
    if not os.path.exists(parentdir):
        print("[QSHOT] Create output folder '%s'" % parentdir)
        os.mkdir(parentdir)

    print('-'*100)
    print('[QSHOT] Execute Rvio command: %s' % entry['command'])
    print('-'*100)
    print('')
    sys.stdout.flush()

    process = subprocess.Popen(entry['command'],
                               stderr=subprocess.PIPE)
    # Don't connect stdout - we want printing while process runs. Fix later
	#                           stdout=subprocess.PIPE,
    process.communicate() # FIXME: Handle stderr here

    print('-'*100)
    print('[QSHOT] Executed Rvio command: %s' % entry['command'])
    print('[QSHOT] Output: %s' % entry['output'])


if __name__=='__main__':
    print('[QSHOT] sys.argv: %s' % sys.argv)
    print('[QSHOT] flags: %s' % FLAGS)

    # Wiseguys dailies hack
    if 'wiseguy' in BATCH_COMMANDS[0]['output']:
        os.system('qshot pull')
        sys.path.append(r'\\storage01\commercial\wiseguy\2020_partnertrailer\editorial')
        import export_dailies

    if len(sys.argv)==1:
        # Running standalone. Just loop through all jobs
        for index, entry in enumerate(BATCH_COMMANDS):
            print('Sync to dailies folder')
            run_job(entry)
            print('Finished %i of %i' % (index+1, len(BATCH_COMMANDS)))

            # Wiseguys dailies hack
            if 'wiseguy' in entry['output']:
                export_dailies.copy_dailies(entry['output'], dry_run=False)

        if os.name=='nt':
            os.system('explorer /select, "%s"'
                      % BATCH_COMMANDS[0]['output'].replace('/', '\\'))
    else:
        # When this is called with a number (usually when running in Qube),
        # execute the corresponding job in the BATCH_COMMANDS list.
        index = int(sys.argv[1])
        entry = BATCH_COMMANDS[index]

        print('[QSHOT] Run job %i of %i' % (index+1, len(BATCH_COMMANDS)))
        run_job(entry)
        print('[QSHOT] Finished %i of %i' % (index+1, len(BATCH_COMMANDS)))

        if 'wiseguy' in BATCH_COMMANDS[0]['output']:
            print('[QSHOT] Sync to dailies folder')
            export_dailies.copy_dailies(entry['output'], dry_run=False)

    sys.exit(0)