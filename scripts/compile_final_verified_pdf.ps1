$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false

try {
    $inPath = (Resolve-Path "Documentation_Final_Audit/Final_Verified_Report.docx").Path
    $outPath = [System.IO.Path]::Combine((Get-Location).Path, "Documentation_Final_Audit", "Final_Verified_Report.pdf")
    Write-Host "Opening DOCX: $inPath"
    $doc = $word.Documents.Open($inPath)
    Write-Host "Exporting PDF: $outPath"
    $doc.SaveAs([ref]$outPath, [ref]17)
    $doc.Close()
    Write-Host "Successfully compiled Final_Verified_Report.pdf!"
}
catch {
    Write-Error $_
}
finally {
    $word.Quit()
}
