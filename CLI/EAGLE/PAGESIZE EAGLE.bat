REM COMANDO PAGESIZE BANCO EAGLE

gbak.exe -g -b -z -l -v -user "sysdba" -password "masterkey" "ALIAS" "C:\Program Files (x86)\Eagle\PDVExpresso\Data\backup.fbk"

PAUSE

gbak.exe -p 8192 -r o -v -l -g -user "sysdba" -password "masterkey" "C:\Program Files (x86)\Eagle\Eagle Gestao\Data\backup.fbk" "ALIAS"