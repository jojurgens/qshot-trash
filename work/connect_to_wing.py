import os,sys,datetime,pprint,time

if __name__=='__main__':
    what = "sys.argv[1]"
    qube_env = dict((k,os.getenv(k)) for k in os.environ if k.startswith('QB'))
    envvars = {}
    for k in ['ARNOLD_PATH','MTOA_VERSION','SHOT']:
        if k in os.environ:
            envvars[k] = os.getenv(k)
    data = {
        'qube': qube_env,
        'job': envvars,
        'vars': dict((k,v) for k,v in os.environ.items()\
                    if k not in envvars and k not in qube_env)
    }
    print pprint.pformat(data)

    f = open(r'c:\qvisten_pipeline\qshot-dev\qshot\WNIG_%s.txt'\
             % datetime.datetime.now().strftime('%Y-%m-%d__%H.%M.%S'), 'w')
    #         % (sys.argv(1), qube_env[, 'w')

    f.write(pprint.pformat(data))
    f.close()



    '''Set up WingIDE as Python debugger'''
    import os, sys
    if os.path.exists(r'C:\Program Files (x86)\Wing IDE 5.1'):
        sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.1')
    else:
        sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.0')
    try:
        import wingdbstub

        Ensure = wingdbstub.Ensure
        Ensure()
    except Exception as err:
        print 'Connecting to WingIde failed:', repr(err)
        print repr(err)

    os