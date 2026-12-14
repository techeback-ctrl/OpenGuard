#!/usr/bin/env bash
# Invoked inside a fresh network/mount namespace on a disposable GitHub runner.
set -euo pipefail
test "$GITHUB_ACTIONS" = true
test "$(id -u)" = 0
test "$(ip -o link show | cut -d: -f2 | tr -d ' ')" = lo
test -z "$(ip -4 route show default)"
test -z "$(ip -6 route show default)"
user="$1"
python="$2"
work="$(mktemp -d "$3/ogk-veth.XXXXXXXX")"
chown "$user" "$work"
srv="ogk-srv-$$"
cli="ogk-cli-$$"
pid=""
cleanup() {
  touch "$work/stop"
  if test -n "$pid"; then wait "$pid" || true; fi
  ip netns delete "$cli" 2>/dev/null || true
  ip netns delete "$srv" 2>/dev/null || true
  # Only this mktemp scratch directory, never repository or machine state.
  rm -rf -- "$work"
}
trap cleanup EXIT
ip netns add "$srv"
ip netns add "$cli"
ip link add ogks0 type veth peer name ogkc0
ip link set ogks0 netns "$srv"
ip link set ogkc0 netns "$cli"
ip -n "$srv" link set lo up
ip -n "$cli" link set lo up
ip -n "$srv" address add 192.168.57.1/30 dev ogks0
ip -n "$cli" address add 192.168.57.2/30 dev ogkc0
ip -n "$srv" link set ogks0 up
ip -n "$cli" link set ogkc0 up
for namespace in "$srv" "$cli"; do
  test -z "$(ip -n "$namespace" -4 route show default)"
  test -z "$(ip -n "$namespace" -6 route show default)"
  if ip -n "$namespace" -4 route get 198.51.100.1 >/dev/null 2>&1; then exit 1; fi
  if ip -n "$namespace" -6 route get 2001:db8::1 >/dev/null 2>&1; then exit 1; fi
  ip -n "$namespace" -brief address
done
echo 'Two real virtual IP interfaces; no default route or external network'
run_probe() {
  local namespace="$1" mode="$2"
  timeout 175s ip netns exec "$namespace" runuser -u "$user" -- env \
    GITHUB_ACTIONS=true OGK_VETH_LAB=1 "$python" -B -m tools.release.lan_probe "$mode" "$work"
}
run_probe "$srv" server &
pid="$!"
for attempt in $(seq 1 400); do
  if test -f "$work/ready"; then break; fi
  kill -0 "$pid"
  sleep .05
done
test -f "$work/ready"
run_probe "$cli" client
ip -n "$cli" link set ogkc0 down
run_probe "$cli" offline
ip -n "$cli" link set ogkc0 up
run_probe "$cli" health
touch "$work/stop"
wait "$pid"
pid=""
echo 'Isolated Linux two-namespace wire probe PASS; Windows Client acceptance NOT RUN'
