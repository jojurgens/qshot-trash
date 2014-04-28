'''Set up WingIDE as Python debugger'''
import os, sys
try:
    import wingdbstub
except:
    sys.path.append(r'C:\Program Files (x86)\Wing IDE 4.1')
    try:
	import wingdbstub
    except:
	sys.path.append(r'C:\Program Files (x86)\Wing IDE 4.1.9-1')
	import wingdbstub

try:
    wingdbstub.Ensure()
except NameError:
    # Obtain exit if fails value
    exit_on_fail = False
    has_key = wingdbstub.has_key

    # Obtain configuration for log file to use, if any
    logfile = os.environ.get('WINGDB_LOGFILE', wingdbstub.kLogFile)
    if logfile == '-' or logfile == None or len(logfile.strip()) == 0:
	    logfile = None

    very_verbose_log = os.environ.get('WINGDB_LOGVERYVERBOSE', wingdbstub.kLogVeryVerbose)
    if type(very_verbose_log) == type('') and very_verbose_log.strip() == '':
	    very_verbose_log = 0

    # Determine remote host/port where the IDE is running
    hostport = os.environ.get('WINGDB_HOSTPORT', wingdbstub.kWingHostPort)
    colonpos = hostport.find(':')
    host = hostport[:colonpos]
    port = int(hostport[colonpos+1:])

    # Determine port to listen on locally for attach requests
    attachport = int(os.environ.get('WINGDB_ATTACHPORT', wingdbstub.kAttachPort))

    # Check if running embedded script
    embedded = int(os.environ.get('WINGDB_EMBEDDED', wingdbstub.kEmbedded))

    # Obtain debug password file search path
    if has_key(os.environ, 'WINGDB_PWFILEPATH'):
	    pwfile_path = os.environ['WINGDB_PWFILEPATH'].split(os.pathsep)
    else:
	    pwfile_path = wingdbstub.kPWFilePath

    # Obtain debug password file name
    if has_key(os.environ, 'WINGDB_PWFILENAME'):
	    pwfile_name = os.environ['WINGDB_PWFILENAME']
    else:
	    pwfile_name = wingdbstub.kPWFileName

    # Load wingdb.py
    wingdb = wingdbstub._ImportWingdb(wingdbstub.WINGHOME, wingdbstub.kUserSettingsDir)
    if wingdb == None:
	    sys.stdout.write("*******************************************************************\n")
	    sys.stdout.write("Error: Cannot find wingdb.py in $(WINGHOME)/bin or $(WINGHOME)/src\n")
	    sys.stdout.write("Error: Please check the WINGHOME definition in wingdbstub.py\n")
	    sys.exit(2)

    # Find the netserver module and create an error stream
    netserver = wingdb.FindNetServerModule(wingdbstub.WINGHOME, wingdbstub.kUserSettingsDir)
    err = wingdb.CreateErrStream(netserver, logfile, very_verbose_log)

    # Start debugging
    debugger = netserver.CNetworkServer(host, port, attachport, err,
	                                        pwfile_path=pwfile_path,
	                                        pwfile_name=pwfile_name,
	                                        autoquit=not embedded)
    debugger.StartDebug(stophere=0)
    os.environ['WINGDB_ACTIVE'] = "1"
    if debugger.ChannelClosed():
	    raise ValueError('Not connected')