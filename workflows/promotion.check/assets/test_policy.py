# SPDX-License-Identifier: Apache-2.0
import unittest

from policy import validate

REPO = 'Dockpipe-Industries/freeflight'
FORK = 'contributor/freeflight'


def pull_request(base, head, head_repo=REPO, base_repo=REPO):
    return {
        'pull_request': {
            'base': {'ref': base, 'repo': {'full_name': base_repo}},
            'head': {'ref': head, 'repo': {'full_name': head_repo}},
        },
    }


class PolicyTests(unittest.TestCase):
    def test_dev_accepts_work_and_dependency_branches(self):
        for head, repository in (
            ('fix/site-design-docs', REPO),
            ('js/dev', REPO),
            ('dependabot/github_actions/dev/actions/setup-python-7.1.0', REPO),
            ('dependabot/npm_and_yarn/workers/typescript/js/dev/typescript-7.0.2', REPO),
            ('feature', FORK),
        ):
            with self.subTest(head=head, repository=repository):
                event = pull_request('dev', head, head_repo=repository)
                self.assertEqual(validate('pull_request', event, REPO),
                                 'No staging or production promotion requested')

    def test_unprotected_target(self):
        event = pull_request('js/dev', 'feature')
        self.assertEqual(validate('pull_request', event, REPO),
                         'No staging or production promotion requested')

    def test_staging_and_production_promotions(self):
        for base, head in [('staging', 'dev'), ('master', 'staging')]:
            with self.subTest(base=base, head=head):
                self.assertEqual(validate('pull_request', pull_request(base, head), REPO),
                                 f'Valid promotion: {head} -> {base}')

    def test_staging_and_production_reject_other_branches(self):
        for base in ('staging', 'master'):
            for head in ('fix/site-design-docs', 'js/dev', 'dependabot/nuget/dev/example'):
                with self.subTest(base=base, head=head), self.assertRaisesRegex(ValueError, 'Expected promotion'):
                    validate('pull_request', pull_request(base, head), REPO)

    def test_staging_and_production_reject_fork_heads(self):
        for base, head in [('staging', 'dev'), ('master', 'staging')]:
            with self.subTest(base=base), self.assertRaisesRegex(ValueError, 'same-repository head'):
                validate('pull_request', pull_request(base, head, head_repo=FORK), REPO)

    def test_foreign_base_is_rejected(self):
        for base in ('js/dev', 'dev', 'staging', 'master'):
            with self.subTest(base=base), self.assertRaisesRegex(ValueError, 'Foreign base repository'):
                validate('pull_request', pull_request(base, 'feature', base_repo=FORK), REPO)

    def queue_event(self, base='refs/heads/dev', repo=REPO, action='checks_requested'):
        return {
            'action': action,
            'repository': {'full_name': repo},
            'merge_group': {'base_ref': base},
        }

    def test_dev_merge_group(self):
        self.assertEqual(validate('merge_group', self.queue_event(), REPO),
                         'No staging or production promotion requested')

    def test_merge_group_rejects_promotion_and_other_branches(self):
        for branch in ('staging', 'master', 'js/dev'):
            with self.subTest(branch=branch), self.assertRaisesRegex(ValueError, 'dev only'):
                validate('merge_group', self.queue_event(base=f'refs/heads/{branch}'), REPO)

    def test_merge_group_requires_local_qualification_request(self):
        with self.assertRaisesRegex(ValueError, 'Foreign queue repository'):
            validate('merge_group', self.queue_event(repo=FORK), REPO)
        with self.assertRaisesRegex(ValueError, 'Unsupported queue action'):
            validate('merge_group', self.queue_event(action='destroyed'), REPO)

    def test_local_events(self):
        for name in ('push', 'workflow_dispatch', 'workflow_call'):
            with self.subTest(name=name):
                self.assertEqual(validate(name, {}, REPO), 'No pull-request promotion requested')
        with self.assertRaisesRegex(ValueError, 'Unsupported event'):
            validate('pull_request_target', {}, REPO)


if __name__ == '__main__':
    unittest.main()
