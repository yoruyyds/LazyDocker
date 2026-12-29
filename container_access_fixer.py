"""
容器访问问题智能诊断和修复工具
自动检测容器访问问题并提供修复方案
"""

import docker
import requests
import socket
import time
from typing import Dict, List, Optional, Tuple
import subprocess
import platform


class ContainerAccessDiagnostics:
    """容器访问诊断类"""
    
    def __init__(self, client: docker.DockerClient):
        self.client = client
        
    def diagnose_container_access(self, container, ports: List[int]) -> Dict:
        """
        全面诊断容器访问问题
        
        Args:
            container: Docker 容器对象
            ports: 要检查的端口列表
            
        Returns:
            dict: 诊断结果
        """
        container_name = container.name
        container_status = container.status
        
        diagnosis = {
            'container_name': container_name,
            'container_id': container.id[:12],
            'status': container_status,
            'issues': [],
            'warnings': [],
            'suggestions': [],
            'can_auto_fix': False,
            'fix_actions': [],
            'severity': 'normal'  # normal, warning, critical
        }
        
        # 1. 检查容器状态
        if container_status != 'running':
            diagnosis['issues'].append({
                'type': 'container_stopped',
                'message': f'容器未运行（状态: {container_status}）',
                'severity': 'critical'
            })
            diagnosis['suggestions'].append('启动容器')
            diagnosis['can_auto_fix'] = True
            diagnosis['fix_actions'].append('start_container')
            diagnosis['severity'] = 'critical'
            return diagnosis
        
        # 2. 检查端口映射
        if not ports:
            diagnosis['issues'].append({
                'type': 'no_ports',
                'message': '容器没有映射任何端口',
                'severity': 'critical'
            })
            diagnosis['suggestions'].append('添加端口映射')
            diagnosis['severity'] = 'critical'
            return diagnosis
        
        # 3. 检查每个端口的可访问性
        port_issues = []
        accessible_ports = []
        
        for port in ports:
            port_check = self._check_port_accessibility(port, container)
            
            if port_check['accessible']:
                accessible_ports.append(port)
            else:
                port_issues.append(port_check)
        
        # 如果所有端口都不可访问
        if not accessible_ports and port_issues:
            diagnosis['severity'] = 'critical'
            
            for issue in port_issues:
                diagnosis['issues'].append({
                    'type': 'port_not_accessible',
                    'message': f"端口 {issue['port']} 无法访问: {issue['reason']}",
                    'severity': 'critical',
                    'port': issue['port'],
                    'details': issue
                })
        
        # 如果部分端口不可访问
        elif port_issues:
            diagnosis['severity'] = 'warning'
            
            for issue in port_issues:
                diagnosis['warnings'].append({
                    'type': 'port_partially_accessible',
                    'message': f"端口 {issue['port']} 可能有问题: {issue['reason']}",
                    'severity': 'warning',
                    'port': issue['port']
                })
        
        # 4. 检查容器健康状态
        health_check = self._check_container_health(container)
        if health_check['has_issues']:
            diagnosis['issues'].extend(health_check['issues'])
            diagnosis['warnings'].extend(health_check['warnings'])
            if health_check['severity'] == 'critical':
                diagnosis['severity'] = 'critical'
        
        # 5. 检查容器日志中的错误
        log_check = self._check_container_logs(container)
        if log_check['has_errors']:
            diagnosis['warnings'].extend(log_check['errors'])
            diagnosis['suggestions'].extend(log_check['suggestions'])
        
        # 6. 检查网络配置
        network_check = self._check_network_config(container)
        if network_check['has_issues']:
            diagnosis['issues'].extend(network_check['issues'])
            diagnosis['suggestions'].extend(network_check['suggestions'])
        
        # 7. 生成修复建议
        self._generate_fix_suggestions(diagnosis, container, ports)
        
        return diagnosis
    
    def _check_port_accessibility(self, port: int, container) -> Dict:
        """检查端口是否可访问"""
        result = {
            'port': port,
            'accessible': False,
            'reason': '',
            'response_time': None
        }
        
        # 1. 检查端口是否在监听
        if not self._is_port_listening(port):
            result['reason'] = '端口未监听'
            return result
        
        # 2. 尝试 HTTP 连接
        http_check = self._try_http_connection(port)
        if http_check['success']:
            result['accessible'] = True
            result['response_time'] = http_check['response_time']
            result['status_code'] = http_check['status_code']
            return result
        
        # 3. 尝试 TCP 连接
        tcp_check = self._try_tcp_connection(port)
        if tcp_check['success']:
            result['accessible'] = True
            result['response_time'] = tcp_check['response_time']
            return result
        
        result['reason'] = http_check.get('error', 'TCP连接失败')
        return result
    
    def _is_port_listening(self, port: int) -> bool:
        """检查端口是否在监听"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            result = sock.connect_ex(('127.0.0.1', port))
            return result == 0
        except:
            return False
        finally:
            sock.close()
    
    def _try_http_connection(self, port: int, timeout: int = 3) -> Dict:
        """尝试 HTTP 连接"""
        result = {'success': False, 'error': '', 'response_time': None, 'status_code': None}
        
        for protocol in ['http', 'https']:
            url = f"{protocol}://localhost:{port}"
            try:
                start_time = time.time()
                response = requests.get(url, timeout=timeout, verify=False, allow_redirects=True)
                response_time = time.time() - start_time
                
                result['success'] = True
                result['response_time'] = response_time
                result['status_code'] = response.status_code
                return result
            except requests.exceptions.SSLError:
                continue
            except requests.exceptions.ConnectionError as e:
                result['error'] = f'连接被拒绝'
            except requests.exceptions.Timeout:
                result['error'] = f'连接超时'
            except Exception as e:
                result['error'] = str(e)
        
        return result
    
    def _try_tcp_connection(self, port: int, timeout: int = 3) -> Dict:
        """尝试 TCP 连接"""
        result = {'success': False, 'response_time': None}
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        
        try:
            start_time = time.time()
            sock.connect(('127.0.0.1', port))
            response_time = time.time() - start_time
            
            result['success'] = True
            result['response_time'] = response_time
        except:
            pass
        finally:
            sock.close()
        
        return result
    
    def _check_container_health(self, container) -> Dict:
        """检查容器健康状态"""
        result = {
            'has_issues': False,
            'issues': [],
            'warnings': [],
            'severity': 'normal'
        }
        
        try:
            # 检查容器是否在重启
            if container.status == 'restarting':
                result['has_issues'] = True
                result['severity'] = 'critical'
                result['issues'].append({
                    'type': 'container_restarting',
                    'message': '容器正在持续重启',
                    'severity': 'critical'
                })
            
            # 检查容器的重启次数
            restart_count = container.attrs.get('RestartCount', 0)
            if restart_count > 5:
                result['has_issues'] = True
                result['warnings'].append({
                    'type': 'high_restart_count',
                    'message': f'容器已重启 {restart_count} 次',
                    'severity': 'warning'
                })
            
            # 检查健康检查状态（如果有）
            health = container.attrs.get('State', {}).get('Health', {})
            if health:
                health_status = health.get('Status', 'none')
                if health_status == 'unhealthy':
                    result['has_issues'] = True
                    result['severity'] = 'critical'
                    result['issues'].append({
                        'type': 'unhealthy',
                        'message': '容器健康检查失败',
                        'severity': 'critical'
                    })
        
        except Exception as e:
            pass
        
        return result
    
    def _check_container_logs(self, container, lines: int = 50) -> Dict:
        """检查容器日志中的错误"""
        result = {
            'has_errors': False,
            'errors': [],
            'suggestions': []
        }
        
        try:
            logs = container.logs(tail=lines).decode('utf-8', errors='ignore').lower()
            
            # 常见错误模式
            error_patterns = {
                'port_in_use': ['address already in use', 'port is already allocated'],
                'connection_refused': ['connection refused', 'econnrefused'],
                'dns_error': ['eai_again', 'getaddrinfo', 'could not resolve'],
                'permission_denied': ['permission denied', 'eacces'],
                'out_of_memory': ['out of memory', 'oom'],
                'database_error': ['database connection failed', 'could not connect to database'],
            }
            
            for error_type, patterns in error_patterns.items():
                for pattern in patterns:
                    if pattern in logs:
                        result['has_errors'] = True
                        result['errors'].append({
                            'type': error_type,
                            'message': f'日志中发现错误: {pattern}',
                            'severity': 'warning'
                        })
                        
                        # 添加针对性建议
                        if error_type == 'port_in_use':
                            result['suggestions'].append('检查端口冲突，尝试更换端口')
                        elif error_type == 'connection_refused':
                            result['suggestions'].append('检查依赖服务是否运行')
                        elif error_type == 'dns_error':
                            result['suggestions'].append('检查网络配置和DNS设置')
                        elif error_type == 'database_error':
                            result['suggestions'].append('检查数据库容器是否运行')
                        
                        break
        
        except Exception as e:
            pass
        
        return result
    
    def _check_network_config(self, container) -> Dict:
        """检查网络配置"""
        result = {
            'has_issues': False,
            'issues': [],
            'suggestions': []
        }
        
        try:
            networks = container.attrs.get('NetworkSettings', {}).get('Networks', {})
            
            if not networks:
                result['has_issues'] = True
                result['issues'].append({
                    'type': 'no_network',
                    'message': '容器未连接到任何网络',
                    'severity': 'critical'
                })
                result['suggestions'].append('将容器连接到网络')
            
            # 检查 IP 地址
            for network_name, network_info in networks.items():
                ip_address = network_info.get('IPAddress')
                if not ip_address:
                    result['has_issues'] = True
                    result['issues'].append({
                        'type': 'no_ip',
                        'message': f'容器在网络 {network_name} 中没有IP地址',
                        'severity': 'warning'
                    })
        
        except Exception as e:
            pass
        
        return result
    
    def _generate_fix_suggestions(self, diagnosis: Dict, container, ports: List[int]):
        """生成修复建议"""
        
        # 如果容器未运行
        if diagnosis['status'] != 'running':
            diagnosis['can_auto_fix'] = True
            diagnosis['fix_actions'].append({
                'action': 'start_container',
                'description': '启动容器',
                'command': f'docker start {container.name}'
            })
            return
        
        # 如果有端口问题
        port_issues = [i for i in diagnosis['issues'] if i['type'] == 'port_not_accessible']
        if port_issues:
            diagnosis['suggestions'].append('尝试重启容器')
            diagnosis['fix_actions'].append({
                'action': 'restart_container',
                'description': '重启容器',
                'command': f'docker restart {container.name}'
            })
            
            diagnosis['suggestions'].append('检查防火墙设置')
            diagnosis['suggestions'].append('检查端口是否被其他程序占用')
        
        # 如果容器在重启
        if any(i.get('type') == 'container_restarting' for i in diagnosis['issues']):
            diagnosis['suggestions'].append('查看容器日志找出重启原因')
            diagnosis['fix_actions'].append({
                'action': 'view_logs',
                'description': '查看容器日志',
                'command': f'docker logs {container.name}'
            })
        
        # 如果有网络问题
        network_issues = [i for i in diagnosis['issues'] if 'network' in i['type']]
        if network_issues:
            diagnosis['suggestions'].append('检查容器网络配置')
            diagnosis['fix_actions'].append({
                'action': 'inspect_network',
                'description': '检查网络配置',
                'command': f'docker inspect {container.name}'
            })


def get_ai_suggestion(diagnosis: Dict) -> str:
    """
    基于诊断结果生成AI建议
    这里可以集成真实的AI API，目前使用规则引擎
    """
    suggestions = []
    
    # 根据问题类型生成建议
    if diagnosis['severity'] == 'critical':
        suggestions.append("🚨 **严重问题**：容器无法正常访问")
        
        if diagnosis['status'] != 'running':
            suggestions.append("💡 **建议**：容器未运行，请先启动容器")
            suggestions.append("📝 **操作**：点击下方的「启动容器」按钮")
        
        elif any(i.get('type') == 'container_restarting' for i in diagnosis['issues']):
            suggestions.append("💡 **建议**：容器正在持续重启，可能存在配置错误")
            suggestions.append("📝 **操作**：")
            suggestions.append("   1. 查看容器日志找出错误原因")
            suggestions.append("   2. 检查环境变量配置")
            suggestions.append("   3. 检查依赖服务是否运行")
        
        elif any('port' in i.get('type', '') for i in diagnosis['issues']):
            suggestions.append("💡 **建议**：端口无法访问，可能的原因：")
            suggestions.append("   • 容器内服务未启动完成（等待1-2分钟）")
            suggestions.append("   • 端口被防火墙阻止")
            suggestions.append("   • 容器内服务配置错误")
            suggestions.append("📝 **操作**：尝试重启容器或检查防火墙设置")
    
    elif diagnosis['severity'] == 'warning':
        suggestions.append("⚠️ **警告**：容器可能存在一些问题")
        suggestions.append("💡 **建议**：检查容器日志和配置")
    
    else:
        suggestions.append("✅ **正常**：容器访问正常")
    
    # 添加具体的修复建议
    if diagnosis.get('suggestions'):
        suggestions.append("\n🔧 **修复建议**：")
        for suggestion in diagnosis['suggestions'][:3]:  # 最多显示3条
            suggestions.append(f"   • {suggestion}")
    
    return "\n".join(suggestions)


# 可以在这里添加真实的AI API集成
def get_ai_suggestion_from_api(diagnosis: Dict, api_key: Optional[str] = None) -> str:
    """
    从AI API获取建议（预留接口）
    可以集成 OpenAI、Claude、或本地模型
    """
    # TODO: 集成真实的AI API
    # 例如：
    # - OpenAI GPT-4
    # - Anthropic Claude
    # - 本地 Ollama 模型
    
    return get_ai_suggestion(diagnosis)
