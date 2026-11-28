param([ValidateSet('phase-seams','label-paths','distance-orders')][string]$Figure='phase-seams')
# Foreground file rendering only. No browser, window, server or retained helper.
$figureRoot = $PSScriptRoot
Add-Type -AssemblyName System.Drawing
$scene = Get-Content -LiteralPath (Join-Path $figureRoot ("outputs\" + $Figure + ".json")) -Raw | ConvertFrom-Json
$bitmap = [System.Drawing.Bitmap]::new([int]$scene.canvas.width,[int]$scene.canvas.height)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
try {
  foreach ($shape in $scene.shapes) {
    if ($shape.kind -eq 'rect') {
      if ($shape.fill -ne 'none') {
        $brush = [System.Drawing.SolidBrush]::new([System.Drawing.ColorTranslator]::FromHtml($shape.fill))
        try { $graphics.FillRectangle($brush,[single]$shape.x,[single]$shape.y,[single]$shape.width,[single]$shape.height) } finally { $brush.Dispose() }
      }
      if ($shape.stroke) {
        $pen = [System.Drawing.Pen]::new([System.Drawing.ColorTranslator]::FromHtml($shape.stroke),1)
        try { $graphics.DrawRectangle($pen,[single]$shape.x,[single]$shape.y,[single]$shape.width,[single]$shape.height) } finally { $pen.Dispose() }
      }
    } elseif ($shape.kind -eq 'text') {
      $font = [System.Drawing.Font]::new('Segoe UI',[single]$shape.size,[System.Drawing.FontStyle]::Regular,[System.Drawing.GraphicsUnit]::Pixel)
      $brush = [System.Drawing.SolidBrush]::new([System.Drawing.ColorTranslator]::FromHtml($shape.fill))
      try { $graphics.DrawString($shape.text,$font,$brush,[single]$shape.x,[single]$shape.y) } finally { $brush.Dispose(); $font.Dispose() }
    } elseif ($shape.kind -eq 'line') {
      $pen = [System.Drawing.Pen]::new([System.Drawing.ColorTranslator]::FromHtml($shape.stroke),[single]$shape.width)
      try { $graphics.DrawLine($pen,[single]$shape.x1,[single]$shape.y1,[single]$shape.x2,[single]$shape.y2) } finally { $pen.Dispose() }
    }
  }
  $bitmap.Save((Join-Path $figureRoot ("outputs\" + $Figure + ".png")),[System.Drawing.Imaging.ImageFormat]::Png)
} finally { $graphics.Dispose(); $bitmap.Dispose() }
Get-FileHash -LiteralPath (Join-Path $figureRoot ("outputs\" + $Figure + ".png")) -Algorithm SHA256 | Select-Object Hash
