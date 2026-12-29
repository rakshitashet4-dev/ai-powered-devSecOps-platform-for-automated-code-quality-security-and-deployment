import ast

def analyze_code(source):
    """Lightweight static quality checks for a Python source file."""
    issues = []
    lines = source.splitlines()
    nonempty = [line for line in lines if line.strip()]
    long_lines = sum(1 for line in lines if len(line) > 100)
    trailing_ws = sum(1 for line in lines if line.rstrip() != line)
    try:
        tree = ast.parse(source)
        syntax_ok = True
        functions = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
        imports = [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and len(node.body) > 30:
                issues.append({"severity":"Medium","message":f"Function '{node.name}' is long (more than 30 statements).","line":node.lineno})
        if not functions and len(lines) > 30:
            issues.append({"severity":"Low","message":"Large file has no functions; consider splitting it into reusable functions.","line":1})
    except SyntaxError as exc:
        syntax_ok = False
        functions, classes, imports = [], [], []
        issues.append({"severity":"Critical","message":f"Python syntax error: {exc.msg}","line":exc.lineno or 1})
    if long_lines:
        issues.append({"severity":"Low","message":f"{long_lines} line(s) exceed 100 characters.","line":1})
    if trailing_ws:
        issues.append({"severity":"Low","message":f"{trailing_ws} line(s) contain trailing whitespace.","line":1})
    if "TODO" in source:
        issues.append({"severity":"Low","message":"TODO markers remain in the source code.","line":1})
    critical = sum(i["severity"] == "Critical" for i in issues)
    medium = sum(i["severity"] == "Medium" for i in issues)
    low = sum(i["severity"] == "Low" for i in issues)
    score = max(0, 100 - critical*35 - medium*12 - low*4)
    return {"score":score,"syntax_valid":syntax_ok,"lines":len(lines),"functions":len(functions),"classes":len(classes),"imports":len(imports),"issues":issues,"critical":critical,"medium":medium,"low":low}
