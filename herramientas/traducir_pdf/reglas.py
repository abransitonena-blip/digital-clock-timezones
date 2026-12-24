"""Traducciones que no necesitan a nadie: frases fijas, intervalos y textos ya traducidos que solo cambian de números."""
import re
FIJAS = {"TOP VIEW": "VISTA SUPERIOR", "BOTTOM VIEW": "VISTA INFERIOR", "SIDE VIEW": "VISTA LATERAL", "END VIEW": "VISTA DEL EXTREMO", "FRONT VIEW": "VISTA FRONTAL", "TOP SIDE": "CARA SUPERIOR", "NOTE": "NOTA", "NOTES": "NOTAS", "SEE NOTE": "VER NOTA",
 "HIGH": "ALTO", "LOW": "BAJO", "TEST": "PRUEBA", "NAME OF TEST": "NOMBRE DE LA PRUEBA", "TIME": "TIEMPO", "TIME (ns)": "TIEMPO (ns)", "TIME (ms)": "TIEMPO (ms)", "TIME (s)": "TIEMPO (s)", "Time (s)": "Tiempo (s)", "Time (ms)": "Tiempo (ms)", "Time (ns)": "Tiempo (ns)",
 "INPUT": "ENTRADA", "OUTPUT": "SALIDA", "GROUND": "TIERRA", "SOURCE": "FUENTE", "GATE": "COMPUERTA", "DRAIN": "DRENAJE", "COLLECTOR": "COLECTOR", "EMITTER": "EMISOR", "ANODE": "ÁNODO", "CATHODE": "CÁTODO", "DATA LOW": "DATO BAJO", "DATA HIGH": "DATO ALTO", "TO LOAD": "A LA CARGA",
 "OFF TIME": "TIEMPO APAGADO", "ON TIME": "TIEMPO ENCENDIDO", "FALL TIME": "TIEMPO DE BAJADA", "RISE TIME": "TIEMPO DE SUBIDA", "High-Z": "Alta impedancia", "HEAT SINK": "DISIPADOR", "TIME-OUT": "TIEMPO AGOTADO", "TIME (SEC)": "TIEMPO (s)", "TIME (sec)": "TIEMPO (s)", "ON TIME (s)": "TIEMPO ENCENDIDO (s)", "OFF TIME (s)": "TIEMPO APAGADO (s)", "t, TIME (ns)": "t, TIEMPO (ns)", "t, TIME (ms)": "t, TIEMPO (ms)", "t, TIME (s)": "t, TIEMPO (s)", "TEST NAME": "NOMBRE DE LA PRUEBA", "SIDE WALL": "PARED LATERAL", "RESET INPUT": "ENTRADA DE RESET", "SERIAL DATA INPUT": "ENTRADA DE DATOS SERIE", "SERIAL CLOCK INPUT": "ENTRADA DE RELOJ SERIE", "SLAVE INPUT": "ENTRADA DEL ESCLAVO", "Low Bits": "Bits bajos", "High Bits": "Bits altos", "TOP VIEw": "VISTA SUPERIOR", "BOTTOM VIEw": "VISTA INFERIOR", "SIDE VIEw": "VISTA LATERAL", "Source Output Current": "Corriente de salida (entrega)", "Input 1, Input 2": "Entrada 1, entrada 2", "Input 3, Input 4": "Entrada 3, entrada 4", "SEATING PLANE": "PLANO DE ASIENTO", "PIN CONFIGURATION": "CONFIGURACIÓN DE PATAS"}
FIJAS.update({k.capitalize(): v.capitalize() for k, v in list(FIJAS.items()) if k.isupper() and "(" not in k and " " in k})
N = r"[+\-−–±]?\s?\d+(?:[.,]\d+)?"; U = r"(?:\s?(?:°\s?[CF]|℃|[munpkMµ]?(?:V|A|W|Hz|F|s|Ω|H)|%|VDC|VCC|V[A-Za-z]{1,4}))?"; X = rf"(?:{N}{U}|\(?V[A-Z]{{1,5}}\)?(?:\s?[+\-−–]\s?\d+(?:\.\d+)?{U})?)"
RANGO = re.compile(rf"((?:T[A-Za-z]{{1,3}}|V[A-Za-z]{{1,4}})\s*=\s*)?({X})\s+(?:to|TO|To)\s+({X})")
ENCAPS = re.compile(r"[(]?(?:DDPAK/)?(?:[A-Z]{2,4} )?\(?TO[−\-– ]?\d{2,3}.*|TO|IS|TO \(NDV\).*|.*PAGESIZEB.*|.*RAMEND.*|IS \(A\)|TO, ?PD|t\((?:LOW|HIGH)\)|[“\"].*[”\"]\.?")   # nombres y código: no se traducen
PAT = [(r"(DS\w+)-page (\d+)", r"\1-página \2"), (r"Page (\d+) of (\d+)", r"Página \1 de \2"), (r"PAGE (\d+) OF (\d+)", r"PÁGINA \1 DE \2"), (r"Table (\d+)", r"Tabla \1"), (r"Figure (\d+)", r"Figura \1"), (r"(\(?)NOTE (\d+)(\)?[.:]?)", r"\1NOTA \2\3"), (r"(\(?)Note (\d+)(\)?[.:]?)", r"\1Nota \2\3"), (r"(\(?)Notes?:", r"\1Nota:"), (r"STYLE (\d+)(:?)", r"ESTILO \1\2"), (r"([A-Z]+\d+) INPUT", r"ENTRADA \1"), (r"(CL = \S+) \(NOTE (\d+)\)", r"\1 (NOTA \2)")]
NUM = re.compile(r"\d+(?:\.\d+)?")
liso = lambda t: re.sub(r"\s+", " ", t).strip()

def sabida(t, M, P=None):
    """La traducción de un texto si ya se conoce: memoria, frase fija o parecida. Lo guardado igual al original no cuenta."""
    v = M.get(t); return v if v and v != t else fija(t) or (P(t) if P else None) or v

def fija(t):
    t = liso(t)
    for a, b in PAT:
        if re.fullmatch(a, t): return re.sub(a, b, t)
    m = RANGO.fullmatch(t)
    if m: return (m[1] or "") + m[2] + " a " + m[3]
    m = re.fullmatch(r"(\(?)(.*?)([:.)]*)", t)
    if m[2] in FIJAS: return m[1] + FIJAS[m[2]] + m[3]

class Parecidas:
    """Reutiliza una traducción cuando el texto es el mismo y solo cambian sus números."""
    def __init__(s, M):
        s.d = {}
        for k, v in M.items():
            k, v = liso(k), v.strip()
            if len(re.findall("[A-Za-z]", k)) > 5 and v and k != v: s.d.setdefault(NUM.sub("#", k), []).append((NUM.findall(k), v))
    def __call__(s, t):
        t = liso(t); q = s.d.get(NUM.sub("#", t))
        if not q: return
        n = NUM.findall(t); r = set()
        for a, v in q:
            b = NUM.findall(v)
            if sorted(a) != sorted(b): continue
            if len(set(a)) < len(a) and a != b: continue            # números repetidos en otro orden: no se sabe cuál es cuál
            it = iter(n if a == b else [n[a.index(x)] for x in b]); r.add(NUM.sub(lambda m: next(it), v))
        return r.pop() if len(r) == 1 else None                      # si hay dos formas de decirlo, que decida una persona

SIM = {"µ": "[µμ\uf06d]", "Ω": "[ΩΩ\uf057]"}
def unidades(o, t):
    """Devuelve a la traducción el µ o el Ω que perdió: «1 s/div» vuelve a ser «1 µs/div». None si no se puede saber dónde iba."""
    for u, c in SIM.items():
        falta = len(re.findall(c, o)) - len(re.findall(c, t))
        if falta <= 0: continue
        for m in re.finditer(rf"([\d(][\d.,]*|\(|/)(\s*)((?:[kKmM]?)){c}(\s?)([A-Za-z]?)", o):
            if falta <= 0: break
            n, pre, suf = re.escape(m[1]), m[3], m[5]
            q = re.compile(rf"((?<![\d.]){n})(\s*){pre}\s*(?={re.escape(suf)}{'(?![A-Za-z])' if suf else '(?:[^A-Za-zΩµ]|$)'})")
            if len(q.findall(t)) >= 1: t = q.sub(lambda z: z[1] + (z[2] or m[2]) + pre + u, t, 1); falta -= 1
        if falta > 0: return None
    return t
