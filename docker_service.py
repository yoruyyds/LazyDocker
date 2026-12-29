"""
LazyDocker Control - 后端 Docker 服务层
保留全部核心后端逻辑与本地 JSON 配置兼容性，供 FastAPI 服务调用
"""

import json
import os
import subprocess
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional

import docker
from docker.errors import DockerException, NotFound

from container_access_fixer import ContainerAccessDiagnostics, get_ai_suggestion


BASE_DIR = Path(__file__).resolve().parent

CATEGORY_MAP = {
    "🎨 AI 绘画": ["comfy", "stable", "sd", "diffusion", "webui"],
    "🤖 大模型/聊天": ["gpt", "ollama", "deepseek", "llama", "chatgpt", "openai"],
    "🗄️ 数据库": ["mysql", "redis", "postgres", "mongodb", "mariadb", "elasticsearch"],
    "⬇️ 下载工具": ["qbittorrent", "transmission", "aria2", "download"],
    "🌐 Web 服务": ["nginx", "apache", "caddy", "traefik"],
    "📊 监控工具": ["grafana", "prometheus", "portainer", "netdata"],
}

DEFAULT_CATEGORY = "📦 其他应用"

CONFIG_FILE = BASE_DIR / "container_config.json"
CATEGORY_ORDER_FILE = BASE_DIR / "category_order.json"
VIEW_MODE_ORDER_FILE = BASE_DIR / "view_mode_order.json"

PREFERRED_WEB_PORTS = [80, 8080, 8188, 3000, 5000, 7860, 443, 8000, 8888, 9000]
DATABASE_PORTS = [3306, 5432, 6379, 27017, 1433, 5984, 9042, 7000, 7001]

DEFAULT_NAV_ITEMS = [
    {"id": "overview", "label": "总览"},
    {"id": "categories", "label": "分类视图"},
    {"id": "monitor", "label": "实时监控"},
    {"id": "ops", "label": "运维工具"},
    {"id": "settings", "label": "配置管理"},
]

_config_lock = threading.Lock()
_stats_lock = threading.Lock()
_stats_cache: Dict[str, Any] = {"data": {}, "ts": 0.0}
_STATS_TTL = 8.0

_client_lock = threading.Lock()
_docker_client: Optional[docker.DockerClient] = None


def get_docker_client(force_reconnect: bool = False) -> docker.DockerClient:
    """获取或重连 Docker 客户端"""
    global _docker_client
    with _client_lock:
        if _docker_client is not None and not force_reconnect:
            try:
                _docker_client.ping()
                return _docker_client
            except Exception:
                _docker_client = None
        client = docker.from_env()
        client.ping()
        _docker_client = client
        return client


# ============ JSON 配置文件读写 ============

def _read_json(path: Path, default: Any) -> Any:
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default
    return default


def _write_json(path: Path, data: Any) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_container_config() -> Dict[str, Any]:
    with _config_lock:
        data = _read_json(CONFIG_FILE, {})
        return data if isinstance(data, dict) else {}


def save_container_config(config: Dict[str, Any]) -> None:
    with _config_lock:
        _write_json(CONFIG_FILE, config)


def load_category_order() -> Dict[str, int]:
    with _config_lock:
        data = _read_json(CATEGORY_ORDER_FILE, {})
        return data if isinstance(data, dict) else {}


def save_category_order(order_config: Dict[str, int]) -> None:
    with _config_lock:
        _write_json(CATEGORY_ORDER_FILE, order_config)


def load_nav_order() -> List[str]:
    valid_ids = [item["id"] for item in DEFAULT_NAV_ITEMS]
    with _config_lock:
        saved = _read_json(VIEW_MODE_ORDER_FILE, [])
    if not isinstance(saved, list):
        return valid_ids
    # 兼容旧版中文名称
    legacy_map = {
        "导航页": "overview",
        "容器列表": "categories",
        "实时监控": "monitor",
        "容器管理": "settings",
        "分类排序": "ops",
    }
    normalized: List[str] = []
    for item in saved:
        mapped = legacy_map.get(item, item)
        if mapped in valid_ids and mapped not in normalized:
            normalized.append(mapped)
    for vid in valid_ids:
        if vid not in normalized:
            normalized.append(vid)
    return normalized


def save_nav_order(order_list: List[str]) -> List[str]:
    valid_ids = [item["id"] for item in DEFAULT_NAV_ITEMS]
    cleaned = [x for x in order_list if x in valid_ids]
    for vid in valid_ids:
        if vid not in cleaned:
            cleaned.append(vid)
    with _config_lock:
        _write_json(VIEW_MODE_ORDER_FILE, cleaned)
    return cleaned


# ============ 容器属性解析 ============

def get_container_image_name(container) -> str:
    """安全获取容器镜像名，避免已删除镜像触发 ImageNotFound"""
    config_image = (container.attrs or {}).get("Config", {}).get("Image")
    if config_image:
        return str(config_image)
    try:
        tags = container.image.tags
        if tags:
            return tags[0]
        return container.image.short_id
    except Exception:
        raw_id = (container.attrs or {}).get("Image", "")
        if raw_id.startswith("sha256:"):
            return raw_id[:19]
        return raw_id or "unknown"


def categorize_container(container_name: str, container_id: str, config: Optional[Dict[str, Any]] = None) -> str:
    cfg = config if config is not None else load_container_config()
    if container_id in cfg and cfg[container_id].get("category"):
        return str(cfg[container_id]["category"])
    lower = container_name.lower()
    for category, keywords in CATEGORY_MAP.items():
        if any(kw in lower for kw in keywords):
            return category
    return DEFAULT_CATEGORY


def get_all_ports(container) -> List[int]:
    ports: List[int] = []
    ports_config = (container.attrs or {}).get("NetworkSettings", {}).get("Ports") or {}
    for _cport, bindings in ports_config.items():
        if bindings:
            for b in bindings:
                if b and "HostPort" in b:
                    try:
                        hp = str(b["HostPort"])
                        p = int(hp.split("-")[0]) if "-" in hp else int(hp)
                        ports.append(p)
                    except (ValueError, TypeError):
                        continue

    if not ports:
        port_bindings = (container.attrs or {}).get("HostConfig", {}).get("PortBindings") or {}
        for _cport, bindings in port_bindings.items():
            if bindings:
                for b in bindings:
                    if b and "HostPort" in b:
                        try:
                            hp = str(b["HostPort"])
                            p = int(hp.split("-")[0]) if "-" in hp else int(hp)
                            ports.append(p)
                        except (ValueError, TypeError):
                            continue
    return sorted(set(ports))


def get_web_ports(ports: List[int]) -> List[int]:
    web = [p for p in ports if p not in DATABASE_PORTS]
    if not web:
        return []
    priority = [p for p in PREFERRED_WEB_PORTS if p in web]
    others = sorted(p for p in web if p not in PREFERRED_WEB_PORTS)
    return priority + others


def has_only_database_ports(ports: List[int]) -> bool:
    return bool(ports) and all(p in DATABASE_PORTS for p in ports)


def get_port_mappings(container) -> List[Dict[str, str]]:
    mappings: List[Dict[str, str]] = []
    ports_config = (container.attrs or {}).get("NetworkSettings", {}).get("Ports") or {}
    if not ports_config:
        ports_config = (container.attrs or {}).get("HostConfig", {}).get("PortBindings") or {}
    for cport, bindings in ports_config.items():
        if bindings:
            for b in bindings:
                if b and b.get("HostPort"):
                    mappings.append({
                        "host_ip": b.get("HostIp") or "0.0.0.0",
                        "host_port": str(b["HostPort"]),
                        "container_port": str(cport),
                    })
        else:
            mappings.append({
                "host_ip": "",
                "host_port": "",
                "container_port": str(cport),
            })
    return mappings


def serialize_container(container, config: Dict[str, Any], cat_order: Dict[str, int], stats_map: Dict[str, Any]) -> Dict[str, Any]:
    cid = container.id
    cname = container.name
    entry = config.get(cid, {})
    display_name = entry.get("display_name") or cname
    category = categorize_container(cname, cid, config)
    pinned = bool(entry.get("pinned", False))
    sort_order = int(entry.get("sort_order", 999))
    all_ports = get_all_ports(container)
    web_ports = get_web_ports(all_ports)
    only_db = has_only_database_ports(all_ports)
    state = (container.attrs or {}).get("State") or {}
    restart_policy = ((container.attrs or {}).get("HostConfig") or {}).get("RestartPolicy") or {}

    stats = stats_map.get(cid) if container.status == "running" else None

    return {
        "id": cid,
        "short_id": cid[:12],
        "name": cname,
        "display_name": display_name,
        "image": get_container_image_name(container),
        "status": container.status,
        "state_detail": state.get("Status", container.status),
        "started_at": state.get("StartedAt", ""),
        "finished_at": state.get("FinishedAt", ""),
        "created_at": (container.attrs or {}).get("Created", ""),
        "restart_policy": restart_policy.get("Name", "no") or "no",
        "health": (state.get("Health") or {}).get("Status"),
        "category": category,
        "category_order": cat_order.get(category, 999),
        "pinned": pinned,
        "sort_order": sort_order,
        "all_ports": all_ports,
        "web_ports": web_ports,
        "only_db_ports": only_db,
        "stats": stats,
        "has_custom_config": bool(entry),
    }


def list_containers_payload(include_stats: bool = True, force_stats: bool = False) -> Dict[str, Any]:
    client = get_docker_client()
    raw_containers = client.containers.list(all=True)
    config = load_container_config()
    cat_order = load_category_order()
    stats_map = get_cached_stats(raw_containers, force=force_stats) if include_stats else _stats_cache.get("data", {})

    items = [serialize_container(c, config, cat_order, stats_map) for c in raw_containers]
    items.sort(key=lambda x: (not x["pinned"], x["sort_order"], x["display_name"].lower(), x["name"].lower()))

    # 分类汇总
    cat_counts: Dict[str, Dict[str, int]] = {}
    for item in items:
        cat = item["category"]
        if cat not in cat_counts:
            cat_counts[cat] = {"total": 0, "running": 0, "order": cat_order.get(cat, 999)}
        cat_counts[cat]["total"] += 1
        if item["status"] == "running":
            cat_counts[cat]["running"] += 1

    categories = [
        {"name": name, **meta}
        for name, meta in sorted(cat_counts.items(), key=lambda kv: (kv[1]["order"], kv[0]))
    ]

    total = len(items)
    running = sum(1 for i in items if i["status"] == "running")
    restarting = sum(1 for i in items if i["status"] == "restarting")
    stopped = total - running - restarting

    valid_stats = [i["stats"] for i in items if i["stats"]]
    total_cpu = round(sum(s["cpu_percent"] for s in valid_stats), 2) if valid_stats else 0.0
    total_mem_mb = round(sum(s["mem_usage_mb"] for s in valid_stats), 1) if valid_stats else 0.0

    return {
        "containers": items,
        "categories": categories,
        "all_known_categories": sorted(
            set(list(CATEGORY_MAP.keys()) + [DEFAULT_CATEGORY] + [c["name"] for c in categories]),
            key=lambda name: (cat_order.get(name, 999), name),
        ),
        "summary": {
            "total": total,
            "running": running,
            "restarting": restarting,
            "stopped": stopped,
            "categories_count": len(categories),
            "stats_count": len(valid_stats),
            "total_cpu": total_cpu,
            "total_mem_mb": total_mem_mb,
            "stats_updated_at": _stats_cache.get("ts", 0.0),
        },
        "fetched_at": time.time(),
    }


def get_container_detail(container_id: str) -> Dict[str, Any]:
    client = get_docker_client()
    container = client.containers.get(container_id)
    config = load_container_config()
    cat_order = load_category_order()
    stats_map = _stats_cache.get("data", {})
    base = serialize_container(container, config, cat_order, stats_map)

    attrs = container.attrs or {}
    mounts = [
        {
            "type": m.get("Type", ""),
            "source": m.get("Source", "") or m.get("Name", ""),
            "destination": m.get("Destination", ""),
            "rw": bool(m.get("RW", True)),
        }
        for m in (attrs.get("Mounts") or [])
    ]
    networks = list(((attrs.get("NetworkSettings") or {}).get("Networks") or {}).keys())
    env_list = (attrs.get("Config") or {}).get("Env") or []
    cmd = (attrs.get("Config") or {}).get("Cmd") or []

    # 实时刷新当前容器 stats
    live_stats = get_container_stats(container) if container.status == "running" else None
    if live_stats is not None:
        with _stats_lock:
            _stats_cache["data"][container.id] = live_stats

    base.update({
        "stats": live_stats,
        "port_mappings": get_port_mappings(container),
        "mounts": mounts,
        "networks": networks,
        "env_count": len(env_list),
        "cmd": " ".join(cmd) if isinstance(cmd, list) else str(cmd),
        "working_dir": (attrs.get("Config") or {}).get("WorkingDir", ""),
    })
    return base


# ============ 资源统计采集 ============

def get_container_stats(container) -> Optional[Dict[str, float]]:
    try:
        stats = container.stats(stream=False)
        cpu_delta = (
            stats["cpu_stats"]["cpu_usage"]["total_usage"]
            - stats["precpu_stats"]["cpu_usage"]["total_usage"]
        )
        system_delta = (
            stats["cpu_stats"]["system_cpu_usage"]
            - stats["precpu_stats"]["system_cpu_usage"]
        )
        cpu_count = stats["cpu_stats"].get("online_cpus", 1) or 1
        cpu_percent = (cpu_delta / system_delta) * cpu_count * 100.0 if system_delta > 0 else 0.0

        mem_usage = stats["memory_stats"].get("usage", 0)
        mem_limit = stats["memory_stats"].get("limit", 1) or 1
        mem_percent = (mem_usage / mem_limit) * 100.0
        mem_usage_mb = mem_usage / 1024 / 1024
        mem_limit_mb = mem_limit / 1024 / 1024

        return {
            "cpu_percent": round(max(cpu_percent, 0.0), 2),
            "mem_usage_mb": round(mem_usage_mb, 1),
            "mem_limit_mb": round(mem_limit_mb, 1),
            "mem_percent": round(max(mem_percent, 0.0), 2),
        }
    except Exception:
        return None


def get_cached_stats(containers: Optional[List[Any]] = None, force: bool = False) -> Dict[str, Any]:
    if containers is None:
        client = get_docker_client()
        containers = client.containers.list(all=True)

    running = [c for c in containers if c.status == "running"]
    if not running:
        with _stats_lock:
            _stats_cache["data"] = {}
            _stats_cache["ts"] = time.time()
        return {}

    now = time.time()
    with _stats_lock:
        if not force and (now - _stats_cache["ts"]) < _STATS_TTL and _stats_cache["data"]:
            return dict(_stats_cache["data"])

    results: Dict[str, Any] = {}
    max_workers = min(8, len(running))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_map = {executor.submit(get_container_stats, c): c.id for c in running}
        for future in as_completed(future_map):
            cid = future_map[future]
            try:
                results[cid] = future.result()
            except Exception:
                results[cid] = None

    with _stats_lock:
        _stats_cache["data"] = results
        _stats_cache["ts"] = time.time()
    return results


def invalidate_stats_cache() -> None:
    with _stats_lock:
        _stats_cache["ts"] = 0.0


# ============ 运维功能（原样保留） ============

def check_data_mounts() -> Dict[str, Any]:
    start_time = time.time()
    client = get_docker_client()
    all_containers = client.containers.list(all=True)

    dangerous_patterns = ["~/", "~\\"]
    stateless_keywords = ["excalidraw", "it-tools", "nginx", "caddy", "traefik", "proxy"]

    problems, warnings, safe, stateless = [], [], [], []

    for container in all_containers:
        cname = container.name
        cid = container.id
        binds = (container.attrs or {}).get("HostConfig", {}).get("Binds") or []
        mounts = (container.attrs or {}).get("Mounts") or []

        if not binds and not mounts:
            if any(kw in cname.lower() for kw in stateless_keywords):
                stateless.append({"name": cname, "id": cid, "message": "无状态容器，通常不需要数据持久化"})
            else:
                warnings.append({
                    "name": cname,
                    "id": cid,
                    "issue": "no_mount",
                    "message": "没有数据挂载，如果需要保存数据请添加数据卷",
                })
            continue

        has_problem = False
        for bind in binds:
            if not bind:
                continue
            parts = bind.split(":")
            if len(parts) < 2:
                continue
            source_path = parts[0]
            if "docker.sock" in source_path:
                continue

            for pattern in dangerous_patterns:
                if source_path.startswith(pattern):
                    problems.append({
                        "name": cname,
                        "id": cid,
                        "issue": "dangerous_path",
                        "path": source_path,
                        "message": f"使用了不安全的路径: {source_path}",
                        "can_auto_fix": True,
                    })
                    has_problem = True
                    break

            if has_problem:
                break

            if source_path.startswith(("C:", "D:", "E:", "F:", "/", "\\")):
                try:
                    if not Path(source_path).exists():
                        problems.append({
                            "name": cname,
                            "id": cid,
                            "issue": "path_not_exist",
                            "path": source_path,
                            "message": f"挂载路径不存在: {source_path}",
                            "can_auto_fix": True,
                        })
                        has_problem = True
                        break
                except Exception:
                    pass

        if not has_problem:
            safe.append({"name": cname, "id": cid, "message": "数据挂载配置正常"})

    return {
        "problems": problems,
        "warnings": warnings,
        "safe": safe,
        "stateless": stateless,
        "total": len(all_containers),
        "elapsed_time": round(time.time() - start_time, 2),
    }


def diagnose_container_issues() -> Dict[str, Any]:
    client = get_docker_client()
    all_containers = client.containers.list(all=True)

    issues: Dict[str, List[Any]] = {
        "restarting": [],
        "no_ports": [],
        "port_conflicts": [],
        "network_issues": [],
    }
    port_usage = defaultdict(list)

    for container in all_containers:
        cname = container.name
        cstatus = container.status
        ports_config = (container.attrs or {}).get("NetworkSettings", {}).get("Ports") or {}
        host_ports: List[str] = []

        for _cport, bindings in ports_config.items():
            if bindings:
                for binding in bindings:
                    if binding and "HostPort" in binding:
                        hp = str(binding["HostPort"])
                        if hp not in host_ports:
                            host_ports.append(hp)
                            port_usage[hp].append(cname)

        if cstatus == "restarting":
            try:
                logs = container.logs(tail=50).decode("utf-8", errors="ignore")
                diagnosis = "未知问题"
                solution: List[str] = []
                logs_lower = logs.lower()
                if "eai_again" in logs_lower or "getaddrinfo" in logs_lower:
                    diagnosis = "数据库连接失败 - 无法解析主机名"
                    solution = [
                        "检查数据库容器是否运行",
                        "确认容器在同一网络",
                        f"重启容器: docker restart {cname}",
                    ]
                elif "econnrefused" in logs_lower:
                    diagnosis = "连接被拒绝 - 目标服务未启动"
                    solution = ["检查依赖服务是否运行", "验证环境变量配置"]
                elif "port" in logs_lower and ("already" in logs_lower or "in use" in logs_lower):
                    diagnosis = "端口已被占用"
                    solution = ["停止占用端口的容器", "修改端口映射"]
                issues["restarting"].append({
                    "name": cname,
                    "id": container.id,
                    "logs": logs,
                    "diagnosis": diagnosis,
                    "solution": solution,
                })
            except Exception:
                issues["restarting"].append({
                    "name": cname,
                    "id": container.id,
                    "logs": "无法获取日志",
                    "diagnosis": "无法分析",
                    "solution": [],
                })
        elif cstatus == "running" and not host_ports:
            exposed = (container.attrs or {}).get("Config", {}).get("ExposedPorts") or {}
            if exposed:
                issues["no_ports"].append({
                    "name": cname,
                    "id": container.id,
                    "exposed_ports": list(exposed.keys()),
                })

    for port, containers in port_usage.items():
        if len(containers) > 1:
            issues["port_conflicts"].append({"port": port, "containers": containers})

    return issues


def check_container_updates(pull_latest: bool = False) -> Dict[str, Any]:
    start_time = time.time()
    client = get_docker_client()

    container_images = {
        "n8n-new": "n8nio/n8n:latest",
        "portainer": "portainer/portainer-ce:latest",
        "uptime-kuma": "louislam/uptime-kuma:1",
        "nocodb": "nocodb/nocodb:latest",
        "it-tools": "corentinth/it-tools:latest",
        "memos": "neosmemo/memos:stable",
        "streamcap": "ihmily/streamcap:latest",
        "trendradar": "wantcat/trendradar:latest",
        "deepwiki": "ghcr.io/asyncfuncai/deepwiki-open:latest",
        "excalidraw": "excalidraw/excalidraw:latest",
    }

    checked = []
    pull_errors = []

    for cname, image_name in container_images.items():
        try:
            container = client.containers.get(cname)
            current_tag = get_container_image_name(container)
            current_id = ((container.attrs or {}).get("Image", ""))[:19]
            if current_id.startswith("sha256:"):
                current_id = current_id[7:19]

            if pull_latest:
                try:
                    client.images.pull(image_name)
                except Exception as e:
                    pull_errors.append(f"{cname}: {str(e)}")

            try:
                latest_img = client.images.get(image_name)
                latest_short = latest_img.id.replace("sha256:", "")[:12]
                is_latest = (current_id == latest_short)
            except Exception:
                is_latest = None

            checked.append({
                "name": cname,
                "id": container.id,
                "image": image_name,
                "status": container.status,
                "current_tag": current_tag,
                "current_id": current_id,
                "is_latest": is_latest,
            })
        except NotFound:
            continue
        except Exception:
            continue

    return {
        "checked_count": len(checked),
        "containers": checked,
        "pull_errors": pull_errors,
        "check_type": "full" if pull_latest else "quick",
        "elapsed_time": round(time.time() - start_time, 2),
    }


def diagnose_single_container_access(container_id: str) -> Dict[str, Any]:
    client = get_docker_client()
    container = client.containers.get(container_id)
    web_ports = get_web_ports(get_all_ports(container))

    if not web_ports:
        return {
            "container_name": container.name,
            "container_id": container.id[:12],
            "status": container.status,
            "severity": "warning",
            "issues": [{"message": "该容器没有映射可从浏览器访问的 Web 端口"}],
            "warnings": [],
            "suggestions": ["检查容器是否仅作为内部服务或数据库运行"],
            "fix_actions": ["view_logs"],
            "ai_suggestion": "该容器当前未映射 Web 端口（可能是内部服务、CLI 任务或数据库容器），如需从浏览器访问请配置端口映射。",
            "ports": [],
        }

    diagnostics = ContainerAccessDiagnostics(client)
    diagnosis = diagnostics.diagnose_container_access(container, web_ports)
    diagnosis["ai_suggestion"] = get_ai_suggestion(diagnosis)
    diagnosis["ports"] = web_ports
    # 规范化 fix_actions 为字符串数组
    normalized_actions = []
    for a in diagnosis.get("fix_actions", []):
        normalized_actions.append(a.get("action", "") if isinstance(a, dict) else str(a))
    diagnosis["fix_actions"] = [a for a in normalized_actions if a]
    return diagnosis


def fix_container_mount(container_name: str) -> Dict[str, Any]:
    try:
        client = get_docker_client()
        container = client.containers.get(container_name)
        image_name = get_container_image_name(container)
        ports_config = (container.attrs or {}).get("HostConfig", {}).get("PortBindings") or {}
        env_vars = (container.attrs or {}).get("Config", {}).get("Env") or []
        restart_policy = ((container.attrs or {}).get("HostConfig") or {}).get("RestartPolicy", {}).get("Name", "no")

        username = os.environ.get("USERNAME", os.environ.get("USER", "user"))
        data_dir = Path(f"C:/Users/{username}/{container_name}-data")
        data_dir.mkdir(parents=True, exist_ok=True)

        container.stop(timeout=10)
        container.remove()

        ports = {}
        for cport, host_bindings in ports_config.items():
            if host_bindings:
                ports[cport] = host_bindings[0]["HostPort"]

        new_container = client.containers.run(
            image_name,
            name=container_name,
            detach=True,
            restart_policy={"Name": restart_policy},
            ports=ports,
            environment=env_vars,
            volumes={str(data_dir): {"bind": "/data", "mode": "rw"}},
        )
        invalidate_stats_cache()
        return {
            "success": True,
            "message": f"容器 {container_name} 已成功修复",
            "data_dir": str(data_dir),
            "container_id": new_container.id,
        }
    except Exception as e:
        return {"success": False, "message": f"修复失败: {str(e)}"}


def open_update_script() -> Dict[str, Any]:
    script_path = BASE_DIR / "🔄容器更新工具.bat"
    if not script_path.exists():
        return {"success": False, "message": "未找到 🔄容器更新工具.bat"}
    subprocess.Popen(["cmd", "/c", "start", "", str(script_path)], shell=True)
    return {"success": True, "message": "已在外部窗口打开更新工具"}
