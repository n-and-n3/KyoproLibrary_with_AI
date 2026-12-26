"""Merge top-level VS Code settings while retaining unrelated JSONC text."""
import json
import re

TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/')


def mask_comments(text):
    return TOKEN.sub(lambda m: m[0] if m[0].startswith('"') else ''.join('\n' if c == '\n' else ' ' for c in m[0]), text)


def scan(text):
    clean = mask_comments(text)
    # Keep offsets stable when allowing JSONC trailing commas.
    clean = re.sub(r'"(?:\\.|[^"\\])*"|,(?=\s*[}\]])',
                   lambda m: ' ' if m[0] == ',' else m[0], clean)
    values = json.loads(clean)
    if not isinstance(values, dict):
        raise ValueError('VS Code settings must be an object.')
    decoder = json.JSONDecoder()
    spans = {}
    cursor = clean.index('{') + 1
    while True:
        while clean[cursor].isspace() or clean[cursor] == ',':
            cursor += 1
        if clean[cursor] == '}':
            return values, spans, cursor
        key, cursor = decoder.raw_decode(clean, cursor)
        cursor = clean.index(':', cursor) + 1
        while clean[cursor].isspace():
            cursor += 1
        start = cursor
        _, cursor = decoder.raw_decode(clean, cursor)
        if key in spans:
            raise ValueError(f'Duplicate top-level setting: {key}')
        spans[key] = (start, cursor)


def merge(text, updates):
    for key, value in updates.items():
        _, spans, close = scan(text)
        encoded = json.dumps(value, ensure_ascii=False, indent=4).replace('\n', '\n    ')
        if key in spans:
            start, end = spans[key]
            text = text[:start] + encoded + text[end:]
        else:
            if spans:
                last_end = max(end for _, end in spans.values())
                if not mask_comments(text)[last_end:close].strip().startswith(','):
                    text = text[:last_end] + ',' + text[last_end:]
                    close += 1
            text = text[:close] + '\n    ' + json.dumps(key) + ': ' + encoded + '\n' + text[close:]
    scan(text)
    return text
