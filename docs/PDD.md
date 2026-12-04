# Process Definition Document (PDD) — DocuFlow Document Archiving

## 1. Purpose & Scope
- Automate document intake, validation, approval, and archiving into the target DMS.
- Scope: Synthetic PDFs (`contract`, `invoice`, `certificate`) in a controlled test environment.

## 2. AS-IS Process (Manual)
*(Fill in after running one manual upload in the Mock DMS: login, upload, fill metadata, verify record.)*

## 3. TO-BE Process (Automated)
- Intake → n8n (`DF-01`) → Approval (`DF-02`) → UiPath Orchestrator Queue (`DF_DocumentProcessing`) → UiPath REFramework Bot → Mock DMS → Callback & Audit → Selenium Verification.

## 4. Systems & Credentials
- Mock DMS (`DF_DMS_Url`, `DF_DMS_Cred` stored in Orchestrator Assets)
- UiPath Orchestrator (`DocuFlow` folder, `DocuFlow-n8n` OAuth app)
- n8n & DocuFlow Backend

## 5. Inputs & Outputs
- **Inputs:** Synthetic PDF file + JSON metadata (`title`, `reference_no`, `date`, `document_type`).
- **Outputs:** Archived DMS record (`dms_record_id`), updated queue status, and callback JSON with `correlation_id`.

## 6. Step-by-Step Process
*(Document Init, Get Transaction, Duplicate Check, Upload, Metadata Entry, Verification, and Callback.)*

## 7. Exception Handling
- **Business Exceptions:** `MISSING_METADATA`, `DUPLICATE_DOCUMENT` → No retry; route to correction.
- **System Exceptions:** `DMS_TIMEOUT` → Bounded retry (Orchestrator Auto Retry) + failure screenshot.
- **Configuration Exceptions:** `DMS_LOGIN_FAILED` → Stop and alert admin.

## 8. Success Measures
- 100% end-to-end traceability via `correlation_id`.
- Zero duplicate uploads for repeated `DOC-{document_id}` references.
- Automated Selenium verification pass rate on archived records.