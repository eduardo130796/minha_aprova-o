param (
    [string]$action = "dev",
    [switch]$build
)

$devFile = "infra/compose/docker-compose.dev.yml"
$prodFile = "infra/compose/docker-compose.prod.yml"

switch ($action) {
    "dev" {
        if ($build) {
            docker compose -f $devFile up --build
        } else {
            docker compose -f $devFile up
        }
    }
    "prod" {
        if ($build) {
            docker compose -f $prodFile up -d --build
        } else {
            docker compose -f $prodFile up -d
        }
    }
    "stop" {
        docker compose -f $devFile down
        docker compose -f $prodFile down
    }
    "logs" {
        docker compose -f $devFile logs -f
    }
    "reset" {
        docker compose -f $devFile down -v
        docker compose -f $prodFile down -v
        docker system prune -f
    }
    default {
        Write-Host "Usage: .\infra\scripts\manage.ps1 [dev|prod|stop|logs|reset] [-build]"
    }
}
