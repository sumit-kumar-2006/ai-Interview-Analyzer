$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false

$jobs = @(
    @{
        In = (Resolve-Path "Documentation_Critical_Audit/Corrected_Report.docx").Path
        Out = [System.IO.Path]::Combine((Get-Location).Path, "Documentation_Critical_Audit", "Corrected_Report.pdf")
    },
    @{
        In = (Resolve-Path "FINAL_PROJECT_DOCUMENTATION/FINAL_AI_INTERVIEW_ANALYZER_REPORT.docx").Path
        Out = [System.IO.Path]::Combine((Get-Location).Path, "FINAL_PROJECT_DOCUMENTATION", "FINAL_AI_INTERVIEW_ANALYZER_REPORT.pdf")
    }
)

try {
    foreach ($job in $jobs) {
        Write-Host "Opening DOCX: $($job.In)"
        $doc = $word.Documents.Open($job.In)
        Write-Host "Exporting PDF: $($job.Out)"
        $doc.SaveAs([ref]$job.Out, [ref]17)
        $doc.Close()
        Write-Host "Successfully compiled $($job.Out)!"
    }
}
catch {
    Write-Error $_
}
finally {
    $word.Quit()
}
