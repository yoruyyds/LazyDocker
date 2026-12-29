use serde::{Deserialize, Serialize};
use std::collections::HashMap;

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct ContainerConfigEntry {
    #[serde(skip_serializing_if = "Option::is_none")]
    pub display_name: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub category: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub pinned: Option<bool>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub sort_order: Option<i32>,
    #[serde(flatten)]
    pub extra: HashMap<String, serde_json::Value>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct ContainerConfigPatch {
    pub display_name: Option<String>,
    pub category: Option<String>,
    pub pinned: Option<bool>,
    pub sort_order: Option<i32>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct CategoryOrderPayload {
    pub orders: HashMap<String, i32>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct NavOrderPayload {
    pub order: Vec<String>,
}

#[derive(Debug, Clone, Serialize)]
pub struct NavItem {
    pub id: &'static str,
    pub label: &'static str,
}

#[derive(Debug, Clone, Serialize)]
pub struct ContainerStats {
    pub cpu_percent: f64,
    pub mem_usage_mb: f64,
    pub mem_limit_mb: f64,
    pub mem_percent: f64,
}

#[derive(Debug, Clone, Serialize)]
pub struct ContainerItem {
    pub id: String,
    pub short_id: String,
    pub name: String,
    pub display_name: String,
    pub image: String,
    pub status: String,
    pub state_detail: String,
    pub started_at: String,
    pub finished_at: String,
    pub created_at: String,
    pub restart_policy: String,
    pub health: Option<String>,
    pub category: String,
    pub category_order: i32,
    pub pinned: bool,
    pub sort_order: i32,
    pub all_ports: Vec<u16>,
    pub web_ports: Vec<u16>,
    pub only_db_ports: bool,
    pub stats: Option<ContainerStats>,
    pub has_custom_config: bool,
}

#[derive(Debug, Clone, Serialize)]
pub struct PortMapping {
    pub host_ip: String,
    pub host_port: String,
    pub container_port: String,
}

#[derive(Debug, Clone, Serialize)]
pub struct MountInfo {
    #[serde(rename = "type")]
    pub mount_type: String,
    pub source: String,
    pub destination: String,
    pub rw: bool,
}

#[derive(Debug, Clone, Serialize)]
pub struct ContainerDetail {
    #[serde(flatten)]
    pub base: ContainerItem,
    pub port_mappings: Vec<PortMapping>,
    pub mounts: Vec<MountInfo>,
    pub networks: Vec<String>,
    pub env_count: usize,
    pub cmd: String,
    pub working_dir: String,
}

#[derive(Debug, Clone, Serialize)]
pub struct CategorySummary {
    pub name: String,
    pub total: usize,
    pub running: usize,
    pub order: i32,
}

#[derive(Debug, Clone, Serialize)]
pub struct DashboardSummary {
    pub total: usize,
    pub running: usize,
    pub restarting: usize,
    pub stopped: usize,
    pub categories_count: usize,
    pub stats_count: usize,
    pub total_cpu: f64,
    pub total_mem_mb: f64,
    pub stats_updated_at: f64,
}

#[derive(Debug, Clone, Serialize)]
pub struct ContainersPayload {
    pub containers: Vec<ContainerItem>,
    pub categories: Vec<CategorySummary>,
    pub all_known_categories: Vec<String>,
    pub summary: DashboardSummary,
    pub fetched_at: f64,
}

#[derive(Debug, Clone, Serialize)]
pub struct StatsSummary {
    pub count: usize,
    pub total_cpu: f64,
    pub total_mem_mb: f64,
}

#[derive(Debug, Clone, Serialize)]
pub struct StatsResponse {
    pub stats: HashMap<String, ContainerStats>,
    pub summary: StatsSummary,
    pub updated_at: f64,
}

#[derive(Debug, Clone, Serialize)]
pub struct IssueMessage {
    #[serde(skip_serializing_if = "Option::is_none")]
    pub r#type: Option<String>,
    pub message: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub severity: Option<String>,
}

#[derive(Debug, Clone, Serialize)]
pub struct AccessDiagnosis {
    pub container_name: String,
    pub container_id: String,
    pub status: String,
    pub severity: String,
    pub issues: Vec<IssueMessage>,
    pub warnings: Vec<IssueMessage>,
    pub suggestions: Vec<String>,
    pub fix_actions: Vec<String>,
    pub ai_suggestion: String,
    pub ports: Vec<u16>,
}

#[derive(Debug, Clone, Serialize)]
pub struct RestartingIssue {
    pub name: String,
    pub id: String,
    pub logs: String,
    pub diagnosis: String,
    pub solution: Vec<String>,
}

#[derive(Debug, Clone, Serialize)]
pub struct NoPortIssue {
    pub name: String,
    pub id: String,
    pub exposed_ports: Vec<String>,
}

#[derive(Debug, Clone, Serialize)]
pub struct PortConflictIssue {
    pub port: String,
    pub containers: Vec<String>,
}

#[derive(Debug, Clone, Serialize)]
pub struct GlobalDiagnosis {
    pub restarting: Vec<RestartingIssue>,
    pub no_ports: Vec<NoPortIssue>,
    pub port_conflicts: Vec<PortConflictIssue>,
    pub network_issues: Vec<String>,
}

#[derive(Debug, Clone, Serialize)]
pub struct MountAuditItem {
    pub name: String,
    pub id: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub issue: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub path: Option<String>,
    pub message: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub can_auto_fix: Option<bool>,
}

#[derive(Debug, Clone, Serialize)]
pub struct MountAuditResult {
    pub problems: Vec<MountAuditItem>,
    pub warnings: Vec<MountAuditItem>,
    pub safe: Vec<MountAuditItem>,
    pub stateless: Vec<MountAuditItem>,
    pub total: usize,
    pub elapsed_time: f64,
}

#[derive(Debug, Clone, Serialize)]
pub struct UpdateCheckItem {
    pub name: String,
    pub id: String,
    pub image: String,
    pub status: String,
    pub current_tag: String,
    pub current_id: String,
    pub is_latest: Option<bool>,
}

#[derive(Debug, Clone, Serialize)]
pub struct UpdateCheckResult {
    pub checked_count: usize,
    pub containers: Vec<UpdateCheckItem>,
    pub pull_errors: Vec<String>,
    pub check_type: String,
    pub elapsed_time: f64,
}

#[derive(Debug, Clone, Serialize)]
pub struct BatchFailedItem {
    pub name: String,
    pub error: String,
}

#[derive(Debug, Clone, Serialize)]
pub struct BatchStartResult {
    pub ok: bool,
    pub total: usize,
    pub succeeded: Vec<String>,
    pub failed: Vec<BatchFailedItem>,
}
