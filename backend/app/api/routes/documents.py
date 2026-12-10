import re
from html import escape
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.database.connection import get_db
from app.models import Document, GovernmentSource, Project
from app.schemas.public import DocumentItemSchema
from app.services.document_service import list_documents

router = APIRouter(prefix="/documents", tags=["Documents & Reports"])


@router.get("", response_model=list[DocumentItemSchema])
def get_documents(
    document_type: str | None = Query(default=None),
    state_id: UUID | None = Query(default=None),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return list_documents(db, document_type=document_type, state_id=state_id, search=search)


@router.get("/{document_id}")
def get_document_evidence(document_id: UUID, request: Request, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc or doc.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Document not found")
    logger.info("Document evidence accessed: doc_id=%s ip=%s", doc.id, request.client.host if request.client else "unknown")
    proj = db.get(Project, doc.project_id) if doc.project_id else None
    src = db.get(GovernmentSource, doc.source_id) if doc.source_id else None
    return {
        "id": str(doc.id),
        "title": doc.title,
        "document_type": doc.document_type,
        "project_code": proj.project_code if proj else None,
        "project_name": proj.name if proj else None,
        "file_url": doc.file_url,
        "source_url": doc.source_url,
        "source_name": src.name if src else None,
        "published_date": doc.published_date.isoformat() if doc.published_date else None,
        "extracted_text": doc.extracted_text,
        "verification_status": doc.verification_status,
        "last_synced_at": doc.last_synced_at.isoformat() if doc.last_synced_at else None,
    }


@router.get("/{document_id}/view", response_class=HTMLResponse)
def view_document_dossier(document_id: UUID, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc or doc.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Document not found")
    proj = db.get(Project, doc.project_id) if doc.project_id else None
    src = db.get(GovernmentSource, doc.source_id) if doc.source_id else None

    title = escape(doc.title or "Official Document")
    doc_type = escape((doc.document_type or "report").replace("_", " ").title())
    status = escape((doc.verification_status or "unverified").replace("_", " ").title())
    proj_label = escape(f"{proj.project_code} — {proj.name}" if proj else "General / National Record")
    src_name = escape(src.name if src else "Official Government Portal")
    pub_date = escape(doc.published_date.isoformat() if doc.published_date else "Not specified")
    extracted = escape(doc.extracted_text or "No extracted text available for this record.")
    raw_ext_url = (doc.source_url or doc.file_url or "").strip()
    is_placeholder = not raw_ext_url or bool(re.search(r"/documents/JN-[A-Z0-9-]+\.pdf$", raw_ext_url, re.IGNORECASE))
    ext_url = escape(raw_ext_url)
    ext_link = (
        f'<p><strong>Source Reference URL:</strong> <a href="{ext_url}" target="_blank" rel="noopener">{ext_url}</a></p>'
        if not is_placeholder
        else "<p><em>Archived in local JAN NIDHI database.</em></p>"
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title} — JAN NIDHI Evidence Dossier</title>
  <style>
    body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; margin: 0; padding: 32px 16px; background: #f8fafc; color: #0f172a; }}
    .sheet {{ max-width: 820px; margin: 0 auto; background: #fff; border: 1px solid #cbd5e1; border-radius: 12px; padding: 32px; box-shadow: 0 4px 20px rgba(15,23,42,0.06); }}
    .top {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #0f172a; padding-bottom: 14px; margin-bottom: 20px; gap: 12px; flex-wrap: wrap; }}
    .brand {{ font-weight: 800; font-size: 14px; letter-spacing: .06em; color: #1d4ed8; text-transform: uppercase; }}
    .badge {{ display: inline-block; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; background: #e0f2fe; color: #0369a1; }}
    h1 {{ font-size: 22px; margin: 0 0 16px; line-height: 1.3; }}
    .meta {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; background: #f1f5f9; padding: 14px 16px; border-radius: 8px; margin-bottom: 20px; font-size: 13px; }}
    .meta div strong {{ display: block; color: #475569; font-size: 11px; text-transform: uppercase; margin-bottom: 2px; }}
    .evidence {{ background: #fffbeb; border-left: 4px solid #d97706; padding: 16px 18px; border-radius: 6px; line-height: 1.65; white-space: pre-wrap; font-size: 15px; }}
    .actions {{ margin-top: 22px; display: flex; gap: 10px; flex-wrap: wrap; }}
    .btn {{ padding: 8px 14px; border-radius: 6px; border: 1px solid #cbd5e1; background: #fff; color: #0f172a; font-weight: 600; cursor: pointer; text-decoration: none; font-size: 13px; }}
    .btn-primary {{ background: #1d4ed8; color: #fff; border-color: #1d4ed8; }}
    @media print {{ .actions {{ display: none; }} body {{ background: #fff; padding: 0; }} .sheet {{ box-shadow: none; border: none; }} }}
  </style>
</head>
<body>
  <div class="sheet">
    <div class="top">
      <div class="brand">JAN NIDHI · Official Evidence Dossier</div>
      <div><span class="badge">{doc_type}</span> <span class="badge">{status}</span></div>
    </div>
    <h1>{title}</h1>
    <div class="meta">
      <div><strong>Project</strong>{proj_label}</div>
      <div><strong>Source Portal</strong>{src_name}</div>
      <div><strong>Published Date</strong>{pub_date}</div>
    </div>
    <h2 style="font-size:14px;text-transform:uppercase;color:#475569;margin:0 0 8px;">Extracted Evidence &amp; Record Summary</h2>
    <div class="evidence">{extracted}</div>
    <div style="margin-top:16px;font-size:12px;color:#475569;">{ext_link}</div>
    <div class="actions">
      <button class="btn btn-primary" onclick="window.print()">Print / Save PDF</button>
    </div>
  </div>
</body>
</html>"""
    return HTMLResponse(content=html)
