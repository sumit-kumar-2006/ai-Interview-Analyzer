$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open('C:\Users\Sumit\.gemini\antigravity\brain\603d74a5-98a6-49a2-9929-a2cdd142a5f0\.user_uploaded\media_1794760115995_a134ec49.docx')
    $doc.ExportAsFixedFormat('D:\AI-Interview-Analyzer\test_orig.pdf', 17)
    $doc.Close([ref]0)
} finally {
    $word.Quit()
}
Write-Host "Exported test_orig.pdf successfully"
