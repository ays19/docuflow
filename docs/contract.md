# DocuFlow — Frozen Integration Contract (v1)

## Allowed Document Statuses
`UPLOADED`, `VALIDATING`, `NEEDS_CORRECTION`, `PENDING_APPROVAL`, `APPROVED`, `PROCESSING`, `ARCHIVED`, `REJECTED`, `FAILED`

## Allowed RPA Result Statuses
`SUCCEEDED`, `BUSINESS_EXCEPTION`, `SYSTEM_EXCEPTION`

## Standard Error Codes
- `DUPLICATE_DOCUMENT` (Business — do not auto-retry)
- `MISSING_METADATA` (Business — do not auto-retry)
- `DMS_TIMEOUT` (System — retryable)
- `DMS_LOGIN_FAILED` (Configuration/System — alert admin)

---

## 1. Request into n8n Webhook & UiPath Queue Specific Content
**Queue Reference:** `DOC-{document_id}`

```json
{
  "event_id": "uuid",
  "correlation_id": "uuid",
  "organization_id": "org-demo-001",
  "workflow_run_id": "uuid",
  "document_id": "uuid",
  "document_type": "contract",
  "file_name": "contract_001.pdf",
  "sha256": "optional-file-hash",
  "metadata": {
    "title": "Test Contract",
    "reference_no": "REF-001",
    "date": "2026-12-01"
  }
}