from pathlib import Path
from runpy import run_path

import httpx
import pytest

MAIN = Path(__file__).resolve().parents[1] / "app" / "main.py"


@pytest.mark.parametrize("anyio_backend", ["asyncio"])
@pytest.mark.anyio
async def test_produccion_sirve_html_recursos_y_api(tmp_path, monkeypatch, anyio_backend):
    (tmp_path / "index.html").write_text("<title>ConvergeX</title>", encoding="utf-8")
    (tmp_path / "taylor.html").write_text("<title>Taylor</title>", encoding="utf-8")
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "app.js").write_text("export {};", encoding="utf-8")
    monkeypatch.setenv("CONVERGEX_STATIC_DIR", str(tmp_path))
    app = run_path(str(MAIN))["app"]

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        assert "<title>ConvergeX</title>" in (await client.get("/")).text
        assert "<title>Taylor</title>" in (await client.get("/taylor.html")).text
        asset = await client.get("/assets/app.js")
        assert asset.text == "export {};"
        assert "javascript" in asset.headers["content-type"]
        assert (await client.get("/api/health")).json() == {"status": "ok"}
        assert "/api/errors/calculate" in (await client.get("/openapi.json")).json()["paths"]
        result = await client.post(
            "/api/errors/calculate", json={"kind": "absolute", "first": 10, "second": 9}
        )
        assert result.json()["result"] == 1
        for path in ("/api/no-existe", "/pagina-inexistente.html"):
            assert (await client.get(path)).status_code == 404


def test_produccion_sin_compilacion_falla_al_arrancar(tmp_path, monkeypatch):
    monkeypatch.setenv("CONVERGEX_STATIC_DIR", str(tmp_path))
    with pytest.raises(RuntimeError, match="frontend compilado"):
        run_path(str(MAIN))


def test_desarrollo_deja_que_vite_sirva_el_frontend(monkeypatch):
    monkeypatch.delenv("CONVERGEX_STATIC_DIR", raising=False)
    app = run_path(str(MAIN))["app"]
    assert all(getattr(route, "name", None) != "frontend" for route in app.routes)
