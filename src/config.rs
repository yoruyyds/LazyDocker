use crate::models::{ContainerConfigEntry, NavItem};
use serde::Serialize;
use std::collections::HashMap;
use std::path::{Path, PathBuf};
use tokio::sync::RwLock;

pub const DEFAULT_CATEGORY: &str = "📦 其他应用";

pub const CATEGORY_RULES: &[(&str, &[&str])] = &[
    ("🎨 AI 绘画", &["comfy", "stable", "sd", "diffusion", "webui"]),
    ("🤖 大模型/聊天", &["gpt", "ollama", "deepseek", "llama", "chatgpt", "openai"]),
    ("🗄️ 数据库", &["mysql", "redis", "postgres", "mongodb", "mariadb", "elasticsearch"]),
    ("⬇️ 下载工具", &["qbittorrent", "transmission", "aria2", "download"]),
    ("🌐 Web 服务", &["nginx", "apache", "caddy", "traefik"]),
    ("📊 监控工具", &["grafana", "prometheus", "portainer", "netdata"]),
];

pub const DEFAULT_NAV_ITEMS: &[NavItem] = &[
    NavItem { id: "overview", label: "总览" },
    NavItem { id: "categories", label: "分类视图" },
    NavItem { id: "monitor", label: "实时监控" },
    NavItem { id: "ops", label: "运维工具" },
    NavItem { id: "settings", label: "配置管理" },
];

pub struct ConfigStore {
    pub base_dir: PathBuf,
    lock: RwLock<()>,
}

impl ConfigStore {
    pub fn new(base_dir: PathBuf) -> Self {
        Self {
            base_dir,
            lock: RwLock::new(()),
        }
    }

    fn container_config_path(&self) -> PathBuf {
        self.base_dir.join("container_config.json")
    }

    fn category_order_path(&self) -> PathBuf {
        self.base_dir.join("category_order.json")
    }

    fn nav_order_path(&self) -> PathBuf {
        self.base_dir.join("view_mode_order.json")
    }

    async fn read_json<T: serde::de::DeserializeOwned + Default>(&self, path: &Path) -> T {
        match tokio::fs::read_to_string(path).await {
            Ok(content) => serde_json::from_str(&content).unwrap_or_default(),
            Err(_) => T::default(),
        }
    }

    async fn write_json<T: Serialize>(&self, path: &Path, value: &T) -> Result<(), String> {
        let content = serde_json::to_string_pretty(value)
            .map_err(|e| format!("序列化配置失败: {e}"))?;
        tokio::fs::write(path, content)
            .await
            .map_err(|e| format!("写入配置失败 {}: {e}", path.display()))
    }

    pub async fn load_container_config(&self) -> HashMap<String, ContainerConfigEntry> {
        let _g = self.lock.read().await;
        self.read_json(&self.container_config_path()).await
    }

    pub async fn save_container_config(
        &self,
        config: &HashMap<String, ContainerConfigEntry>,
    ) -> Result<(), String> {
        let _g = self.lock.write().await;
        self.write_json(&self.container_config_path(), config).await
    }

    pub async fn load_category_order(&self) -> HashMap<String, i32> {
        let _g = self.lock.read().await;
        self.read_json(&self.category_order_path()).await
    }

    pub async fn save_category_order(&self, orders: &HashMap<String, i32>) -> Result<(), String> {
        let _g = self.lock.write().await;
        self.write_json(&self.category_order_path(), orders).await
    }

    pub async fn load_nav_order(&self) -> Vec<String> {
        let _g = self.lock.read().await;
        let saved: Vec<String> = self.read_json(&self.nav_order_path()).await;
        normalize_nav_order(&saved)
    }

    pub async fn save_nav_order(&self, order: &[String]) -> Result<Vec<String>, String> {
        let _g = self.lock.write().await;
        let normalized = normalize_nav_order(order);
        self.write_json(&self.nav_order_path(), &normalized).await?;
        Ok(normalized)
    }
}

pub fn normalize_nav_order(saved: &[String]) -> Vec<String> {
    let valid: Vec<&'static str> = DEFAULT_NAV_ITEMS.iter().map(|i| i.id).collect();
    let mut out: Vec<String> = Vec::new();
    for item in saved {
        let mapped = match item.as_str() {
            "导航页" => "overview",
            "容器列表" => "categories",
            "实时监控" => "monitor",
            "容器管理" => "settings",
            "分类排序" => "ops",
            other => other,
        };
        if valid.contains(&mapped) && !out.iter().any(|x| x == mapped) {
            out.push(mapped.to_string());
        }
    }
    for v in valid {
        if !out.iter().any(|x| x == v) {
            out.push(v.to_string());
        }
    }
    out
}

pub fn categorize_container(
    container_name: &str,
    container_id: &str,
    config: &HashMap<String, ContainerConfigEntry>,
) -> String {
    if let Some(entry) = config.get(container_id) {
        if let Some(cat) = &entry.category {
            let trimmed = cat.trim();
            if !trimmed.is_empty() {
                return trimmed.to_string();
            }
        }
    }
    let lower = container_name.to_lowercase();
    for (category, keywords) in CATEGORY_RULES {
        if keywords.iter().any(|kw| lower.contains(kw)) {
            return (*category).to_string();
        }
    }
    DEFAULT_CATEGORY.to_string()
}
