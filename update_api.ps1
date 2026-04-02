# Get all JSX files
Get-ChildItem -Path "src/*.jsx" | ForEach-Object {
    \ = \.FullName
    Write-Host "Processing: \" -ForegroundColor Green
    
    # Read file content
    \ = Get-Content \ -Raw
    
    # Replace all instances of http://localhost:5000 with empty string
    \ = \ -replace 'http://localhost:5000', ''
    
    # Write back to file
    \ | Set-Content \ -NoNewline
    
    Write-Host "  ✅ Updated" -ForegroundColor Green
}
