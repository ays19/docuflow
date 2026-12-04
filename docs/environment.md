# DocuFlow — Environment & Access Record

## Target DMS
- **Choice:** Local Mock DMS (Login, Upload + Metadata form, Search/Results list)
- **Data Rule:** Synthetic PDFs only (`test-data/`). No real or confidential documents.

## UiPath Orchestrator
- **Folder:** `DocuFlow`
- **Machine Template:** Workspace template (1 Production / Unattended runtime)
- **Robot:** `Default Robot` (Unattended)
- **Queue:** `DF_DocumentProcessing` (Unique Reference: Yes, Auto Retry: Yes)
- **Assets:**
  - `DF_DMS_Url` (Text)
  - `DF_DMS_Cred` (Credential)
- **External Application (OAuth):** `DocuFlow-n8n` (Confidential, Application Scopes: `OR.Folders.Read`, `OR.Queues.Read`, `OR.Queues.Write`, `OR.Jobs.Read`, `OR.Jobs.Write`, assigned to `DocuFlow` folder)

## Local Stack
- UiPath Studio (Windows)
- n8n (local/cloud instance)
- Python + Selenium + pytest
- Django + PostgreSQL (Days 9–11)