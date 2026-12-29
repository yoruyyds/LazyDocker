use crate::config::{categorize_container, ConfigStore, CATEGORY_RULES, DEFAULT_CATEGORY};
use crate::models::*;
use serde_json::Value;
use std::collections::{BTreeSet, HashMap};
use std::path::Path;
use std::process::Stdio;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::TcpStream;
use tokio::process::Command;
use tokio::sync::RwLock;

const PREFERRED_WEB_PORTS: &[u16] = &[80, 8080, 8188, 3000, 5000, 7860, 443, 8000, 8888, 9000];
const DATABASE_PORTS: &[u16] = &[3306, 5432, 6379, 27017, 1433, 5984, 9042, 7000, 7001];
const STATS_TTL_SECS: f64 = 8.0;

#[cfg(windows)]
const CREATE_NO_WINDOW: u32 = 0x0800_0000;

struct StatsCache {
    data: HashMap<String, ContainerStats>,
    ts: f64,
}

pub struct DockerService {
    pub config: ConfigStore,
    stats_cache: RwLock<StatsCache>,
    stopped_ports_cache: RwLock<HashMap<String, Vec<u16>>>,
}

impl DockerService {
    pub fn new(config: ConfigStore) -> Self {
        Self {
            config,
            stats_cache: RwLock::new(StatsCache {
                data: HashMap::new(),
                ts: 0.0,
            }),
            stopped_ports_cache: RwLock::new(HashMap::new()),
        }
    }

    pub async fn warm_stopped_ports_cache(&self) {
        if let Ok(raw_list) = self.inspect_all_raw().await {
            let mut map = HashMap::new();
            for raw in &raw_list {
                let id = raw.get("Id").and_then(|x| x.as_str()).unwrap_or("");
                if !id.is_empty() {
                    let ports = extract_all_ports(raw);
                    if !ports.is_empty() {
                        map.insert(id.to_string(), ports);
                    }
                }
            }
            let mut cache = self.stopped_ports_cache.write().await;
            *cache = map;
        }
    }

    pub fn now_secs() -> f64 {
        SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map(|d| d.as_secs_f64())
            .unwrap_or(0.0)
    }

    async fn run_docker(&self, args: &[&str]) -> Result<String, String> {
        let mut cmd = Command::new("docker");
        cmd.args(args).stdout(Stdio::piped()).stderr(Stdio::piped());
        #[cfg(windows)]
        cmd.creation_flags(CREATE_NO_WINDOW);

        let output = cmd
            .output()
            .await
            .map_err(|e| format!("无法执行 docker 命令: {e}"))?;

        if !output.status.success() {
            let stderr = String::from_utf8_lossy(&output.stderr).trim().to_string();
            let stdout = String::from_utf8_lossy(&output.stdout).trim().to_string();
            let msg = if !stderr.is_empty() { stderr } else { stdout };
            return Err(if msg.is_empty() {
                format!("docker {:?} 执行失败", args)
            } else {
                msg
            });
        }

        Ok(String::from_utf8_lossy(&output.stdout).into_owned())
    }

    async fn run_docker_owned(&self, args: Vec<String>) -> Result<String, String> {
        let refs: Vec<&str> = args.iter().map(|s| s.as_str()).collect();
        self.run_docker(&refs).await
    }

    pub async fn health(&self) -> Value {
        match self
            .run_docker(&["version", "--format", "{{.Server.Version}}"])
            .await
        {
            Ok(ver) => serde_json::json!({
                "ok": true,
                "docker_connected": true,
                "docker_version": ver.trim(),
                "backend": "rust-axum",
            }),
            Err(e) => serde_json::json!({
                "ok": false,
                "docker_connected": false,
                "error": e,
                "backend": "rust-axum",
            }),
        }
    }

    async fn inspect_all_raw(&self) -> Result<Vec<Value>, String> {
        let ids_out = self
            .run_docker(&["ps", "-a", "--no-trunc", "--format", "{{.ID}}"])
            .await?;
        let ids: Vec<String> = ids_out
            .lines()
            .map(|l| l.trim().to_string())
            .filter(|l| !l.is_empty())
            .collect();
        if ids.is_empty() {
            return Ok(Vec::new());
        }
        let mut args = vec!["inspect".to_string()];
        args.extend(ids);
        let raw = self.run_docker_owned(args).await?;
        serde_json::from_str(&raw).map_err(|e| format!("解析 docker inspect JSON 失败: {e}"))
    }

    async fn inspect_one_raw(&self, id: &str) -> Result<Value, String> {
        let raw = self.run_docker(&["inspect", id]).await?;
        let arr: Vec<Value> =
            serde_json::from_str(&raw).map_err(|e| format!("解析容器详情失败: {e}"))?;
        arr.into_iter().next().ok_or_else(|| "容器不存在".to_string())
    }

    pub async fn invalidate_stats_cache(&self) {
        let mut cache = self.stats_cache.write().await;
        cache.ts = 0.0;
    }

    pub async fn get_cached_stats(
        &self,
        force: bool,
    ) -> Result<(HashMap<String, ContainerStats>, f64), String> {
        let now = Self::now_secs();
        if !force {
            let cache = self.stats_cache.read().await;
            if (now - cache.ts) < STATS_TTL_SECS && !cache.data.is_empty() {
                return Ok((cache.data.clone(), cache.ts));
            }
        }

        let out = self
            .run_docker(&[
                "stats",
                "--no-stream",
                "--no-trunc",
                "--format",
                "{{json .}}",
            ])
            .await?;

        let mut map = HashMap::new();
        for line in out.lines() {
            let trimmed = line.trim();
            if trimmed.is_empty() {
                continue;
            }
            if let Ok(v) = serde_json::from_str::<Value>(trimmed) {
                let id = v.get("ID").and_then(|x| x.as_str()).unwrap_or("");
                if id.is_empty() {
                    continue;
                }
                let cpu_str = v.get("CPUPerc").and_then(|x| x.as_str()).unwrap_or("0%");
                let mem_perc_str = v.get("MemPerc").and_then(|x| x.as_str()).unwrap_or("0%");
                let mem_usage_str = v.get("MemUsage").and_then(|x| x.as_str()).unwrap_or("");

                let cpu_percent = parse_percent(cpu_str);
                let mem_percent = parse_percent(mem_perc_str);
                let (mem_usage_mb, mem_limit_mb) = parse_mem_pair(mem_usage_str);

                map.insert(
                    id.to_string(),
                    ContainerStats {
                        cpu_percent: round2(cpu_percent),
                        mem_usage_mb: round1(mem_usage_mb),
                        mem_limit_mb: round1(mem_limit_mb),
                        mem_percent: round2(mem_percent),
                    },
                );
            }
        }

        let ts = Self::now_secs();
        let mut cache = self.stats_cache.write().await;
        cache.data = map.clone();
        cache.ts = ts;
        Ok((map, ts))
    }

    fn serialize_container(
        raw: &Value,
        config: &HashMap<String, ContainerConfigEntry>,
        cat_order: &HashMap<String, i32>,
        stats_map: &HashMap<String, ContainerStats>,
    ) -> ContainerItem {
        let id = raw
            .get("Id")
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .to_string();
        let short_id: String = id.chars().take(12).collect();
        let raw_name = raw.get("Name").and_then(|x| x.as_str()).unwrap_or("");
        let name = raw_name.trim_start_matches('/').to_string();

        let entry = config.get(&id);
        let display_name = entry
            .and_then(|e| e.display_name.clone())
            .filter(|s| !s.trim().is_empty())
            .unwrap_or_else(|| name.clone());
        let category = categorize_container(&name, &id, config);
        let category_order = *cat_order.get(&category).unwrap_or(&999);
        let pinned = entry.and_then(|e| e.pinned).unwrap_or(false);
        let sort_order = entry.and_then(|e| e.sort_order).unwrap_or(999);

        let image = raw
            .pointer("/Config/Image")
            .and_then(|x| x.as_str())
            .filter(|s| !s.is_empty())
            .map(|s| s.to_string())
            .unwrap_or_else(|| {
                let raw_img = raw.get("Image").and_then(|x| x.as_str()).unwrap_or("unknown");
                if raw_img.starts_with("sha256:") {
                    raw_img.chars().take(19).collect()
                } else {
                    raw_img.to_string()
                }
            });

        let state = raw.get("State");
        let status = state
            .and_then(|s| s.get("Status"))
            .and_then(|x| x.as_str())
            .unwrap_or("unknown")
            .to_string();
        let started_at = state
            .and_then(|s| s.get("StartedAt"))
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .to_string();
        let finished_at = state
            .and_then(|s| s.get("FinishedAt"))
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .to_string();
        let health = state
            .and_then(|s| s.pointer("/Health/Status"))
            .and_then(|x| x.as_str())
            .map(|s| s.to_string());
        let created_at = raw
            .get("Created")
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .to_string();
        let restart_policy = raw
            .pointer("/HostConfig/RestartPolicy/Name")
            .and_then(|x| x.as_str())
            .filter(|s| !s.is_empty())
            .unwrap_or("no")
            .to_string();

        let all_ports = extract_all_ports(raw);
        let web_ports = filter_web_ports(&all_ports);
        let only_db_ports =
            !all_ports.is_empty() && all_ports.iter().all(|p| DATABASE_PORTS.contains(p));

        let stats = if status == "running" {
            stats_map.get(&id).cloned()
        } else {
            None
        };

        ContainerItem {
            id,
            short_id,
            name,
            display_name,
            image,
            status: status.clone(),
            state_detail: status,
            started_at,
            finished_at,
            created_at,
            restart_policy,
            health,
            category,
            category_order,
            pinned,
            sort_order,
            all_ports,
            web_ports,
            only_db_ports,
            stats,
            has_custom_config: entry.is_some(),
        }
    }

    pub async fn list_containers(
        &self,
        include_stats: bool,
        force_stats: bool,
    ) -> Result<ContainersPayload, String> {
        let ps_out = self
            .run_docker(&["ps", "-a", "--no-trunc", "--format", "{{json .}}"])
            .await?;
        let config = self.config.load_container_config().await;
        let cat_order = self.config.load_category_order().await;
        let cached_ports = self.stopped_ports_cache.read().await.clone();

        let (stats_map, stats_ts) = if include_stats {
            self.get_cached_stats(force_stats).await.unwrap_or_default()
        } else {
            let cache = self.stats_cache.read().await;
            (cache.data.clone(), cache.ts)
        };

        let mut items: Vec<ContainerItem> = Vec::new();
        for line in ps_out.lines() {
            let trimmed = line.trim();
            if trimmed.is_empty() {
                continue;
            }
            let Ok(v) = serde_json::from_str::<Value>(trimmed) else {
                continue;
            };
            let id = v.get("ID").and_then(|x| x.as_str()).unwrap_or("").to_string();
            if id.is_empty() {
                continue;
            }
            let short_id: String = id.chars().take(12).collect();
            let raw_names = v.get("Names").and_then(|x| x.as_str()).unwrap_or("");
            let name = raw_names
                .split(',')
                .next()
                .unwrap_or(raw_names)
                .trim_start_matches('/')
                .to_string();
            let entry = config.get(&id);
            let display_name = entry
                .and_then(|e| e.display_name.clone())
                .filter(|s| !s.trim().is_empty())
                .unwrap_or_else(|| name.clone());
            let category = categorize_container(&name, &id, &config);
            let category_order = *cat_order.get(&category).unwrap_or(&999);
            let pinned = entry.and_then(|e| e.pinned).unwrap_or(false);
            let sort_order = entry.and_then(|e| e.sort_order).unwrap_or(999);
            let image = v
                .get("Image")
                .and_then(|x| x.as_str())
                .unwrap_or("unknown")
                .to_string();
            let status = v
                .get("State")
                .and_then(|x| x.as_str())
                .unwrap_or("unknown")
                .to_lowercase();
            let state_detail = v
                .get("Status")
                .and_then(|x| x.as_str())
                .unwrap_or(&status)
                .to_string();
            let created_at = v
                .get("CreatedAt")
                .and_then(|x| x.as_str())
                .unwrap_or("")
                .to_string();

            let ports_str = v.get("Ports").and_then(|x| x.as_str()).unwrap_or("");
            let mut all_ports = parse_ps_ports(ports_str);
            if all_ports.is_empty() {
                if let Some(prev) = cached_ports.get(&id) {
                    all_ports = prev.clone();
                }
            }
            let web_ports = filter_web_ports(&all_ports);
            let only_db_ports =
                !all_ports.is_empty() && all_ports.iter().all(|p| DATABASE_PORTS.contains(p));
            let stats = if status == "running" {
                stats_map.get(&id).cloned()
            } else {
                None
            };

            items.push(ContainerItem {
                id,
                short_id,
                name,
                display_name,
                image,
                status,
                state_detail,
                started_at: String::new(),
                finished_at: String::new(),
                created_at,
                restart_policy: "—".to_string(),
                health: None,
                category,
                category_order,
                pinned,
                sort_order,
                all_ports,
                web_ports,
                only_db_ports,
                stats,
                has_custom_config: entry.is_some(),
            });
        }

        items.sort_by(|a, b| {
            b.pinned
                .cmp(&a.pinned)
                .then_with(|| a.sort_order.cmp(&b.sort_order))
                .then_with(|| a.display_name.to_lowercase().cmp(&b.display_name.to_lowercase()))
                .then_with(|| a.name.to_lowercase().cmp(&b.name.to_lowercase()))
        });

        let mut cat_map: HashMap<String, (usize, usize, i32)> = HashMap::new();
        for item in &items {
            let entry = cat_map
                .entry(item.category.clone())
                .or_insert((0, 0, *cat_order.get(&item.category).unwrap_or(&999)));
            entry.0 += 1;
            if item.status == "running" {
                entry.1 += 1;
            }
        }

        let mut categories: Vec<CategorySummary> = cat_map
            .into_iter()
            .map(|(name, (total, running, order))| CategorySummary {
                name,
                total,
                running,
                order,
            })
            .collect();
        categories.sort_by(|a, b| a.order.cmp(&b.order).then_with(|| a.name.cmp(&b.name)));

        let mut known_set: BTreeSet<String> = BTreeSet::new();
        for (name, _) in CATEGORY_RULES {
            known_set.insert((*name).to_string());
        }
        known_set.insert(DEFAULT_CATEGORY.to_string());
        for c in &categories {
            known_set.insert(c.name.clone());
        }
        let mut all_known_categories: Vec<String> = known_set.into_iter().collect();
        all_known_categories.sort_by(|a, b| {
            let oa = *cat_order.get(a).unwrap_or(&999);
            let ob = *cat_order.get(b).unwrap_or(&999);
            oa.cmp(&ob).then_with(|| a.cmp(b))
        });

        let total = items.len();
        let running = items.iter().filter(|i| i.status == "running").count();
        let restarting = items.iter().filter(|i| i.status == "restarting").count();
        let stopped = total.saturating_sub(running + restarting);

        let valid_stats: Vec<&ContainerStats> = items.iter().filter_map(|i| i.stats.as_ref()).collect();
        let total_cpu = round2(valid_stats.iter().map(|s| s.cpu_percent).sum());
        let total_mem_mb = round1(valid_stats.iter().map(|s| s.mem_usage_mb).sum());
        let stats_count = valid_stats.len();
        let categories_count = categories.len();

        Ok(ContainersPayload {
            containers: items,
            categories,
            all_known_categories,
            summary: DashboardSummary {
                total,
                running,
                restarting,
                stopped,
                categories_count,
                stats_count,
                total_cpu,
                total_mem_mb,
                stats_updated_at: stats_ts,
            },
            fetched_at: Self::now_secs(),
        })
    }

    pub async fn get_container_detail(&self, id: &str) -> Result<ContainerDetail, String> {
        let raw = self.inspect_one_raw(id).await?;
        let config = self.config.load_container_config().await;
        let cat_order = self.config.load_category_order().await;
        let stats_map = {
            let cache = self.stats_cache.read().await;
            cache.data.clone()
        };
        let base = Self::serialize_container(&raw, &config, &cat_order, &stats_map);

        let mounts = raw
            .get("Mounts")
            .and_then(|v| v.as_array())
            .map(|arr| {
                arr.iter()
                    .map(|m| {
                        let source = m
                            .get("Source")
                            .and_then(|x| x.as_str())
                            .filter(|s| !s.is_empty())
                            .or_else(|| m.get("Name").and_then(|x| x.as_str()))
                            .unwrap_or("")
                            .to_string();
                        MountInfo {
                            mount_type: m.get("Type").and_then(|x| x.as_str()).unwrap_or("").to_string(),
                            source,
                            destination: m
                                .get("Destination")
                                .and_then(|x| x.as_str())
                                .unwrap_or("")
                                .to_string(),
                            rw: m.get("RW").and_then(|x| x.as_bool()).unwrap_or(true),
                        }
                    })
                    .collect()
            })
            .unwrap_or_default();

        let networks = raw
            .pointer("/NetworkSettings/Networks")
            .and_then(|v| v.as_object())
            .map(|m| m.keys().cloned().collect())
            .unwrap_or_default();

        let env_count = raw
            .pointer("/Config/Env")
            .and_then(|v| v.as_array())
            .map(|a| a.len())
            .unwrap_or(0);

        let cmd = match raw.pointer("/Config/Cmd") {
            Some(Value::Array(arr)) => arr
                .iter()
                .filter_map(|v| v.as_str())
                .collect::<Vec<_>>()
                .join(" "),
            Some(Value::String(s)) => s.clone(),
            _ => String::new(),
        };

        let working_dir = raw
            .pointer("/Config/WorkingDir")
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .to_string();

        let port_mappings = extract_port_mappings(&raw);

        Ok(ContainerDetail {
            base,
            port_mappings,
            mounts,
            networks,
            env_count,
            cmd,
            working_dir,
        })
    }

    pub async fn get_logs(&self, id: &str, tail: u32) -> Result<Value, String> {
        let mut cmd = Command::new("docker");
        let tail_str = tail.to_string();
        cmd.args(["logs", "--tail", &tail_str, id])
            .stdout(Stdio::piped())
            .stderr(Stdio::piped());
        #[cfg(windows)]
        cmd.creation_flags(CREATE_NO_WINDOW);

        let output = cmd
            .output()
            .await
            .map_err(|e| format!("读取日志失败: {e}"))?;

        if !output.status.success() && output.stdout.is_empty() && output.stderr.is_empty() {
            return Err("无法读取容器日志".to_string());
        }

        // docker logs 会把 stderr 与 stdout 分开返回，合并展示更完整
        let mut logs = String::from_utf8_lossy(&output.stdout).into_owned();
        let err_part = String::from_utf8_lossy(&output.stderr);
        if !err_part.trim().is_empty() {
            if !logs.is_empty() && !logs.ends_with('\n') {
                logs.push('\n');
            }
            logs.push_str(&err_part);
        }

        Ok(serde_json::json!({
            "id": id,
            "name": id,
            "tail": tail,
            "logs": logs,
        }))
    }

    pub async fn container_action(&self, id: &str, action: &str) -> Result<Value, String> {
        let args: Vec<&str> = match action {
            "start" => vec!["start", id],
            "stop" => vec!["stop", "-t", "10", id],
            "restart" => vec!["restart", "-t", "10", id],
            _ => return Err("不支持的操作".to_string()),
        };
        self.run_docker(&args).await?;
        self.invalidate_stats_cache().await;
        let status = if action == "stop" { "exited" } else { "running" };
        Ok(serde_json::json!({
            "ok": true,
            "id": id,
            "status": status,
        }))
    }

    pub async fn batch_start_stopped(&self) -> Result<BatchStartResult, String> {
        let raw_list = self.inspect_all_raw().await?;
        let mut stopped = Vec::new();
        for r in raw_list {
            let status = r.pointer("/State/Status").and_then(|x| x.as_str()).unwrap_or("");
            if status == "exited" {
                let id = r.get("Id").and_then(|x| x.as_str()).unwrap_or("").to_string();
                let name = r
                    .get("Name")
                    .and_then(|x| x.as_str())
                    .unwrap_or("")
                    .trim_start_matches('/')
                    .to_string();
                if !id.is_empty() {
                    stopped.push((id, name));
                }
            }
        }

        let total = stopped.len();
        let mut succeeded = Vec::new();
        let mut failed = Vec::new();
        for (id, name) in stopped {
            match self.run_docker(&["start", &id]).await {
                Ok(_) => succeeded.push(name),
                Err(e) => failed.push(BatchFailedItem { name, error: e }),
            }
        }
        self.invalidate_stats_cache().await;

        Ok(BatchStartResult {
            ok: true,
            total,
            succeeded,
            failed,
        })
    }

    pub async fn diagnose_single(&self, id: &str) -> Result<AccessDiagnosis, String> {
        let raw = self.inspect_one_raw(id).await?;
        let name = raw
            .get("Name")
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .trim_start_matches('/')
            .to_string();
        let status = raw
            .pointer("/State/Status")
            .and_then(|x| x.as_str())
            .unwrap_or("unknown")
            .to_string();
        let short_id: String = raw
            .get("Id")
            .and_then(|x| x.as_str())
            .unwrap_or(id)
            .chars()
            .take(12)
            .collect();

        let web_ports = filter_web_ports(&extract_all_ports(&raw));
        let mut issues = Vec::new();
        let mut warnings = Vec::new();
        let mut suggestions = Vec::new();
        let mut fix_actions = Vec::new();

        if status != "running" {
            issues.push(IssueMessage {
                r#type: Some("container_stopped".to_string()),
                message: format!("容器当前未运行（状态: {status}）"),
                severity: Some("critical".to_string()),
            });
            suggestions.push("启动容器".to_string());
            fix_actions.push("start_container".to_string());
            fix_actions.push("view_logs".to_string());
            return Ok(AccessDiagnosis {
                container_name: name,
                container_id: short_id,
                status,
                severity: "critical".to_string(),
                issues,
                warnings,
                suggestions,
                fix_actions,
                ai_suggestion: "检测到容器未处于运行状态，建议先点击「启动容器」，若无法保持运行请查看日志排查启动错误。".to_string(),
                ports: web_ports,
            });
        }

        if web_ports.is_empty() {
            return Ok(AccessDiagnosis {
                container_name: name,
                container_id: short_id,
                status,
                severity: "warning".to_string(),
                issues: vec![IssueMessage {
                    r#type: Some("no_ports".to_string()),
                    message: "该容器没有映射可从浏览器访问的 Web 端口".to_string(),
                    severity: Some("warning".to_string()),
                }],
                warnings,
                suggestions: vec!["检查容器是否仅作为内部服务或数据库运行".to_string()],
                fix_actions: vec!["view_logs".to_string()],
                ai_suggestion: "该容器未映射对外 Web 端口（可能是内部服务、数据库或后台任务），如需浏览器访问请补充宿主机端口映射。".to_string(),
                ports: Vec::new(),
            });
        }

        let mut accessible = 0usize;
        for &port in &web_ports {
            match probe_local_port(port).await {
                Ok(ms) => {
                    accessible += 1;
                    if ms > 1500 {
                        warnings.push(IssueMessage {
                            r#type: Some("slow_response".to_string()),
                            message: format!("端口 {port} 响应较慢（{ms} ms）"),
                            severity: Some("warning".to_string()),
                        });
                    }
                }
                Err(reason) => {
                    issues.push(IssueMessage {
                        r#type: Some("port_unreachable".to_string()),
                        message: format!("端口 {port} 暂时无法访问：{reason}"),
                        severity: Some("critical".to_string()),
                    });
                }
            }
        }

        let severity = if accessible == 0 {
            fix_actions.push("restart_container".to_string());
            fix_actions.push("view_logs".to_string());
            "critical".to_string()
        } else if !issues.is_empty() || !warnings.is_empty() {
            fix_actions.push("restart_container".to_string());
            fix_actions.push("view_logs".to_string());
            "warning".to_string()
        } else {
            "normal".to_string()
        };

        let ai_suggestion = match severity.as_str() {
            "normal" => format!(
                "容器 {} 运行正常，全部 {} 个 Web 端口均已通过本机连通性探测。",
                name,
                web_ports.len()
            ),
            "warning" => "部分端口存在异常或响应较慢，建议检查容器日志确认对应服务是否仍在初始化。".to_string(),
            _ => "所有对外 Web 端口当前均无法连接，建议查看日志确认服务监听地址是否为 0.0.0.0，或尝试重启容器。".to_string(),
        };

        Ok(AccessDiagnosis {
            container_name: name,
            container_id: short_id,
            status,
            severity,
            issues,
            warnings,
            suggestions,
            fix_actions,
            ai_suggestion,
            ports: web_ports,
        })
    }

    pub async fn diagnose_all(&self) -> Result<GlobalDiagnosis, String> {
        let raw_list = self.inspect_all_raw().await?;
        let mut restarting = Vec::new();
        let mut no_ports = Vec::new();
        let mut port_usage: HashMap<String, Vec<String>> = HashMap::new();

        for raw in &raw_list {
            let id = raw.get("Id").and_then(|x| x.as_str()).unwrap_or("").to_string();
            let name = raw
                .get("Name")
                .and_then(|x| x.as_str())
                .unwrap_or("")
                .trim_start_matches('/')
                .to_string();
            let status = raw.pointer("/State/Status").and_then(|x| x.as_str()).unwrap_or("");

            let host_ports = extract_all_ports(raw);
            for p in &host_ports {
                port_usage.entry(p.to_string()).or_default().push(name.clone());
            }

            if status == "restarting" {
                let logs = self
                    .get_logs(&id, 50)
                    .await
                    .ok()
                    .and_then(|v| v.get("logs").and_then(|s| s.as_str()).map(|s| s.to_string()))
                    .unwrap_or_else(|| "无法获取日志".to_string());
                let lower = logs.to_lowercase();
                let (diagnosis, solution) = if lower.contains("eai_again") || lower.contains("getaddrinfo") {
                    (
                        "数据库连接失败 - 无法解析主机名".to_string(),
                        vec![
                            "检查数据库容器是否运行".to_string(),
                            "确认容器在同一网络".to_string(),
                            format!("重启容器: docker restart {name}"),
                        ],
                    )
                } else if lower.contains("econnrefused") {
                    (
                        "连接被拒绝 - 目标服务未启动".to_string(),
                        vec![
                            "检查依赖服务是否运行".to_string(),
                            "验证环境变量配置".to_string(),
                        ],
                    )
                } else if lower.contains("port") && (lower.contains("already") || lower.contains("in use")) {
                    (
                        "端口已被占用".to_string(),
                        vec!["停止占用端口的容器".to_string(), "修改端口映射".to_string()],
                    )
                } else {
                    ("未知重启原因".to_string(), vec!["查看完整日志定位异常".to_string()])
                };

                restarting.push(RestartingIssue {
                    name,
                    id,
                    logs,
                    diagnosis,
                    solution,
                });
            } else if status == "running" && host_ports.is_empty() {
                let exposed_ports: Vec<String> = raw
                    .pointer("/Config/ExposedPorts")
                    .and_then(|v| v.as_object())
                    .map(|m| m.keys().cloned().collect())
                    .unwrap_or_default();
                if !exposed_ports.is_empty() {
                    no_ports.push(NoPortIssue {
                        name,
                        id,
                        exposed_ports,
                    });
                }
            }
        }

        let mut port_conflicts: Vec<PortConflictIssue> = port_usage
            .into_iter()
            .filter(|(_, cs)| cs.len() > 1)
            .map(|(port, containers)| PortConflictIssue { port, containers })
            .collect();
        port_conflicts.sort_by(|a, b| a.port.cmp(&b.port));

        Ok(GlobalDiagnosis {
            restarting,
            no_ports,
            port_conflicts,
            network_issues: Vec::new(),
        })
    }

    pub async fn check_data_mounts(&self) -> Result<MountAuditResult, String> {
        let start = Instant::now();
        let raw_list = self.inspect_all_raw().await?;
        let stateless_keywords = ["excalidraw", "it-tools", "nginx", "caddy", "traefik", "proxy"];

        let mut problems = Vec::new();
        let mut warnings = Vec::new();
        let mut safe = Vec::new();
        let mut stateless = Vec::new();

        for raw in &raw_list {
            let id = raw.get("Id").and_then(|x| x.as_str()).unwrap_or("").to_string();
            let name = raw
                .get("Name")
                .and_then(|x| x.as_str())
                .unwrap_or("")
                .trim_start_matches('/')
                .to_string();

            let binds: Vec<String> = raw
                .pointer("/HostConfig/Binds")
                .and_then(|v| v.as_array())
                .map(|arr| {
                    arr.iter()
                        .filter_map(|x| x.as_str().map(|s| s.to_string()))
                        .collect()
                })
                .unwrap_or_default();
            let mounts_len = raw
                .get("Mounts")
                .and_then(|v| v.as_array())
                .map(|a| a.len())
                .unwrap_or(0);

            if binds.is_empty() && mounts_len == 0 {
                if stateless_keywords.iter().any(|kw| name.to_lowercase().contains(kw)) {
                    stateless.push(MountAuditItem {
                        name,
                        id,
                        issue: None,
                        path: None,
                        message: "无状态容器，通常不需要数据持久化".to_string(),
                        can_auto_fix: None,
                    });
                } else {
                    warnings.push(MountAuditItem {
                        name,
                        id,
                        issue: Some("no_mount".to_string()),
                        path: None,
                        message: "没有数据挂载，如果需要保存数据请添加数据卷".to_string(),
                        can_auto_fix: Some(true),
                    });
                }
                continue;
            }

            let mut has_problem = false;
            for bind in &binds {
                let parts: Vec<&str> = bind.split(':').collect();
                if parts.len() < 2 {
                    continue;
                }
                let src = parts[0];
                if src.contains("docker.sock") {
                    continue;
                }
                if src.starts_with("~/") || src.starts_with("~\\") {
                    problems.push(MountAuditItem {
                        name: name.clone(),
                        id: id.clone(),
                        issue: Some("dangerous_path".to_string()),
                        path: Some(src.to_string()),
                        message: format!("使用了不安全的路径: {src}"),
                        can_auto_fix: Some(true),
                    });
                    has_problem = true;
                    break;
                }
                if src.starts_with('/')
                    || src.starts_with('\\')
                    || src.starts_with("C:")
                    || src.starts_with("D:")
                    || src.starts_with("E:")
                    || src.starts_with("F:")
                {
                    if !Path::new(src).exists() {
                        problems.push(MountAuditItem {
                            name: name.clone(),
                            id: id.clone(),
                            issue: Some("path_not_exist".to_string()),
                            path: Some(src.to_string()),
                            message: format!("挂载路径不存在: {src}"),
                            can_auto_fix: Some(true),
                        });
                        has_problem = true;
                        break;
                    }
                }
            }

            if !has_problem {
                safe.push(MountAuditItem {
                    name,
                    id,
                    issue: None,
                    path: None,
                    message: "数据挂载配置正常".to_string(),
                    can_auto_fix: None,
                });
            }
        }

        Ok(MountAuditResult {
            problems,
            warnings,
            safe,
            stateless,
            total: raw_list.len(),
            elapsed_time: round2(start.elapsed().as_secs_f64()),
        })
    }

    pub async fn check_updates(&self, pull_latest: bool) -> Result<UpdateCheckResult, String> {
        let start = Instant::now();
        let targets: &[(&str, &str)] = &[
            ("n8n-new", "n8nio/n8n:latest"),
            ("portainer", "portainer/portainer-ce:latest"),
            ("uptime-kuma", "louislam/uptime-kuma:1"),
            ("nocodb", "nocodb/nocodb:latest"),
            ("it-tools", "corentinth/it-tools:latest"),
            ("memos", "neosmemo/memos:stable"),
            ("streamcap", "ihmily/streamcap:latest"),
            ("trendradar", "wantcat/trendradar:latest"),
            ("deepwiki", "ghcr.io/asyncfuncai/deepwiki-open:latest"),
            ("excalidraw", "excalidraw/excalidraw:latest"),
        ];

        let mut containers = Vec::new();
        let mut pull_errors = Vec::new();

        for (cname, image_name) in targets {
            let Ok(raw) = self.inspect_one_raw(cname).await else {
                continue;
            };
            let id = raw.get("Id").and_then(|x| x.as_str()).unwrap_or("").to_string();
            let status = raw
                .pointer("/State/Status")
                .and_then(|x| x.as_str())
                .unwrap_or("unknown")
                .to_string();
            let current_tag = raw
                .pointer("/Config/Image")
                .and_then(|x| x.as_str())
                .unwrap_or("unknown")
                .to_string();
            let current_id = raw
                .get("Image")
                .and_then(|x| x.as_str())
                .unwrap_or("")
                .trim_start_matches("sha256:")
                .chars()
                .take(12)
                .collect::<String>();

            if pull_latest {
                if let Err(e) = self.run_docker(&["pull", image_name]).await {
                    pull_errors.push(format!("{cname}: {e}"));
                }
            }

            let is_latest = self
                .run_docker(&["image", "inspect", image_name, "--format", "{{.Id}}"])
                .await
                .ok()
                .map(|latest| {
                    let latest_short: String = latest
                        .trim()
                        .trim_start_matches("sha256:")
                        .chars()
                        .take(12)
                        .collect();
                    current_id == latest_short
                });

            containers.push(UpdateCheckItem {
                name: (*cname).to_string(),
                id,
                image: (*image_name).to_string(),
                status,
                current_tag,
                current_id,
                is_latest,
            });
        }

        Ok(UpdateCheckResult {
            checked_count: containers.len(),
            containers,
            pull_errors,
            check_type: if pull_latest { "full" } else { "quick" }.to_string(),
            elapsed_time: round2(start.elapsed().as_secs_f64()),
        })
    }

    pub async fn fix_container_mount(&self, container_name: &str) -> Value {
        let raw = match self.inspect_one_raw(container_name).await {
            Ok(v) => v,
            Err(e) => {
                return serde_json::json!({ "success": false, "message": format!("修复失败: {e}") });
            }
        };

        let image = raw
            .pointer("/Config/Image")
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .to_string();
        let restart_policy = raw
            .pointer("/HostConfig/RestartPolicy/Name")
            .and_then(|x| x.as_str())
            .filter(|s| !s.is_empty())
            .unwrap_or("no")
            .to_string();

        let username = std::env::var("USERNAME")
            .or_else(|_| std::env::var("USER"))
            .unwrap_or_else(|_| "user".to_string());
        let data_dir = format!("C:/Users/{username}/{container_name}-data");
        if let Err(e) = tokio::fs::create_dir_all(&data_dir).await {
            return serde_json::json!({ "success": false, "message": format!("创建数据目录失败: {e}") });
        }

        let mut args = vec![
            "run".to_string(),
            "-d".to_string(),
            "--name".to_string(),
            container_name.to_string(),
            "--restart".to_string(),
            restart_policy,
            "-v".to_string(),
            format!("{data_dir}:/data:rw"),
        ];

        if let Some(pb) = raw.pointer("/HostConfig/PortBindings").and_then(|v| v.as_object()) {
            for (cport, bindings) in pb {
                if let Some(arr) = bindings.as_array() {
                    if let Some(hp) = arr.first().and_then(|b| b.get("HostPort")).and_then(|x| x.as_str()) {
                        let cp = cport.split('/').next().unwrap_or(cport);
                        args.push("-p".to_string());
                        args.push(format!("{hp}:{cp}"));
                    }
                }
            }
        }

        if let Some(envs) = raw.pointer("/Config/Env").and_then(|v| v.as_array()) {
            for e in envs {
                if let Some(s) = e.as_str() {
                    args.push("-e".to_string());
                    args.push(s.to_string());
                }
            }
        }

        args.push(image);

        let _ = self.run_docker(&["stop", "-t", "10", container_name]).await;
        if let Err(e) = self.run_docker(&["rm", container_name]).await {
            return serde_json::json!({ "success": false, "message": format!("删除旧容器失败: {e}") });
        }

        match self.run_docker_owned(args).await {
            Ok(new_id) => {
                self.invalidate_stats_cache().await;
                serde_json::json!({
                    "success": true,
                    "message": format!("容器 {container_name} 已成功修复"),
                    "data_dir": data_dir,
                    "container_id": new_id.trim(),
                })
            }
            Err(e) => serde_json::json!({ "success": false, "message": format!("重建容器失败: {e}") }),
        }
    }

    pub fn open_update_script(&self) -> Value {
        let script = self.config.base_dir.join("🔄容器更新工具.bat");
        if !script.exists() {
            return serde_json::json!({
                "success": false,
                "message": "未找到 🔄容器更新工具.bat"
            });
        }
        let res = std::process::Command::new("cmd")
            .args(["/c", "start", "", &script.to_string_lossy()])
            .spawn();
        match res {
            Ok(_) => serde_json::json!({
                "success": true,
                "message": "已在外部窗口打开更新工具"
            }),
            Err(e) => serde_json::json!({
                "success": false,
                "message": format!("启动更新工具失败: {e}")
            }),
        }
    }
}

// ============ 解析工具函数 ============

fn parse_ps_ports(ports_str: &str) -> Vec<u16> {
    // 格式示例: "0.0.0.0:5055->5055/tcp, [::]:8502->8502/tcp, 3000/tcp"
    let mut set = BTreeSet::new();
    for segment in ports_str.split(',') {
        let seg = segment.trim();
        if let Some((host_part, _)) = seg.split_once("->") {
            if let Some((_, port_part)) = host_part.rsplit_once(':') {
                let first = port_part.split('-').next().unwrap_or(port_part);
                if let Ok(port) = first.trim().parse::<u16>() {
                    set.insert(port);
                }
            }
        }
    }
    set.into_iter().collect()
}

fn extract_all_ports(raw: &Value) -> Vec<u16> {
    let mut set = BTreeSet::new();
    let sources = [
        raw.pointer("/NetworkSettings/Ports"),
        raw.pointer("/HostConfig/PortBindings"),
    ];
    for src in sources.into_iter().flatten() {
        if let Some(obj) = src.as_object() {
            for bindings in obj.values() {
                if let Some(arr) = bindings.as_array() {
                    for b in arr {
                        if let Some(hp) = b.get("HostPort").and_then(|x| x.as_str()) {
                            let part = hp.split('-').next().unwrap_or(hp);
                            if let Ok(port) = part.trim().parse::<u16>() {
                                set.insert(port);
                            }
                        }
                    }
                }
            }
        }
    }
    set.into_iter().collect()
}

fn filter_web_ports(ports: &[u16]) -> Vec<u16> {
    let web: Vec<u16> = ports
        .iter()
        .copied()
        .filter(|p| !DATABASE_PORTS.contains(p))
        .collect();
    let mut out = Vec::new();
    for &p in PREFERRED_WEB_PORTS {
        if web.contains(&p) {
            out.push(p);
        }
    }
    for p in web {
        if !out.contains(&p) {
            out.push(p);
        }
    }
    out
}

fn extract_port_mappings(raw: &Value) -> Vec<PortMapping> {
    let mut out = Vec::new();
    let src = raw
        .pointer("/NetworkSettings/Ports")
        .filter(|v| v.as_object().map(|m| !m.is_empty()).unwrap_or(false))
        .or_else(|| raw.pointer("/HostConfig/PortBindings"));

    if let Some(Value::Object(obj)) = src {
        for (cport, bindings) in obj {
            match bindings.as_array() {
                Some(arr) if !arr.is_empty() => {
                    for b in arr {
                        let hp = b.get("HostPort").and_then(|x| x.as_str()).unwrap_or("");
                        if !hp.is_empty() {
                            out.push(PortMapping {
                                host_ip: b
                                    .get("HostIp")
                                    .and_then(|x| x.as_str())
                                    .filter(|s| !s.is_empty())
                                    .unwrap_or("0.0.0.0")
                                    .to_string(),
                                host_port: hp.to_string(),
                                container_port: cport.clone(),
                            });
                        }
                    }
                }
                _ => out.push(PortMapping {
                    host_ip: String::new(),
                    host_port: String::new(),
                    container_port: cport.clone(),
                }),
            }
        }
    }
    out
}

fn parse_percent(s: &str) -> f64 {
    s.trim()
        .trim_end_matches('%')
        .parse::<f64>()
        .unwrap_or(0.0)
        .max(0.0)
}

fn parse_size_to_mb(s: &str) -> f64 {
    let trimmed = s.trim();
    let split_idx = trimmed
        .find(|c: char| !(c.is_ascii_digit() || c == '.'))
        .unwrap_or(trimmed.len());
    let num = trimmed[..split_idx].trim().parse::<f64>().unwrap_or(0.0);
    let unit = trimmed[split_idx..].trim().to_lowercase();
    match unit.as_str() {
        "b" => num / (1024.0 * 1024.0),
        "kib" => num / 1024.0,
        "kb" => num / 1000.0,
        "mib" => num,
        "mb" => num * 1_000_000.0 / (1024.0 * 1024.0),
        "gib" => num * 1024.0,
        "gb" => num * 1_000_000_000.0 / (1024.0 * 1024.0),
        "tib" => num * 1024.0 * 1024.0,
        _ => num,
    }
}

fn parse_mem_pair(s: &str) -> (f64, f64) {
    let mut parts = s.split('/');
    let used = parts.next().map(parse_size_to_mb).unwrap_or(0.0);
    let limit = parts.next().map(parse_size_to_mb).unwrap_or(0.0);
    (used, limit)
}

fn round1(v: f64) -> f64 {
    (v * 10.0).round() / 10.0
}

fn round2(v: f64) -> f64 {
    (v * 100.0).round() / 100.0
}

async fn probe_local_port(port: u16) -> Result<u128, String> {
    let start = Instant::now();
    let addr = format!("127.0.0.1:{port}");
    let stream_res = tokio::time::timeout(Duration::from_millis(1200), TcpStream::connect(&addr)).await;
    let mut stream = match stream_res {
        Ok(Ok(s)) => s,
        Ok(Err(_)) => return Err("端口未监听或连接被拒绝".to_string()),
        Err(_) => return Err("连接超时".to_string()),
    };

    let req = format!("GET / HTTP/1.1\r\nHost: localhost:{port}\r\nConnection: close\r\n\r\n");
    if stream.write_all(req.as_bytes()).await.is_ok() {
        let mut buf = [0u8; 64];
        let _ = tokio::time::timeout(Duration::from_millis(800), stream.read(&mut buf)).await;
    }
    Ok(start.elapsed().as_millis())
}
