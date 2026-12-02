import os
import pytest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)
SAMPLE_PDF_1 = str(Path(__file__).parent / "data" / "sample_paper_1.pdf")
SAMPLE_PDF_2 = str(Path(__file__).parent / "data" / "sample_paper_2.pdf")

def test_health_endpoint():
    res = client.get("/api/health")
    assert res.status_code == 200
    json_data = res.json()
    assert json_data["success"] is True
    assert json_data["data"]["status"] == "online"

def test_dashboard_stats_endpoint():
    res = client.get("/api/dashboard/stats")
    assert res.status_code == 200
    json_data = res.json()
    assert json_data["success"] is True
    data = json_data["data"]
    assert "total_papers" in data
    assert "processed_papers" in data

def test_upload_and_pipeline():
    with open(SAMPLE_PDF_1, "rb") as f:
        res = client.post(
            "/api/upload",
            files={"files": ("sample_paper_1.pdf", f, "application/pdf")}
        )
    assert res.status_code == 200
    json_data = res.json()
    assert json_data["success"] is True
    uploaded = json_data["data"]
    assert len(uploaded) == 1
    paper_id = uploaded[0]["paper_id"]

    # Check paper list
    list_res = client.get("/api/papers")
    assert list_res.status_code == 200
    assert any(p["paper_id"] == paper_id for p in list_res.json()["data"])

    # Check paper details
    detail_res = client.get(f"/api/papers/{paper_id}")
    assert detail_res.status_code == 200
    assert detail_res.json()["data"]["paper_id"] == paper_id

    # Check paper file serve
    file_res = client.get(f"/api/papers/{paper_id}/file")
    assert file_res.status_code == 200
    assert file_res.headers["content-type"] == "application/pdf"

    # Upload second paper for comparison
    with open(SAMPLE_PDF_2, "rb") as f2:
        res2 = client.post(
            "/api/upload",
            files={"files": ("sample_paper_2.pdf", f2, "application/pdf")}
        )
    assert res2.status_code == 200
    paper_id_2 = res2.json()["data"][0]["paper_id"]

    # Check comparison endpoint
    comp_res = client.post("/api/compare", json={"paper_ids": [paper_id, paper_id_2]})
    assert comp_res.status_code == 200
    assert comp_res.json()["success"] is True

    # Check gap analysis endpoint
    gap_res = client.post("/api/gap-analysis", json={"paper_ids": [paper_id, paper_id_2]})
    assert gap_res.status_code == 200
    assert gap_res.json()["success"] is True

    # Check report generation endpoint
    rep_res = client.post("/api/reports/generate", json={
        "title": "Automated Test Report",
        "paper_ids": [paper_id, paper_id_2],
        "include_comparisons": True,
        "include_gaps": True
    })
    assert rep_res.status_code == 200
    report_id = rep_res.json()["data"]["report_id"]

    # Download report PDF
    rep_file_res = client.get(f"/api/reports/{report_id}/file")
    assert rep_file_res.status_code == 200
    assert rep_file_res.headers["content-type"] == "application/pdf"

    # Check semantic search & QA endpoints
    search_res = client.post("/api/search", json={"query": "transformer retrieval", "top_k": 3})
    assert search_res.status_code == 200
    assert search_res.json()["success"] is True

    ask_res = client.post("/api/ask", json={"question": "What benchmarks were evaluated?"})
    assert ask_res.status_code == 200
    assert ask_res.json()["success"] is True

    hist_res = client.get("/api/history")
    assert hist_res.status_code == 200
    assert len(hist_res.json()["data"]) >= 2

    reindex_res = client.post("/api/system/reindex")
    assert reindex_res.status_code == 200
    assert reindex_res.json()["success"] is True

    clear_hist_res = client.delete("/api/history")
    assert clear_hist_res.status_code == 200
    assert clear_hist_res.json()["data"]["cleared"] is True

    # Clean up test papers
    client.delete(f"/api/papers/{paper_id}")
    client.delete(f"/api/papers/{paper_id_2}")
