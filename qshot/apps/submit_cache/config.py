
_RUN_IN_SUBPROCESS = False

COMMAND_FLAGS = {
	'sabeltann2': (
		'cache',
		'assetsim',
		'groom',
		#'assets',
		'stichGroom',
		'stichAssetsim',
		'runup',
		#'args'
	),
	'default':  (
	   'cache',
	   'cacherender',
	   'groomexport',
	   'clothsim',
	   'hairsim',
	   'wrap',
	   'slaprender',
	   'runup',
   )
}
for prj in ('heltsuper', 'spermageddon', 'bukkene'):
	COMMAND_FLAGS[prj] = COMMAND_FLAGS['sabeltann2']

PACKAGES = [
	'studio', 'qcache', 'qudini', 'qsd', 'qhda', 'qpublish'
]

QCACHE_DOC = """
<table border="1" cellpadding="5" cellspacing="0">
    <thead>
        <tr>
            <th>Name</th>
            <th>Type</th>
            <th>Explanation</th>
            <th>Default Value</th>
        </tr>
    </thead>
    <tbody>
        <!-- GUI Args -->
        <tr>
            <td>projectname</td>
            <td>str</td>
            <td>Project name</td>
            <td></td>
        </tr>
        <tr>
            <td>shots</td>
            <td>str</td>
            <td>Comma separated list of shot names</td>
            <td>''</td>
        </tr>
        <tr>
            <td>animfile</td>
            <td>str</td>
            <td>Maya scene</td>
            <td></td>
        </tr>
        <tr>
            <td>assets</td>
            <td>str</td>
            <td>Assets</td>
            <td>''</td>
        </tr>
        <tr>
            <td>cache</td>
            <td>bool</td>
            <td>Cache</td>
            <td>False</td>
        </tr>
        <tr>
            <td>assetsim</td>
            <td>bool</td>
            <td>Submit cloth jobs and groom jobs</td>
            <td>False</td>
        </tr>
        <tr>
            <td>dryrun</td>
            <td>bool</td>
            <td>Run in dryrun mode, test to see if job is already active in deadline</td>
            <td>False</td>
        </tr>
        <tr>
            <td>groomexport</td>
            <td>bool</td>
            <td>Submit groom</td>
            <td>False</td>
        </tr>
        <tr>
            <td>clothsim</td>
            <td>bool</td>
            <td>Submit clothsim</td>
            <td>False</td>
        </tr>
        <tr>
            <td>hairsim</td>
            <td>bool</td>
            <td>Submit hairsim</td>
            <td>False</td>
        </tr>
        <tr>
            <td>wrap</td>
            <td>bool</td>
            <td>Submit wrap</td>
            <td>False</td>
        </tr>
        <tr>
            <td>runup</td>
            <td>bool</td>
            <td>Cache custom runup</td>
            <td>False</td>
        </tr>
        <tr>
            <td>cacherender</td>
            <td>bool</td>
            <td>Submit cache render</td>
            <td>True</td>
        </tr>
        <tr>
            <td>slaprender</td>
            <td>bool</td>
            <td>Submit slap render</td>
            <td>False</td>
        </tr>
        <tr>
            <td>bootstrap</td>
            <td>action='store_true'</td>
            <td>Bootstrap studio environment with given project</td>
            <td>False</td>
        </tr>
        <tr>
            <td>pythonpath</td>
            <td>str</td>
            <td>Python path</td>
            <td></td>
        </tr>
        <tr>
            <td>f</td>
            <td>str</td>
            <td>Unnamed argument</td>
            <td></td>
        </tr>
        <!-- Debug Args -->
        <tr>
            <td>debug_job_suffix</td>
            <td>str</td>
            <td>Add a string as suffix to job. Uses random string if value is '1'</td>
            <td>''</td>
        </tr>
        <tr>
            <td>debug_wing</td>
            <td>action='store_true'</td>
            <td>Connect to WingIde when submit.py runs in Deadline</td>
            <td>False</td>
        </tr>
        <tr>
            <td>debug_machine</td>
            <td>str</td>
            <td>Specify which machine to run the job on</td>
            <td>''</td>
        </tr>
        <tr>
            <td>debug_priority</td>
            <td>str</td>
            <td>Override default priority</td>
            <td>''</td>
        </tr>
        <tr>
            <td>debug_fakerun</td>
            <td>action='store_true'</td>
            <td>Run without actually writing any files</td>
            <td>False</td>
        </tr>
        <tr>
            <td>quit_when_done</td>
            <td>action='store_true'</td>
            <td>Quit when done</td>
            <td></td>
        </tr>
    </tbody>
</table>

"""