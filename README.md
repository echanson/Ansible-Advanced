# Ansible Exercise — Distributed Flask Application Deployment

Ansible solution to deploy a multi-tier Flask web application with MySQL, HTTP load balancing (HAProxy), and email notification, aligned with the exercise architecture diagram.

## Architecture

### Logical layers

|-------------------------------------|---------------------------|------------------------------------------|
| Layer                               | Ansible role              | Playbook                                 |
|-------------------------------------|---------------------------|------------------------------------------|
| Notification Email                  | `notification`            | `playbooks/notification-email.yml`       |
| Configure Load Balancing            | `haproxy`                 | `playbooks/configure-load-balancing.yml` |
| Run Services (×3)                   | `services`                | `playbooks/run-services.yml`             |
| Download App Source Code            | `git_source`              | `playbooks/download-app-source.yml`      |
| Install Application (Flask + MySQL) | `flask_app`, `mysql`      | `playbooks/install-application.yml`      |
| Install Dependencies (Python ×3)    | `dependencies`            | `playbooks/install-dependencies.yml`     |
| Deploy Servers (×3 + LB + DB)       | `provision_vms`, `common` | `playbooks/deploy-servers.yml`           |
|-------------------------------------|---------------------------|------------------------------------------|

### Physical infrastructure

- **Cloud**: AWS Free Tier, Google Cloud Free Tier, or Azure Free Tier (configurable via `cloud_provider`)
- **Distributed model**: 3 web servers + 1 load balancer + 1 MySQL database
- **GitHub**: source code download via the `ansible.builtin.git` module
- **Docker** (optional): `playbooks/docker-optional.yml`

## Project structure

```
Ansible-Advanced/
├── site.yml                    # Generic playbook (all clouds via cloud_provider)
├── clouds/                     # ★ 1 main.yml per cloud
│   ├── aws/main.yml            # AWS pipeline (EC2 + dynamic inventory)
│   ├── gcp/main.yml            # GCP pipeline (Compute + firewall)
│   ├── azure/main.yml          # Azure pipeline (RG + VNet + NSG)
│   └── common/application-plays.yml  # Shared application layers
├── workflow.yml                # AAP workflow definition
├── ansible.cfg
├── requirements.yml            # Ansible Galaxy collections
├── inventory/
│   ├── hosts.yml               # Static inventory (local lab)
│   ├── aws_ec2.yml             # AWS dynamic inventory
│   ├── gcp_compute.yml         # GCP dynamic inventory
│   ├── azure_rm.yml            # Azure dynamic inventory
│   └── group_vars/all/
│       ├── main.yml            # Shared variables
│       ├── aws.yml             # ★ AWS variables
│       ├── gcp.yml             # ★ GCP variables
│       ├── azure.yml           # ★ Azure variables
│       └── vault.yml           # Secrets (plain text for the exercise)
├── CONFIGURATION-CLOUDS.md     # Checklist to complete for all 3 clouds
├── playbooks/                  # Layer playbooks (AAP job templates)
├── roles/
│   ├── provision_vms/          # Cloud VM deployment
│   ├── common/                 # Base server configuration
│   ├── dependencies/           # Python dependencies
│   ├── mysql/                  # MySQL server
│   ├── flask_app/              # Flask configuration
│   ├── git_source/             # GitHub clone
│   ├── services/               # systemd/Gunicorn services
│   ├── haproxy/                # HTTP load balancing
│   └── notification/           # Notification email
└── files/sample-app/           # Sample Flask application (push to GitHub yourself)
```

## Implementation constraints covered

|-----------------------------------|-----------------------------------------------------------------------|
| Constraint                        | Implementation                                                        |
|-----------------------------------|-----------------------------------------------------------------------|
| Cloud environment (AWS/GCP/Azure) | `provision_vms` role with `aws.yml`, `gcp.yml`, `azure.yml` tasks     |
| Ansible roles                     | 9 modular roles + Galaxy collections documented in `requirements.yml` |
| Cloud + Git modules               | `amazon.aws.ec2_instance`,                                            |
|                                   | `google.cloud.gcp_compute_instance`,                                  |
|                                   | `azure.azcollection.azure_rm_virtualmachine`,                         |
|                                   | `ansible.builtin.git`                                                 |
| Dynamic inventory                 | `inventory/aws_ec2.yml`, `gcp_compute.yml`, `azure_rm.yml`            |
| Ansible Vault                     | `inventory/group_vars/all/vault.yml`                                  |
|                                   | (plain text for the exercise; encrypt in production)                  |
| Docker (optional)                 | `playbooks/docker-optional.yml`                                       |
| GitHub repository + README        | echanson/Ansible-Advanced/README.md                                   |
|-----------------------------------|-----------------------------------------------------------------------|

## Prerequisites

- Ansible >= 2.14
- Python 3
- Cloud access (AWS/GCP/Azure) or Vagrant for local lab
- SSH key configured

## Installation

# Install collections
ansible-galaxy collection install -r requirements.yml

# Configure secrets in inventory/group_vars/all/vault.yml (plain text for the exercise)

# Configure variables in inventory/group_vars/all/main.yml
# - cloud_provider: aws | gcp | azure | local
# - app_git_repo: xxx
# - aws_key_name, aws_ami, etc.
```

## Flask application (GitHub repository)

Copy `files/sample-app/` into **your** GitHub repository, then update `app_git_repo` in `main.yml`:

```yaml
app_git_repo: "https://github.com/echanson/Ansible-Advanced.git"
```

## Execution

### Per cloud (recommended) — 1 main.yml per provider

Each file chains **cloud-specific tasks**, then the shared application layers.

**AWS:**
```bash
ansible-playbook clouds/aws/main.yml -i inventory/aws_ec2.yml
```

**Google Cloud:**
```bash
ansible-playbook clouds/gcp/main.yml -i inventory/gcp_compute.yml
```

**Azure:**
```bash
ansible-playbook clouds/azure/main.yml -i inventory/azure_rm.yml
```

|-------|-------------------------------------------------------------------------------------|
| Cloud | Cloud-specific steps in `main.yml`                                                  |
|-------|-------------------------------------------------------------------------------------|
| AWS   | STS check → Security Group + EC2 → refresh `aws_ec2` → wait SSH (`ec2-user`)        |
| GCP   | Project check → Compute Engine → firewall rules → refresh `gcp_compute` → wait SSH  |
| Azure | SSH key check → RG + VNet + VMs → NSG → refresh `azure_rm` → wait SSH (`azureuser`) |
|-------|-------------------------------------------------------------------------------------|

### Local lab (Vagrant)

```bash
# cloud_provider: local in main.yml
ansible-playbook -i inventory/hosts.yml site.yml
```

### AWS cloud with dynamic inventory

```bash
# cloud_provider: aws in main.yml
export AWS_ACCESS_KEY_ID=AKIA...
export AWS_SECRET_ACCESS_KEY=...

ansible-playbook site.yml
ansible-playbook -i inventory/aws_ec2.yml playbooks/configure-load-balancing.yml
```

### Layer-by-layer execution (AAP job templates)

```bash
ansible-playbook playbooks/deploy-servers.yml
ansible-playbook playbooks/install-dependencies.yml
ansible-playbook playbooks/install-application.yml
ansible-playbook playbooks/download-app-source.yml
ansible-playbook playbooks/run-services.yml
ansible-playbook playbooks/configure-load-balancing.yml
ansible-playbook playbooks/notification-email.yml
```

### Docker (optional)

```bash
ansible-playbook playbooks/docker-optional.yml
```

## Ansible Automation Platform workflow

The `workflow.yml` file describes the visual workflow with 7 steps linked by `success_nodes`. Import it into AAP by creating a Workflow Template and the corresponding Job Templates pointing to the playbooks in `playbooks/`.

## Verification

```bash
# Access via load balancer
curl http://<IP_LB>/

# Backend health checks
curl http://<IP_WEB>:5000/health
```

## Security

- Never commit real production secrets; for this exercise `vault.yml` remains plain text for pedagogical purposes
- Never commit `.vault_pass`, SSH keys, or AWS/GCP/Azure cloud credentials
- Use IAM roles / service accounts with minimal privileges
