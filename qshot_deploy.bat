::RV
C:\Windows\SysWOW64\Robocopy.exe "\\qfile01\pipeline\pipeline\qscripts\qscripts_current\qscripts\packages\qshot\qshot_2_2" "C:\qvisten_pipeline\qshot" /E /DCOPY:T /xo /purge /XF *.p *.rar *.git *.wpr *.wpu *.pyc *.ai /XD .git *docs_api_build docs_api
"C:\qvisten_pipeline\qshot\.kill_pyc.py"