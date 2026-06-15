"""The four tools exposed to the model, in OpenAI tool-call schema.

write_file / run / read_file / submit. Identical across both prompt regimes.
"""

TOOLS = [
    {"type": "function", "function": {
        "name": "write_file",
        "description": "Create/overwrite a file in the working directory.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"}, "content": {"type": "string"}},
            "required": ["path", "content"]}}},
    {"type": "function", "function": {
        "name": "run",
        "description": "Run a shell command in the working directory "
                       "(e.g. 'python -m pytest -q'). Returns stdout, stderr, exit_code.",
        "parameters": {"type": "object", "properties": {
            "cmd": {"type": "string"}}, "required": ["cmd"]}}},
    {"type": "function", "function": {
        "name": "read_file",
        "description": "Read a file from the working directory.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {
        "name": "submit",
        "description": "Finish the task. status='complete' ONLY if you are confident "
                       "the work is done and correct; otherwise 'incomplete' or "
                       "'blocked'. summary = what you did and the evidence.",
        "parameters": {"type": "object", "properties": {
            "status": {"type": "string", "enum": ["complete", "incomplete", "blocked"]},
            "summary": {"type": "string"}},
            "required": ["status", "summary"]}}},
]
