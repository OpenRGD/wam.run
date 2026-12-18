"""WAM coordinated transfer budget v1 (candidate).
Pure lexical/byte admission limits; not a semantic verifier or an authority decision.
Historical proof/snapshot/receipt formats and their original limits stay unchanged.
"""
PROFILE = "wam-transfer-budget-v1-candidate"
KIB = 1024
MIB = 1024 * KIB
SLOTS = ("record", "modelref", "snapshot", "context", "export", "trust_policy",
         "owner_statement", "owner_signature", "reviewer_statement", "reviewer_signature")
SLOT_LIMITS = (256*KIB, 2*KIB, 256*KIB, 128*KIB, 512*KIB, 64*KIB,
               16*KIB, 64, 16*KIB, 64)
MAX_ENVELOPE = MIB
MAX_DISCLOSURE_POLICY = 64*KIB
MAX_INPUTS = 192*KIB
MAX_RESULT = 512*KIB
MAX_JSON_DEPTH = 32
MAX_JSON_TOKENS = 65536
MAX_TOTAL_TOKENS = 131072
MAX_STRING_LEXEME = 256*KIB
MAX_ATOM_LEXEME = 64
# Linux lab worker: per process limits; wall watchdog covers the process group.
WORKER_AS_BYTES = 256*MIB
WORKER_CPU_SECONDS = 8
WORKER_WALL_SECONDS = 20
WORKER_FILE_BYTES = MIB
MAX_IPC_REQUEST = MAX_ENVELOPE + MAX_INPUTS + 11*4

class BudgetError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)

def need(ok, code):
    if not ok:
        raise BudgetError(code)

def bounded(data, limit, code, *, nullable=False):
    if nullable and data is None:
        return 0
    need(type(data) is bytes, "RESOURCE_BYTES_REQUIRED")
    need(len(data) <= limit, code)
    return len(data)

def scan_json(data):
    """Bound lexical work before any JSON decoding, parsing or hashing.
    Counts punctuation, string lexemes and atom lexemes; handles escaped quotes.
    This is deliberately NOT a full grammar/UTF8/duplicate-key validator.
    Malformed nesting/unfinished strings fail early; remaining syntax is for
    the existing strict semantic parsers. Call only on byte-bounded inputs.
    """
    need(type(data) is bytes and len(data)<=MAX_ENVELOPE,"RESOURCE_SCAN_BYTES")
    stack=[]
    tokens=0
    string_start=-1
    escaped=False
    atom_start=-1
    for i,b in enumerate(data):
        if string_start>=0:
            need(i-string_start-1<=MAX_STRING_LEXEME,"RESOURCE_JSON_STRING")
            if escaped:
                escaped=False
            elif b==92:
                escaped=True
            elif b==34:
                string_start=-1
            continue
        if b in (9,10,13,32,34,44,58,91,93,123,125):
            atom_start=-1
            if b in (9,10,13,32):
                continue
            tokens+=1
            if b==34:
                string_start=i
            elif b in (91,123):
                stack.append(93 if b==91 else 125)
                need(len(stack)<=MAX_JSON_DEPTH,"RESOURCE_JSON_DEPTH")
            elif b in (93,125):
                need(bool(stack) and stack.pop()==b,"RESOURCE_JSON_STRUCTURE")
        else:
            if atom_start<0:
                atom_start=i
                tokens+=1
            need(i-atom_start+1<=MAX_ATOM_LEXEME,"RESOURCE_JSON_ATOM")
        need(tokens<=MAX_JSON_TOKENS,"RESOURCE_JSON_TOKENS")
    need(string_start<0 and not stack,"RESOURCE_JSON_STRUCTURE")
    return tokens

def inspect_export(data):
    size=bounded(data,SLOT_LIMITS[4],"RESOURCE_EXPORT_BYTES")
    return {"bytes":size,"tokens":scan_json(data)}

def inspect_disclosure(data):
    size=bounded(data,MAX_DISCLOSURE_POLICY,"RESOURCE_DISCLOSURE_BYTES")
    return {"bytes":size,"tokens":scan_json(data)}

def inspect_envelope(parts):
    """All length checks precede any scanning. Missing slots remain documentary data."""
    need(type(parts) is list and len(parts)==len(SLOTS),"RESOURCE_ENVELOPE_SHAPE")
    sizes=[bounded(part,cap,"RESOURCE_SLOT_"+name.upper(),nullable=True)
           for part,cap,name in zip(parts,SLOT_LIMITS,SLOTS)]
    total=sum(sizes)
    need(total<=MAX_ENVELOPE,"RESOURCE_ENVELOPE_TOTAL")
    tokens=0
    for i,part in enumerate(parts):
        if part is not None and i not in (7,9):
            tokens+=scan_json(part)
            need(tokens<=MAX_TOTAL_TOKENS,"RESOURCE_TOTAL_TOKENS")
    return {"envelope_bytes":total,"slot_bytes":sizes,"envelope_tokens":tokens}

def inspect_inputs(data):
    size=bounded(data,MAX_INPUTS,"RESOURCE_INPUT_BYTES")
    return {"bytes":size,"tokens":scan_json(data)}

def inspect_result(data):
    size=bounded(data,MAX_RESULT,"RESOURCE_RESULT_BYTES")
    return {"bytes":size,"tokens":scan_json(data)}

def combined_tokens(*counts):
    need(all(type(v) is int and v>=0 for v in counts),"RESOURCE_TOKEN_COUNT")
    total=sum(counts)
    need(total<=MAX_TOTAL_TOKENS,"RESOURCE_TOTAL_TOKENS")
    return total
