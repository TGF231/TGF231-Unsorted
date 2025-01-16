--NCMS MONOFÁSICOS AUTOPEÇAS EAGLE
update NCM N
set N.NCM_TRIBUTACAO_MONOFASICA = 1
where N.NCM_ID LIKE '4009%'
    or N.NCM_ID LIKE '4011%'
    or N.NCM_ID LIKE '4013%'
    or N.NCM_ID LIKE '6813%'
    or N.NCM_ID LIKE '8429%'
    or N.NCM_ID LIKE '8431%'
    or N.NCM_ID LIKE '8511%'
    or N.NCM_ID LIKE '8701%'
    or N.NCM_ID LIKE '8702%'
    or N.NCM_ID LIKE '8703%'
    or N.NCM_ID LIKE '8704%'
    or N.NCM_ID LIKE '8705%'
    or N.NCM_ID LIKE '8706%'
    or N.NCM_ID LIKE '8707%'
    or N.NCM_ID LIKE '8708%'
    or N.NCM_ID LIKE '84335%'
    or N.NCM_ID LIKE '85272%'
    or N.NCM_ID LIKE '840820%'
    or N.NCM_ID LIKE '840991%'
    or N.NCM_ID LIKE '840999%'
    or N.NCM_ID LIKE '841330%'
    or N.NCM_ID LIKE '841520%'
    or N.NCM_ID LIKE '843320%'
    or N.NCM_ID LIKE '848310%'
    or N.NCM_ID LIKE '848330%'
    or N.NCM_ID LIKE '848340%'
    or N.NCM_ID LIKE '848350%'
    or N.NCM_ID LIKE '850520%'
    or N.NCM_ID LIKE '851220%'
    or N.NCM_ID LIKE '851240%'
    or N.NCM_ID LIKE '853910%'
    or N.NCM_ID LIKE '870600%'
    or N.NCM_ID IN (
        '40161010',
        '40169990',
        '70071100',
        '70072100',
        '70091000',
        '73201000',
        '83012000',
        '83023000',
        '84073390',
        '84073490',
        '84089090',
        '84122110',
        '84122190',
        '84123110',
        '84136019',
        '84139100',
        '84148019',
        '84148021',
        '84148022',
        '84149039',
        '84212300',
        '84213100',
        '84314100',
        '84314200',
        '84324000',
        '84328000',
        '84329000',
        '84333000',
        '84334000',
        '84339090',
        '84811000',
        '84812090',
        '84818092',
        '84818099',
        '84832000',
        '85011019',
        '85071000',
        '85123000',
        '85129000',
        '85365090',
        '85443000',
        '87012000',
        '90292010',
        '90299010',
        '90303921',
        '90318040',
        '91040000',
        '94012000'
    )
update PRODUTOS
set CSTPIS_ID = '04',
    CSTCOFINS_ID = '04',
    ALIQ_PIS = 0,
    ALIQ_COFINS = 0,
    CSTPIS_ENT = '70',
    CSTCOFINS_ENT = '70',
    where NCM_ID LIKE '4009%'
    or NCM_ID LIKE '4011%'
    or NCM_ID LIKE '4013%'
    or NCM_ID LIKE '6813%'
    or NCM_ID LIKE '8429%'
    or NCM_ID LIKE '8431%'
    or NCM_ID LIKE '8511%'
    or NCM_ID LIKE '8701%'
    or NCM_ID LIKE '8702%'
    or NCM_ID LIKE '8703%'
    or NCM_ID LIKE '8704%'
    or NCM_ID LIKE '8705%'
    or NCM_ID LIKE '8706%'
    or NCM_ID LIKE '8707%'
    or NCM_ID LIKE '8708%'
    or NCM_ID LIKE '84335%'
    or NCM_ID LIKE '85272%'
    or NCM_ID LIKE '840820%'
    or NCM_ID LIKE '840991%'
    or NCM_ID LIKE '840999%'
    or NCM_ID LIKE '841330%'
    or NCM_ID LIKE '841520%'
    or NCM_ID LIKE '843320%'
    or NCM_ID LIKE '848310%'
    or NCM_ID LIKE '848330%'
    or NCM_ID LIKE '848340%'
    or NCM_ID LIKE '848350%'
    or NCM_ID LIKE '850520%'
    or NCM_ID LIKE '851220%'
    or NCM_ID LIKE '851240%'
    or NCM_ID LIKE '853910%'
    or NCM_ID LIKE '870600%'
    or NCM_ID IN (
        '40161010',
        '40169990',
        '70071100',
        '70072100',
        '70091000',
        '73201000',
        '83012000',
        '83023000',
        '84073390',
        '84073490',
        '84089090',
        '84122110',
        '84122190',
        '84123110',
        '84136019',
        '84139100',
        '84148019',
        '84148021',
        '84148022',
        '84149039',
        '84212300',
        '84213100',
        '84314100',
        '84314200',
        '84324000',
        '84328000',
        '84329000',
        '84333000',
        '84334000',
        '84339090',
        '84811000',
        '84812090',
        '84818092',
        '84818099',
        '84832000',
        '85011019',
        '85071000',
        '85123000',
        '85129000',
        '85365090',
        '85443000',
        '87012000',
        '90292010',
        '90299010',
        '90303921',
        '90318040',
        '91040000',
        '94012000'
    )