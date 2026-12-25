import sys, json, re
pend, memf = sys.argv[1:3]
P = json.load(open(pend)); M = json.load(open(memf))
PIN = {"SOURCE":"FUENTE","GATE":"COMPUERTA","DRAIN":"DRENAJE","COLLECTOR":"COLECTOR","EMITTER":"EMISOR","BASE":"BASE","ANODE":"ÁNODO","CATHODE":"CÁTODO","SOURCE & SUBSTRATE":"FUENTE Y SUSTRATO","CATHODE & ANODE":"CÁTODO Y ÁNODO","GROUND 2":"TIERRA 2","GROUND":"TIERRA","OUTPUT":"SALIDA","MAIN TERMINAL 1":"TERMINAL PRINCIPAL 1","MAIN TERMINAL 2":"TERMINAL PRINCIPAL 2","SUBSTRATE":"SUSTRATO","ANODE 1":"ÁNODO 1","ANODE 2":"ÁNODO 2","CATHODE 1":"CÁTODO 1","CATHODE 2":"CÁTODO 2","NOT CONNECTED":"NO CONECTADO","RETURN":"RETORNO","INPUT":"ENTRADA","COLLECTOR/ANODE":"COLECTOR/ÁNODO","LOGIC":"LÓGICA","STYLE":"ESTILO","PIN":"PIN","SEATING":"PLANO DE","PLANE":"ASIENTO","MILLIMETERS":"MILÍMETROS","INCHES":"PULGADAS","NOTES:":"NOTAS:","DIM":"DIM","MIN":"MÍN","MAX":"MÁX","Min":"Mín.","Typ":"Típ.","Max":"Máx."}
n = 0
for k in P:
    if k in M: continue
    m = re.match(r"^STYLE (\d+):?$", k)
    if m: M[k] = k.replace("STYLE", "ESTILO"); n += 1
    elif k in PIN: M[k] = PIN[k]; n += 1
json.dump(M, open(memf, "w"), ensure_ascii=False, indent=0); print(n, "automáticas")
