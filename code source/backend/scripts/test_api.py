#!/usr/bin/env python3
"""
Simple OpenAPI-driven API tester.
Loads `backend/openapi.yaml`, iterates endpoints, sends requests with dummy data,
and writes a JSON report to `backend/scripts/test_report.json`.

Usage:
  python backend/scripts/test_api.py --base-url http://localhost:5000
"""
import argparse
import json
import re
import sys
from pathlib import Path

import requests
import yaml


def load_spec(path: Path):
    with path.open('r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def sample_for_schema(schema, components):
    # If schema is a $ref, resolve
    if not schema:
        return {}
    if '$ref' in schema:
        ref = schema['$ref']
        name = ref.split('/')[-1]
        comp = components.get(name, {})
        return sample_for_schema(comp, components)
    typ = schema.get('type')
    if typ == 'object':
        props = schema.get('properties', {})
        out = {}
        for k, v in props.items():
            t = v.get('type')
            if t == 'integer':
                out[k] = 1
            elif t == 'boolean':
                out[k] = True
            else:
                out[k] = f"sample_{k}"
        return out
    if typ == 'array':
        items = schema.get('items', {})
        return [sample_for_schema(items, components)]
    if typ == 'integer':
        return 1
    return 'sample'


# Counter for rotating IDs to avoid using ID=1 which gets deleted in tests
_id_counter = 5

def fill_path_params(path, parameters):
    # Replace {param} with example values heuristically
    global _id_counter
    
    def repl(match):
        global _id_counter
        name = match.group(1)
        if parameters:
            for p in parameters:
                if p.get('name') == name and p.get('schema', {}).get('type') == 'integer':
                    id_val = str(_id_counter)
                    _id_counter = 5 + ((_id_counter - 5 + 1) % 6)  # Rotate through 5-10
                    return id_val
        if 'id' in name or name.endswith('_id'):
            id_val = str(_id_counter)
            _id_counter = 5 + ((_id_counter - 5 + 1) % 6)  # Rotate through 5-10
            return id_val
        if 'year' in name:
            return '2025-2026'
        if 'capacity' in name:
            return '30'
        if 'query' in name:
            return 'test'
        if 'building' in name:
            return 'Main'
        return 'sample'

    return re.sub(r"\{([^/}]+)\}", repl, path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base-url', default='http://localhost:5000', help='Base URL of the API')
    parser.add_argument('--spec', default=str(Path(__file__).parents[1] / 'openapi.yaml'))
    parser.add_argument('--out', default=str(Path(__file__).parent / 'test_report.json'))
    args = parser.parse_args()

    spec_path = Path(args.spec)
    if not spec_path.exists():
        print('Spec file not found:', spec_path)
        sys.exit(2)

    spec = load_spec(spec_path)
    components = (spec.get('components', {}) or {}).get('schemas', {})

    results = []

    for raw_path, methods in (spec.get('paths') or {}).items():
        for method, op in methods.items():
            method_upper = method.upper()
            parameters = op.get('parameters') or []
            path_filled = fill_path_params(raw_path, parameters)
            url = args.base_url.rstrip('/') + path_filled

            # Build payload if needed
            payload = None
            request_body = op.get('requestBody') or {}
            if request_body:
                content = request_body.get('content', {})
                app_json = content.get('application/json', {})
                example = app_json.get('example')
                schema = app_json.get('schema')
                if example is not None:
                    payload = example
                elif schema is not None:
                    payload = sample_for_schema(schema, components)
                else:
                    payload = {}

            try:
                resp = None
                if method_upper == 'GET':
                    resp = requests.get(url, timeout=6)
                elif method_upper == 'POST':
                    resp = requests.post(url, json=payload, timeout=6)
                elif method_upper == 'PUT':
                    resp = requests.put(url, json=payload, timeout=6)
                elif method_upper == 'DELETE':
                    resp = requests.delete(url, timeout=6)
                else:
                    # skip unsupported
                    continue

                try:
                    body = resp.json()
                except Exception:
                    body = resp.text[:1000]

                results.append({
                    'path': raw_path,
                    'method': method_upper,
                    'url': url,
                    'status_code': resp.status_code,
                    'ok': resp.ok,
                    'response': body,
                })
                symbol = '✅' if resp.ok else '❌'
                # Print short response for failures to help debugging
                if resp.ok:
                    print(f"{symbol} {method_upper} {url} -> {resp.status_code}")
                else:
                    short = body if isinstance(body, str) else json.dumps(body)
                    short = short.replace('\n', ' ')[:200]
                    print(f"{symbol} {method_upper} {url} -> {resp.status_code} - {short}")
            except Exception as e:
                results.append({
                    'path': raw_path,
                    'method': method_upper,
                    'url': url,
                    'status_code': None,
                    'ok': False,
                    'error': str(e),
                })
                print(f"❌ {method_upper} {url} -> ERROR: {e}")

    out_path = Path(args.out)
    out_path.write_text(json.dumps({'results': results}, indent=2), encoding='utf-8')
    print('\nReport written to', out_path)


if __name__ == '__main__':
    main()
