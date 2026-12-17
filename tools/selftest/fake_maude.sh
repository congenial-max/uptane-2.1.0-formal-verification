#!/usr/bin/env bash
# fake_maude.sh -- stand-in for 'maude' in the plumbing self-test (prints a version, nothing else)
case "${1:-}" in
  --version) echo "3.5.1" ;;
  *) echo "fake maude (selftest only)" ;;
esac
exit 0
