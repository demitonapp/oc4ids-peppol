"""Command-line interface for the OC4IDS-over-Peppol proof.

Subcommands:
  validate  Validate a bare OC4IDS package (binding spec 8).
  wrap      Wrap a package into a Peppol SBD (Route 1, binding spec 4-5).
  unwrap    Extract the package from an SBD.
  send      Wrap + transmit over a (mock) access point, print Ack + MLR (4-10).
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .envelope import PublisherSenderMismatch, unwrap, wrap
from .project import load_package
from .transport import DoctypeNotSupported, MockTransport
from .validate import validate_package


def _print(obj: Any) -> None:
    print(json.dumps(obj, indent=2))


def _cmd_validate(args: argparse.Namespace) -> int:
    pkg = load_package(args.package)
    result = validate_package(pkg, engine=args.engine)
    if args.json:
        _print(result.as_dict())
    else:
        if result.valid:
            print(f"VALID  ({args.package})  engine={result.engine} oc4ids={result.oc4ids_version}")
        else:
            print(f"INVALID  ({args.package})  {len(result.errors)} error(s):")
            for e in result.errors:
                print(f"  - {e}")
        for w in result.warnings:
            print(f"  warning: {w}")
    return 0 if result.valid else 1


def _cmd_wrap(args: argparse.Namespace) -> int:
    pkg = load_package(args.package)
    try:
        sbd = wrap(pkg, sender_abn=args.sender, receiver_abn=args.receiver)
    except PublisherSenderMismatch as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 2
    if args.out:
        with open(args.out, "wb") as fh:
            fh.write(sbd)
        print(f"wrote {args.out} ({len(sbd)} bytes)")
    else:
        sys.stdout.buffer.write(sbd)
    return 0


def _cmd_unwrap(args: argparse.Namespace) -> int:
    with open(args.sbd, "rb") as fh:
        header, pkg = unwrap(fh.read())
    if args.header:
        _print(header.__dict__)
    else:
        _print(pkg)
    return 0


def _cmd_send(args: argparse.Namespace) -> int:
    pkg = load_package(args.package)
    try:
        sbd = wrap(pkg, sender_abn=args.sender, receiver_abn=args.receiver)
    except PublisherSenderMismatch as exc:
        print(f"REFUSED (pre-send): {exc}", file=sys.stderr)
        return 2
    # An empty supported set simulates an agency that has not advertised the doctype.
    transport = MockTransport(supported_doctypes=set() if args.unsupported else None)
    try:
        receipt = transport.send(sbd)
    except DoctypeNotSupported as exc:
        print(f"REFUSED (SMP): {exc}", file=sys.stderr)
        return 3
    out = {
        "transport_ack": receipt.transport_ack,
        "duplicate": receipt.duplicate,
        "mlr": receipt.mlr.as_dict(),
    }
    _print(out)
    return 0 if receipt.mlr.accepted else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="oc4ids-peppol", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    v = sub.add_parser("validate", help="validate a bare OC4IDS package")
    v.add_argument("package")
    v.add_argument("--engine", choices=["jsonschema", "cove"], default="jsonschema")
    v.add_argument("--json", action="store_true", help="machine-readable output")
    v.set_defaults(func=_cmd_validate)

    w = sub.add_parser("wrap", help="wrap a package into a Peppol SBD")
    w.add_argument("package")
    w.add_argument("--sender", required=True, help="sender ABN")
    w.add_argument("--receiver", required=True, help="receiver (agency) ABN")
    w.add_argument("-o", "--out", help="output .sbd.xml path (default: stdout)")
    w.set_defaults(func=_cmd_wrap)

    u = sub.add_parser("unwrap", help="extract the package from an SBD")
    u.add_argument("sbd")
    u.add_argument("--header", action="store_true", help="print the SBD header instead")
    u.set_defaults(func=_cmd_unwrap)

    s = sub.add_parser("send", help="wrap + transmit over a mock access point")
    s.add_argument("package")
    s.add_argument("--sender", required=True, help="sender ABN")
    s.add_argument("--receiver", required=True, help="receiver (agency) ABN")
    s.add_argument(
        "--unsupported",
        action="store_true",
        help="simulate an agency that has not advertised the doctype in its SMP",
    )
    s.set_defaults(func=_cmd_send)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
