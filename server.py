"""
LazyDocker Control - FastAPI 现代化仪表盘服务入口
运行方式: python server.py [--port 58888] [--host localhost]
"""

import argparse
from pathlib import Path
from typing import Dict, List, Optional

import uvicorn
from docker.errors import DockerException, NotFound
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import docker_service as ds


BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"
ASSETS_DIR = BASE_DIR / "assets"

app = FastAPI(title="LazyDocker Control", version="2.0.0")

if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")
if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")


# ============ 请求模型 ============

class ContainerConfigPatch(BaseModel):
    display_name: Optional[str] = None
    category: Optional[str] = None
    pinned: Optional[bool] = None
    sort_order: Optional[int] = None


class CategoryOrderPayload(BaseModel):
    orders: Dict[str, int]


class NavOrderPayload(BaseModel):
    order: List[str]


# ============ 页面入口 ============

@app.get("/")
def serve_index():
    index_file = WEB_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="前端页面 web/index.html 不存在")
    return FileResponse(str(index_file), headers={"Cache-Control": "no-store"})


# ============ 健康检查 ============

@app.get("/api/health")
def api_health():
    try:
        client = ds.get_docker_client()
        version = client.version().get("Version", "")
        return {"ok": True, "docker_connected": True, "docker_version": version}
    except DockerException as e:
        return {"ok": False, "docker_connected": False, "error": str(e)}


# ============ 容器列表与详情 ============

@app.get("/api/containers")
def api_list_containers(
    include_stats: bool = Query(True),
    force_stats: bool = Query(False),
):
    try:
        return ds.list_containers_payload(include_stats=include_stats, force_stats=force_stats)
    except DockerException as e:
        raise HTTPException(status_code=503, detail=f"无法连接到 Docker: {e}")


@app.get("/api/stats")
def api_stats(force: bool = Query(False)):
    try:
        data = ds.get_cached_stats(force=force)
        valid = [s for s in data.values() if s]
        return {
            "stats": data,
            "summary": {
                "count": len(valid),
                "total_cpu": round(sum(s["cpu_percent"] for s in valid), 2),
                "total_mem_mb": round(sum(s["mem_usage_mb"] for s in valid), 1),
            },
            "updated_at": ds._stats_cache.get("ts", 0.0),
        }
    except DockerException as e:
        raise HTTPException(status_code=503, detail=str(e))


@app.get("/api/containers/{container_id}")
def api_container_detail(container_id: str):
    try:
        return ds.get_container_detail(container_id)
    except NotFound:
        raise HTTPException(status_code=404, detail="容器不存在")
    except DockerException as e:
        raise HTTPException(status_code=503, detail=str(e))


@app.get("/api/containers/{container_id}/logs")
def api_container_logs(container_id: str, tail: int = Query(200, ge=10, le=2000)):
    try:
        client = ds.get_docker_client()
        container = client.containers.get(container_id)
        logs = container.logs(tail=tail, timestamps=False).decode("utf-8", errors="replace")
        return {"id": container.id, "name": container.name, "tail": tail, "logs": logs}
    except NotFound:
        raise HTTPException(status_code=404, detail="容器不存在")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取日志失败: {e}")


# ============ 容器控制 ============

@app.post("/api/containers/{container_id}/start")
def api_start_container(container_id: str):
    try:
        client = ds.get_docker_client()
        container = client.containers.get(container_id)
        container.start()
        ds.invalidate_stats_cache()
        return {"ok": True, "id": container.id, "name": container.name, "status": "running"}
    except NotFound:
        raise HTTPException(status_code=404, detail="容器不存在")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"启动失败: {e}")


@app.post("/api/containers/{container_id}/stop")
def api_stop_container(container_id: str):
    try:
        client = ds.get_docker_client()
        container = client.containers.get(container_id)
        container.stop(timeout=10)
        ds.invalidate_stats_cache()
        return {"ok": True, "id": container.id, "name": container.name, "status": "exited"}
    except NotFound:
        raise HTTPException(status_code=404, detail="容器不存在")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"停止失败: {e}")


@app.post("/api/containers/{container_id}/restart")
def api_restart_container(container_id: str):
    try:
        client = ds.get_docker_client()
        container = client.containers.get(container_id)
        container.restart(timeout=10)
        ds.invalidate_stats_cache()
        return {"ok": True, "id": container.id, "name": container.name, "status": "running"}
    except NotFound:
        raise HTTPException(status_code=404, detail="容器不存在")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"重启失败: {e}")


@app.post("/api/containers/batch-start")
def api_batch_start():
    try:
        client = ds.get_docker_client()
        stopped = [c for c in client.containers.list(all=True) if c.status == "exited"]
        succeeded, failed = [], []
        for c in stopped:
            try:
                c.start()
                succeeded.append(c.name)
            except Exception as e:
                failed.append({"name": c.name, "error": str(e)})
        ds.invalidate_stats_cache()
        return {
            "ok": True,
            "total": len(stopped),
            "succeeded": succeeded,
            "failed": failed,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"批量启动失败: {e}")


# ============ 容器与分类配置 ============

@app.patch("/api/containers/{container_id}/config")
def api_patch_container_config(container_id: str, payload: ContainerConfigPatch):
    config = ds.load_container_config()
    entry = config.get(container_id, {})
    if payload.display_name is not None:
        entry["display_name"] = payload.display_name.strip()
    if payload.category is not None:
        entry["category"] = payload.category.strip()
    if payload.pinned is not None:
        entry["pinned"] = bool(payload.pinned)
    if payload.sort_order is not None:
        entry["sort_order"] = max(0, min(999, int(payload.sort_order)))
    config[container_id] = entry
    ds.save_container_config(config)
    return {"ok": True, "id": container_id, "config": entry}


@app.delete("/api/containers/{container_id}/config")
def api_reset_container_config(container_id: str):
    config = ds.load_container_config()
    if container_id in config:
        del config[container_id]
        ds.save_container_config(config)
    return {"ok": True, "id": container_id}


@app.get("/api/categories")
def api_get_categories():
    data = ds.list_containers_payload(include_stats=False)
    return {
        "categories": data["categories"],
        "order": ds.load_category_order(),
        "known": data["all_known_categories"],
    }


@app.put("/api/categories/order")
def api_put_category_order(payload: CategoryOrderPayload):
    cleaned = {str(k): max(0, min(999, int(v))) for k, v in payload.orders.items()}
    ds.save_category_order(cleaned)
    return {"ok": True, "order": cleaned}


@app.get("/api/nav/order")
def api_get_nav_order():
    return {"order": ds.load_nav_order(), "items": ds.DEFAULT_NAV_ITEMS}


@app.put("/api/nav/order")
def api_put_nav_order(payload: NavOrderPayload):
    saved = ds.save_nav_order(payload.order)
    return {"ok": True, "order": saved}


# ============ 诊断与运维工具 ============

@app.post("/api/containers/{container_id}/diagnose")
def api_diagnose_container(container_id: str):
    try:
        return ds.diagnose_single_container_access(container_id)
    except NotFound:
        raise HTTPException(status_code=404, detail="容器不存在")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"诊断失败: {e}")


@app.post("/api/ops/updates")
def api_ops_updates(pull: bool = Query(False)):
    try:
        return ds.check_container_updates(pull_latest=pull)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"检查更新失败: {e}")


@app.post("/api/ops/open-updater")
def api_open_updater():
    return ds.open_update_script()


@app.post("/api/ops/diagnose")
def api_ops_diagnose():
    try:
        return ds.diagnose_container_issues()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"诊断失败: {e}")


@app.post("/api/ops/mounts")
def api_ops_mounts():
    try:
        return ds.check_data_mounts()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"检查挂载失败: {e}")


@app.post("/api/ops/mounts/{container_name}/fix")
def api_ops_fix_mount(container_name: str):
    return ds.fix_container_mount(container_name)


def main():
    parser = argparse.ArgumentParser(description="LazyDocker Control FastAPI Server")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=58888)
    args = parser.parse_args()
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
