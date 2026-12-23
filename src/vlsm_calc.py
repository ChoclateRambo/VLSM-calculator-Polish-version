from __future__ import annotations

import argparse
import ipaddress
import json
import math
from pathlib import Path
from typing import Any


def hosts_to_prefix(hosts_needed: int) -> int:
    """Zwraca najmniejszy prefiks CIDR (IPv4) mieszczący zadaną liczbę hostów."""
    if hosts_needed < 1:
        raise ValueError("Liczba hostów musi być >= 1.")

    # +2 dla adresu sieci i broadcastu; minimum /30 (4 adresy) dla sensownego VLSM
    total_needed = hosts_needed + 2
    host_bits = max(2, math.ceil(math.log2(total_needed)))
    prefix = 32 - host_bits
    if prefix < 1:
        raise ValueError(f"Za dużo hostów ({hosts_needed}) dla IPv4.")
    return prefix


def allocate_vlsm(
    base_cidr: str,
    requirements: list[tuple[str, int]],
) -> list[dict[str, Any]]:
    """Dzieli sieć bazową na podsieci VLSM od największej do najmniejszej."""
    network = ipaddress.ip_network(base_cidr, strict=False)
    if network.version != 4:
        raise ValueError("Aktualnie obsługiwany jest tylko IPv4.")

    if not requirements:
        raise ValueError("Lista podsieci nie może być pusta.")

    seen_names: set[str] = set()
    for name, hosts in requirements:
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("Nazwa podsieci nie może być pusta.")
        if clean_name in seen_names:
            raise ValueError(f"Duplikat nazwy podsieci: '{clean_name}'.")
        seen_names.add(clean_name)

    current_ip = int(network.network_address)
    max_ip = int(network.broadcast_address)

    # Sortowanie malejące po liczbie hostów (a przy remisie po nazwie dla deterministyczności)
    sorted_reqs = sorted(requirements, key=lambda item: (-item[1], item[0]))
    allocations: list[dict[str, Any]] = []

    for name, hosts in sorted_reqs:
        prefix = hosts_to_prefix(hosts)
        subnet_size = 2 ** (32 - prefix)

        # Wyrównanie do granicy podsieci
        if current_ip % subnet_size != 0:
            current_ip = ((current_ip // subnet_size) + 1) * subnet_size

        subnet_end = current_ip + subnet_size - 1
        if subnet_end > max_ip:
            raise ValueError(
                f"Brak miejsca w {network} dla podsieci '{name}' (wymagane hosty: {hosts})."
            )

        subnet = ipaddress.ip_network((current_ip, prefix))
        usable_hosts = list(subnet.hosts())
        capacity = max(len(usable_hosts), 0)

        allocations.append(
            {
                "name": name,
                "requested_hosts": hosts,
                "usable_hosts": capacity,
                "cidr": str(subnet),
                "netmask": str(subnet.netmask),
                "network": str(subnet.network_address),
                "first_usable": str(usable_hosts[0]) if usable_hosts else None,
                "last_usable": str(usable_hosts[-1]) if usable_hosts else None,
                "broadcast": str(subnet.broadcast_address),
            }
        )

        current_ip = subnet_end + 1

    return allocations


def load_config(json_path: Path) -> tuple[str, list[tuple[str, int]]]:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    base_cidr = data["base_cidr"]
    subnets_raw = data["subnets"]

    requirements: list[tuple[str, int]] = []
    for entry in subnets_raw:
        requirements.append((str(entry["name"]), int(entry["hosts"])))
    return base_cidr, requirements


def print_table(base_cidr: str, allocations: list[dict[str, Any]]) -> None:
    print(f"\nSieć bazowa: {base_cidr}\n")
    headers = ["NAZWA", "REQ", "USABLE", "CIDR", "MASKA", "PIERWSZY-OSTATNI", "BROADCAST"]
    rows = []
    for row in allocations:
        rng = (
            f"{row['first_usable']} - {row['last_usable']}"
            if row["first_usable"] and row["last_usable"]
            else "-"
        )
        rows.append(
            [
                row["name"],
                str(row["requested_hosts"]),
                str(row["usable_hosts"]),
                row["cidr"],
                row["netmask"],
                rng,
                row["broadcast"],
            ]
        )

    widths = [len(h) for h in headers]
    for r in rows:
        for i, val in enumerate(r):
            widths[i] = max(widths[i], len(val))

    fmt = "  ".join(f"{{:<{w}}}" for w in widths)
    print(fmt.format(*headers))
    print("-" * (sum(widths) + 2 * (len(widths) - 1)))
    for r in rows:
        print(fmt.format(*r))
    print()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Kalkulator adresacji IPv4 VLSM z obsługą plików JSON."
    )
    parser.add_argument(
        "-c",
        "--config",
        type=Path,
        required=True,
        help="Ścieżka do pliku JSON z definicją sieci i podsieci.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Opcjonalna ścieżka do zapisania wyników jako JSON.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    base_cidr, requirements = load_config(args.config)
    allocations = allocate_vlsm(base_cidr, requirements)
    print_table(base_cidr, allocations)

    if args.output:
        payload = {"base_cidr": base_cidr, "allocations": allocations}
        args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"Zapisano wynik do: {args.output}")


if __name__ == "__main__":
    main()