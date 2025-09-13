#!/bin/sh
date="02-09-2025"
db_nm="02_09_25"

scp mlvov@00.000.00.0:/home/00000/dump_$date.sql.gz .
gunzip < ./dump_$date.sql.gz | docker exec -i <container_id> psql -U user -d radzha$db_nm