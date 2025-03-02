# ColorCalibration

## Automatischer Durchlauf
Für einen automatischen Durchlauf das Verzeichnis ,,annotation'' in dem Verzeichnis drüber ablegen (also ..). Weiterhin muss miniconda oder conda installiert und aktiviert sein.

make run <- führt das gesamte Programm aus
make evaluate <- führt die automatische Auswertung von Ergebnissen aus
make createEnvironment <- erstellt eine conda Umgebung
make loadPackage <- läd notwendige Pakete (opencv=4.10 und matplotlib)
make testing <- Durchlauf der Parameter Tests

## Manueller Durchlauf
Achtung, keine automatische Paketinstallation oder Erzeugung von Umgebung.

python src/Main.py -h : Tooltipps 
-d : Set the destination path.
-s : Set the source path.
-S : Set space size for bilateral filter.
-C : Set color size for bilateral filter.
-B : Set block size for adaptive filter.
-T : Set constant for adaptive filter.


