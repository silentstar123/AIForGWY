# fill_xls.ps1 —— 在省定 .xls 空表副本上填数，保留原有列宽、边框、字体
#
# 用法（本机 PowerShell 禁止直接跑 .ps1 时，用 Invoke-Expression 绕过）：
#   $code = Get-Content -LiteralPath .\fill_xls.ps1 -Raw -Encoding UTF8
#   Invoke-Expression $code
# 或在参数已写死的情况下：
#   Invoke-Expression ((Get-Content -Raw .\fill_xls.ps1) )
#
# 参数说明：
#   -Template        省定空表（或已填过部分的表）路径
#   -Output          输出路径（建议新文件名，模板保持不动）
#   -Tsv             数据文件，UTF-8、制表符分隔，一行一个项目；
#                    第 1 列写序号，第 2 列起为各字段，字段内不得含 tab 或换行
#   -RowOffset       序号→Excel 行 的偏移，默认 1（序号 1 写在第 2 行）
#   -ColCount        数据列数，默认 13
#   -AutoFitFrom     参与自适应行高的起始行，默认 2（第 1 行是表头）
# 说明：写入后整表 WrapText，行高按内容自适应，最后以 FileFormat 56 存回真 .xls。

param(
    [Parameter(Mandatory = $true)][string]$Template,
    [Parameter(Mandatory = $true)][string]$Output,
    [Parameter(Mandatory = $true)][string]$Tsv,
    [int]$RowOffset = 1,
    [int]$ColCount = 13,
    [int]$AutoFitFrom = 2
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $Template)) { throw "模板不存在: $Template" }
if (-not (Test-Path -LiteralPath $Tsv)) { throw "数据文件不存在: $Tsv" }

Copy-Item -LiteralPath $Template -Destination $Output -Force

# 省定表原件常带只读属性，Copy-Item 会把只读一起复制过来，Excel 存盘会报 E_FAIL
$outItem = Get-Item -LiteralPath $Output
if ($outItem.IsReadOnly) { $outItem.IsReadOnly = $false }

$lines = Get-Content -LiteralPath $Tsv -Encoding UTF8 | Where-Object { $_.Trim() -ne "" }
if (-not $lines) { throw "数据文件为空: $Tsv" }

$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false
$xl.DisplayAlerts = $false
$xl.ScreenUpdating = $false

$maxRow = 0
try {
    $wb = $xl.Workbooks.Open((Resolve-Path -LiteralPath $Output).Path)
    $ws = $wb.Worksheets.Item(1)

    foreach ($line in $lines) {
        $f = $line -split "`t"
        if ($f.Count -lt $ColCount) {
            throw ("列数不足（需要 {0} 列，实际 {1} 列）: {2}" -f $ColCount, $f.Count, $line)
        }
        $seq = 0
        if (-not [int]::TryParse($f[0].Trim(), [ref]$seq)) {
            throw ("首列应为序号数字: {0}" -f $f[0])
        }
        $r = $seq + $RowOffset
        if ($r -gt $maxRow) { $maxRow = $r }

        $ws.Cells.Item($r, 1).Value2 = [int]$seq
        for ($c = 2; $c -le $ColCount; $c++) {
            # 先设文本格式再写值：否则 "1.20"、"0.80" 这类会被 Excel 存成数值，
            # 同一列里文本与数值混排，小数位也会被吃掉
            $ws.Cells.Item($r, $c).NumberFormat = "@"
            $ws.Cells.Item($r, $c).Value2 = [string]$f[$c - 1]
        }
    }

    $ws.Range($ws.Cells.Item(1, 1), $ws.Cells.Item($maxRow, $ColCount)).WrapText = $true
    $ws.Rows(("{0}:{1}" -f $AutoFitFrom, $maxRow)).AutoFit() | Out-Null

    $wb.SaveAs((Resolve-Path -LiteralPath $Output).Path, 56)  # 56 = xlExcel8(.xls)
    $wb.Close($false)
    Write-Output ("OK rows={0} cols={1} -> {2}" -f $lines.Count, $ColCount, $Output)
}
finally {
    $xl.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
    [GC]::Collect()
}
