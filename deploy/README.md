# Deploy to AWS (one EC2 server, ~₹1.7/hour for t3.small in Mumbai)

Nothing here runs automatically: each step costs money only once you run it.

## 1. Create the server (AWS CLI, region ap-south-1)
```bash
aws ec2 create-key-pair --key-name belesaala --query KeyMaterial --output text > ~/.ssh/belesaala.pem && chmod 600 ~/.ssh/belesaala.pem
SG=$(aws ec2 create-security-group --group-name belesaala --description "BELE-SAALA" --query GroupId --output text)
for p in 22 80 443; do aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port $p --cidr 0.0.0.0/0; done
AMI=$(aws ssm get-parameter --name /aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id --query Parameter.Value --output text)
aws ec2 run-instances --image-id $AMI --instance-type t3.small --key-name belesaala --security-group-ids $SG \
  --block-device-mappings '[{"DeviceName":"/dev/sda1","Ebs":{"VolumeSize":20}}]' \
  --user-data file://deploy/user-data.sh --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=belesaala}]'
```
Get the public IP: `aws ec2 describe-instances --filters Name=tag:Name,Values=belesaala --query 'Reservations[].Instances[].PublicIpAddress' --output text`

## 2. Ship the code and start
```bash
IP=<public ip>
rsync -az --exclude .venv --exclude var -e "ssh -i ~/.ssh/belesaala.pem" ./ ubuntu@$IP:/opt/belesaala/
ssh -i ~/.ssh/belesaala.pem ubuntu@$IP
cd /opt/belesaala && echo "DOMAIN=${IP//./-}.sslip.io" >> .env && echo "PUBLIC_URL=https://${IP//./-}.sslip.io" >> .env
docker compose --env-file .env up -d --build
```
- Dashboard: `https://<ip-with-dashes>.sslip.io/dashboard`
- n8n (your n8n cloud): import `n8n/*.json`, replace `YOUR-SERVER` with `<ip-with-dashes>.sslip.io` and the `X-Cron-Key` value with `CRON_KEY` from `.env`, then activate both workflows.
- Telegram webhook: `docker compose exec api python -c "from belesaala.channels import telegram; print(telegram.set_webhook('https://<ip-with-dashes>.sslip.io/telegram/webhook'))"`

## 3. Auto-deploy on push to main (GitHub Actions)
`.github/workflows/deploy.yml` runs the tests on every push and PR. On a push to `main` that passes the tests,
it copies the code to `/opt/belesaala` (rsync; the server's `.env` and data are never touched), runs
`docker compose up -d --build`, and checks that `https://<ip-with-dashes>.sslip.io/dashboard` returns 200.

One-time setup (needs admin on the GitHub repo): **Settings → Secrets and variables → Actions → New repository secret**
- `EC2_HOST`: the server's public IP, e.g. `13.233.10.20`
- `EC2_SSH_KEY`: the whole contents of `~/.ssh/belesaala.pem`, including the BEGIN/END lines

Until both are set, the deploy job is skipped and only the tests run. Run it by hand from the **Actions** tab → CI/CD → Run workflow.
The server must keep port 22 open to the internet (step 1 does this), because GitHub's runners have no fixed IP.
Do the first deploy by hand (step 2) so that `.env`, `DOMAIN` and `PUBLIC_URL` exist on the server.

## 4. After the hackathon: delete everything
```bash
aws ec2 terminate-instances --instance-ids <id>   # then delete the security group and key pair
```
