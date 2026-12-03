import argparse
import json
from .models import CallInput
from .detector import audit_transcript, highest_severity

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="JSONL file containing call records")
    args = parser.parse_args()
    total = flagged = 0
    with open(args.input, encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            record = CallInput.model_validate(json.loads(line))
            findings = audit_transcript(record.transcript)
            total += 1
            flagged += bool(findings)
            print(json.dumps({"call_id": record.call_id, "status": "flagged" if findings else "clean",
                              "highest_severity": highest_severity(findings),
                              "findings": [f.model_dump() for f in findings]}))
    print(f"Audited {total} calls; flagged {flagged}.")
if __name__ == "__main__":
    main()
