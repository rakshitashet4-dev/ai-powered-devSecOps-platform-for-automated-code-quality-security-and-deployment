import re

PATTERNS = [
    ("Critical", "Possible hardcoded credential", r'(?i)\b(password|passwd|api_key|secret|token)\s*=\s*[\'"][^\'"]{4,}[\'"]'),
    ("High", "Possible use of eval()", r'\beval\s*\('),
    ("High", "Possible use of exec()", r'\bexec\s*\('),
    ("Medium", "Subprocess shell=True can be unsafe", r'\bshell\s*=\s*True'),
    ("Medium", "Weak hash algorithm (MD5/SHA1)", r'\b(md5|sha1)\s*\('),
    ("Low", "Possible SQL string formatting; use parameterized queries", r'(?i)(SELECT|INSERT|UPDATE|DELETE).*(%s|\.format\(|f[\'"])'),
]

def scan_code(source):
    findings = []
    for number, line in enumerate(source.splitlines(), start=1):
        for severity, title, pattern in PATTERNS:
            if re.search(pattern, line):
                findings.append({"severity":severity,"message":title,"line":number,"snippet":line.strip()[:140]})
    counts = {level:sum(x["severity"] == level for x in findings) for level in ["Critical","High","Medium","Low"]}
    return {"findings":findings,"total":len(findings),"critical":counts["Critical"],"high":counts["High"],"medium":counts["Medium"],"low":counts["Low"],"scanner":"Built-in pattern scanner"}
