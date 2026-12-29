#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod config;
mod docker;
mod models;

use axum::{
    extract::{Path as AxumPath, Query, State},
    http::{header, StatusCode, Uri},
    response::{IntoResponse, Response},
    routing::{get, patch, post, put},
    Json, Router,
};
use config::{ConfigStore, DEFAULT_NAV_ITEMS};
use docker::DockerService;
use models::*;
use rust_embed::Embed;
use serde::Deserialize;
use serde_json::json;
use std::net::{SocketAddr, TcpStream as StdTcpStream};
use std::path::PathBuf;
use std::sync::Arc;
use std::time::Duration;
use tower_http::cors::CorsLayer;

#[derive(Embed)]
#[folder = "web/"]
struct WebAssets;

#[derive(Embed)]
#[folder = "assets/"]
#[include = "*.png"]
#[include = "*.ico"]
struct BrandAssets;

#[derive(Clone)]
struct AppState {
    docker: Arc<DockerService>,
}

fn resolve_base_dir() -> PathBuf {
    // 严格以 .exe 所在目录为准，避免因快捷方式或启动工作目录不同导致配置丢失
    if let Ok(exe) = std::env::current_exe() {
        if let Some(exe_dir) = exe.parent() {
            // 仅在开发/仓库内直接运行 target/release 或 target/debug 产物时，回溯到包含 Cargo.toml 的项目根目录
            let is_target_profile = exe_dir
                .file_name()
                .and_then(|n| n.to_str())
                .map(|n| n.eq_ignore_ascii_case("release") || n.eq_ignore_ascii_case("debug"))
                .unwrap_or(false)
                && exe_dir
                    .parent()
                    .and_then(|p| p.file_name())
                    .and_then(|n| n.to_str())
                    .map(|n| n.eq_ignore_ascii_case("target"))
                    .unwrap_or(false);

            if is_target_profile {
                if let Some(repo_root) = exe_dir.parent().and_then(|p| p.parent()) {
                    if repo_root.join("Cargo.toml").exists() {
                        return repo_root.to_path_buf();
                    }
                }
            }
            return exe_dir.to_path_buf();
        }
    }
    PathBuf::from(".")
}

fn is_port_already_running(port: u16) -> bool {
    let addr = SocketAddr::from(([127, 0, 0, 1], port));
    StdTcpStream::connect_timeout(&addr, Duration::from_millis(250)).is_ok()
}

fn open_in_browser(url: &str) {
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x0800_0000;
        let _ = std::process::Command::new("cmd")
            .args(["/c", "start", "", url])
            .creation_flags(CREATE_NO_WINDOW)
            .spawn();
    }
    #[cfg(not(windows))]
    {
        let _ = std::process::Command::new("xdg-open").arg(url).spawn();
    }
}

fn has_flag(flag: &str) -> bool {
    std::env::args().any(|a| a == flag)
}

fn api_err(status: StatusCode, msg: impl Into<String>) -> Response {
    (status, Json(json!({ "detail": msg.into() }))).into_response()
}

// ============ 静态资源托管（rust-embed 内嵌单文件） ============

async fn serve_index() -> Response {
    match WebAssets::get("index.html") {
        Some(content) => (
            StatusCode::OK,
            [
                (header::CONTENT_TYPE, "text/html; charset=utf-8".to_string()),
                (header::CACHE_CONTROL, "no-store".to_string()),
            ],
            content.data.into_owned(),
        )
            .into_response(),
        None => (StatusCode::NOT_FOUND, "index.html not embedded").into_response(),
    }
}

async fn serve_static(uri: Uri) -> Response {
    let path = uri.path().trim_start_matches("/static/");
    match WebAssets::get(path) {
        Some(content) => {
            let mime = mime_guess::from_path(path).first_or_octet_stream();
            (
                StatusCode::OK,
                [
                    (header::CONTENT_TYPE, mime.as_ref().to_string()),
                    (header::CACHE_CONTROL, "public, max-age=3600".to_string()),
                ],
                content.data.into_owned(),
            )
                .into_response()
        }
        None => (StatusCode::NOT_FOUND, "static asset not found").into_response(),
    }
}

async fn serve_brand_asset(uri: Uri) -> Response {
    let path = uri.path().trim_start_matches("/assets/");
    match BrandAssets::get(path) {
        Some(content) => {
            let mime = mime_guess::from_path(path).first_or_octet_stream();
            (
                StatusCode::OK,
                [
                    (header::CONTENT_TYPE, mime.as_ref().to_string()),
                    (header::CACHE_CONTROL, "public, max-age=86400".to_string()),
                ],
                content.data.into_owned(),
            )
                .into_response()
        }
        None => (StatusCode::NOT_FOUND, "brand asset not found").into_response(),
    }
}

// ============ Query 参数 ============

#[derive(Deserialize)]
struct ListQuery {
    #[serde(default = "default_true")]
    include_stats: bool,
    #[serde(default)]
    force_stats: bool,
}

#[derive(Deserialize)]
struct ForceQuery {
    #[serde(default)]
    force: bool,
}

#[derive(Deserialize)]
struct LogsQuery {
    #[serde(default = "default_tail")]
    tail: u32,
}

#[derive(Deserialize)]
struct PullQuery {
    #[serde(default)]
    pull: bool,
}

fn default_true() -> bool {
    true
}

fn default_tail() -> u32 {
    200
}

// ============ API Handlers ============

async fn api_health(State(st): State<AppState>) -> impl IntoResponse {
    Json(st.docker.health().await)
}

async fn api_list_containers(
    State(st): State<AppState>,
    Query(q): Query<ListQuery>,
) -> Response {
    match st.docker.list_containers(q.include_stats, q.force_stats).await {
        Ok(payload) => Json(payload).into_response(),
        Err(e) => api_err(StatusCode::SERVICE_UNAVAILABLE, e),
    }
}

async fn api_stats(State(st): State<AppState>, Query(q): Query<ForceQuery>) -> Response {
    match st.docker.get_cached_stats(q.force).await {
        Ok((stats, updated_at)) => {
            let count = stats.len();
            let total_cpu = (stats.values().map(|s| s.cpu_percent).sum::<f64>() * 100.0).round() / 100.0;
            let total_mem_mb = (stats.values().map(|s| s.mem_usage_mb).sum::<f64>() * 10.0).round() / 10.0;
            Json(StatsResponse {
                stats,
                summary: StatsSummary {
                    count,
                    total_cpu,
                    total_mem_mb,
                },
                updated_at,
            })
            .into_response()
        }
        Err(e) => api_err(StatusCode::SERVICE_UNAVAILABLE, e),
    }
}

async fn api_container_detail(
    State(st): State<AppState>,
    AxumPath(id): AxumPath<String>,
) -> Response {
    match st.docker.get_container_detail(&id).await {
        Ok(detail) => Json(detail).into_response(),
        Err(e) => api_err(StatusCode::NOT_FOUND, e),
    }
}

async fn api_container_logs(
    State(st): State<AppState>,
    AxumPath(id): AxumPath<String>,
    Query(q): Query<LogsQuery>,
) -> Response {
    let tail = q.tail.clamp(10, 2000);
    match st.docker.get_logs(&id, tail).await {
        Ok(v) => Json(v).into_response(),
        Err(e) => api_err(StatusCode::INTERNAL_SERVER_ERROR, e),
    }
}

async fn api_start(State(st): State<AppState>, AxumPath(id): AxumPath<String>) -> Response {
    match st.docker.container_action(&id, "start").await {
        Ok(v) => Json(v).into_response(),
        Err(e) => api_err(StatusCode::INTERNAL_SERVER_ERROR, e),
    }
}

async fn api_stop(State(st): State<AppState>, AxumPath(id): AxumPath<String>) -> Response {
    match st.docker.container_action(&id, "stop").await {
        Ok(v) => Json(v).into_response(),
        Err(e) => api_err(StatusCode::INTERNAL_SERVER_ERROR, e),
    }
}

async fn api_restart(State(st): State<AppState>, AxumPath(id): AxumPath<String>) -> Response {
    match st.docker.container_action(&id, "restart").await {
        Ok(v) => Json(v).into_response(),
        Err(e) => api_err(StatusCode::INTERNAL_SERVER_ERROR, e),
    }
}

async fn api_batch_start(State(st): State<AppState>) -> Response {
    match st.docker.batch_start_stopped().await {
        Ok(res) => Json(res).into_response(),
        Err(e) => api_err(StatusCode::INTERNAL_SERVER_ERROR, e),
    }
}

async fn api_patch_config(
    State(st): State<AppState>,
    AxumPath(id): AxumPath<String>,
    Json(patch): Json<ContainerConfigPatch>,
) -> Response {
    let mut cfg = st.docker.config.load_container_config().await;
    let entry = cfg.entry(id.clone()).or_default();
    if let Some(name) = patch.display_name {
        entry.display_name = Some(name.trim().to_string());
    }
    if let Some(cat) = patch.category {
        entry.category = Some(cat.trim().to_string());
    }
    if let Some(pinned) = patch.pinned {
        entry.pinned = Some(pinned);
    }
    if let Some(order) = patch.sort_order {
        entry.sort_order = Some(order.clamp(0, 999));
    }
    let saved = entry.clone();
    match st.docker.config.save_container_config(&cfg).await {
        Ok(()) => Json(json!({ "ok": true, "id": id, "config": saved })).into_response(),
        Err(e) => api_err(StatusCode::INTERNAL_SERVER_ERROR, e),
    }
}

async fn api_delete_config(
    State(st): State<AppState>,
    AxumPath(id): AxumPath<String>,
) -> Response {
    let mut cfg = st.docker.config.load_container_config().await;
    if cfg.remove(&id).is_some() {
        if let Err(e) = st.docker.config.save_container_config(&cfg).await {
            return api_err(StatusCode::INTERNAL_SERVER_ERROR, e);
        }
    }
    Json(json!({ "ok": true, "id": id })).into_response()
}

async fn api_get_categories(State(st): State<AppState>) -> Response {
    match st.docker.list_containers(false, false).await {
        Ok(data) => {
            let order = st.docker.config.load_category_order().await;
            Json(json!({
                "categories": data.categories,
                "order": order,
                "known": data.all_known_categories,
            }))
            .into_response()
        }
        Err(e) => api_err(StatusCode::SERVICE_UNAVAILABLE, e),
    }
}

async fn api_put_category_order(
    State(st): State<AppState>,
    Json(payload): Json<CategoryOrderPayload>,
) -> Response {
    let cleaned = payload
        .orders
        .into_iter()
        .map(|(k, v)| (k, v.clamp(0, 999)))
        .collect();
    match st.docker.config.save_category_order(&cleaned).await {
        Ok(()) => Json(json!({ "ok": true, "order": cleaned })).into_response(),
        Err(e) => api_err(StatusCode::INTERNAL_SERVER_ERROR, e),
    }
}

async fn api_get_nav_order(State(st): State<AppState>) -> Response {
    let order = st.docker.config.load_nav_order().await;
    Json(json!({
        "order": order,
        "items": DEFAULT_NAV_ITEMS,
    }))
    .into_response()
}

async fn api_put_nav_order(
    State(st): State<AppState>,
    Json(payload): Json<NavOrderPayload>,
) -> Response {
    match st.docker.config.save_nav_order(&payload.order).await {
        Ok(saved) => Json(json!({ "ok": true, "order": saved })).into_response(),
        Err(e) => api_err(StatusCode::INTERNAL_SERVER_ERROR, e),
    }
}

async fn api_diagnose_container(
    State(st): State<AppState>,
    AxumPath(id): AxumPath<String>,
) -> Response {
    match st.docker.diagnose_single(&id).await {
        Ok(d) => Json(d).into_response(),
        Err(e) => api_err(StatusCode::INTERNAL_SERVER_ERROR, e),
    }
}

async fn api_ops_updates(State(st): State<AppState>, Query(q): Query<PullQuery>) -> Response {
    match st.docker.check_updates(q.pull).await {
        Ok(res) => Json(res).into_response(),
        Err(e) => api_err(StatusCode::INTERNAL_SERVER_ERROR, e),
    }
}

async fn api_ops_open_updater(State(st): State<AppState>) -> Response {
    Json(st.docker.open_update_script()).into_response()
}

async fn api_ops_diagnose(State(st): State<AppState>) -> Response {
    match st.docker.diagnose_all().await {
        Ok(res) => Json(res).into_response(),
        Err(e) => api_err(StatusCode::INTERNAL_SERVER_ERROR, e),
    }
}

async fn api_ops_mounts(State(st): State<AppState>) -> Response {
    match st.docker.check_data_mounts().await {
        Ok(res) => Json(res).into_response(),
        Err(e) => api_err(StatusCode::INTERNAL_SERVER_ERROR, e),
    }
}

async fn api_ops_fix_mount(
    State(st): State<AppState>,
    AxumPath(name): AxumPath<String>,
) -> Response {
    Json(st.docker.fix_container_mount(&name).await).into_response()
}

fn parse_port_from_args() -> u16 {
    let args: Vec<String> = std::env::args().collect();
    for i in 0..args.len() {
        if args[i] == "--port" {
            if let Some(val) = args.get(i + 1) {
                if let Ok(p) = val.parse::<u16>() {
                    return p;
                }
            }
        }
    }
    58888
}

#[tokio::main]
async fn main() {
    let port = parse_port_from_args();
    let no_browser = has_flag("--no-browser");
    let url = format!("http://localhost:{port}");

    // 单实例检测：若端口已在监听，直接打开浏览器并优雅退出，不重复启动报错
    if is_port_already_running(port) {
        if !no_browser {
            open_in_browser(&url);
        }
        return;
    }

    let base_dir = resolve_base_dir();
    let config = ConfigStore::new(base_dir.clone());
    let docker = Arc::new(DockerService::new(config));
    // 后台预热已停止容器的历史端口映射缓存
    let warm_docker = Arc::clone(&docker);
    tokio::spawn(async move {
        warm_docker.warm_stopped_ports_cache().await;
    });
    let state = AppState { docker };

    let app = Router::new()
        .route("/", get(serve_index))
        .route("/static/{*path}", get(serve_static))
        .route("/assets/{*path}", get(serve_brand_asset))
        .route("/api/health", get(api_health))
        .route("/api/containers", get(api_list_containers))
        .route("/api/stats", get(api_stats))
        .route("/api/containers/batch-start", post(api_batch_start))
        .route("/api/containers/{id}", get(api_container_detail))
        .route("/api/containers/{id}/logs", get(api_container_logs))
        .route("/api/containers/{id}/start", post(api_start))
        .route("/api/containers/{id}/stop", post(api_stop))
        .route("/api/containers/{id}/restart", post(api_restart))
        .route("/api/containers/{id}/config", patch(api_patch_config).delete(api_delete_config))
        .route("/api/containers/{id}/diagnose", post(api_diagnose_container))
        .route("/api/categories", get(api_get_categories))
        .route("/api/categories/order", put(api_put_category_order))
        .route("/api/nav/order", get(api_get_nav_order).put(api_put_nav_order))
        .route("/api/ops/updates", post(api_ops_updates))
        .route("/api/ops/open-updater", post(api_ops_open_updater))
        .route("/api/ops/diagnose", post(api_ops_diagnose))
        .route("/api/ops/mounts", post(api_ops_mounts))
        .route("/api/ops/mounts/{name}/fix", post(api_ops_fix_mount))
        .layer(CorsLayer::permissive())
        .with_state(state);

    let addr = SocketAddr::from(([127, 0, 0, 1], port));
    println!("===========================================");
    println!("  LazyDocker Control v3.0 (Rust + Axum)");
    println!("  Config Dir: {}", base_dir.display());
    println!("  Listening:  {url}");
    println!("===========================================");

    let listener = match tokio::net::TcpListener::bind(addr).await {
        Ok(l) => l,
        Err(_) => {
            if !no_browser {
                open_in_browser(&url);
            }
            return;
        }
    };

    if !no_browser {
        let open_url = url.clone();
        tokio::spawn(async move {
            tokio::time::sleep(Duration::from_millis(250)).await;
            open_in_browser(&open_url);
        });
    }

    axum::serve(listener, app).await.expect("HTTP 服务运行异常");
}
