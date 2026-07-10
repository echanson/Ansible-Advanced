# Configuration for all 3 clouds — checklist

Replace each `CHANGEME-*` value in `inventory/group_vars/all/`.

---

## AWS (`aws.yml`)

|----------------|-------------------------|------------------------------------|
| Variable       | To fill in              | Where to find it                   |
|----------------|-------------------------|------------------------------------|
| `aws_key_name` | `CHANGEME-aws-key-name` | EC2 → Key Pairs → create or import |
| `aws_ami`      | Verify for your region  | See command in `aws.yml`           |
| `aws_region`   | `eu-west-1` (default)   | AWS Console → region (top right)   |
|----------------|-------------------------|------------------------------------|

**Credentials (terminal, not in files):**
```powershell
$env:AWS_ACCESS_KEY_ID = "AKIA..."
$env:AWS_SECRET_ACCESS_KEY = "..."
$env:AWS_DEFAULT_REGION = "eu-west-1"
```

**Run:**
```powershell
cd "[your own local path]\Ansible-Advanced"
ansible-playbook clouds/aws/main.yml -i inventory/aws_ec2.yml
```

---

## Google Cloud (`gcp.yml`)

|------------------|----------------------------|--------------------------------|
| Variable         | To fill in                 | Where to find it               |
|------------------|----------------------------|--------------------------------|
| `gcp_project_id` | `CHANGEME-gcp-project-id`  | GCP Console → project selector |
| `gcp_zone`       | `europe-west1-b` (default) | Compute Engine → zones         |
|------------------|----------------------------|--------------------------------|

**Credentials (terminal):**
```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS = "C:\path\to\service-account.json"
# or: gcloud auth application-default login
```

**Run:**
```powershell
ansible-playbook clouds/gcp/main.yml -i inventory/gcp_compute.yml
```

---

## Azure (`azure.yml`)

|-------------------------|----------------------------------------|------------------------------|
| Variable                | To fill in                             | Where to find it             |
|-------------------------|----------------------------------------|------------------------------|
| `azure_subscription_id` | `CHANGEME-subscription-id`             | `az account show --query id` |
| `azure_resource_group`  | `flask-webapp-rg` (created by Ansible) | —                            |
| `azure_location`        | `westeurope` (default)                 | —                            |
| `azure_admin_username`  | `azureuser` (default)                  | —                            |
|-------------------------|----------------------------------------|------------------------------|

**Prerequisite:** SSH key `~/.ssh/id_rsa.pub` must exist

**Credentials (terminal):**
```powershell
az login
az account set --subscription "CHANGEME-subscription-id"
```

**Run:**
```powershell
ansible-playbook clouds/azure/main.yml -i inventory/azure_rm.yml
```

---

## Shared (`main.yml` + `vault.yml`)

|-------------------------------------------|----------------------------------------------------------|
| Variable                                  | To fill in                                               |
|-------------------------------------------|----------------------------------------------------------|
| `app_git_repo`                            | URL of **your** Flask GitHub repository                  |
| `smtp_host`, `smtp_recipients`            | Real SMTP (or set `notification_enabled: false`)         |
| `vault_mysql_*`, `vault_flask_secret_key` | Secrets in `vault.yml` (**plain text** for the exercise) |
|-------------------------------------------|----------------------------------------------------------|

> **Note:** `vault.yml` is not encrypted for this exercise so values remain visible. In production, use `ansible-vault encrypt`.

---

## Recommended order for testing

1. Configure `vault.yml` + `app_git_repo`
2. Choose **one** cloud and fill in its file (`aws.yml`, `gcp.yml`, or `azure.yml`)
3. Configure terminal credentials
4. Run the matching `main.yml`
5. Repeat for the other 2 clouds
