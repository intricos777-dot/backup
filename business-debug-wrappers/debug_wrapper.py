#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
debug_wrapper.py — Universal debugging and self-healing wrapper for business ventures.

Provides:
- Error detection and classification
- Automatic fix suggestions
- Log analysis
- Performance profiling
- Dependency conflict resolution
- Configuration validation
- Database health checks
- API endpoint testing

Usage:
    python3 debug_wrapper.py --all                          # Check everything
    python3 debug_wrapper.py --repo ~/Projects/games/x      # Check specific repo
    python3 debug_wrapper.py --logs                         # Analyze recent logs
    python3 debug_wrapper.py --fix                          # Fix detected issues
    python3 debug_wrapper.py --performance                  # Performance analysis
    python3 debug_wrapper.py --security                     # Security audit
    python3 debug_wrapper.py --dependencies                 # Dependency analysis
    python3 debug_wrapper.py --config                       # Config validation
    python3 debug_wrapper.py --api                          # API endpoint testing
"""

import argparse
import json
import logging
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

# ============================================================================
# CONFIGURATION
# ============================================================================

CONFIG_DIR = Path.home() / ".config" / "debug-wrapper"
CONFIG_FILE = CONFIG_DIR / "config.json"
LOG_DIR = Path.home() / ".local" / "share" / "debug-wrapper" / "logs"
REPORT_DIR = Path.home() / ".local" / "share" / "debug-wrapper" / "reports"

PROJECTS_ROOT = Path.home() / "Projects"

# Error patterns and fixes
ERROR_FIXES = {
    # Python errors
    "ModuleNotFoundError": {
        "fix": "pip install {module}",
        "severity": "high",
        "auto_fixable": True,
    },
    "ImportError": {
        "fix": "pip install {module}",
        "severity": "high",
        "auto_fixable": True,
    },
    "SyntaxError": {
        "fix": "Check syntax near line {line}",
        "severity": "critical",
        "auto_fixable": False,
    },
    "IndentationError": {
        "fix": "Fix indentation near line {line}",
        "severity": "critical",
        "auto_fixable": False,
    },
    "TypeError": {
        "fix": "Review type usage near line {line}",
        "severity": "medium",
        "auto_fixable": False,
    },
    "AttributeError": {
        "fix": "Check object attributes near line {line}",
        "severity": "medium",
        "auto_fixable": False,
    },
    # Node.js errors
    "ENOENT": {
        "fix": "File not found: {path}",
        "severity": "high",
        "auto_fixable": False,
    },
    "EACCES": {
        "fix": "Permission denied: {path}",
        "severity": "high",
        "auto_fixable": True,
    },
    # Git errors
    "merge conflict": {
        "fix": "Resolve merge conflicts manually",
        "severity": "high",
        "auto_fixable": False,
    },
    "failed to push": {
        "fix": "Pull latest changes first, then push",
        "severity": "medium",
        "auto_fixable": True,
    },
    # Build errors
    "No such file or directory": {
        "fix": "Check file paths in configuration",
        "severity": "high",
        "auto_fixable": False,
    },
    "permission denied": {
        "fix": "chmod +x {file} or run with sudo",
        "severity": "medium",
        "auto_fixable": True,
    },
    "port already in use": {
        "fix": "Kill process on port {port} or use different port",
        "severity": "medium",
        "auto_fixable": True,
    },
    "connection refused": {
        "fix": "Start the required service first",
        "severity": "high",
        "auto_fixable": False,
    },
    "database is locked": {
        "fix": "Close other database connections or restart the application",
        "severity": "medium",
        "auto_fixable": True,
    },
    "disk full": {
        "fix": "Free up disk space",
        "severity": "critical",
        "auto_fixable": False,
    },
    "out of memory": {
        "fix": "Reduce memory usage or add more RAM",
        "severity": "critical",
        "auto_fixable": False,
    },
}

# Performance thresholds
PERFORMANCE_THRESHOLDS = {
    "response_time_ms": 500,
    "memory_usage_mb": 512,
    "cpu_usage_percent": 80,
    "disk_usage_percent": 85,
    "db_query_time_ms": 100,
    "page_load_time_ms": 2000,
}

# Security checks
SECURITY_CHECKS = [
    "exposed_secrets",
    "outdated_dependencies",
    "insecure_configurations",
    "missing_authentication",
    "sql_injection_risk",
    "xss_vulnerabilities",
    "csrf_protection",
    "rate_limiting",
    "https_enforcement",
    "secure_headers",
]


class Colors:
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    RESET = "\033[0m"


def setup_logging():
    """Setup logging to file and console."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_DIR / f"debug_{datetime.now().strftime('%Y%m%d')}.log"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger(__name__)


def run_cmd(cmd, timeout=30):
    """Run a shell command safely."""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd="/tmp",
        )
        return result
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, -1, "", "TIMEOUT")
    except Exception as e:
        return subprocess.CompletedProcess(cmd, -1, "", str(e))


def load_config():
    """Load configuration."""
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE) as f:
            return json.load(f)
    return {
        "projects_root": str(PROJECTS_ROOT),
        "error_fixes": ERROR_FIXES,
        "performance_thresholds": PERFORMANCE_THRESHOLDS,
        "security_checks": SECURITY_CHECKS,
        "auto_fix": True,
        "max_fixes_per_run": 10,
    }


def save_config(config):
    """Save configuration."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)


# ============================================================================
# LOG ANALYZER
# ============================================================================

class LogAnalyzer:
    """Analyze application logs for errors and patterns."""

    def __init__(self):
        self.errors = []
        self.warnings = []
        self.patterns = {}

    def analyze_logs(self, log_dir: Path, max_lines: int = 1000) -> dict:
        """Analyze log files in a directory."""
        results = {
            "error_count": 0,
            "warning_count": 0,
            "recent_errors": [],
            "patterns": {},
        }

        if not log_dir.exists():
            return results

        # Find log files
        log_files = list(log_dir.glob("*.log")) + list(log_dir.glob("*.txt"))
        
        for log_file in log_files[:5]:  # Limit to 5 files
            try:
                with open(log_file, "r", errors="ignore") as f:
                    lines = f.readlines()
                
                # Analyze last N lines
                for line in lines[-max_lines:]:
                    line = line.strip()
                    if not line:
                        continue

                    # Check for error patterns
                    for pattern_name, fix_info in ERROR_FIXES.items():
                        if pattern_name.lower() in line.lower():
                            results["error_count"] += 1
                            results["recent_errors"].append({
                                "file": str(log_file),
                                "pattern": pattern_name,
                                "line": line[:200],
                                "fix": fix_info.get("fix", "No fix available"),
                                "severity": fix_info.get("severity", "medium"),
                                "auto_fixable": fix_info.get("auto_fixable", False),
                            })

                    # Check for warnings
                    if any(w in line.lower() for w in ["warning", "warn", "deprecated", "obsolete"]):
                        results["warning_count"] += 1

            except Exception as e:
                logging.warning(f"Failed to analyze {log_file}: {e}")

        return results


# ============================================================================
# PERFORMANCE PROFILER
# ============================================================================

class PerformanceProfiler:
    """Profile system and application performance."""

    def __init__(self):
        self.metrics = {}

    def profile_system(self) -> dict:
        """Profile system-wide performance."""
        metrics = {}

        # CPU usage
        result = run_cmd("top -bn1 | grep 'Cpu(s)' | awk '{print $2}' | cut -d'%' -f1")
        if result.returncode == 0:
            try:
                metrics["cpu_usage"] = float(result.stdout.strip())
            except ValueError:
                metrics["cpu_usage"] = -1

        # Memory usage
        result = run_cmd("free -m | awk 'NR==2{printf \"%.1f\", $3*100/$2 }'")
        if result.returncode == 0:
            try:
                metrics["memory_usage_percent"] = float(result.stdout.strip())
            except ValueError:
                metrics["memory_usage_percent"] = -1

        # Disk usage
        result = run_cmd("df -h / | awk 'NR==2{print $5}' | cut -d'%' -f1")
        if result.returncode == 0:
            try:
                metrics["disk_usage_percent"] = int(result.stdout.strip())
            except ValueError:
                metrics["disk_usage_percent"] = -1

        # Load average
        result = run_cmd("cat /proc/loadavg | awk '{print $1}'")
        if result.returncode == 0:
            try:
                metrics["load_average"] = float(result.stdout.strip())
            except ValueError:
                metrics["load_average"] = -1

        # Network connections
        result = run_cmd("ss -tuln | wc -l")
        if result.returncode == 0:
            try:
                metrics["open_ports"] = int(result.stdout.strip())
            except ValueError:
                metrics["open_ports"] = -1

        # Process count
        result = run_cmd("ps aux | wc -l")
        if result.returncode == 0:
            try:
                metrics["process_count"] = int(result.stdout.strip())
            except ValueError:
                metrics["process_count"] = -1

        self.metrics = metrics
        return metrics

    def profile_repo(self, repo_path: Path) -> dict:
        """Profile a specific repository."""
        metrics = {}

        # Repository size
        result = run_cmd(f"du -sh {repo_path} 2>/dev/null | cut -f1")
        if result.returncode == 0:
            metrics["size"] = result.stdout.strip()

        # File count
        result = run_cmd(f"find {repo_path} -type f | wc -l")
        if result.returncode == 0:
            try:
                metrics["file_count"] = int(result.stdout.strip())
            except ValueError:
                metrics["file_count"] = -1

        # Code lines (approximate)
        result = run_cmd(f"find {repo_path} -name '*.py' -o -name '*.js' -o -name '*.ts' -o -name '*.cpp' -o -name '*.c' -o -name '*.h' | xargs wc -l 2>/dev/null | tail -1")
        if result.returncode == 0:
            try:
                metrics["code_lines"] = int(result.stdout.strip().split()[0])
            except (ValueError, IndexError):
                metrics["code_lines"] = -1

        # Last commit
        result = run_cmd(f"cd {repo_path} && git log -1 --format='%ci' 2>/dev/null")
        if result.returncode == 0:
            metrics["last_commit"] = result.stdout.strip()

        # Contributors
        result = run_cmd(f"cd {repo_path} && git shortlog -sn --all 2>/dev/null | wc -l")
        if result.returncode == 0:
            try:
                metrics["contributors"] = int(result.stdout.strip())
            except ValueError:
                metrics["contributors"] = -1

        return metrics

    def check_thresholds(self) -> list:
        """Check if metrics exceed thresholds."""
        issues = []

        if self.metrics.get("cpu_usage", 0) > PERFORMANCE_THRESHOLDS["cpu_usage_percent"]:
            issues.append({
                "type": "high_cpu",
                "severity": "high",
                "message": f"CPU usage: {self.metrics['cpu_usage']}% (threshold: {PERFORMANCE_THRESHOLDS['cpu_usage_percent']}%)",
                "auto_fixable": False,
            })

        if self.metrics.get("memory_usage_percent", 0) > 90:
            issues.append({
                "type": "high_memory",
                "severity": "critical",
                "message": f"Memory usage: {self.metrics['memory_usage_percent']}%",
                "auto_fixable": False,
            })

        if self.metrics.get("disk_usage_percent", 0) > PERFORMANCE_THRESHOLDS["disk_usage_percent"]:
            issues.append({
                "type": "high_disk",
                "severity": "high",
                "message": f"Disk usage: {self.metrics['disk_usage_percent']}% (threshold: {PERFORMANCE_THRESHOLDS['disk_usage_percent']}%)",
                "auto_fixable": False,
            })

        return issues


# ============================================================================
# SECURITY AUDITOR
# ============================================================================

class SecurityAuditor:
    """Audit security of repositories and configurations."""

    def __init__(self):
        self.findings = []

    def audit_repo(self, repo_path: Path) -> list:
        """Audit a repository for security issues."""
        findings = []

        # Check for exposed secrets
        findings.extend(self._check_secrets(repo_path))

        # Check for insecure configurations
        findings.extend(self._check_config(repo_path))

        # Check for outdated dependencies
        findings.extend(self._check_dependencies(repo_path))

        # Check for missing security headers
        findings.extend(self._check_security_headers(repo_path))

        return findings

    def _check_secrets(self, repo_path: Path) -> list:
        """Check for exposed secrets."""
        findings = []

        # Secret patterns
        patterns = [
            (r'(?i)(api[_-]?key|apikey)\s*[=:]\s*["\'][a-z0-9]{20,}["\']', "API key exposed"),
            (r'(?i)(password|passwd|pwd)\s*[=:]\s*["\'][^"\']{8,}["\']', "Password exposed"),
            (r'(?i)(secret[_-]?key|secretkey)\s*[=:]\s*["\'][a-z0-9]{20,}["\']', "Secret key exposed"),
            (r'(?i)(token|access[_-]?token)\s*[=:]\s*["\'][a-z0-9]{20,}["\']', "Token exposed"),
            (r'(?i)aws[_-]?secret[_-]?access[_-]?key\s*[=:]\s*["\'][a-z0-9/+=]{40}["\']', "AWS secret exposed"),
            (r'(?i)-----BEGIN (RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----', "Private key exposed"),
        ]

        for pattern, description in patterns:
            result = run_cmd(f"cd {repo_path} && git grep -l -E '{pattern}' 2>/dev/null | head -5")
            if result.returncode == 0 and result.stdout.strip():
                for file in result.stdout.strip().split("\n")[:5]:
                    if file and not any(safe in file for safe in [".example", ".template", "README", ".md", "test", "spec"]):
                        findings.append({
                            "type": "exposed_secret",
                            "severity": "critical",
                            "message": f"{description} in {file}",
                            "file": file,
                            "auto_fixable": False,
                        })

        # Check .env files
        result = run_cmd(f"cd {repo_path} && git ls-files | grep -E '\\.env$' | grep -v example | head -5")
        if result.returncode == 0 and result.stdout.strip():
            findings.append({
                "type": "env_committed",
                "severity": "critical",
                "message": ".env file committed to repository",
                "files": result.stdout.strip().split("\n"),
                "auto_fixable": False,
            })

        return findings

    def _check_config(self, repo_path: Path) -> list:
        """Check for insecure configurations."""
        findings = []

        # Check for debug mode in production
        result = run_cmd(f"cd {repo_path} && git grep -l -i 'debug.*=.*true' 2>/dev/null | head -5")
        if result.returncode == 0 and result.stdout.strip():
            findings.append({
                "type": "debug_mode",
                "severity": "medium",
                "message": "Debug mode enabled in configuration",
                "auto_fixable": False,
            })

        # Check for insecure CORS
        result = run_cmd(f"cd {repo_path} && git grep -l -i 'cors.*\\*' 2>/dev/null | head -5")
        if result.returncode == 0 and result.stdout.strip():
            findings.append({
                "type": "insecure_cors",
                "severity": "medium",
                "message": "Insecure CORS configuration (wildcard origin)",
                "auto_fixable": False,
            })

        # Check for missing HTTPS
        result = run_cmd(f"cd {repo_path} && git grep -l 'http://' 2>/dev/null | grep -v 'localhost' | grep -v '127.0.0.1' | head -5")
        if result.returncode == 0 and result.stdout.strip():
            findings.append({
                "type": "missing_https",
                "severity": "low",
                "message": "HTTP URLs found (should use HTTPS)",
                "auto_fixable": False,
            })

        return findings

    def _check_dependencies(self, repo_path: Path) -> list:
        """Check for outdated/vulnerable dependencies."""
        findings = []

        # Check Python dependencies
        if (repo_path / "requirements.txt").exists():
            result = run_cmd("pip audit --format=json 2>/dev/null || echo '[]'")
            if result.returncode == 0:
                try:
                    vulns = json.loads(result.stdout)
                    if isinstance(vulns, list) and vulns:
                        for vuln in vulns[:5]:
                            findings.append({
                                "type": "vulnerable_dependency",
                                "severity": vuln.get("severity", "medium"),
                                "message": f"Vulnerable package: {vuln.get('name', 'unknown')} ({vuln.get('id', 'unknown')})",
                                "auto_fixable": True,
                            })
                except json.JSONDecodeError:
                    pass

        # Check Node.js dependencies
        if (repo_path / "package.json").exists():
            result = run_cmd(f"cd {repo_path} && npm audit --json 2>/dev/null || echo '{{}}'")
            if result.returncode == 0:
                try:
                    audit = json.loads(result.stdout)
                    if audit.get("metadata", {}).get("vulnerabilities", {}).get("total", 0) > 0:
                        findings.append({
                            "type": "npm_vulnerabilities",
                            "severity": "medium",
                            "message": f"{audit['metadata']['vulnerabilities']['total']} npm vulnerabilities found",
                            "auto_fixable": True,
                        })
                except json.JSONDecodeError:
                    pass

        return findings

    def _check_security_headers(self, repo_path: Path) -> list:
        """Check for missing security headers."""
        findings = []

        # Check for common security headers in web apps
        security_headers = [
            "X-Content-Type-Options",
            "X-Frame-Options",
            "X-XSS-Protection",
            "Strict-Transport-Security",
            "Content-Security-Policy",
        ]

        for header in security_headers:
            result = run_cmd(f"cd {repo_path} && git grep -l -i '{header}' 2>/dev/null | head -1")
            if result.returncode == 0 and not result.stdout.strip():
                findings.append({
                    "type": "missing_security_header",
                    "severity": "low",
                    "message": f"Missing security header: {header}",
                    "auto_fixable": False,
                })

        return findings


# ============================================================================
# DEPENDENCY ANALYZER
# ============================================================================

class DependencyAnalyzer:
    """Analyze and resolve dependency issues."""

    def __init__(self):
        self.issues = []

    def analyze(self, repo_path: Path) -> list:
        """Analyze dependencies for a repository."""
        issues = []

        # Python dependencies
        if (repo_path / "requirements.txt").exists():
            issues.extend(self._analyze_python_deps(repo_path))

        # Node.js dependencies
        if (repo_path / "package.json").exists():
            issues.extend(self._analyze_node_deps(repo_path))

        # Rust dependencies
        if (repo_path / "Cargo.toml").exists():
            issues.extend(self._analyze_rust_deps(repo_path))

        return issues

    def _analyze_python_deps(self, repo_path: Path) -> list:
        """Analyze Python dependencies."""
        issues = []

        # Check for missing packages
        result = run_cmd(f"cd {repo_path} && pip list --format=json 2>/dev/null")
        if result.returncode == 0:
            try:
                installed = {p["name"].lower(): p["version"] for p in json.loads(result.stdout)}
                with open(repo_path / "requirements.txt") as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#"):
                            pkg = re.split(r'[><=!]', line)[0].strip().lower()
                            if pkg and pkg not in installed:
                                issues.append({
                                    "type": "missing_package",
                                    "severity": "high",
                                    "message": f"Python package not installed: {line}",
                                    "package": pkg,
                                    "auto_fixable": True,
                                })
            except (json.JSONDecodeError, KeyError):
                pass

        # Check for version conflicts
        result = run_cmd(f"cd {repo_path} && pip check 2>&1")
        if result.returncode != 0 and result.stdout.strip():
            for line in result.stdout.strip().split("\n"):
                if "has requirement" and "but you have" in line:
                    issues.append({
                        "type": "version_conflict",
                        "severity": "medium",
                        "message": line,
                        "auto_fixable": True,
                    })

        return issues

    def _analyze_node_deps(self, repo_path: Path) -> list:
        """Analyze Node.js dependencies."""
        issues = []

        if not (repo_path / "node_modules").exists():
            issues.append({
                "type": "node_modules_missing",
                "severity": "medium",
                "message": "node_modules not installed",
                "auto_fixable": True,
            })

        return issues

    def _analyze_rust_deps(self, repo_path: Path) -> list:
        """Analyze Rust dependencies."""
        issues = []

        result = run_cmd(f"cd {repo_path} && cargo check 2>&1 | head -20")
        if result.returncode != 0:
            if "error[E" in result.stdout:
                issues.append({
                    "type": "compilation_error",
                    "severity": "high",
                    "message": "Rust compilation errors found",
                    "auto_fixable": False,
                })

        return issues


# ============================================================================
# CONFIGURATION VALIDATOR
# ============================================================================

class ConfigValidator:
    """Validate configuration files."""

    def __init__(self):
        self.issues = []

    def validate(self, repo_path: Path) -> list:
        """Validate configuration files."""
        issues = []

        # Check for common config files
        config_files = [
            "config.yaml",
            "config.yml",
            "config.json",
            "config.toml",
            ".env",
            ".env.example",
            "settings.py",
            "settings.json",
        ]

        for config_file in config_files:
            config_path = repo_path / config_file
            if config_path.exists():
                issues.extend(self._validate_config_file(config_path))

        return issues

    def _validate_config_file(self, config_path: Path) -> list:
        """Validate a single configuration file."""
        issues = []

        try:
            with open(config_path) as f:
                content = f.read()

            # Check for syntax errors based on file type
            if config_path.suffix == ".json":
                try:
                    json.loads(content)
                except json.JSONDecodeError as e:
                    issues.append({
                        "type": "invalid_json",
                        "severity": "high",
                        "message": f"Invalid JSON in {config_path.name}: {e}",
                        "auto_fixable": False,
                    })

            elif config_path.suffix in (".yaml", ".yml"):
                try:
                    import yaml
                    yaml.safe_load(content)
                except ImportError:
                    pass  # yaml not installed
                except Exception as e:
                    issues.append({
                        "type": "invalid_yaml",
                        "severity": "high",
                        "message": f"Invalid YAML in {config_path.name}: {e}",
                        "auto_fixable": False,
                    })

            # Check for placeholder values
            if "YOUR_" in content or "CHANGE_ME" in content or "TODO" in content:
                issues.append({
                    "type": "placeholder_values",
                    "severity": "medium",
                    "message": f"Placeholder values found in {config_path.name}",
                    "auto_fixable": False,
                })

        except Exception as e:
            logging.warning(f"Failed to validate {config_path}: {e}")

        return issues


# ============================================================================
# API TESTER
# ============================================================================

class APITester:
    """Test API endpoints."""

    def __init__(self):
        self.results = []

    def test_endpoint(self, url: str, method: str = "GET", expected_status: int = 200) -> dict:
        """Test a single API endpoint."""
        result = {
            "url": url,
            "method": method,
            "expected_status": expected_status,
            "actual_status": -1,
            "response_time_ms": -1,
            "success": False,
            "error": None,
        }

        start = time.time()
        cmd = f"curl -s -o /dev/null -w '%{{http_code}}' -X {method} --max-time 5 '{url}'"
        response = run_cmd(cmd, timeout=10)
        elapsed = (time.time() - start) * 1000

        result["response_time_ms"] = round(elapsed, 2)

        if response.returncode == 0:
            try:
                result["actual_status"] = int(response.stdout.strip())
                result["success"] = result["actual_status"] == expected_status
            except ValueError:
                result["error"] = "Invalid response"
        else:
            result["error"] = response.stderr or "Request failed"

        return result

    def test_repo_apis(self, repo_path: Path) -> list:
        """Test APIs defined in a repository."""
        results = []

        # Look for API definitions
        api_files = list(repo_path.glob("**/api*.py")) + list(repo_path.glob("**/routes*.py")) + list(repo_path.glob("**/endpoints*.py"))

        for api_file in api_files[:3]:
            # Extract URLs from the file
            with open(api_file) as f:
                content = f.read()

            # Find route definitions
            urls = re.findall(r'@.*\.(get|post|put|delete)\s*\(\s*["\']([^"\']+)["\']', content)
            for method, path in urls:
                if path.startswith("/"):
                    # Assume localhost:8000 for testing
                    url = f"http://localhost:8000{path}"
                    result = self.test_endpoint(url, method.upper())
                    results.append(result)

        return results


# ============================================================================
# MAIN DEBUG WRAPPER
# ============================================================================

class DebugWrapper:
    """Main debug wrapper orchestrator."""

    def __init__(self):
        self.config = load_config()
        self.logger = logging.getLogger(__name__)
        self.log_analyzer = LogAnalyzer()
        self.profiler = PerformanceProfiler()
        self.security_auditor = SecurityAuditor()
        self.dependency_analyzer = DependencyAnalyzer()
        self.config_validator = ConfigValidator()
        self.api_tester = APITester()
        self.all_issues = []

    def debug_all(self):
        """Run all debug checks."""
        print(f"{Colors.CYAN}{Colors.BOLD}Running full debug analysis...{Colors.RESET}\n")

        # System performance
        print(f"{Colors.BOLD}System Performance:{Colors.RESET}")
        metrics = self.profiler.profile_system()
        for key, value in metrics.items():
            print(f"  {key}: {value}")

        # Check thresholds
        threshold_issues = self.profiler.check_thresholds()
        self.all_issues.extend(threshold_issues)

        print()

        # Scan all repos
        if PROJECTS_ROOT.exists():
            for category_dir in PROJECTS_ROOT.iterdir():
                if not category_dir.is_dir() or category_dir.name.startswith("."):
                    continue

                for repo_dir in category_dir.iterdir():
                    if not repo_dir.is_dir() or repo_dir.name.startswith("."):
                        continue

                    print(f"{Colors.BOLD}Checking: {repo_dir.name}{Colors.RESET}")
                    self._debug_repo(repo_dir)

        # Print summary
        self._print_summary()

    def debug_repo(self, repo_path: Path):
        """Debug a specific repository."""
        print(f"{Colors.CYAN}{Colors.BOLD}Debugging: {repo_path.name}{Colors.RESET}\n")
        self._debug_repo(repo_path)
        self._print_summary()

    def _debug_repo(self, repo_path: Path):
        """Run all debug checks on a repo."""
        # Log analysis
        log_dir = repo_path / "logs"
        if log_dir.exists():
            log_results = self.log_analyzer.analyze_logs(log_dir)
            if log_results["error_count"] > 0:
                self.all_issues.extend(log_results["recent_errors"][:5])

        # Performance profiling
        metrics = self.profiler.profile_repo(repo_path)
        for key, value in metrics.items():
            print(f"  {key}: {value}")

        # Security audit
        security_findings = self.security_auditor.audit_repo(repo_path)
        self.all_issues.extend(security_findings)

        # Dependency analysis
        dep_issues = self.dependency_analyzer.analyze(repo_path)
        self.all_issues.extend(dep_issues)

        # Config validation
        config_issues = self.config_validator.validate(repo_path)
        self.all_issues.extend(config_issues)

        # API testing
        api_results = self.api_tester.test_repo_apis(repo_path)
        for result in api_results:
            if not result["success"]:
                self.all_issues.append({
                    "type": "api_failure",
                    "severity": "high",
                    "message": f"API {result['method']} {result['url']} failed: {result.get('error', 'Unknown error')}",
                    "auto_fixable": False,
                })

    def _print_summary(self):
        """Print summary of all issues."""
        print(f"\n{Colors.BOLD}{'='*60}{Colors.RESET}")
        print(f"{Colors.BOLD}Summary:{Colors.RESET}")
        print(f"  Total issues: {len(self.all_issues)}")

        critical = sum(1 for i in self.all_issues if i.get("severity") == "critical")
        high = sum(1 for i in self.all_issues if i.get("severity") == "high")
        medium = sum(1 for i in self.all_issues if i.get("severity") == "medium")
        low = sum(1 for i in self.all_issues if i.get("severity") == "low")

        print(f"  {Colors.RED if critical else ''}Critical: {critical}{Colors.RESET}")
        print(f"  {Colors.RED if high else ''}High: {high}{Colors.RESET}")
        print(f"  {Colors.YELLOW if medium else ''}Medium: {medium}{Colors.RESET}")
        print(f"  {Colors.BLUE}Low: {low}{Colors.RESET}")

        if self.all_issues:
            print(f"\n{Colors.BOLD}Top Issues:{Colors.RESET}")
            for issue in self.all_issues[:10]:
                color = {
                    "critical": Colors.RED,
                    "high": Colors.RED,
                    "medium": Colors.YELLOW,
                    "low": Colors.BLUE,
                }.get(issue.get("severity", "low"), "")

                auto_fix = " [AUTO-FIXABLE]" if issue.get("auto_fixable") else ""
                print(f"  {color}[{issue.get('severity', 'low').upper()}]{Colors.RESET} "
                      f"{issue.get('message', 'No description')}{auto_fix}")

    def fix_all(self):
        """Attempt to fix all auto-fixable issues."""
        fixed = 0
        for issue in self.all_issues:
            if issue.get("auto_fixable", False):
                # Apply fix based on issue type
                if issue["type"] == "missing_package":
                    run_cmd(f"pip install {issue.get('package', '')} --quiet 2>/dev/null")
                    fixed += 1
                elif issue["type"] == "node_modules_missing":
                    run_cmd("npm install --silent 2>/dev/null || yarn install --silent 2>/dev/null")
                    fixed += 1
                elif issue["type"] == "stale_build":
                    run_cmd(f"rm -rf {issue.get('repo', '.')}/build")
                    fixed += 1

                if fixed >= self.config.get("max_fixes_per_run", 10):
                    break

        print(f"{Colors.GREEN}Fixed {fixed} issues{Colors.RESET}")


def main():
    parser = argparse.ArgumentParser(description="Debug Wrapper — Universal debugging and self-healing")
    parser.add_argument("--all", action="store_true", help="Check everything")
    parser.add_argument("--repo", help="Check specific repo path")
    parser.add_argument("--logs", action="store_true", help="Analyze recent logs")
    parser.add_argument("--fix", action="store_true", help="Fix detected issues")
    parser.add_argument("--performance", action="store_true", help="Performance analysis")
    parser.add_argument("--security", action="store_true", help="Security audit")
    parser.add_argument("--dependencies", action="store_true", help="Dependency analysis")
    parser.add_argument("--config", action="store_true", help="Config validation")
    parser.add_argument("--api", action="store_true", help="API endpoint testing")
    args = parser.parse_args()

    if not any([args.all, args.repo, args.logs, args.fix, args.performance, args.security, args.dependencies, args.config, args.api]):
        parser.print_help()
        return

    logger = setup_logging()
    wrapper = DebugWrapper()

    if args.all:
        wrapper.debug_all()
    elif args.repo:
        wrapper.debug_repo(Path(args.repo))
    elif args.fix:
        wrapper.debug_all()
        wrapper.fix_all()
    elif args.performance:
        metrics = wrapper.profiler.profile_system()
        for key, value in metrics.items():
            print(f"{key}: {value}")
    elif args.security:
        # Security audit all repos
        for category_dir in PROJECTS_ROOT.iterdir():
            if not category_dir.is_dir():
                continue
            for repo_dir in category_dir.iterdir():
                if not repo_dir.is_dir():
                    continue
                findings = wrapper.security_auditor.audit_repo(repo_dir)
                if findings:
                    print(f"\n{repo_dir.name}:")
                    for f in findings:
                        print(f"  [{f['severity']}] {f['message']}")
    elif args.dependencies:
        # Dependency analysis all repos
        for category_dir in PROJECTS_ROOT.iterdir():
            if not category_dir.is_dir():
                continue
            for repo_dir in category_dir.iterdir():
                if not repo_dir.is_dir():
                    continue
                issues = wrapper.dependency_analyzer.analyze(repo_dir)
                if issues:
                    print(f"\n{repo_dir.name}:")
                    for i in issues:
                        print(f"  [{i['severity']}] {i['message']}")
    elif args.config:
        # Config validation all repos
        for category_dir in PROJECTS_ROOT.iterdir():
            if not category_dir.is_dir():
                continue
            for repo_dir in category_dir.iterdir():
                if not repo_dir.is_dir():
                    continue
                issues = wrapper.config_validator.validate(repo_dir)
                if issues:
                    print(f"\n{repo_dir.name}:")
                    for i in issues:
                        print(f"  [{i['severity']}] {i['message']}")
    elif args.api:
        # API testing all repos
        for category_dir in PROJECTS_ROOT.iterdir():
            if not category_dir.is_dir():
                continue
            for repo_dir in category_dir.iterdir():
                if not repo_dir.is_dir():
                    continue
                results = wrapper.api_tester.test_repo_apis(repo_dir)
                if results:
                    print(f"\n{repo_dir.name}:")
                    for r in results:
                        status = "✅" if r["success"] else "❌"
                        print(f"  {status} {r['method']} {r['url']} ({r['response_time_ms']}ms)")


if __name__ == "__main__":
    main()
