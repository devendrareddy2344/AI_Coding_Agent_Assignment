Param(
    [Parameter(Mandatory=$true)]
    [string]$RemoteOrGh
)

# Examples:
# .\publish_to_github.ps1 https://github.com/user/repo.git
# .\publish_to_github.ps1 user/repo

if (Get-Command gh -ErrorAction SilentlyContinue) {
    if ($RemoteOrGh -match '/') {
        Write-Host "Creating GitHub repo via gh: $RemoteOrGh"
        gh repo create $RemoteOrGh --public --source=. --remote=origin --push
        exit 0
    }
}

$remoteUrl = $RemoteOrGh
if (-not (Test-Path .git)) {
    git init
}

git add .
try {
    git commit -m "chore: update"
} catch {
    git commit -m "chore: initial commit" | Out-Null
}

try { git remote remove origin } catch { }
git remote add origin $remoteUrl
try { git branch -M main } catch { }

git push -u origin main
Write-Host "Pushed to $remoteUrl"
