# SPDX-License-Identifier: Apache-2.0
"""Check the source branches for staging and production promotion."""
import json
import os
from pathlib import Path

PROMOTIONS = {'staging': 'dev', 'master': 'staging'}


def require(value, message):
    if not value:
        raise ValueError(message)


def validate(event_name, event, repository):
    if event_name == 'merge_group':
        require(event.get('action') == 'checks_requested', 'Unsupported queue action')
        require((event.get('repository') or {}).get('full_name') == repository,
                'Foreign queue repository')
        base = (event.get('merge_group') or {}).get('base_ref')
        require(base == 'refs/heads/dev', 'Merge queue trial supports dev only')
        return 'No staging or production promotion requested'

    if event_name != 'pull_request':
        require(event_name in {'push', 'workflow_dispatch', 'workflow_call'}, 'Unsupported event')
        return 'No pull-request promotion requested'

    pr = event['pull_request']
    base = pr['base']
    require(base['repo']['full_name'] == repository, 'Foreign base repository')

    expected_head = PROMOTIONS.get(base['ref'])
    if expected_head is None:
        return 'No staging or production promotion requested'

    head = pr['head']
    require(head['repo']['full_name'] == repository, 'Promotion requires same-repository head')
    require(head['ref'] == expected_head, f"Expected promotion {expected_head} -> {base['ref']}")
    return f"Valid promotion: {head['ref']} -> {base['ref']}"


def main():
    name = os.environ['GITHUB_EVENT_NAME']
    event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
    print(validate(name, event, os.environ['GITHUB_REPOSITORY']))


if __name__ == '__main__':
    main()
