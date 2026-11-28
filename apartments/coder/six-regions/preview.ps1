# Optional Windows/.NET preview of the original drawing specification.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$studyOriginalEncoding=[Console]::OutputEncoding
try {
  [Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
  $studyDrawing = node (Join-Path $PSScriptRoot 'case.mjs') --drawing-json | ConvertFrom-Json
  if ($LASTEXITCODE -ne 0) { throw 'Study certificate failed' }
} finally {[Console]::OutputEncoding=$studyOriginalEncoding}
$studyBitmap=[Drawing.Bitmap]::new([int]$studyDrawing.width,[int]$studyDrawing.height)
$studyGraphics=[Drawing.Graphics]::FromImage($studyBitmap)
try {
  $studyGraphics.SmoothingMode=[Drawing.Drawing2D.SmoothingMode]::AntiAlias
  $studyGraphics.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
  $studyGraphics.Clear([Drawing.ColorTranslator]::FromHtml($studyDrawing.background))
  foreach($polygon in $studyDrawing.polygons){
    $points=[Drawing.PointF[]]@($polygon.points | ForEach-Object {[Drawing.PointF]::new([float]$_.x,[float]$_.y)})
    $brush=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($polygon.fill))
    try {$studyGraphics.FillPolygon($brush,$points)} finally {$brush.Dispose()}
  }
  foreach($line in $studyDrawing.lines){
    $points=[Drawing.PointF[]]@($line.points | ForEach-Object {[Drawing.PointF]::new([float]$_.x,[float]$_.y)})
    $pen=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml($line.stroke),[float]$line.width)
    try {$studyGraphics.DrawLines($pen,$points)} finally {$pen.Dispose()}
  }
  foreach($label in $studyDrawing.text){
    $brush=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($label.color))
    $font=[Drawing.Font]::new('Georgia',[float]$label.size,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
    try {$studyGraphics.DrawString($label.value,$font,$brush,[float]$label.x,([float]$label.y-[float]$label.size*.95))} finally {$font.Dispose();$brush.Dispose()}
  }
  $studyBitmap.Save((Join-Path $PSScriptRoot 'six-regions.png'),[Drawing.Imaging.ImageFormat]::Png)
} finally {$studyGraphics.Dispose();$studyBitmap.Dispose()}
