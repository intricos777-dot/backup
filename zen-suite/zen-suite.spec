%global _hardened_build 1
%global _zen_version 1.0.0
%global _distro kali

Name:           zen-suite
Version:        %{_zen_version}
Release:        1%{?dist}
Summary:        Zen Suite - Hardened Linux environments for security research and AI-driven operations
License:        MIT
URL:            https://github.com/intricos777-dot/zen-suite
Source0:        https://github.com/intricos777-dot/zen-suite/releases/download/v%{version}/zen-suite-%{version}.tar.gz
Source1:        zen-suite.pem
Source2:        zen-suite.der

BuildArch:      noarch
BuildRequires:  systemd-rpm-macros
BuildRequires:  coreutils
BuildRequires:  findutils
BuildRequires:  sed
BuildRequires:  grep
Requires(post): systemd
Requires(preun): systemd
Requires(postun): systemd

%description
The Zen Suite is a comprehensive, hardened Linux environment combining
offensive security tools, AI runtimes, cryptocurrency automation, and
autonomous self-evolution into a reproducible, verifiable build.

This meta-package provides:
- Zen Suite repository configuration
- Component installation scripts
- System hardening policies
- BDE patrol framework
- Signal guard daemon
- Hermes self-evolve framework
- Post-install configuration

%package -n zen-suite-boot
Summary: Zen Suite boot-time components
Requires: grub2-efi
Requires: shim
Requires: tpm2-tools
Requires: systemd-cryptsetup

%description -n zen-suite-boot
Boot-time hardening components for Zen Suite including SecureBoot
integration, TPM2 disk unlocking, and measured boot verification.

%package -n zen-suite-security
Summary: Zen Suite security and integrity components
Requires: aide
Requires: rkhunter
Requires: lynis
Requires: firejail
Requires: apparmor
Requires: audit
Requires: fail2ban

%description -n zen-suite-security
Security and integrity components for Zen Suite including file
integrity monitoring, rootkit detection, sandboxing, and
intrusion prevention.

%package -n zen-suite-ai
Summary: Zen Suite AI runtime components
Requires: ollama
Requires: python311
Requires: python311-pip

%description -n zen-suite-ai
AI runtime components for Zen Suite including Ollama, model weights,
and Hermes Agent integration.

%package -n zen-suite-crypto
Summary: Zen Suite cryptocurrency components
Requires: python311
Requires: python311-pip
Requires: redis

%description -n zen-suite-crypto
Cryptocurrency automation components for Zen Suite including
coinbase-agent-tools, crypto-bot, and supporting libraries.

%package -n zen-suite-bde
Summary: Zen Suite BDE patrol framework
Requires: aide
Requires: audit
Requires: systemd

%description -n zen-suite-bde
Boot-time and runtime integrity patrol framework for Zen Suite.

%prep
%setup -q -n zen-suite-%{version}

%build
# Nothing to build; this is a meta-package with scripts
echo "Version: %{version}" > BUILD_INFO
echo "Built: $(date -u +%%Y-%%m-%%dT%%H:%%M:%%SZ)" >> BUILD_INFO

%install
rm -rf %{buildroot}

# Install main meta-package files
mkdir -p %{buildroot}%{_sysconfdir}/zen-suite
mkdir -p %{buildroot}%{_sysconfdir}/zen-suite/scripts
mkdir -p %{buildroot}%{_sysconfdir}/zen-suite/config
mkdir -p %{buildroot}%{_sysconfdir}/systemd/system
mkdir -p %{buildroot}%{_datadir}/zen-suite

# Install repository configuration
install -D -m 644 conf/zen-suite.repo %{buildroot}%{_sysconfdir}/yum.repos.d/zen-suite.repo

# Install GPG key
install -D -m 644 %{SOURCE1} %{buildroot}%{_sysconfdir}/pki/rpm-gpg/zen-suite.gpg
install -D -m 644 %{SOURCE2} %{buildroot}%{_sysconfdir}/pki/rpm-gpg/zen-suite.der

# Install scripts
install -D -m 755 scripts/install-zen.sh %{buildroot}%{_bindir}/install-zen.sh
install -D -m 755 scripts/zen-verify %{buildroot}%{_bindir}/zen-verify
install -D -m 755 scripts/zen-security %{buildroot}%{_bindir}/zen-security

# Install configuration files
install -D -m 644 config/config.yaml %{buildroot}%{_sysconfdir}/zen-suite/config.yaml
install -D -m 644 config/hardening.conf %{buildroot}%{_sysconfdir}/zen-suite/hardening.conf

# Install systemd units
install -D -m 644 systemd/bde-patrol.service %{buildroot}%{_unitdir}/bde-patrol.service
install -D -m 644 systemd/bde-patrol.timer %{buildroot}%{_unitdir}/bde-patrol.timer
install -D -m 644 systemd/signal-guard.service %{buildroot}%{_unitdir}/signal-guard.service
install -D -m 644 systemd/ollama.service %{buildroot}%{_unitdir}/ollama.service
install -D -m 644 systemd/hermes-self-evolve.service %{buildroot}%{_unitdir}/hermes-self-evolve.service
install -D -m 644 systemd/hermes-self-evolve.timer %{buildroot}%{_unitdir}/hermes-self-evolve.timer

# Install boot components
mkdir -p %{buildroot}%{_bootdir}/grub
install -D -m 644 boot/grub/grub.cfg %{buildroot}%{_bootdir}/grub/grub.cfg
install -D -m 600 boot/grub/zen.cfg %{buildroot}%{_bootdir}/grub/zen.cfg

# Install security policies
mkdir -p %{buildroot}%{_sysconfdir}/apparmor.d
install -D -m 644 security/apparmor/* %{buildroot}%{_sysconfdir}/apparmor.d/

mkdir -p %{buildroot}%{_sysconfdir}/selinux
install -D -m 644 security/selinux/*.pp %{buildroot}%{_sysconfdir}/selinux/

# Install documentation
mkdir -p %{buildroot}%{_datadir}/doc/zen-suite
install -D -m 644 docs/*.md %{buildroot}%{_datadir}/doc/zen-suite/

# Install signing key for reproducible builds
install -D -m 644 zen-suite.gpg %{buildroot}%{_sysconfdir}/zen-suite/zen-suite.gpg

%pre
# Create zen-suite group and user
getent group zen-suite >/dev/null || groupadd -r zen-suite
getent passwd zen-suite >/dev/null || useradd -r -g zen-suite -d /var/lib/zen-suite -s /sbin/nologin zen-suite
exit 0

%post
%systemd_post bde-patrol.service bde-patrol.timer signal-guard.service ollama.service hermes-self-evolve.service hermes-self-evolve.timer

# Initialize BDE patrol baseline
if [ ! -f %{_sysconfdir}/bde-patrol/baseline.db ]; then
    echo "Initializing BDE patrol baseline..."
    bde-patrol init --quiet
fi

# Reload AppArmor
if command -v apparmor_parser >/dev/null 2>&1; then
    apparmor_parser -r %{_sysconfdir}/apparmor.d/* 2>/dev/null || true
fi

# Enable firewall if not already enabled
if ! systemctl is-active --quiet firewalld; then
    echo "Note: Enable firewalld (nftables) for network hardening:"
    echo "  sudo systemctl enable --now firewalld"
fi

echo "Zen Suite %{version} installed successfully."
echo "Run 'zen-verify --full' to verify installation."
echo "Run 'zen-security status' to check security posture."

%preun
%systemd_preun bde-patrol.service bde-patrol.timer signal-guard.service ollama.service hermes-self-evolve.service hermes-self-evolve.timer

%postun
if [ $1 -eq 0 ]; then
    echo "Zen Suite removed. Backup preserved in /var/backups/zen-suite/"
fi

%files -n zen-suite
%doc README.md LICENSE docs/*.md
%config(noreplace) %{_sysconfdir}/zen-suite/config.yaml
%config(noreplace) %{_sysconfdir}/zen-suite/hardening.conf
%dir %{_sysconfdir}/zen-suite
%dir %{_sysconfdir}/zen-suite/scripts
%dir %{_sysconfdir}/zen-suite/config
%{_bindir}/install-zen.sh
%{_bindir}/zen-verify
%{_bindir}/zen-security
%{_sysconfdir}/zen-suite/scripts/*
%{_sysconfdir}/zen-suite/config/*
%{_datadir}/zen-suite/
%ghost %dir %{_sysconfdir}/zen-suite/logs

%files -n zen-suite-boot
%doc docs/SECURITY.md docs/INSTALL.md
%config(noreplace) %{_bootdir}/grub/grub.cfg
%config(noreplace) %{_bootdir}/grub/zen.cfg
%{_sysconfdir}/pki/rpm-gpg/zen-suite.gpg
%{_sysconfdir}/pki/rpm-gpg/zen-suite.der

%files -n zen-suite-security
%config(noreplace) %{_sysconfdir}/apparmor.d/zen-*
%config(noreplace) %{_sysconfdir}/selinux/zen-*
%doc docs/SECURITY.md

%files -n zen-suite-ai
%doc docs/COMPONENTS.md
%dir %{_localstatedir}/lib/ollama
%dir %{_localstatedir}/cache/ollama
%ghost %dir %{_localstatedir}/log/ollama

%files -n zen-suite-crypto
%doc docs/COMPONENTS.md
%dir %{_localstatedir}/lib/crypto-bot
%dir %{_localstatedir}/log/crypto-bot
%config(noreplace) %{_sysconfdir}/crypto-bot/config.yaml

%files -n zen-suite-bde
%doc docs/COMPONENTS.md docs/SECURITY.md
%dir %{_localstatedir}/lib/bde-patrol
%dir %{_localstatedir}/log/bde-patrol
%dir %{_localstatedir}/lib/lam
%dir %{_localstatedir}/log/lam
%config(noreplace) %{_sysconfdir}/bde-patrol/config.yaml
%config(noreplace) %{_sysconfdir}/bde-patrol/patrols.yaml
%config(noreplace) %{_sysconfdir}/lam/config.yaml

%changelog
* Sun Aug 09 2026 Living Sin <intricos777-dot@users.noreply.github.com> - 1.0.0-1
- Initial release
- Full disk encryption with TPM2 support
- BDE patrol framework
- Signal guard daemon
- Ollama runtime with hardening
- Cryptocurrency automation tools
- Hermes self-evolve framework
- Comprehensive documentation
