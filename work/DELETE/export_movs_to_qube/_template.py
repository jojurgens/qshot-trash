# -*- coding: utf-8-*-
# Written by {THIS_FILE}
# Qshot {QSHOT_VERSION}

from __future__ import print_function, division
import sys, subprocess, os, socket
import datetime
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

def verify_output(entry, mov_date, raise_exception=True):
    def job_failed(entry, msg, extra_text=''):
        error_explanation = (
            'The source footage may not exist; the machine this job ran on (%s)\n'
            'may have problems with Rvio; Qube/Deadline may not have write permission, \n'
            'or something else went wrong. Make sure the source footage actually exists,\n'
            'or try to omit the machine from the job. You can also try to run the job locally.\n'
            ) % socket.gethostname()
        sep = '-'*80
        print(('{{sep}}'
               '\nMISERABLE FAILURE'
               '\nExporting {{entry[output]}}:'
               '\n{{msg}} {{extra_text}}'
               '\n\n{{error_explanation}}'
               '\n{{sep}}').format(**locals()))
        if raise_exception:
            raise OSError(msg)
        else:
            return msg

    if mov_date:
        new_time = os.path.getmtime(entry['output'])
        if os.path.getmtime(entry['output'])==mov_date:
            return job_failed(entry, ('Movie has same date as previous version (%s)'
                                      % datetime.datetime.fromtimestamp(mov_date)),
                              '- most likely, no new mov was saved.')
        else:
            print('Old/new date: %s / %s'
                  % (datetime.datetime.fromtimestamp(new_time),
                     datetime.datetime.fromtimestamp(mov_date)))
    else:
        if not os.path.exists(entry['output']):
            return job_failed(entry, 'Cannot find output movie')
    return True


if __name__=='__main__':
    print('[QSHOT] sys.argv: %s' % sys.argv)
    print('[QSHOT] flags: %s' % FLAGS)

    # Wiseguys dailies hack
    if 'wiseguy' in BATCH_COMMANDS[0]['output']:
        os.system('qshot pull')
        sys.path.append(r'\\storage01\commercial\wiseguy\2020_partnertrailer\editorial')
        import export_dailies

    if len(sys.argv)==1:
        # Submit all jobs in one go
        errors = []
        # Running standalone. Just loop through all jobs
        for index, entry in enumerate(BATCH_COMMANDS):
            # If a mov already exists, remember the date and size
            if os.path.exists(entry['output']):
                mov_date = os.path.getmtime(entry['output'])
            else:
                mov_date = None

            print('[QSHOT] Run job %i of %i' % (index+1, len(BATCH_COMMANDS)))
            run_job(entry)

            result = verify_output(entry, mov_date, raise_exception=False)
            if result is True:
                print('Finished %i of %i' % (index+1, len(BATCH_COMMANDS)))
            else:
                errors.append('%s - %s' % (entry['output'], result))

            # Wiseguys dailies hack
            if 'wiseguy' in entry['output']:
                export_dailies.copy_dailies(entry['output'], dry_run=False)

        if os.name=='nt':
            os.system('explorer /select, "%s"'
                      % BATCH_COMMANDS[0]['output'].replace('/', '\\'))
        if errors:
            print('\n'.join(errors))
            raise Exception('Shit got sick')
    else:
        # Submit individual job...
        # When this is called with a number (usually when running in Qube),
        # execute the corresponding job in the BATCH_COMMANDS list.
        index = int(sys.argv[1])
        entry = BATCH_COMMANDS[index]

        # If a mov already exists, remember the date and size
        if os.path.exists(entry['output']):
            mov_date = os.path.getmtime(entry['output'])
        else:
            mov_date = None

        # EXECUTE RVIO COMMAND
        print('[QSHOT] Run job %i of %i' % (index+1, len(BATCH_COMMANDS)))
        run_job(entry)

        verify_output(entry, mov_date)

        print('[QSHOT] Output: %s' % entry['output'])
        print('[QSHOT] Finished %i of %i' % (index+1, len(BATCH_COMMANDS)))

        if 'wiseguy' in BATCH_COMMANDS[0]['output']:
            print('[QSHOT] Sync to dailies folder')
            export_dailies.copy_dailies(entry['output'], dry_run=False)

    sys.exit(0)