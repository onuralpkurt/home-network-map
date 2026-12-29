import argparse, json, sys
from .core import collect, output_document, save_baseline

def main(argv=None):
    p=argparse.ArgumentParser(description="Passively inspect the local OS neighbor cache (no probes/scanning).")
    p.add_argument("--json", dest="json_path", help="write inventory JSON to this path (default: stdout)")
    p.add_argument("--baseline", help="compare against a local JSON baseline and flag unseen MAC addresses")
    p.add_argument("--save-baseline", help="save current table as a local baseline")
    p.add_argument("--resolve-hostnames", action="store_true", help="optionally resolve listed IPs through the OS resolver")
    args=p.parse_args(argv)
    try:
        entries=collect(resolve=args.resolve_hostnames)
        if args.save_baseline: save_baseline(args.save_baseline, entries)
        doc=output_document(entries,args.baseline)
        text=json.dumps(doc,indent=2)+"\n"
        if args.json_path:
            with open(args.json_path,"w",encoding="utf-8") as f: f.write(text)
        else: sys.stdout.write(text)
        return 0
    except (RuntimeError,OSError,ValueError) as exc:
        print(f"error: {exc}",file=sys.stderr); return 2
if __name__ == "__main__": raise SystemExit(main())
