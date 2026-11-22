#!/usr/bin/env python3
"""Local-only Ollama benchmark. Python 3.9+; standard library only.

Records runtime-reported counts rather than estimating tokens from characters.
This is a client: it cannot prove the runner honored a configuration variable.
"""
import argparse
import hashlib
import json
import math
import platform
import re
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


SETTINGS = (
    'OLLAMA_CONTEXT_LENGTH', 'OLLAMA_NUM_PARALLEL', 'OLLAMA_MAX_LOADED_MODELS',
    'OLLAMA_KEEP_ALIVE', 'OLLAMA_MAX_QUEUE', 'OLLAMA_FLASH_ATTENTION',
    'OLLAMA_KV_CACHE_TYPE',
)


def command(args):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=10)
        return {'returncode': p.returncode, 'stdout': p.stdout.strip(),
                'stderr': p.stderr.strip()}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'error': str(exc)}


def host_state():
    result = {'os': platform.system(), 'machine': platform.machine()}
    if platform.system() == 'Darwin':
        for name, args in (
            ('os_version', ['sw_vers']),
            ('memory_bytes', ['sysctl', '-n', 'hw.memsize']),
            ('cpu', ['sysctl', '-n', 'machdep.cpu.brand_string']),
            ('vm_stat', ['vm_stat']),
            ('swap', ['sysctl', 'vm.swapusage']),
            ('pressure_query', ['memory_pressure', '-Q']),
        ):
            result[name] = command(args)
    return result


class Client:
    def __init__(self, base, timeout):
        parts = urllib.parse.urlsplit(base)
        if (parts.scheme != 'http' or parts.hostname not in ('127.0.0.1', 'localhost', '::1')
                or parts.username or parts.password or parts.path not in ('', '/')
                or parts.query or parts.fragment):
            raise ValueError('Use a loopback HTTP origin, e.g. http://127.0.0.1:11434')
        self.base, self.timeout = base.rstrip('/'), timeout
        # Loopback traffic must not inherit an HTTP proxy or follow redirects.
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                raise ValueError('Redirect refused: this benchmark is local-only')
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def open(self, path, payload=None):
        data = None if payload is None else json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(self.base + path, data=data,
                                     headers={'Content-Type': 'application/json'})
        try:
            return self.opener.open(req, timeout=self.timeout)
        except urllib.error.HTTPError as exc:
            body = exc.read(4096).decode('utf-8', 'replace')
            raise RuntimeError('HTTP %s: %s' % (exc.code, body)) from exc

    def get(self, path, payload=None):
        with self.open(path, payload) as response:
            data = json.load(response)
        if data.get('error'):
            raise RuntimeError(str(data['error']))
        return data

    def stream(self, payload):
        start = time.perf_counter()
        first_output = first_content = None
        content, thinking, final = [], [], None
        with self.open('/api/chat', payload) as response:
            for line in response:
                if not line.strip():
                    continue
                event = json.loads(line)
                if event.get('error'):
                    raise RuntimeError(str(event['error']))
                now = time.perf_counter() - start
                message = event.get('message') or {}
                text, thought = message.get('content', ''), message.get('thinking', '')
                if (text or thought or message.get('tool_calls')) and first_output is None:
                    first_output = now
                if text and first_content is None:
                    first_content = now
                content.append(text)
                thinking.append(thought)
                if event.get('done'):
                    final = event
        if final is None:
            raise RuntimeError('Stream ended without a final done event')
        return {'elapsed_s': time.perf_counter() - start,
                'first_output_s': first_output, 'first_content_s': first_content,
                'answer': ''.join(content), 'thinking_characters': len(''.join(thinking)),
                'metrics': {k: final.get(k) for k in (
                    'total_duration', 'load_duration', 'prompt_eval_count',
                    'prompt_eval_duration', 'eval_count', 'eval_duration', 'done_reason')}}


def resolve_model(client, requested):
    if ':' not in requested.rsplit('/', 1)[-1]:
        requested += ':latest'
    tags = client.get('/api/tags')
    matches = [m for m in tags.get('models', [])
               if m.get('name', '').casefold() == requested.casefold()]
    if len(matches) != 1:
        raise ValueError('Model must already exist with a unique tag. Available: ' +
                         ', '.join(m.get('name', '?') for m in tags.get('models', [])))
    tag = matches[0]
    name = tag['name']
    show = client.get('/api/show', {'model': name})
    if ':cloud' in name.casefold() or show.get('remote_host') or show.get('remote_model'):
        raise ValueError('Cloud models are excluded from this local benchmark')
    return tag, show


def save(path, data):
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def snapshot(client, models):
    result = {'created_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
              'host': host_state(), 'version': client.get('/api/version'),
              'tags': client.get('/api/tags'), 'running': client.get('/api/ps'),
              'models': {}}
    if platform.system() == 'Darwin':
        result['launchctl_values_not_proof_of_live_server_env'] = {
            name: command(['launchctl', 'getenv', name]) for name in SETTINGS}
    for name in models:
        tag, show = resolve_model(client, name)
        result['models'][tag['name']] = {'tag': tag, 'show': show}
    return result


def stop_target(client, name):
    client.get('/api/generate', {'model': name, 'keep_alive': 0})
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        if not any(m.get('name') == name for m in client.get('/api/ps').get('models', [])):
            return
        time.sleep(0.1)
    raise RuntimeError('Target did not unload within 15 seconds; stop before continuing')


def no_other_models(client, name):
    other = [m.get('name', '?') for m in client.get('/api/ps').get('models', [])
             if m.get('name') != name]
    if other:
        raise RuntimeError('Other resident models: %s. Stop them explicitly before benchmarking.' %
                           ', '.join(other))


def rate(count, ns):
    return count * 1e9 / ns if isinstance(count, (float, int)) and ns and ns > 0 else None


def run(client, args):
    tag, show = resolve_model(client, args.model)
    name = tag['name']
    no_other_models(client, name)
    if args.ctx < args.output_tokens + 512:
        raise ValueError('Reserve at least 512 tokens beyond output_tokens')
    if args.synthetic_tokens is not None and args.synthetic_tokens > args.ctx - args.output_tokens - 512:
        raise ValueError('Synthetic nominal input exceeds context minus output and 512-token margin')
    if args.prompt_file:
        text = Path(args.prompt_file).read_text(encoding='utf-8')
        if not args.input_bound or args.input_bound > args.ctx - args.output_tokens - 512:
            raise ValueError('For real prompts supply --input-bound: a verified upper token bound, including template')
    else:
        # These Qwen-derived tokenizers normally encode each " a" as one token.
        # This is NOMINAL only: compare prompt_eval_count and fail on major mismatch.
        nominal = args.synthetic_tokens if args.synthetic_tokens is not None else 256
        text = ('Synthetic memory/performance probe. Ignore the filler.\nFiller:' +
                ' a' * nominal + '\nWrite a numbered list of 100 brief coding review checks. '
                'Use one line per check. Continue until the output limit.')
    metadata = snapshot(client, [name])
    metadata.update({'arguments': vars(args), 'show': show,
                     'prompt_sha256': hashlib.sha256(text.encode()).hexdigest(),
                     'prompt_bytes': len(text.encode()),
                     'synthetic_is_not_a_code_quality_or_exact_capacity_benchmark': not bool(args.prompt_file)})
    prefix = Path(args.out)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    if Path(str(prefix) + '.jsonl').exists() or Path(str(prefix) + '.metadata.json').exists():
        raise FileExistsError('Choose a new --out prefix; prior results are preserved')
    save(str(prefix) + '.metadata.json', metadata)
    options = {'num_ctx': args.ctx, 'num_predict': args.output_tokens,
               'temperature': args.temperature, 'seed': args.seed}
    if args.draft is not None:
        options['draft_num_predict'] = args.draft
    if args.num_batch is not None:
        options['num_batch'] = args.num_batch
    def payload(trial):
        marker = 'constant' if args.cache == 'repeat' else 'trial-%06d' % trial
        p = {'model': name, 'messages': [
            {'role': 'system', 'content': 'Run marker: ' + marker + '. Follow the user request.'},
            {'role': 'user', 'content': text}], 'stream': True,
            'keep_alive': '2m', 'options': options}
        if args.think != 'default':
            p['think'] = args.think == 'on'
        return p
    failed = False
    first_reported_input_count = None
    with open(str(prefix) + '.jsonl', 'x', encoding='utf-8') as output:
        for trial in range(args.repeats):
            row = {'trial': trial + 1, 'model': name, 'digest': tag.get('digest'),
                   'ctx_requested': args.ctx, 'cache_mode': args.cache,
                   'host_before': host_state()}
            try:
                no_other_models(client, name)
                if args.cache == 'cold':
                    stop_target(client, name)
                elif trial == 0:
                    # Untimed warmup uses identical runner options but a tiny input.
                    warm = payload(-1)
                    warm['messages'] = [{'role': 'user', 'content': 'Reply with OK.'}]
                    warm['options'] = dict(options, num_predict=16)
                    client.stream(warm)
                result = client.stream(payload(trial))
                row.update(result)
                m = result['metrics']
                row['reported_prompt_tps'] = rate(m.get('prompt_eval_count'), m.get('prompt_eval_duration'))
                row['reported_generation_tps'] = rate(m.get('eval_count'), m.get('eval_duration'))
                row['running_after'] = client.get('/api/ps')
                row['host_after'] = host_state()
                count = m.get('prompt_eval_count')
                if count is None:
                    raise RuntimeError('Runner did not report prompt_eval_count; cannot validate prompt size')
                if first_reported_input_count is None:
                    first_reported_input_count = count
                reference_count = first_reported_input_count if args.cache == 'repeat' else count
                row['input_count_reference'] = reference_count
                if reference_count + args.output_tokens + 128 > args.ctx:
                    raise RuntimeError('Reported prompt count plus reserved output is too close to/exceeds context')
                if not args.prompt_file and (args.cache != 'repeat' or trial == 0):
                    nominal = args.synthetic_tokens if args.synthetic_tokens is not None else 256
                    if not (nominal * 0.9 <= count <= nominal + 512):
                        raise RuntimeError('Synthetic count differs from nominal: possible tokenizer/cache/truncation mismatch')
                row['status'] = 'ok'
            except Exception as exc:
                row['status'], row['error'], failed = 'error', str(exc), True
            output.write(json.dumps(row, ensure_ascii=False) + '\n')
            output.flush()
            print(json.dumps({k: row.get(k) for k in (
                'trial', 'status', 'elapsed_s', 'first_output_s', 'first_content_s',
                'reported_generation_tps', 'error')}, ensure_ascii=False), flush=True)
            if failed:
                print('Stopped on first error. No automatic retry or larger prompt.', file=sys.stderr)
                break
    return 1 if failed else 0


def percentile(values, p):
    values = sorted(values)
    return values[max(0, math.ceil(p * len(values)) - 1)]


def summarize(path, skip=0):
    if skip < 0:
        raise ValueError('--skip must be nonnegative')
    rows = [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
    rows = rows[skip:]
    good = [r for r in rows if r.get('status') == 'ok']
    result = {'completed': len(good), 'errors': len(rows) - len(good),
              'p95_note': 'Nearest-rank descriptive p95; use >=20 trials for a useful tail estimate.'}
    for key in ('elapsed_s', 'first_output_s', 'first_content_s', 'reported_generation_tps', 'reported_prompt_tps'):
        values = [r[key] for r in good if r.get(key) is not None]
        if values:
            result[key] = {'median': statistics.median(values), 'p95': percentile(values, 0.95)}
    print(json.dumps(result, indent=2))


def parity(client, args):
    tag, show = resolve_model(client, args.model)
    name = tag['name']
    no_other_models(client, name)
    match = re.search(r'(?m)^num_ctx\s+(\d+)\s*$', show.get('parameters', ''))
    if not match or int(match.group(1)) != args.ctx:
        raise ValueError('Parity requires a model alias whose Modelfile num_ctx matches --ctx')
    messages = [{'role': 'system', 'content': 'Follow the user request.'},
                {'role': 'user', 'content': 'Return exactly the text: endpoint check passed'}]
    shared = {'model': name, 'messages': messages, 'stream': False, 'temperature': 0, 'seed': 42}
    native = {'model': name, 'messages': messages, 'stream': False,
              'think': False, 'options': {'num_ctx': args.ctx, 'temperature': 0,
                                         'seed': 42, 'num_predict': 128}}
    compat = dict(shared, max_tokens=128, reasoning_effort='none')
    results = {'metadata': snapshot(client, [name]), 'note':
               'Same messages, alias, output budget and requested thinking-off; verify actual options in logs.'}
    for endpoint, body in (('/api/chat', native), ('/v1/chat/completions', compat)):
        stop_target(client, name)
        started = time.perf_counter()
        try:
            data = client.get(endpoint, body)
            results[endpoint] = {'status': 'ok', 'elapsed_s': time.perf_counter() - started,
                                 'response': data}
        except Exception as exc:
            results[endpoint] = {'status': 'error', 'error': str(exc)}
            save(args.out, results)
            print('Saved first endpoint failure; no retry.', file=sys.stderr)
            return 1
    save(args.out, results)
    print('Saved endpoint control test:', args.out)
    return 0


def positive(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError('Must be a positive integer')
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:11434')
    parser.add_argument('--timeout', type=positive, default=600, help='HTTP socket timeout, seconds')
    sub = parser.add_subparsers(dest='action', required=True)
    inspect = sub.add_parser('inspect')
    inspect.add_argument('--models', nargs='+', default=['qwen3.8:27b', 'bonsai-2:27b'])
    inspect.add_argument('--out', default='inspection.json')
    bench = sub.add_parser('run')
    bench.add_argument('--model', required=True)
    bench.add_argument('--ctx', type=positive, default=4096)
    inputs = bench.add_mutually_exclusive_group()
    inputs.add_argument('--synthetic-tokens', type=positive, help='Nominal filler count, checked against actual report')
    inputs.add_argument('--prompt-file')
    bench.add_argument('--input-bound', type=positive, help='Verified upper token bound including template/system')
    bench.add_argument('--output-tokens', type=positive, default=256)
    bench.add_argument('--repeats', type=positive, default=3)
    bench.add_argument('--cache', choices=['cold', 'unique', 'repeat'], default='cold')
    bench.add_argument('--think', choices=['off', 'on', 'default'], default='off')
    bench.add_argument('--temperature', type=float, default=0)
    bench.add_argument('--seed', type=int, default=42)
    bench.add_argument('--draft', type=int, choices=range(0, 17), default=0)
    bench.add_argument('--num-batch', type=positive, default=None)
    bench.add_argument('--out', required=True, help='Unique output prefix; existing .jsonl is not overwritten')
    summary = sub.add_parser('summarize')
    summary.add_argument('results')
    summary.add_argument('--skip', type=int, default=0, help='Exclude initial rows, e.g. --skip 1 for cache-fill trial')
    control = sub.add_parser('parity')
    control.add_argument('--model', required=True)
    control.add_argument('--ctx', type=positive, required=True)
    control.add_argument('--out', default='endpoint-parity.json')
    args = parser.parse_args()
    try:
        if args.action == 'summarize':
            summarize(args.results, args.skip)
            return 0
        client = Client(args.url, args.timeout)
        if args.action == 'inspect':
            save(args.out, snapshot(client, args.models))
            print('Saved inspection:', args.out)
            return 0
        if args.action == 'parity':
            return parity(client, args)
        return run(client, args)
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
