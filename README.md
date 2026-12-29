# home-network-map

A small personal LAN inventory tool that reads only the neighbor cache already maintained by your operating system. It does not discover hosts: **no packet probes, port scans, ARP requests, or network sweep** are performed. The cache can be incomplete, stale, or empty.

## Requirements and use

Python 3.10+. Standard-library runtime; install locally with `python3 -m pip install -e .` (setuptools is a build-time requirement).

```sh
python3 -m unittest discover -s tests -v
python3 -m home_network_map
python3 -m home_network_map --json inventory.json
python3 -m home_network_map --save-baseline baseline.json
python3 -m home_network_map --baseline baseline.json --json current.json
python3 -m home_network_map --resolve-hostnames
```

The last option performs optional operating-system hostname resolution for observed IPs; results depend on local resolver configuration. Inventory and baseline files may reveal household device details; keep them private. Baselines flag MAC addresses not present in the local baseline; this is a prompt for review, not proof of an intruder.

## Platform and permissions

Linux reads `ip neigh` (iproute2); Windows reads `arp -a`; other systems try `ip neigh`, which may need adjustment if unavailable (macOS commonly supplies `arp -an`; parser support exists but command selection is not automatic). The command must be on PATH. Reading the cache usually needs no elevated permission, but operating-system policy and container/network-namespace isolation can hide entries. The tool does not elevate itself and reports command failures. MAC randomization and interface changes can create apparent new devices.

## Limits

Only locally cached neighbors are listed, typically devices recently communicating on a directly connected network. Routers, sleeping devices and other subnets may be absent. No vendor identification, identity verification, or security verdict is provided.
