"""Independent Uriel Facebook companion; never runs the YouTube producer."""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from src.facebook import FacebookError, crosspost
from src.util import ROOT

LEDGER = ROOT / 'out/facebook-ledger/ledger.json'


def configured_access() -> tuple[str, str]:
    if os.environ.get('SF_PROFILE') != 'uriel':
        raise FacebookError('Uriel Facebook must use its own channel profile.')
    page = os.environ.get('URIEL_FB_PAGE_ID', '')
    token = os.environ.get('URIEL_FB_PAGE_ACCESS_TOKEN', '')
    if page != '192021378300953' or not token:
        raise FacebookError('Uriel requires explicitly configured Reelaimovies Page access; no implicit credential fallback.')
    return page, token


def restore_history() -> None:
    # The owner confirmed one shared Page: use its common ledger and lock.
    from channels.pipnpop.scheduled import restore
    restore('facebook')


def run(run_id: int, ledger: Path = LEDGER) -> None:
    if os.environ.get('URIEL_FB_ENABLED') != 'true':
        print('Uriel Facebook disabled; YouTube and Channel 3 unchanged.')
        return
    page, token = configured_access()
    # These generic variables exist only in this independent Facebook process.
    os.environ.update(FB_ENABLED='true', FB_PAGE_ID=page, FB_PAGE_ACCESS_TOKEN=token)
    crosspost('uriel', run_id, ledger)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id', type=int)
    parser.add_argument('--restore-history', action='store_true')
    args = parser.parse_args()
    if args.restore_history:
        restore_history()
    elif args.run_id and args.run_id > 0:
        run(args.run_id)
    else:
        parser.error('Provide a positive --run-id or --restore-history.')


if __name__ == '__main__':
    try:
        main()
    except FacebookError as exc:
        raise SystemExit(str(exc)) from None