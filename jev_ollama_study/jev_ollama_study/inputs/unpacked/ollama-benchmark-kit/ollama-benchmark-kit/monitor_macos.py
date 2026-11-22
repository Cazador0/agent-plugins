#!/usr/bin/env python3
"""Sample observed host memory and Ollama state; Ctrl-C stops. No GPU-peak claim."""
import argparse
import json
import platform
import time
from benchmark import Client, command, host_state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', default='memory-samples.jsonl')
    parser.add_argument('--interval', type=float, default=2.0)
    args = parser.parse_args()
    if args.interval < 1:
        parser.error('Use an interval of at least 1 second')
    client = Client('http://127.0.0.1:11434', 5)
    try:
        with open(args.out, 'x', encoding='utf-8') as output:
            while True:
                row = {'unix_time': time.time(), 'host': host_state()}
                if platform.system() == 'Darwin':
                    processes = command(['ps', '-axo', 'pid=,rss=,comm='])
                    row['process_rss_kib_samples_not_gpu_allocations'] = [
                        line.strip() for line in processes.get('stdout', '').splitlines()
                        if 'ollama' in line.lower() or 'runner' in line.lower()]
                try:
                    row['running'] = client.get('/api/ps')
                except Exception as exc:
                    row['server_error'] = str(exc)
                output.write(json.dumps(row) + '\n')
                output.flush()
                time.sleep(args.interval)
    except KeyboardInterrupt:
        return 0


if __name__ == '__main__':
    raise SystemExit(main())
