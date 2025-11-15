import re

# tokenizar
token_spec = [
    ("NUMBER", r"\d+"),
    ("PRINT", r"print"),                
    ("ID", r"[a-zA-Z_][a-zA-Z0-9_]*"),
    ("EQ", r"="),
    ("PLUS", r"\+"),
    ("MINUS", r"-"),
    ("MUL", r"\*"),
    ("DIV", r"/"),
    ("LP", r"\("),
    ("RP", r"\)"),
    ("SKIP", r"[ \t]+"),
]

tok_regex = "|".join(f"(?P<{name}>{regex})" for name, regex in token_spec)
master = re.compile(tok_regex)

def tokenize(text):
    tokens = []
    for m in master.finditer(text):
        kind = m.lastgroup
        value = m.group()
        if kind == "SKIP":
            continue
        tokens.append((kind, value))
    tokens.append(("EOF", "EOF"))
    return tokens

# AST nodos
class Node: pass

class Num(Node):
    def __init__(self, value): self.value = value
    def gen(self, tg): return self.value, Code()
    def __repr__(self): return f"Num({self.value})"

class Id(Node):
    def __init__(self, name): self.name = name
    def gen(self, tg): return self.name, Code()
    def __repr__(self): return f"Id({self.name})"

class BinOp(Node):
    def __init__(self, op, l, r):
        self.op = op; self.l = l; self.r = r
    def gen(self, tg):
        ldir, lcode = self.l.gen(tg)
        rdir, rcode = self.r.gen(tg)
        c = Code(); c.extend(lcode); c.extend(rcode)
        tmp = tg.new()
        c.add(f"{tmp} = {ldir} {self.op} {rdir}")
        return tmp, c
    def __repr__(self): return f"BinOp({self.op}, {self.l!r}, {self.r!r})"

class Assign(Node):
    def __init__(self, name, expr): self.name = name; self.expr = expr
    def gen(self, tg):
        edir, ecode = self.expr.gen(tg)
        c = Code(); c.extend(ecode)
        c.add(f"{self.name} = {edir}")
        return None, c
    def __repr__(self): return f"Assign({self.name}, {self.expr!r})"

class Print(Node):
    def __init__(self, expr): self.expr = expr
    def gen(self, tg):
        edir, ecode = self.expr.gen(tg)
        c = Code(); c.extend(ecode)
        c.add(f"print {edir}")
        return None, c
    def __repr__(self): return f"Print({self.expr!r})"

# temp
class TempGen:
    def __init__(self): self.c = 0
    def new(self): self.c += 1; return f"t{self.c}"

# code
class Code:
    def __init__(self): self.lines = []
    def add(self, x): self.lines.append(x)
    def extend(self, o): self.lines += o.lines
    def __str__(self): return "\n".join(self.lines)

# parser
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0
        self.current = tokens[0]

    def eat(self, kind):
        if self.current[0] == kind:
            self.i += 1
            self.current = self.tokens[self.i]
        else:
            raise Exception(f"Se esperaba {kind}, se encontró {self.current}")

    def parse(self):
        return self.stmt()

    def stmt(self):
        if self.current[0] == "ID":
            name = self.current[1]
            self.eat("ID")
            self.eat("EQ")
            expr = self.expr()
            return Assign(name, expr)

        elif self.current[0] == "PRINT":
            self.eat("PRINT")
            self.eat("LP")
            expr = self.expr()
            self.eat("RP")
            return Print(expr)

        else:
            raise Exception("Sentencia no válida")

    def expr(self):
        node = self.term()
        while self.current[0] in ("PLUS", "MINUS"):
            op = self.current[1]
            self.eat(self.current[0])
            node = BinOp(op, node, self.term())
        return node

    def term(self):
        node = self.factor()
        while self.current[0] in ("MUL", "DIV"):
            op = self.current[1]
            self.eat(self.current[0])
            node = BinOp(op, node, self.factor())
        return node

    def factor(self):
        if self.current[0] == "NUMBER":
            v = self.current[1]
            self.eat("NUMBER")
            return Num(v)

        elif self.current[0] == "ID":
            v = self.current[1]
            self.eat("ID")
            return Id(v)

        elif self.current[0] == "LP":
            self.eat("LP")
            node = self.expr()
            self.eat("RP")
            return node

        else:
            raise Exception("Factor inesperado")

# tabla de simbolos
def collect_symbols(node, table):
    if node is None:
        return
    # Si es Id, añadir su nombre
    if isinstance(node, Id):
        table.add(node.name)
        return
    # Si es Assign, añadir el nombre asignado (lado izquierdo) además de recorrer la expresión
    if isinstance(node, Assign):
        table.add(node.name)
        collect_symbols(node.expr, table)
        return
    # Si es Print, recorrer su expresión
    if isinstance(node, Print):
        collect_symbols(node.expr, table)
        return
    # Si es BinOp, recorrer hijos
    if isinstance(node, BinOp):
        collect_symbols(node.l, table)
        collect_symbols(node.r, table)
        return
    # Si es Num, no hace nada
    # Por seguridad, recorrer atributos que sean Node
    if hasattr(node, "__dict__"):
        for val in node.__dict__.values():
            if isinstance(val, Node):
                collect_symbols(val, table)
            elif isinstance(val, list) or isinstance(val, tuple):
                for item in val:
                    if isinstance(item, Node):
                        collect_symbols(item, table)

# árbol
def pretty_node(node, indent=0):
    pad = "  " * indent
    if isinstance(node, Assign):
        return f"{pad}{node.name} =\n{pretty_node(node.expr, indent+1)}"
    if isinstance(node, Print):
        return f"{pad}print\n{pretty_node(node.expr, indent+1)}"
    if isinstance(node, BinOp):
        return f"{pad}{node.op}\n{pretty_node(node.l, indent+1)}\n{pretty_node(node.r, indent+1)}"
    if isinstance(node, Id):
        return f"{pad}Id({node.name})"
    if isinstance(node, Num):
        return f"{pad}Num({node.value})"
    return f"{pad}{repr(node)}"

#  MAIN 
if __name__ == "__main__":
    text = input("Ingresa una sentencia Python: ")

    tokens = tokenize(text)
    parser = Parser(tokens)
    ast = parser.parse()

    # print AST
    print("\n===== AST =====")
    print(pretty_node(ast))

    # símbolos
    symbols = set()
    collect_symbols(ast, symbols)
    print("\n===== TABLA DE SÍMBOLOS =====")
    for s in sorted(symbols):
        print("-", s)

    # generar C3D
    tg = TempGen()
    _, code = ast.gen(tg)
    print("\n===== CÓDIGO DE TRES DIRECCIONES =====")
    print(code)
