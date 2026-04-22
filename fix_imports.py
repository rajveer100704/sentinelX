import os
import re

mappings = {
    # Imports
    r"from gateway": "from sentinelx.api",
    r"from safety_engine": "from sentinelx.core",
    r"from router": "from sentinelx.core",
    r"from policy_engine": "from sentinelx.core",
    r"from decision_engine": "from sentinelx.core",
    r"from model_clients": "from sentinelx.infra",
    r"from middleware": "from sentinelx.middleware",
    r"from observability": "from sentinelx.observability",
    r"from plugins": "from sentinelx.plugins",
    r"from streaming": "from sentinelx.core",
    r"import gateway": "import sentinelx.api as gateway",
    r"import safety_engine": "import sentinelx.core as safety_engine",
    r"import router": "import sentinelx.core as router",
    r"import model_clients": "import sentinelx.infra as model_clients",
    # Monkeypatch Strings
    r"\"gateway\.routes": "\"sentinelx.api.routes",
    r"\"middleware\.rate_limit": "\"sentinelx.middleware.rate_limit",
    r"\"safety_engine\.": "\"sentinelx.core.",
}

def fix_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    new_content = content
    for pattern, replacement in mappings.items():
        new_content = re.sub(pattern, replacement, new_content)
    
    if new_content != content:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Fixed {path}")

def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        for f in filenames:
            if f.endswith(".py"):
                fix_file(os.path.join(dirpath, f))

if __name__ == "__main__":
    walk("sentinelx")
    walk("tests")
