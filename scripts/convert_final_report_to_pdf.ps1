$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $inPath = (Resolve-Path "FINAL_PROJECT_DOCUMENTATION/FINAL_AI_INTERVIEW_ANALYZER_REPORT.docx").Path
    $outPath = [System.IO.Path]::Combine((Get-Location).Path, "FINAL_PROJECT_DOCUMENTATION", "FINAL_AI_INTERVIEW_ANALYZER_REPORT.pdf")
    Write-Host "Opening DOCX: $inPath"
    $doc = $word.Documents.Open($inPath)
    Write-Host "Exporting PDF: $outPath"
    $doc.SaveAs([ref]$outPath, [ref]17)
    $doc.Close()
    Write-Host "Successfully compiled FINAL_AI_INTERVIEW_ANALYZER_REPORT.pdf!"
}
catch {
    Write-Error $_
}
finally {
    $word.Quit()
}
