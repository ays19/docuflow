import hashlib
import json
import shutil
import uuid
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent


def create_simple_pdf(filepath: Path, lines: list[str]) -> str:
    def escape(text: str) -> str:
        return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    text_ops = ["BT", "/F1 14 Tf", "72 740 Td", "22 TL"]
    for i, line in enumerate(lines):
        if i == 0:
            text_ops.append(f"({escape(line)}) Tj")
        else:
            text_ops.append(f"T* ({escape(line)}) Tj")
    text_ops.append("ET")
    stream_bytes = ("\n".join(text_ops) + "\n").encode("latin-1")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
        b"4 0 obj\n<< /Length " + str(len(stream_bytes)).encode() + b" >>\nstream\n" + stream_bytes + b"endstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]

    body = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(body))
        body.extend(obj)

    xref_pos = len(body)
    body.extend(f"xref\n0 {len(offsets)}\n".encode())
    body.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        body.extend(f"{off:010d} 00000 n \n".encode())

    body.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode()
    )
    filepath.write_bytes(body)
    return hashlib.sha256(body).hexdigest()


def build_payload(doc_type: str, file_name: str, sha256: str, metadata: dict) -> dict:
    return {
        "event_id": str(uuid.uuid4()),
        "correlation_id": str(uuid.uuid4()),
        "organization_id": "org-demo-001",
        "workflow_run_id": str(uuid.uuid4()),
        "document_id": str(uuid.uuid4()),
        "document_type": doc_type,
        "file_name": file_name,
        "sha256": sha256,
        "metadata": metadata,
    }


def main():
    h_contract = create_simple_pdf(
        OUT_DIR / "contract_001.pdf",
        ["DOCUFLOW SYNTHETIC TEST DOCUMENT", "Type: Contract", "Ref: REF-001", "Date: 2026-12-01"],
    )
    h_invoice = create_simple_pdf(
        OUT_DIR / "invoice_001.pdf",
        ["DOCUFLOW SYNTHETIC TEST DOCUMENT", "Type: Invoice", "Ref: REF-002", "Date: 2026-12-02"],
    )
    h_cert = create_simple_pdf(
        OUT_DIR / "certificate_001.pdf",
        ["DOCUFLOW SYNTHETIC TEST DOCUMENT", "Type: Certificate", "Ref: REF-003", "Date: 2026-12-03"],
    )

    # 4th PDF: exact duplicate of contract_001.pdf
    shutil.copyfile(OUT_DIR / "contract_001.pdf", OUT_DIR / "contract_001_duplicate.pdf")

    # 5th PDF: valid PDF paired with missing metadata payload
    h_missing = create_simple_pdf(
        OUT_DIR / "missing_metadata_001.pdf",
        ["DOCUFLOW SYNTHETIC TEST DOCUMENT", "Case: Missing Metadata Business Exception"],
    )

    payloads = {
        "valid_contract": build_payload(
            "contract", "contract_001.pdf", h_contract,
            {"title": "Synthetic Vendor Contract", "reference_no": "REF-001", "date": "2026-12-01"},
        ),
        "valid_invoice": build_payload(
            "invoice", "invoice_001.pdf", h_invoice,
            {"title": "Synthetic Cloud Invoice", "reference_no": "REF-002", "date": "2026-12-02"},
        ),
        "valid_certificate": build_payload(
            "certificate", "certificate_001.pdf", h_cert,
            {"title": "Synthetic Compliance Certificate", "reference_no": "REF-003", "date": "2026-12-03"},
        ),
        "duplicate_contract": build_payload(
            "contract", "contract_001_duplicate.pdf", h_contract,
            {"title": "Synthetic Vendor Contract Duplicate", "reference_no": "REF-001", "date": "2026-12-01"},
        ),
        "missing_metadata": build_payload(
            "contract", "missing_metadata_001.pdf", h_missing,
            {"title": "", "reference_no": "", "date": "2026-12-04"},
        ),
    }

    (OUT_DIR / "sample_payloads.json").write_text(json.dumps(payloads, indent=2))
    print("Generated 5 synthetic PDFs and sample_payloads.json in", OUT_DIR)


if __name__ == "__main__":
    main()