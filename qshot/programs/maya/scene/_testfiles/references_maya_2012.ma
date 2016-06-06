//Maya ASCII 2012 scene
//Name: q002.0_light.ma
//Last modified: Tue, Nov 27, 2012 07:53:57 PM
//Codeset: 1252
file -rdi 1 -ns "suv" -rfn "suvRN" "N:/pelle2/asset/prop/vehicle/suv/suv_cache.mb";
file -rdi 1 -ns "limousin" -rfn "limousinRN" "N:/pelle2/asset/prop/vehicle/limousin/limousin_cache.mb";
file -rdi 1 -ns "richard" -rfn "richardRN" "N:/pelle2/asset/char/main/richard/richard_cache.mb";
file -rdi 1 -ns "politiMester" -rfn "politiMesterRN" "N:/pelle2/asset/char/main/politiMester/politiMester_cache.mb";
file -rdi 1 -ns "carVauxhall" -rfn "carVauxhallRN" "N:/pelle2/asset/prop/vehicle/carVauxhall/carVauxhall_cache.mb";
file -rdi 1 -ns "carVauxhall1" -rfn "carVauxhall1RN" "N:/pelle2/asset/prop/vehicle/carVauxhall/carVauxhall_cache.mb";
file -rdi 1 -ns "gas_station" -rfn "gas_stationRN" "N:/pelle2/asset/set/gas_station/gas_station_high.mb";
file -rdi 2 -pm "gas_station:high_house_gas_stationPM" -ap -pt "original" -ns
		 "gas_station" -rfn "gas_station:high_house_gas_stationRN" "N:/pelle2//asset/set/gas_station/high_house_gas_station.mb";
file -rdi 2 -pm "gas_station:high_house_cityPM" -ap -pt "original" -ns "city"
		 -rfn "gas_station:high_house_cityRN" "N:/pelle2//asset/set/gas_station/high_house_city.mb";
file -rdi 3 -ns "house_06" -rfn "gas_station:city:house_06RN" "N:/pelle2//asset/set/gas_station/subAsset/house_01.mb";
file -rdi 3 -ns "house_02" -rfn "gas_station:city:house_02RN" "N:/pelle2//asset/set/gas_station/subAsset/house_02.mb";
file -rdi 3 -ns "house_03" -rfn "gas_station:city:house_03RN" "N:/pelle2//asset/set/gas_station/subAsset/house_03.mb";
file -rdi 3 -ns "house_04" -rfn "gas_station:city:house_04RN" "N:/pelle2//asset/set/gas_station/subAsset/house_04.mb";
file -rdi 3 -ns "house_05" -rfn "gas_station:city:house_05RN" "N:/pelle2//asset/set/gas_station/subAsset/house_05.mb";
file -rdi 3 -ns "house_07" -rfn "gas_station:city:house_06RN1" "N:/pelle2//asset/set/gas_station/subAsset/house_06.mb";
file -rdi 3 -ns "church" -rfn "gas_station:city:churchRN" "N:/pelle2//asset/set/gas_station/subAsset/church.mb";
file -rdi 3 -ns "kiosk" -rfn "gas_station:city:kioskRN" "N:/pelle2//asset/set/gas_station/subAsset/kiosk.mb";
file -rdi 3 -ns "townhouse" -rfn "gas_station:city:townhouseRN" "N:/pelle2//asset/set/gas_station/subAsset/townhouse.mb";
file -rdi 3 -ns "glasshouse" -rfn "gas_station:city:glasshouseRN" "N:/pelle2//asset/set/gas_station/subAsset/glasshouse.mb";
file -rdi 3 -ns "g_mall" -rfn "gas_station:city:g_mallRN" "N:/pelle2//asset/set/gas_station/subAsset/g_mall.mb";
file -rdi 2 -pm "gas_station:high_house_police_stationPM" -ap -pt "original"
		 -ns "police_station" -rfn "gas_station:high_house_police_stationRN" "N:/pelle2//asset/set/gas_station/high_house_police_station.mb";
file -rdi 3 -ns "policehouse" -rfn "gas_station:police_station:policehouseRN"
		 "N:/pelle2//asset/set/gas_station/subAsset/policehouse.mb";
file -rdi 2 -pm "gas_station:high_house_gas_stationPM" -pt "high_house_gas_stationPM1"
		 -ns "gas_station" -dr 1 -rfn "gas_station:high_house_gas_stationhigh_house_gas_stationPM1RN"
		 "N:/pelle2//asset/set/gas_station/assetDev/high_house_gas_station.ma";
file -rdi 2 -pm "gas_station:high_house_cityPM" -pt "high" -ns "city" -dr 1
		 -rfn "gas_station:high_house_cityhighRN" "N:/pelle2//asset/set/gas_station/assetDev/high_house_city.ma";
file -rdi 2 -pm "gas_station:high_house_police_stationPM" -pt "high" -ns "police_station"
		 -dr 1 -rfn "gas_station:high_house_police_stationhighRN" "N:/pelle2//asset/set/gas_station/assetDev/high_house_police_station.ma";
file -rdi 1 -ns "cam" -rfn "camRN" "N:/pelle2/footage/q002.0/anim/cache/q002.0_anim//camera_q002.0_anim_s001_s004_to_s010_s012_to_s014.ma";
file -rdi 1 -ns "cam1" -rfn "camRN1" "N:/pelle2/footage/q002.0/anim/cache/q002.0_anim//camera_q002.0_anim_s002_s011.ma";
file -rdi 1 -ns "cam2" -rfn "camRN2" "N:/pelle2/footage/q002.0/anim/cache/q002.0_anim//camera_q002.0_anim_s003.0.ma";
file -rdi 1 -rpr "gas_station_setdressing" -rfn "gas_station_setdressingRN"
		 "N:/pelle2/asset/set/gas_station/gas_station_setdressing.mb";
file -rdi 1 -rpr "mountain" -rfn "mountainRN" "N:/pelle2/asset/setdress/mountain/mountain.mb";
file -rdi 1 -rpr "fog" -rfn "fogRN" "N:/pelle2/elements/renderSettings/fog.mb";
file -rdi 1 -rpr "mask_aovs" -rfn "mask_aovsRN" "N:/pelle2/elements/renderSettings/mask_aovs.mb";
file -r -ns "suv" -dr 1 -rfn "suvRN" "N:/pelle2/asset/prop/vehicle/suv/suv_cache.mb";
file -r -ns "limousin" -dr 1 -rfn "limousinRN" "N:/pelle2/asset/prop/vehicle/limousin/limousin_cache.mb";
file -r -ns "richard" -dr 1 -rfn "richardRN" "N:/pelle2/asset/char/main/richard/richard_cache.mb";
file -r -ns "politiMester" -dr 1 -rfn "politiMesterRN" "N:/pelle2/asset/char/main/politiMester/politiMester_cache.mb";
file -r -ns "carVauxhall" -dr 1 -rfn "carVauxhallRN" "N:/pelle2/asset/prop/vehicle/carVauxhall/carVauxhall_cache.mb";
file -r -ns "carVauxhall1" -dr 1 -rfn "carVauxhall1RN" "N:/pelle2/asset/prop/vehicle/carVauxhall/carVauxhall_cache.mb";
file -r -ns "gas_station" -dr 1 -rfn "gas_stationRN" "N:/pelle2/asset/set/gas_station/gas_station_high.mb";
file -r -ns "cam" -dr 1 -rfn "camRN" "N:/pelle2/footage/q002.0/anim/cache/q002.0_anim//camera_q002.0_anim_s001_s004_to_s010_s012_to_s014.ma";
file -r -ns "cam1" -dr 1 -rfn "camRN1" "N:/pelle2/footage/q002.0/anim/cache/q002.0_anim//camera_q002.0_anim_s002_s011.ma";
file -r -ns "cam2" -dr 1 -rfn "camRN2" "N:/pelle2/footage/q002.0/anim/cache/q002.0_anim//camera_q002.0_anim_s003.0.ma";
file -r -rpr "gas_station_setdressing" -dr 1 -rfn "gas_station_setdressingRN" "N:/pelle2/asset/set/gas_station/gas_station_setdressing.mb";
file -r -rpr "mountain" -dr 1 -rfn "mountainRN" "N:/pelle2/asset/setdress/mountain/mountain.mb";
file -r -rpr "fog" -dr 1 -rfn "fogRN" "N:/pelle2/elements/renderSettings/fog.mb";
file -r -rpr "mask_aovs" -dr 1 -rfn "mask_aovsRN" "N:/pelle2/elements/renderSettings/mask_aovs.mb";
requires maya "2012";
requires "mtoa" "0.14.0";
requires "Mayatomr" "2012.0m - 3.9.1.48 ";
requires "shaveNode" "1.1";
requires "stereoCamera" "10.0";
currentUnit -l centimeter -a degree -t film;
fileInfo "application" "maya";
fileInfo "product" "Maya 2012";
fileInfo "version" "2012 x64";
fileInfo "cutIdentifier" "201201180158-821180";
fileInfo "osv" "Microsoft Windows 7 Business Edition, 64-bit Windows 7  (Build 7600)\n";
createNode transform -s -n "persp";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 251.24278592835881 19.005239321490706 355.19653137233064 ;
	setAttr ".r" -type "double3" 6.8616472703954203 -91.399999999997007 0 ;
createNode camera -s -n "perspShape" -p "persp";
	setAttr -k off ".v" no;
	setAttr ".fl" 34.999999999999986;
	setAttr ".coi" 11.919286223425635;
	setAttr ".imn" -type "string" "persp";
	setAttr ".den" -type "string" "persp_depth";
	setAttr ".man" -type "string" "persp_mask";
	setAttr ".tp" -type "double3" 262.53761291503906 16.811054706573486 354.747802734375 ;
	setAttr ".hc" -type "string" "viewSet -p %camera";
	setAttr -s 2 ".b";
	setAttr ".ai_translator" -type "string" "perspective";