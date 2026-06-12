"""
ProposalFlow AI — Streamlit API Client
HTTP client for communicating with the FastAPI backend.
"""

import os
from datetime import datetime
from typing import Any, Optional

import httpx

API_URL = os.getenv("API_URL", "http://localhost:8000")
API_PREFIX = "/api/v1"


class APIClient:
    """HTTP client wrapping all FastAPI endpoints."""

    def __init__(self, base_url: str = API_URL):
        self.base_url = base_url
        self.prefix = API_PREFIX
        self.timeout = httpx.Timeout(60.0, connect=10.0)

    def _url(self, path: str) -> str:
        return f"{self.base_url}{self.prefix}{path}"

    def _handle_response(self, response: httpx.Response) -> Any:
        """Handle HTTP response, raise on errors."""
        if response.status_code >= 400:
            try:
                detail = response.json().get("detail", response.text)
            except Exception:
                detail = response.text
            raise Exception(f"API Error ({response.status_code}): {detail}")
        if response.status_code == 204:
            return None
        return response.json()

    # ---- Health ----

    def health_check(self) -> bool:
        try:
            r = httpx.get(f"{self.base_url}/health", timeout=5.0)
            return r.status_code == 200
        except Exception:
            return False

    # ---- Clients ----

    def get_clients(self, skip: int = 0, limit: int = 100, status: Optional[str] = None) -> dict:
        params = {"skip": skip, "limit": limit}
        if status:
            params["status"] = status
        r = httpx.get(self._url("/clients/"), params=params, timeout=self.timeout)
        return self._handle_response(r)

    def get_client(self, client_id: int) -> dict:
        r = httpx.get(self._url(f"/clients/{client_id}"), timeout=self.timeout)
        return self._handle_response(r)

    def create_client(self, data: dict) -> dict:
        r = httpx.post(self._url("/clients/"), json=data, timeout=self.timeout)
        return self._handle_response(r)

    def update_client(self, client_id: int, data: dict) -> dict:
        r = httpx.put(self._url(f"/clients/{client_id}"), json=data, timeout=self.timeout)
        return self._handle_response(r)

    def delete_client(self, client_id: int) -> None:
        r = httpx.delete(self._url(f"/clients/{client_id}"), timeout=self.timeout)
        self._handle_response(r)

    # ---- Projects ----

    def get_projects(self, skip: int = 0, limit: int = 100, client_id: Optional[int] = None) -> dict:
        params = {"skip": skip, "limit": limit}
        if client_id:
            params["client_id"] = client_id
        r = httpx.get(self._url("/projects/"), params=params, timeout=self.timeout)
        return self._handle_response(r)

    def get_project(self, project_id: int) -> dict:
        r = httpx.get(self._url(f"/projects/{project_id}"), timeout=self.timeout)
        return self._handle_response(r)

    def create_project(self, data: dict) -> dict:
        r = httpx.post(self._url("/projects/"), json=data, timeout=self.timeout)
        return self._handle_response(r)

    def update_project(self, project_id: int, data: dict) -> dict:
        r = httpx.put(self._url(f"/projects/{project_id}"), json=data, timeout=self.timeout)
        return self._handle_response(r)

    # ---- Proposals ----

    def generate_proposal(self, data: dict) -> dict:
        r = httpx.post(self._url("/proposals/generate"), json=data, timeout=self.timeout)
        return self._handle_response(r)

    def get_proposals(self, project_id: Optional[int] = None) -> dict:
        params = {}
        if project_id:
            params["project_id"] = project_id
        r = httpx.get(self._url("/proposals/"), params=params, timeout=self.timeout)
        return self._handle_response(r)

    def get_proposal(self, proposal_id: int) -> dict:
        r = httpx.get(self._url(f"/proposals/{proposal_id}"), timeout=self.timeout)
        return self._handle_response(r)

    # ---- Quotations ----

    def generate_quotation(self, data: dict) -> dict:
        r = httpx.post(self._url("/quotations/generate"), json=data, timeout=self.timeout)
        return self._handle_response(r)

    # ---- Emails ----

    def generate_email(self, data: dict) -> dict:
        r = httpx.post(self._url("/emails/generate"), json=data, timeout=self.timeout)
        return self._handle_response(r)

    # ---- Documents ----

    def upload_document(self, file_bytes: bytes, filename: str, description: str = "") -> dict:
        files = {"file": (filename, file_bytes)}
        data = {"description": description}
        r = httpx.post(self._url("/documents/upload"), files=files, data=data, timeout=self.timeout)
        return self._handle_response(r)

    def get_documents(self) -> dict:
        r = httpx.get(self._url("/documents/"), timeout=self.timeout)
        return self._handle_response(r)

    def delete_document(self, document_id: int) -> None:
        r = httpx.delete(self._url(f"/documents/{document_id}"), timeout=self.timeout)
        self._handle_response(r)

    def search_knowledge_base(self, query: str) -> dict:
        r = httpx.post(self._url("/documents/search"), json={"query": query}, timeout=self.timeout)
        return self._handle_response(r)

    # ---- Chat ----

    def send_chat_message(self, message: str, session_id: Optional[str] = None) -> dict:
        data = {"message": message}
        if session_id:
            data["session_id"] = session_id
        r = httpx.post(self._url("/chat/"), json=data, timeout=self.timeout)
        return self._handle_response(r)

    def get_chat_history(self, session_id: str) -> dict:
        r = httpx.get(self._url(f"/chat/history/{session_id}"), timeout=self.timeout)
        return self._handle_response(r)

    # ---- Analytics ----

    def get_analytics_overview(self) -> dict:
        r = httpx.get(self._url("/analytics/overview"), timeout=self.timeout)
        return self._handle_response(r)


# Singleton instance
api = APIClient()
