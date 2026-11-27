# Separate personal coherence figure, no interactive window.
Add-Type -AssemblyName System.Drawing
$data=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'results\coherence.json') -Raw | ConvertFrom-Json
$bitmap=[Drawing.Bitmap]::new(1100,650);$g=[Drawing.Graphics]::FromImage($bitmap)
$g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$owned=[Collections.Generic.List[IDisposable]]::new()
function Brush($hex){$b=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($hex));$owned.Add($b);return $b}
function Font($size,$bold=$false){$style=if($bold){[Drawing.FontStyle]::Bold}else{[Drawing.FontStyle]::Regular};$f=[Drawing.Font]::new('Segoe UI',$size,$style);$owned.Add($f);return $f}
$ink=Brush '#e2e9ee';$muted=Brush '#a9b8c8';$dark=Brush '#102131';$gold=Brush '#efd18b';$good=Brush '#8dcdd0';$poor=Brush '#d69da7';$middle=Brush '#d7c7a0'
$title=Font 23;$body=Font 13;$cellFont=Font 19 $true;$small=Font 11
function Text($value,$x,$y,$font=$body,$brush=$ink){$g.DrawString([string]$value,$font,$brush,[single]$x,[single]$y)}
try {
  $g.Clear([Drawing.ColorTranslator]::FromHtml('#0d1724'))
  Text 'When coherence breaks' 30 20 $title $gold
  Text 'Exact histogram recoveries out of eight / original PCM unchanged' 32 72 $body $muted
  $windows=@(0.02,0.1,0.5,1.0);$factors=@(0.998,0.999,1.0,1.001,1.002)
  for($col=0;$col -lt 5;$col++){Text ('{0:+0.0;-0.0;0.0}%' -f (($factors[$col]-1)*100)) (216+168*$col) 136 $body}
  for($row=0;$row -lt 4;$row++){
    Text ('{0:0.00} s' -f $windows[$row]) 70 (195+79*$row) $body
    for($col=0;$col -lt 5;$col++){
      $result=$data.rows | Where-Object { $_.window_seconds -eq $windows[$row] -and $_.declared_rate_factor -eq $factors[$col] }
      $brush=if($result.exact_recoveries -eq 8){$good}elseif($result.exact_recoveries -ge 4){$middle}else{$poor}
      $x=190+168*$col;$y=180+79*$row
      $g.FillRectangle($brush,$x,$y,154,65)
      Text ($result.exact_recoveries.ToString()+' / 8') ($x+40) ($y+15) $cellFont $dark
    }
  }
  Text 'Nominal declared-rate error (integer analysis rate rounded)' 260 519 $body $muted
  Text 'Rows: analysis window duration. One correct coherent second has count residual about 2.24e-5.' 35 568 $small
  Text 'Longer integration can magnify a wrong clock. These eight examples are not a robustness guarantee.' 35 598 $small $muted
  $bitmap.Save((Join-Path $PSScriptRoot 'results\coherence.png'),[Drawing.Imaging.ImageFormat]::Png)
}finally{foreach($item in $owned){$item.Dispose()};$g.Dispose();$bitmap.Dispose()}
