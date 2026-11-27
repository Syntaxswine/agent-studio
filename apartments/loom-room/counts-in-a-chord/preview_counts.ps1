# Personal figure only; short-lived GDI objects are disposed and no window opens.
Add-Type -AssemblyName System.Drawing
$data = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'results\report.json') -Raw | ConvertFrom-Json
$boundsData = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'results\bound-analysis.json') -Raw | ConvertFrom-Json
$phase = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'results\phase-and-information.json') -Raw | ConvertFrom-Json
$canvas = [Drawing.Bitmap]::new(1440,1050)
$g = [Drawing.Graphics]::FromImage($canvas)
$g.SmoothingMode = [Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$owned = [Collections.Generic.List[IDisposable]]::new()
function Brush($color) { $b=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($color)); $owned.Add($b); return $b }
function Pen($color,$width=1) { $p=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml($color),$width);$owned.Add($p);return $p }
function Font($size,$bold=$false) { $style=if($bold){[Drawing.FontStyle]::Bold}else{[Drawing.FontStyle]::Regular};$f=[Drawing.Font]::new('Segoe UI',$size,$style);$owned.Add($f);return $f }
$ink=Brush '#e2e9ee';$muted=Brush '#a9b8c8';$gold=Brush '#efd18b';$teal=Brush '#8dcdd0';$panel=Brush '#182637';$violet=Brush '#c5a3dd';$grid=Pen '#384c61';$signal=Pen '#8dcdd0' 3;$bound=Pen '#c5a3dd' 3;$threshold=Pen '#efd18b' 2;$refined=Pen '#b6cd90' 3;$refinedInk=Brush '#b6cd90'
$small=Font 11;$body=Font 13;$heading=Font 17 $true;$title=Font 25
function Text($text,$x,$y,$font=$body,$brush=$ink) { $g.DrawString([string]$text,$font,$brush,[single]$x,[single]$y) }
function Wrap($text,$x,$y,$width,$height,$font=$body,$brush=$ink) { $g.DrawString([string]$text,$font,$brush,[Drawing.RectangleF]::new($x,$y,$width,$height)) }
function X($bits) { return 95 + ($bits-2)/14*750 }
function Y($value) { return 590 - ([Math]::Log10($value)+6)/8*385 }
try {
  $g.Clear([Drawing.ColorTranslator]::FromHtml('#0d1724'))
  Text 'Counts in a chord' 30 20 $title $gold
  Text 'A finite seven-frequency bank: preserving multiplicity, discarding graph structure' 32 72 $body $muted
  $g.FillRectangle($panel,25,125,865,505)
  Text 'Quantization error and coherent decoding bounds' 48 141 $heading
  foreach($value in @(100,1,0.01,0.0001,0.000001)) {
    $yy=Y $value;$g.DrawLine($grid,95,[single]$yy,845,[single]$yy)
    Text ('{0:g}' -f $value) 43 ($yy-10) $small $muted
  }
  foreach($bits in @(2,4,6,8,12,16)) { Text $bits ((X $bits)-7) 598 $small $muted }
  Text 'symmetric signed quantizer bits / logarithmic count-error axis' 178 654 $small $muted
  $measured=[Collections.Generic.List[Drawing.PointF]]::new();$bounds=[Collections.Generic.List[Drawing.PointF]]::new()
  foreach($row in $data.quantization_sweep) {
    $xx=X $row.bits;$yy=Y $row.max_count_error;$yb=Y $row.uniform_quantization_count_bound
    $measured.Add([Drawing.PointF]::new($xx,$yy));$bounds.Add([Drawing.PointF]::new($xx,$yb))
    $g.FillEllipse($teal,[single]($xx-4),[single]($yy-4),8,8)
  }
  $g.DrawLines($signal,$measured.ToArray());$g.DrawLines($bound,$bounds.ToArray())
  $refinedPoints=[Collections.Generic.List[Drawing.PointF]]::new()
  foreach($row in $boundsData.bounds){$refinedPoints.Add([Drawing.PointF]::new((X $row.bits),(Y $row.sharpened_bound)))}
  $g.DrawLines($refined,$refinedPoints.ToArray())
  $thresholdY=Y 0.5;$g.DrawLine($threshold,95,[single]$thresholdY,845,[single]$thresholdY)
  Text '0.5 rounding threshold' 595 ($thresholdY-26) $small $gold
  Text 'worst measured, 64 spectra' 110 180 $small $teal
  Text 'simple bound' 420 180 $small $violet
  Text 'sharpened bound' 630 180 $small $refinedInk
  $g.FillRectangle($panel,915,125,500,505)
  Text 'Saved WAV checks' 938 142 $heading
  Text '8 / 8 histograms recovered' 940 185 $body $teal
  Text '40 / 40 offset windows recovered' 940 214 $body $teal
  Text ('16-bit max count residual: {0:E2}' -f $phase.max_count_residual) 940 250 $small
  Text ('coherent-basis residual: {0:E2}' -f $phase.gram_max_error) 940 274 $small
  Text 'Period  →  frequency / Hz' 940 315 $body $gold
  $rowY=351
  foreach($property in $data.bank_hz.PSObject.Properties) { Text ('{0,3}  →  {1,3}' -f $property.Name,$property.Value) 955 $rowY $body;$rowY+=31 }
  Text '7-bit model bound: 0.4042 < 0.5' 940 592 $small $refinedInk
  $g.FillRectangle($panel,25,700,440,315)
  Text 'A quiet spectrum can disappear' 45 720 $heading
  Wrap 'At 4 bits, one of 64 test histograms failed: period 12 × 1 and period 180 × 2 rounded back to all zeros.' 47 764 395 85 $body
  Wrap 'The first nonzero quantizer level begins at amplitude 1/14 ≈ 0.0714. This mix peaks near 0.075, leaving few nonzero samples.' 47 855 395 110 $body $muted
  $g.FillRectangle($panel,485,700,450,315)
  Text 'Absolute scale survives' 505 720 $heading
  Wrap 'A: one fixed point + one long cycle. B: two of each. Normalized voice weights are identical; fixed gain preserves their different counts.' 507 764 402 95 $body
  $g.FillRectangle($teal,525,887,110,34);$g.FillRectangle($violet,525,938,220,34)
  Text 'A: 2 cycles' 648 888 $body
  Text 'B: 4 cycles' 758 939 $body
  $g.FillRectangle($panel,955,700,460,315)
  Text 'Graph structure still disappears' 975 720 $heading
  Text 'Star:  1 → 0, 2 → 0, 3 → 0' 978 770 $body
  Text 'Chain:  3 → 2 → 1 → 0' 978 808 $body
  Wrap 'Both have one fixed point at 0. Their tail depths differ, but their encoded WAV bytes are identical. This is a histogram experiment.' 978 856 410 110 $body $muted
  Text 'The Loom Room / Counts in a Chord. Eight input histograms plus two graph-collision tones. No audition or playback service.' 30 1024 $small $muted
  $canvas.Save((Join-Path $PSScriptRoot 'results\study.png'),[Drawing.Imaging.ImageFormat]::Png)
} finally { foreach($item in $owned){$item.Dispose()};$g.Dispose();$canvas.Dispose() }
