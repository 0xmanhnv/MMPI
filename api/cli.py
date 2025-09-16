import argparse
from dotenv import load_dotenv

def main():
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument("--objective", type=str, required=True, help="Path to objective YAML")
    parser.add_argument("--avoid", type=str, help="Comma-separated avoid words")
    parser.add_argument("--prefer", type=str, help="Comma-separated preferred styles")
    args = parser.parse_args()

    print(f"[CLI] Running pipeline with objective={args.objective}")
    if args.avoid:
        print(f"[CLI] Avoid words: {args.avoid}")
    if args.prefer:
        print(f"[CLI] Preferred styles: {args.prefer}")
    # TODO: call supervisor + pipeline

if __name__ == "__main__":
    main()