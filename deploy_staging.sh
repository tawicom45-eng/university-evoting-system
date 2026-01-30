#!/bin/bash
# Deployment Script for University eVoting System Staging Environment

set -e

echo "================================"
echo "University eVoting System"
echo "Staging Environment Deployment"
echo "================================"

# ============================================================================
# ENVIRONMENT SETUP
# ============================================================================

export ENVIRONMENT="staging"
export TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# ============================================================================
# FUNCTIONS
# ============================================================================

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed"
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed"
        exit 1
    fi
    
    # Check .env file
    if [ ! -f ".env" ]; then
        log_error ".env file not found. Creating from template..."
        cp .env.example .env
        log_warning "Please update .env with your configuration"
    fi

    # Source secrets if present (secrets.env should be gitignored and contain production secrets)
    if [ -f "secrets.env" ]; then
        log_info "Sourcing secrets.env"
        # shellcheck disable=SC1091
        source secrets.env
    else
        log_warning "secrets.env not found — ensure SMTP credentials are available on the server"
    fi
    
    log_info "Prerequisites check passed"
}

build_images() {
    log_info "Building Docker images..."
    docker-compose -f docker-compose.staging.yml build
    log_info "Images built successfully"
}

start_services() {
    log_info "Starting services..."
    docker-compose -f docker-compose.staging.yml up -d
    log_info "Services started"
}

wait_for_services() {
    log_info "Waiting for services to be ready..."
    
    # Wait for database
    for i in {1..30}; do
        if docker-compose -f docker-compose.staging.yml exec -T postgres pg_isready -U evoting &> /dev/null; then
            log_info "Database is ready"
            break
        fi
        log_info "Waiting for database... ($i/30)"
        sleep 2
    done
    
    # Wait for Redis
    for i in {1..30}; do
        if docker-compose -f docker-compose.staging.yml exec -T redis redis-cli ping &> /dev/null; then
            log_info "Redis is ready"
            break
        fi
        log_info "Waiting for Redis... ($i/30)"
        sleep 2
    done
}

run_migrations() {
    log_info "Running database migrations..."
    docker-compose -f docker-compose.staging.yml exec -T web python manage.py migrate
    log_info "Migrations completed"
}

collect_static() {
    log_info "Collecting static files..."
    docker-compose -f docker-compose.staging.yml exec -T web python manage.py collectstatic --noinput
    log_info "Static files collected"
}

create_superuser() {
    log_info "Creating superuser..."
    docker-compose -f docker-compose.staging.yml exec -T web python manage.py createsuperuser
}

seed_database() {
    log_info "Seeding database with sample data..."
    docker-compose -f docker-compose.staging.yml exec -T web python manage.py seed_elections
    log_info "Database seeded"
}

run_tests() {
    log_info "Running tests..."
    docker-compose -f docker-compose.staging.yml exec -T web python manage.py test
    log_info "Tests passed"
}

check_health() {
    log_info "Checking system health..."
    
    # Check web service
    if curl -s http://localhost:8000/health/ > /dev/null; then
        log_info "Web service: OK"
    else
        log_error "Web service: FAILED"
    fi
    
    # Check database
    if docker-compose -f docker-compose.staging.yml exec -T postgres pg_isready -U evoting &> /dev/null; then
        log_info "Database: OK"
    else
        log_error "Database: FAILED"
    fi
    
    # Check Redis
    if docker-compose -f docker-compose.staging.yml exec -T redis redis-cli ping &> /dev/null; then
        log_info "Redis: OK"
    else
        log_error "Redis: FAILED"
    fi
}

generate_report() {
    log_info "Generating deployment report..."
    
    cat > deployment_report_${TIMESTAMP}.txt << EOF
================================
Deployment Report
Time: $(date)
Environment: ${ENVIRONMENT}
================================

1. Services Status
---
$(docker-compose -f docker-compose.staging.yml ps)

2. Database
---
Database: evoting_db
User: evoting
Host: postgres:5432

3. Application
---
URL: http://localhost:8000
Admin: http://localhost:8000/admin
API: http://localhost:8000/api

4. Cache & Message Queue
---
Redis: redis:6379

5. Email Configuration
---
SMTP Host: ${EMAIL_HOST}
SMTP Port: ${EMAIL_PORT}

6. Deployed Containers
---
$(docker ps --format "table {{.ID}}\t{{.Names}}\t{{.Status}}")

================================
EOF
    
    log_info "Report saved to: deployment_report_${TIMESTAMP}.txt"
    cat deployment_report_${TIMESTAMP}.txt
}

# ============================================================================
# MAIN DEPLOYMENT FLOW
# ============================================================================

main() {
    log_info "Starting deployment process..."
    
    # Step 1: Check prerequisites
    check_prerequisites
    
    # Step 2: Build images
    build_images
    
    # Step 3: Start services
    start_services
    
    # Step 4: Wait for services
    wait_for_services
    
    # Step 5: Run migrations
    run_migrations
    
    # Step 6: Collect static files
    collect_static
    
    # Step 7: Check health
    check_health
    
    # Step 8: Generate report
    generate_report
    
    log_info "================================"
    log_info "Deployment completed successfully!"
    log_info "================================"
    log_info "Access the application at:"
    log_info "  - Web: http://localhost:8000"
    log_info "  - Admin: http://localhost:8000/admin"
    log_info "  - API: http://localhost:8000/api"
    log_info "================================"
}

# Run main function
main "$@"
