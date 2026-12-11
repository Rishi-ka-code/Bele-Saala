# Deploy to AWS (one EC2 server, about ₹2.5/hour for t3.small in Mumbai)

No AWS CLI needed: the server is made in the AWS website, and GitHub Actions copies the code onto it.
Works from Windows 10/11 (PowerShell already has `ssh` and `scp`) and from Mac/Linux.
The server costs money from the moment you click **Launch** until you **terminate** it.

You need: the AWS account login, admin on the GitHub repo (or a teammate who has it), and the `.env` file with the keys (from Subhash, privately).

## 1. Launch the server (AWS Console)
1. Log in to the AWS Console. Top right, set the region to **Asia Pacific (Mumbai) ap-south-1**.
2. **EC2 → Launch instance**:
   - **Name:** `belesaala`
   - **Image:** Ubuntu Server 24.04 LTS (64-bit x86)
   - **Instance type:** `t3.small` (not t3.micro: 1 GB of memory is too little for the Docker build)
   - **Key pair → Create new key pair:** name `belesaala`, type RSA, format `.pem`. It downloads once. Keep it private: never in git, chat or a screenshot.
   - **Network settings:** tick **Allow SSH**, **Allow HTTPS** and **Allow HTTP** from Anywhere (0.0.0.0/0). GitHub Actions needs SSH, because its machines have no fixed IP.
   - **Configure storage:** 20 GiB, gp3
   - **Advanced details → User data:** paste the whole of `deploy/user-data.sh` (installs Docker on first boot)
3. **Launch instance**. Open the instance and copy its **Public IPv4 address**, e.g. `13.233.10.20`.
   - The site address is that IP with dashes plus `.sslip.io`, e.g. `13-233-10-20.sslip.io`.
4. Wait about 3 minutes for Docker to install.

**Don't stop the instance overnight.** A stopped and restarted instance gets a new IP, which breaks the address, the Telegram webhook, n8n and the GitHub secret. If you need a fixed IP, attach an Elastic IP (EC2 → Elastic IPs → Allocate → Associate).

## 2. Put the keys on the server (PowerShell on Windows)
```powershell
$IP  = "13.233.10.20"                      # your instance's IP
$PEM = "$env:USERPROFILE\.ssh\belesaala.pem"
mkdir "$env:USERPROFILE\.ssh" -Force | Out-Null
Move-Item "$env:USERPROFILE\Downloads\belesaala.pem" $PEM
icacls $PEM /inheritance:r /grant:r "$($env:USERNAME):R"   # ssh refuses a key that others can read

ssh -i $PEM ubuntu@$IP "docker --version"   # answer 'yes' the first time; if docker is missing, wait a minute and retry
```
Open the `.env` from Subhash in Notepad and add two lines at the end, with your IP in dashes:
```
DOMAIN=13-233-10-20.sslip.io
PUBLIC_URL=https://13-233-10-20.sslip.io
```
Then copy it up and remove Windows line endings:
```powershell
scp -i $PEM .\.env ubuntu@${IP}:/opt/belesaala/.env
ssh -i $PEM ubuntu@$IP "sed -i 's/\r$//' /opt/belesaala/.env"
```
(Mac/Linux: the same commands with `IP=...`, `PEM=~/.ssh/belesaala.pem` and `chmod 600 $PEM` instead of `icacls`.)

## 3. Deploy with GitHub Actions
In the repo on GitHub: **Settings → Secrets and variables → Actions → New repository secret**:
- `EC2_HOST`: the IP, e.g. `13.233.10.20`
- `EC2_SSH_KEY`: open `belesaala.pem` in Notepad and paste all of it, including the `BEGIN` and `END` lines

Then **Actions → CI/CD → Run workflow** (branch `main`). Its steps:
- run the tests,
- copy the code to `/opt/belesaala` (never touching the server's `.env` or data),
- run `docker compose up -d --build`,
- check that `https://<ip-with-dashes>.sslip.io/dashboard` returns 200.

A green run means the site is live. The first build takes about 5 minutes.

From now on **every push to `main` redeploys automatically**, and only if the tests pass.
Until both secrets are set, the deploy step is skipped and only the tests run.

## 4. Connect Telegram, check, hand over
```powershell
ssh -i $PEM ubuntu@$IP
```
On the server:
```bash
cd /opt/belesaala
docker compose exec api python -c "from belesaala.channels import telegram; import os; print(telegram.set_webhook(os.environ['PUBLIC_URL'] + '/telegram/webhook'))"
# (re-run this after setting or changing TELEGRAM_WEBHOOK_SECRET in .env + 'docker compose up -d', or the bot goes silent)
docker compose ps            # api and caddy both "Up"
docker compose logs -f api   # live logs; Ctrl+C to leave
```
- Open `https://<ip-with-dashes>.sslip.io/dashboard` on a phone.
- Send the address to Subhash (for n8n) and to Rishi (for the voice-agent tools).
- Don't run `scripts/telegram_poll.py` against the bot after this: it deletes the webhook.

**Earth Engine key file** (satellite data for real farmers): it lives outside git, in `secrets/gee-key.json`; deploys never touch it.
```powershell
ssh -i $PEM ubuntu@$IP "mkdir -p /opt/belesaala/secrets && chmod 700 /opt/belesaala/secrets"
scp -i $PEM "$env:USERPROFILE\Downloads\gee-key.json" ubuntu@${IP}:/opt/belesaala/secrets/gee-key.json
ssh -i $PEM ubuntu@$IP "chmod 600 /opt/belesaala/secrets/gee-key.json"
```
Set `GEE_PROJECT` in `.env` too. Then delete the file from Downloads.

**Changing a key later:** `nano /opt/belesaala/.env` on the server, then `cd /opt/belesaala && docker compose up -d --force-recreate api`. Deploys never overwrite `.env`.

**Your own domain** (optional; the sslip.io address keeps working next to it):
1. At the domain company, add two A records to the server IP: `@` and `market`.
2. In `/opt/belesaala/.env` add `CUSTOM_DOMAIN=yourdomain.com` and change `PUBLIC_URL=https://yourdomain.com`
   (optional: `MARKET_URL=https://market.yourdomain.com/app`). Leave `DOMAIN` as the sslip.io name: the deploy checks it.
3. `cd /opt/belesaala && docker compose --env-file .env up -d --force-recreate` (Caddy fetches the certificates).
4. Re-run the `set_webhook` command above, then move the ElevenLabs tool URLs and the n8n URLs to the new domain.

n8n (Subhash's n8n cloud): see `n8n/README.md`. Import the three workflows, set the Telegram credential and chat id, then put the events webhook's production URL in `.env` as `N8N_WEBHOOK_URL` and run `docker compose up -d`.

## 5. After the hackathon: delete everything
In EC2:
- **Instances** → select it → **Instance state → Terminate**.
- Then delete the **Security group** (`launch-wizard-…`), the **Key pair** `belesaala`, and any **Elastic IP** (Release it).
- On GitHub, delete the two secrets.
