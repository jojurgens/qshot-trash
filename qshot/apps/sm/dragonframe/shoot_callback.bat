rem echo %* >> c:\rtshoot\logs\shoot_callback_bat.log
C:\python27\python.exe "C:\qvisten_pipeline\qshot\qshot-master\qshot\sm\dragonframe\shoot_callback.py" -seq %1 -shot %2 -take %3 -action %4 -frame %5 -exposure %6 -exposure_name %7 -image_path %8 %9


:: echo Production    : %1  >>  c:\qvisten_pipeline\qshot_deploy-dev\qshot-master\qshot\programs\dragon\scripts\shoot_callback_KAKA.txt
:: echo S3ene         : %2  >>  c:\qvisten_pipeline\qshot_deploy-dev\qshot-master\qshot\programs\dragon\scripts\shoot_callback_KAKA.txt
:: echo Take          : %3  >>  c:\qvisten_pipeline\qshot_deploy-dev\qshot-master\qshot\programs\dragon\scripts\shoot_callback_KAKA.txt
:: echo Action        : %4  >>  c:\qvisten_pipeline\qshot_deploy-dev\qshot-master\qshot\programs\dragon\scripts\shoot_callback_KAKA.txt
:: echo Frame         : %5  >>  c:\qvisten_pipeline\qshot_deploy-dev\qshot-master\qshot\programs\dragon\scripts\shoot_callback_KAKA.txt
:: echo Exposure      : %6  >>  c:\qvisten_pipeline\qshot_deploy-dev\qshot-master\qshot\programs\dragon\scripts\shoot_callback_KAKA.txt
:: echo Exposure Name : %7  >>  c:\qvisten_pipeline\qshot_deploy-dev\qshot-master\qshot\programs\dragon\scripts\shoot_callback_KAKA.txt
:: echo Image Path    : %8  >>  c:\qvisten_pipeline\qshot_deploy-dev\qshot-master\qshot\programs\dragon\scripts\shoot_callback_KAKA.txt
:: echo ------------------------------------------------------- >>  c:\qvisten_pipeline\qshot_deploy-dev\qshot-master\qshot\programs\dragon\scripts\shoot_callback_KAKA.txt