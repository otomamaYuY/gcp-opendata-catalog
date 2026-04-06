.PHONY: init-infra deploy-infra deploy-app deploy-all verify-lb dev-app install-dev lint format test get-diff

# --- Infrastructure ---
init-infra:
	cd infra && terraform init

deploy-infra:
	cd infra && terraform plan
	cd infra && terraform apply -auto-approve

# --- Application ---
install-dev:
	cd app && pip install -r requirements-dev.txt
	# Git Hook (Pre-commit) の物理インストール
	pre-commit install

dev-app:
	cd app && uvicorn main:app --reload

deploy-app:
	cd app && gcloud run deploy opendata-provider-app \
		--source . \
		--platform managed \
		--allow-unauthenticated \
		--ingress internal-and-cloud-load-balancing \
		--region asia-northeast1

# Phase 3: Full deploy pipeline (infra first, then app)
deploy-all: deploy-infra deploy-app

# --- Verification ---
verify-lb:
	@echo "=== Load Balancer Health Check ==="
	@LB_IP=$$(cd infra && terraform output -raw load_balancer_ip 2>/dev/null) && \
	if [ -z "$$LB_IP" ]; then \
		echo "ERROR: Could not retrieve LB IP. Run 'make deploy-infra' first."; \
		exit 1; \
	fi && \
	echo "LB IP: $$LB_IP" && \
	HTTP_CODE=$$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "http://$$LB_IP/health") && \
	echo "Health endpoint HTTP status: $$HTTP_CODE" && \
	if [ "$$HTTP_CODE" = "200" ]; then \
		echo "✓ Load Balancer is healthy"; \
	else \
		echo "✗ Unexpected status (CDN/LB may still be propagating — retry in a few minutes)"; \
	fi

# --- AI Harness (Strict Quality & Security Assurance) ---
lint:
	# Pre-commit hook を全ファイルに手動で強制実行（Gitleaksでのパスワードチェック等含む）
	pre-commit run --all-files

format:
	cd app && ruff format .
	cd infra && terraform fmt

test:
	cd app && pytest tests/ -v

# --- Diffs (Code and Infra Review) ---
get-diff:
	git diff
	cd infra && terraform plan
