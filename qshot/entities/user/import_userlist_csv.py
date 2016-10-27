MSPROJECT_NAMES = """Are Austnes
Carl Corneil
Daniel Sappa
David Rodriguez
Eva Jansson
Frode Mohrsen
Ida Bratrud
Jonas Larsen
Khim Tengesdal
Morten Øverlie
Randi Vedeld
Raymond Kreppene
Steven Elvesaeter
Yaprak Morali
Borja Veganzones
Olve Askim
Vibeke Cleaverley Rodriguez
William Ashurst
Armando
Ola Haldor
Nicolas Valade
Hoss
William Eckbo Avgerinos
Per
Maja Bugge
David Beer
Henrik
Will A
Arnfinn
Henrik Linnes
Morten Lund Hansen
Steven
Morten
Vibeke
Dani
Yaprak
William
Maja
Jimmy
Jonas Martin Larsen
Ola Haldor Voll
Peter Spence
Morten Lund
Jimmy Johansson
Arnfinn Moseng
""".split('\n')
from qshot.sql.model import User
users = User.find()
users = dict((usr.name, usr) for usr in users)
for line in MSPROJECT_NAMES:
	if line not in users:
		print line
	else:
		users[line].ms_project_name = line
User.commit()
### -*- coding: utf-8-*-
### disgusting Excel export from Tripletex:
##CSV = u"""003 Carl Franklin Corneil ;E-post;
##;carl@qvisten.no;
##;Adresse;
##;Motzfeldts gate 7, 0187 Oslo, Norge;
##;Mobil;
##;98099595;
##;;
##;;
##005 Yaprak Morali Austnes ;E-post;
##;yaprak@qvisten.no;
##;Adresse;
##;Jens Bjelkes gate 18 B, 0562 Oslo, Norge;
##;Mobil;
##;41184430;
##;;
##;;
##009 Steven Elvesæter ;E-post;
##;steven.e@qvisten.no;
##;Adresse;
##;Hegdehaugsveien 5 A, 0352 Oslo, Norge;
##;Mobil;
##;99752211;
##;;
##;;
##010 Raymond Kreppene ;E-post;
##;raymond@qvisten.no;
##;Adresse;
##;Rognerudveien 18 D, 0681 Oslo, Norge;
##;Mobil;
##;93058196;
##;;
##;;
##012 Eva Kristin Jansson ;E-post;
##;eva@qvisten.no;
##;Adresse;
##;Dyretråkket 31, 1251 Oslo, Norge;
##;Mobil;
##;92069255;
##;;
##;;
##013 Thomas Eklo Skaara ;E-post;
##;thomas@qvisten.no;
##;Adresse;
##;Kruses gate 1, 0263 Oslo, Norge;
##;Mobil;
##;46968730;
##;;
##;;
##015 Are Austnes ;E-post;
##;are@qvisten.no;
##;Adresse;
##;Jens Bjelkes gate 18 B, 0562 Oslo, Norge;
##;Mobil;
##;41500452;
##;;
##;;
##016 Frode Mohrsen ;E-post;
##;frode@qvisten.no;
##;Adresse;
##;Vibes gate 22, 0356 Oslo, Norge;
##;Mobil;
##;41621213;
##;;
##;;
##017 Khim Roger Tengesdal ;E-post;
##;khim@qvisten.no;
##;Adresse;
##;Karlstadgata 8 A, 0553 Oslo, Norge;
##;Mobil;
##;48290823;
##;;
##;;
##018 Morten Christian Øverlie ;E-post;
##;morten@qvisten.no;
##;Adresse;
##;Sigurdsgate 20 A, 0650 Oslo, Norge;
##;Mobil;
##;48116439;
##;;
##;;
##082 Daniel Sappa ;E-post;
##;danisappa@gmail.com;
##;Adresse;
##;Welhavensgate 2, 0166 Oslo, Norge;
##;Mobil;
##;48192993;
##;Hjem;
##;41794574832;
##;;
##;;
##083 Marius Vibe ;E-post;
##;vibe.film@yahoo.com;
##;Adresse;
##;Bekkelagsterrassen 6, 1177 Oslo, Norge;
##;Mobil;
##;91359554;
##088 Olve Askim ;E-post;
##;olvea@yahoo.com;
##;Adresse;
##;Thereses gate 9, 0358 Oslo, Norge;
##;Mobil;
##;45667790;
##090 Vibeke Cleaverley Rodriguez ;E-post;
##;vibeke@qvisten.no;
##;Adresse;
##;Dælenenggata 11 E, 0567 Oslo, Norge;
##;Mobil;
##;41304033;
##;;
##;;
##;;
##;;
##091 David C Rodriguez ;E-post;
##;pbnjgod@gmail.com;
##;Adresse;
##;Dælenenggata 11 E, 0567 Oslo, Norge;
##;Hjem;
##;14155152395;
##092 Malin Engseth ;E-post;
##;tigon.xz@gmail.com;
##;Adresse;
##;Gamleveien 142, 2410 Hernes, Norge;
##;Mobil;
##;95117021;
##093 Randi Vedeld ;E-post;
##;Randi@qvisten.no;
##;Adresse;
##;Treschows gate 15 C, 0470 Oslo, Norge;
##;Mobil;
##;90994251;
##;;
##;;
##094 Lucas Pettersson ;E-post;
##;lucaspettersson89@gmail.com;
##;Adresse;
##;Birger Jarlsgatan 129 A, 113 56 STOCKHOLM, Sverige;
##;Hjem;
##;46730712395;
##;;
##;;
##098 Espen Schei ;E-post;
##;espenschei@yahoo.no;
##;Adresse;
##;Sverdrupsgate 9a, 0559 Oslo, Norge;
##;Mobil;
##;40860982;
##;;
##;;
##;;
##;;
##104 Borja Veganzones ;E-post;
##;borja@qvisten.no;
##;Adresse;
##;Bestum skolevei 1 B, 0280 Oslo;
##;Mobil;
##;45195777;
##;;
##;;
##115 Ole Christian Løken ;E-post;
##;olecloken@gmail.com;
##;Adresse;
##;Karupveien 30, 2005 Rælingen;
##;Mobil;
##;988 49 080;
##123 Bjarne Drageset Anmarkrud ;E-post;
##;bjarnetv@outlook.com;
##;Adresse;
##;Rathkesgate 14b, 0558 Oslo, Norge;
##;Mobil;
##;90508956;
##;;
##;;
##124 Martin Drageset Anmarkrud ;E-post;
##;haingis@gmail.com;
##;Adresse;
##;Rosenberggaten 30, 5015 Bergen, Norge;
##;Mobil;
##;93203188;
##;;
##;;
##519 Morten Nygaard Pedersen ;E-post;
##;morten.n.pedersen@gmail.com;
##;Adresse;
##;Krumgata 2, 0170 Oslo, Norge;
##;Mobil;
##;41128109;
##523 William John Ashurst ;E-post;
##;willie.ashurst@gmail.com;
##;Adresse;
##;Blakstad Hageby 12 B, 1392 Vettre, Norge;
##;Mobil;
##;47892276;
##524 Jonas Martin Larsen ;E-post;
##;post@jonasmlarsen.com;
##;Adresse;
##;H0301, Frederik Glads gate 22b, 0482 Oslo, Norge;
##;Mobil;
##;92495058;
##549 Eilef Sandnæs ;E-post;
##;Heileif@msn.com;
##;Adresse;
##;Frederiks Glads gate 22B, 0482 Oslo, Norge;
##;Mobil;
##;917 13 147;
##001 Ove Heiborg ;E-post;
##;ove@qvisten.no;
##;Adresse;
##;Frimannsgate 20, 0165 Oslo, Norge;
##;Mobil;
##;90104576;
##002 Mia Lindgren ;E-post;
##;mia@qvisten.no;
##;Adresse;
##;Haugeråsen 49 b, 1480 Slattum, Norge;
##;Mobil;
##;90166979;
##004 Rasmus Andre Sivertsen ;E-post;
##;rasmus@qvisten.no;
##;Adresse;
##;Tromsøgata 21, 0565 Oslo, Norge;
##;Mobil;
##;91643264;
##006 Alexandra Chauvin ;E-post;
##;alexandra@qvisten.no;
##;Adresse;
##;Frimannsgt 20, 0165 Oslo, Norge;
##;Mobil;
##;93675331;
##007 Fredrik Fottland ;E-post;
##;fredrik@qvisten.no;
##;Adresse;
##;Ekebergveien 307, 1166 Oslo, Norge;
##;Mobil;
##;92609922;
##;;
##;;
##008 Georg Barlindhaug Ellingsen ;E-post;
##;georg@qvisten.no;
##;Adresse;
##;Blåbærstien 18, 1450 Nesoddtangen, Norge;
##;Mobil;
##;99469136;
##;;
##;;
##011 Cecilie Koller ;E-post;
##;cecilie@qvisten.no;
##;Adresse;
##;Michelets vei 112 E, 1368 Stabekk, Norge;
##;Mobil;
##;90179459;
##;;
##;;
##014 Martin Skarbø ;E-post;
##;martin@qvisten.no;
##;Adresse;
##;Grenseveien 30 C, 0571 Oslo, Norge;
##;Mobil;
##;91841890;
##019 Jo Hjertaker Jürgens ;E-post;
##;jo@qvisten.no;
##;Adresse;
##;Korsgt 27 C, 0657 Oslo, Norge;
##;Mobil;
##;97538451;
##;;
##;;
##020 Irene Sødal ;E-post;
##;irene@qvisten.no;
##;Adresse;
##;Frognerseterveien 1 A, 0775 Oslo, Norge;
##;Mobil;
##;90606020;
##;;
##;;
##021 Alexander Rydberg ;E-post;
##;alexander@rydberg.no;
##;Adresse;
##;Agmund Bolts Vei 47, 0664 Oslo, Norge;
##;Mobil;
##;94014132;
##;;
##;;
##022 Petter Byermoen Jahre ;E-post;
##;pbjahre@broadpark.no;
##;Adresse;
##;Fløyveien 45, 3084 Holmestrand, Norge;
##;Mobil;
##;91396044;
##;;
##;;
##024 Elisabeth Opdal ;E-post;
##;elisabeth@qvisten.no;
##;Adresse;
##;Sverdrupsgate 12, 0559 Oslo;
##;Mobil;
##;90595039;
##;;
##;;
##025 Lise Osvoll ;E-post;
##;lise@qvisten.no;
##;Adresse;
##;Fjordvangen 93, 1450 Nesodden, Norge;
##;Mobil;
##;91591895;
##;;
##;;
##026 Anne-Grethe Thillesen ;E-post;
##;anne-grethe@qvisten.no;
##;Adresse;
##;Oppsal terr. 59, 0686 Oslo, Norge;
##;Mobil;
##;41082164;
##027 Alexandra Perez-Seoane ;E-post;
##;alexandra.ps@qvisten.no;
##;Adresse;
##;Frydenlundgata 15, 0169 Oslo, Norge;
##;Mobil;
##;41025127;
##087 Hege Berg ;E-post;
##;haberg@gmail.com;
##;Adresse;
##;Oskar Braatens gate 28, 0474 Oslo;
##;Mobil;
##;92446288;
##;;
##;;
##;;
##;;
##089 Martin Andersson ;E-post;
##;martinandersson@me.com;
##;Adresse;
##;Valhallveien 17, 0196 Oslo, Norge;
##;Mobil;
##;91623758;
##114 Arabelle Cortado ;E-post;
##;atcortado@yahoo.com.hk;
##;Adresse;
##;Bjørnemyrveien 44, 1415 Oppegård;
##;Mobil;
##;96736365;
##117 Lene Juliussen ;E-post;
##;juliussen.lene@gmail.com;
##;Adresse;
##;Dælenenggara 30, 0567 Oslo, Norge;
##;Mobil;
##;958 27 699;
##126 Arnfinn Moseng ;E-post;
##;arnfinn.moseng@qvisten.no;
##301 Arnt Egil Andreassen ;E-post;
##;arnt.egil@qvisten.no;
##504 Ole-Jacob Skipperud ;E-post;
##;ole-jacob@qvisten.no;
##;Adresse;
##;Ljabruveien 44, 1167 Oslo;
##023 Marius Solheim ;E-post;
##;marius.s@qvisten.no;
##;Adresse;
##;Frimannsgate 22 B, 0165 Oslo, Norge;
##;Mobil;
##;41511261;
##;;
##;;
##080 Liliana Swirska ;E-post;
##;liliana@qvisten.no;
##;Adresse;
##;Birkenlundvn 14 F, 4842 Arendal, Norge;
##;Mobil;
##;41034024;
##;;
##;;
##081 Sylvia Bjerknes Clausen ;E-post;
##;sylvia@qvisten.no;
##;Adresse;
##;Frimannsgate 22 B, 0165 Oslo, Norge;
##;Mobil;
##;97662946;
##;;
##;;
##084 Grant Regan ;E-post;
##;art@grantregan.com;
##;Adresse;
##;Trondheimsveien 171, 0570 Oslo;
##;Mobil;
##;41250463;
##085 Heidi Dahle ;E-post;
##;dahle.heidi@gmail.com;
##;Adresse;
##;Øvre Utsiktsvei 45, 1450 Nesoddtangen, Norge;
##;Mobil;
##;92064562;
##086 Truls Heiborg ;E-post;
##;truls@qvisten.no;
##;Adresse;
##;Frimannsgate 20, 0165 Oslo, Norge;
##;Mobil;
##;99553617;
##;;
##;;
##095 Marcos Valin ;E-post;
##;marcos.valin@gmail.com;
##;Adresse;
##;Therese gate 16 J, 0452 Oslo;
##;;
##;;
##096 Jens Gulliksen ;E-post;
##;jens@qvisten.no;
##;Adresse;
##;Rathkes gate 7A, 0558 Oslo, Norge;
##;Mobil;
##;47854338;
##;;
##;;
##097 Hugo Vieites Caamano ;E-post;
##;hugovieitescaamano@gmail.com;
##;Adresse;
##;Theresesgt 16 J, 0452 Oslo;
##;;
##;;
##099 Morten Skallerud ;E-post;
##;morten@cameramagica.no;
##;Adresse;
##;Betzy Kjellbergsvei24 B, 0486 Oslo, Norge;
##;Mobil;
##;92226498;
##;;
##;;
##100 Janne Karin Hansen ;E-post;
##;janne.k.hansen@gmail.com;
##;Adresse;
##;Hesteskoen 9, 0493 Oslo, Norge;
##;Mobil;
##;98484452;
##;;
##;;
##101 Kristian Kim Larsen ;E-post;
##;kristianlars1@gmail.com;
##;Adresse;
##;Daletoppen 6, 1387 Hvalstad, Norge;
##;Mobil;
##;48270740;
##;;
##;;
##102 Håvard Karlsen ;E-post;
##;hk.no@hotmail.com;
##;Adresse;
##;Kristine Bonnevies vei 8, 0952 Oslo, Norge;
##;Mobil;
##;93423313;
##;;
##;;
##103 Simon Furdal ;E-post;
##;skfurdal@gmail.com;
##;Adresse;
##;Niels Juels gate 47 A, 0259 Oslo, Norge;
##;Mobil;
##;92887879;
##;;
##;;
##105 Bård Grape ;E-post;
##;bard@grapefilm.com;
##;Adresse;
##;Nadderudveien 94 (leil. 8), 1362 Hosle, Norge;
##;Mobil;
##;91120054;
##;;
##;;
##106 Danail Kraev ;E-post;
##;dido.kraev@mail.bg;
##;Adresse;
##;Nils Collett Vogts vei 80, 0766 Oslo, Norge;
##;Mobil;
##;3,59889E+11;
##107 Elodie Poncon ;E-post;
##;saieloo@yahoo.fr;
##;Adresse;
##;Eilert Sundtsgate 38, 0259 Oslo, Norge;
##;Mobil;
##;33628412981;
##108 Michael Hughes ;E-post;
##;michael_hughes@gmx.co.uk;
##;Adresse;
##;Eilert Sundts gate 38, 0259 Oslo, Storbritannia;
##;Mobil;
##;4,47989E+11;
##109 Todor Iliev ;E-post;
##;todor@qvisten.no;
##;Adresse;
##;Nils Collett vogts vei 80, 0766 Oslo, Bulgaria;
##;Mobil;
##;3,59889E+11;
##;;
##;;
##110 Jan Knutsen ;E-post;
##;jan@janknutsen.com;
##;Adresse;
##;Smalgangen 18, 0188 Oslo;
##;Mobil;
##;91683181;
##;;
##;;
##111 Alvaro Alonso Lomba ;E-post;
##;alvaroalonsolomba@gmail.com;
##;Adresse;
##;Therese gate 16 J, 0452 Oslo, Estland;
##;Mobil;
##;37258190981;
##;;
##;;
##112 Manuel Rubio Najera ;E-post;
##;manu9916@hotmail.com;
##;Adresse;
##;Nils Collett vogts vei 80, 0766 Oslo, Spania;
##;Mobil;
##;34671246076;
##113 Eirik Grønmo Bjørnsen ;E-post;
##;eirikgb@gmail.com;
##;Adresse;
##;Nordahl Bruns gate 14, 0165 Oslo;
##;Mobil;
##;48282903;
##;;
##;;
##116 Torbjørn Nymark ;E-post;
##;torbjorn3d@gmail.com;
##;Adresse;
##;Malerhaugveien 7, 0661 Oslo, Norge;
##;Mobil;
##;922 07 969;
##;;
##;;
##118 Jose Angel Rodrigues Castineira ;E-post;
##;angel.r.castineira@gmail.com;
##;;
##;;
##119 Oscar Rodriguez Cid ;E-post;
##;rodoscar1@gmail.com;
##;Adresse;
##;xxx;
##;Mobil;
##;+34Ê960Ê041Ê492;
##;;
##;;
##120 Maren Foldvik ;E-post;
##;marenfoldvik@gmail.com;
##;Adresse;
##;Wesselsgate 6b, 0165 Oslo, Norge;
##;Mobil;
##;90884594;
##;;
##;;
##121 Cesar Diaz Melendez ;E-post;
##;cesardm75@gmail.com;
##;Adresse;
##;Andorra 91, 5D ?28043? Madrid, Spain;
##;;
##;;
##122 Ragnhild Prestholt ;E-post;
##;ragnhildp@gmail.com;
##;Adresse;
##;Korsgata 27b, 0551 Oslo, Norge;
##;Mobil;
##;90593577;
##;;
##;;
##125 Thiago Silva Calcado ;E-post;
##;contact@calssado.com;
##;Adresse;
##;Skiftedalsveien 31, 5354 Straume, Norge;
##;Mobil;
##;459 04 692;
##;;
##;;
##516 Merethe Holtet ;E-post;
##;mh@shiftdesign.no;
##;Adresse;
##;Stallerudveien 93, 0693 Oslo;
##;Mobil;
##;97001034;
##;;
##;;
##527 Knut Svanes Lunde ;E-post;
##;knut.svanes.lunde@gmail.com;
##;Adresse;
##;Båhusveien 6, 0573 Oslo, Norge;
##;Mobil;
##;47393442;
##;;
##;;
##546 Zacharias Grøstad ;E-post;
##;groestad4@hotmail.com;
##;;
##;;
##803 Birgit Hove ;E-post;
##;birgithv@gmail.com;
##;Adresse;
##;Skjulstadvegen 266, 2100 Skarnes, Norge;
##;Mobil;
##;41147366;
##;;
##;;
##804 Radost Radoslavova Kerefeyna ;E-post;
##;radost.kerefeyna@gmail.com;
##;Adresse;
##;"Ovcha kupel" bl.601, app.20, 1618 Sofia, Bulgaria";
##;Mobil;
##;3,59887E+11;
##812 Barbara Siemaskzko ;E-post;
##;barbara_siemaszko@gazeta.pl;
##;Adresse;
##;Niemofewskiepo 213, 91-849 Lodz, Poland;
##816 Kevin Stick  ;E-post;
##;kevin@qvisten.no;
##;Adresse;
##;x;
##;Mobil;
##;98604954;
##;;
##;;
##500 Torgrim Sommerfeldt ;E-post;
##;torgrimsommerfeldt@hotmail.com;
##;Adresse;
##;3055 Krogstadelva;
##501 Jan-Tore Andersen ;E-post;
##;rodgiver@gmail.com;
##;Adresse;
##;2013 Skjetten;
##502 Jesper Hoel ;E-post;
##;jesper_hoel@hotmail.com;
##;Adresse;
##;0174 Oslo;
##503 Mette Leipart ;E-post;
##;mettehball@hotmail.com;
##;Adresse;
##;0680 Oslo;
##505 Lene Puntervold ;E-post;
##;lene_punt@hotmail.com;
##;Adresse;
##;0169 Oslo;
##506 Tania C. Longe ;E-post;
##;tanialonge@gmail.com;
##507 Christer Braathen ;E-post;
##;christer.braathen@gmail.com;
##;Adresse;
##;0674 Oslo;
##508 Vilde Dons ;E-post;
##;vilde.dons@hotmail.com;
##;Adresse;
##;7041 Trondheim;
##509 Madison Nicole Granlund Miller ;E-post;
##;granlundk@gmail.com;
##;Adresse;
##;2022 Gjerdrum;
##510 Jon Stensby ;E-post;
##;juleniss1@gmail.com;
##;Adresse;
##;1166 Oslo;
##511 Thomas Myhrer ;E-post;
##;thomas1myhrer@gmail.com;
##;Adresse;
##;1816 Skiptvet;
##512 Lill Venke Ramberg ;E-post;
##;ramberg80@gmail.com;
##;Adresse;
##;1406 Ski;
##513 Mattis Herman Nyquist ;E-post;
##;mattisherman@gmail.com;
##;Adresse;
##;0650 Oslo;
##514 Sebastian Warholm ;E-post;
##;sebwarholm@gmail.com;
##;Adresse;
##;Olav Nygards veg 135, 0688 Oslo, Norge;
##;Mobil;
##;47828357;
##520 Jørn Eiris ;E-post;
##;jorneiris@gmail.com;
##;Adresse;
##;0567 Oslo;
##532 Ingrid Vollan ;Adresse;
##;Vestbyvn.24 C, 0976 Oslo, Norge;
##533 Erik Grønvold ;E-post;
##;ergroenv@online.no;
##;Adresse;
##;Gamlelinja 21 A, 1254 Oslo, Norge;
##534 Felix Dietrichson ;Adresse;
##;Frognersetervn 1 A, 0775 Oslo, Norge;
##535 Reidar Fuglestad ;E-post;
##;reidar@dyreparken.no;
##;Adresse;
##;Alvestien 13, 4638 Kristiansand, Norge;
##;Mobil;
##;4797059710;
##536 Maria Cristina De Leon ;;
##537 Anders Reime ;E-post;
##;anders@monkey.no;
##;Adresse;
##;Fossv 165, 3647 Hvittingfoss, Norge;
##538 Kim Berg ;E-post;
##;kim@jarlzberg.com;
##;Adresse;
##;Solligrenda 84, 0491 Oslo, Norge;
##;Mobil;
##;97793988;
##539 Jarl Johnsen ;Adresse;
##;Christian Michelsens vei 77, 1472 Fjellhamar, Norge;
##540 Levi Gawrock Trøite ;Adresse;
##;Christian Michelsens vei 77, 1472 Fjellhamar, Norge;
##541 Jonas Haukeland ;Adresse;
##;Eysteins vei 3 B, 1450 Nesoddtangen, Norge;
##542 Cecilie Greve ;E-post;
##;grevececilie@gmail.com;
##;Adresse;
##;Huk Aveny 14B, 0287 Oslo;
##;Mobil;
##;91637300;
##543 Louis Tenenti ;E-post;
##;cecilie@qvisten.no;
##;Adresse;
##;Micheletsvei 112 e, 1369 Stabekk, Norge;
##;;
##;;
##544 Håkon Oxaas Karlsen ;E-post;
##;h.o.karlsen@gmail.com;
##;Adresse;
##;Herman Fossgate 18, 0171 Oslo;
##545 Leandro Camano ;;
##547 Tor Adam Slettebø ;E-post;
##;toradam1989@gmail.com;
##548 Simon Zahn ;E-post;
##;simonzah2212@gmail.com;
##550 Filip Agnihotri ;E-post;
##;x@x.x;
##;Adresse;
##;x;
##;Mobil;
##;95862711;
##551 Jacob Schøyen Andersen ;Adresse;
##;Thorvald Meyers gt 4 B, 0555 Oslo;
##552 Halvor Rasmus Tverdal ;Adresse;
##;Furutoppveien 105, 3440 Røyken;
##553 Eira Elise Øverås ;Adresse;
##;Maridalsveien 33, 0175 Oslo;
##554 Håkon Thorstensen Nielsen ;;
##555 Beate Varre Sandøy ;E-post;
##;beate@soler.no;
##;Adresse;
##;Lønnåsen 1, 1362 Hosle, Norge;
##;Mobil;
##;92424737;
##515 Marianne Kvaale Jenssen ;E-post;
##;marianne.kvaale.jenssen@gmail.com;
##;Adresse;
##;0165 Oslo;
##517 Mikolaj Watt ;E-post;
##;mikolaj@qvisten.no;
##;Adresse;
##;Marikloppa 62 B, 1458 Fjellstrand, Norge;
##518 Mehmet Özdemir ;E-post;
##;contact@mehmetozdemir.se;
##;Adresse;
##;0165 Oslo;
##521 Karl Erik Ruud ;E-post;
##;keru63@gmail.com;
##;Adresse;
##;Trollåsveien 11, 1414 Trollåsen, Norge;
##522 Tonje Landsnes Joa ;E-post;
##;tonjeljoa@gmail.com;
##;Adresse;
##;c/o Veslemøy Midtskogen, Toftesgate 14 B, 0556 Oslo, Norge;
##526 Bartlomiej Trebinski ;E-post;
##;pan.bajek@gmail.com;
##;Adresse;
##;Stovner Senter 1, 0985 Oslo, Norge;
##528 Thomas Smestad ;E-post;
##;smestad.thomas@gmail.com;
##;Adresse;
##;Veståsveien 20, 3142 Vestskogen, Norge;
##529 Ingvild Ashurst ;E-post;
##;ingvildoo@yahoo.com;
##;Adresse;
##;Blakstad Hageby 12 B, 1392 Vettre, Norge;
##530 Marcus Bruland Osjord ;E-post;
##;makkbru@gmail.com;
##;Adresse;
##;Ebbells gate 2 A, 0183 Oslo, Norge;
##531 Jan Ivar Solås ;E-post;
##;jansolaas@gmail.com;
##;Adresse;
##;Bolignr H0203, Vogts gate 49, 0477 Oslo, Norge;
##801 Gabriella Stenlund ;E-post;
##;gabriella@qvisten.no;
##802 Svein Otto Vesteng ;E-post;
##;svein.otto@qvisten.no;
##806 Morten Andersen ;E-post;
##;mortenblaa@gmail.com;
##809 Bjørn Blaabjerg Sørensen ;E-post;
##;bjorn@qvisten.no;
##;Adresse;
##;Sandakerveien 101d, co. Linnea Sophie Saatvedt, 0484 Oslo, Norge;
##;Mobil;
##;4 520 938 137;
##810 Michelle Klitgård From ;E-post;
##;michelle@qvisten.no;
##;Adresse;
##;Sandakerveien 101D, co. Linnea Sophie Saatvedt, 0484 Oslo;
##;Mobil;
##;(+45) 31431990;
##820 Håkon Marcus ;E-post;
##;hakon@qvisten.no;
##;Adresse;
##;Teigenveien 10, 3113 Tønsberg, Norge;
##;Mobil;
##;92495074;
##127 Erik Storstein ;E-post;
##;erikstorstein@gmail.com;
##;Adresse;
##;Eiksveien 72a, 1361 Østerås, 1361 Østerås;
##;Mobil;
##;47641424;
##;;
##;;
##Lise Flakstad ;E-post;?
##;lf@bakertilly.no;
##Steve Cole ;E-post;?
##;cole@intelliview.no;
##"""
##
##entry = []
##entries = []
##for i, line in enumerate(CSV.split('\n')):
##	if line==';;' or not line:
##		continue
##	if all([x.isdigit() for x in line[:3]]) and line[3]==' ' \
##	   and line[4] and not line[4].isdigit():
##		entries.append(entry)
##		entry = [line]
##	else:
##		entry.append(line)
##
##users = []
##for i, entry in enumerate(entries): # entry = entries[1]
##	if not entry:
##		continue
##	splat = entry[0].strip().split(';')[0].split(' ')
##	user = {
##	    #'id': '%i-%i' % (i, int(splat[0])),
##	    'id': int(splat[0]),
##	    'name': (' '.join(splat[1:])).strip(),
##	    'email':'', 'address':'', 'phone':''}
##	if entry[0].endswith(';Adresse;'):
##		user['address'] = entry[1].replace(';', '').strip()
##	elif len(entry)>1:
##		user['email'] = entry[1].replace(';', '').strip()
##
##	if len(entry)>2:
##		user['address'] = entry[3].replace(';', '').strip()
##
##	if user['email'] and '@' not in user['email']:
##		'@'
##	elif '@' in user['address']:
##		'@'
##	if '@qvisten' in user['email']:
##		user['email'] = ''
##
##	# acytually, just splitting by keys is probably better:
##	entrytext = ''.join(entry).replace(';;',';')
##	if 'Mobil' in entrytext:
##		user['phone'] = entrytext.split('Mobil;')[-1].split(';')[0].strip()
##	#print i, user
##	users.append(user)
##
##headers = ["id", "name", "email", "phone", "address"]
##tabledata = [[row[k] for k in headers]
##             for row in users]
##from qshot.lib.prettytable import PrettyTable
##table = PrettyTable(headers)
##for h in headers:
##	table.align[h] = 'l'
##for row in users:
##	table.add_row([row[k] for k in headers])
##print table
##
####from qshot.sql.model import User
####dbusers = User.find()
####dbusers = dict((x.name.split(' ')[0], x) for x in dbusers)
####csvusers = dict((x['name'].split(' ')[0], x) for x in users)
####
####for piss, punk in csvusers.items():
####	dbusr = dbusers.get(piss)
####	if dbusr and not dbusr.employee_id:
####		try:
####			print punk['id'], punk['name'], '-', dbusr.code
####		except:
####			print punk['id']
####		if raw_input('') == 'x':
####			print 'SKIP'
####		else:
####			dbusr.employee_id = punk['id']
####User.commit()
####csvusers
##
##
