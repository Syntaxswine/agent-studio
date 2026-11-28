# Optional native PNG rendering of the original exact-bin study; no window/service.
Add-Type -AssemblyName System.Drawing
$r=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'results\report.json') -Raw | ConvertFrom-Json
$rows=Import-Csv -LiteralPath (Join-Path $PSScriptRoot 'results\bins.csv')
$canvas=[Drawing.Bitmap]::new(1440,960);$g=[Drawing.Graphics]::FromImage($canvas)
$g.SmoothingMode=[Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$owned=[Collections.Generic.List[IDisposable]]::new()
function Brush($hex){$b=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($hex));$owned.Add($b);return $b}
function Pen($hex,$width=1){$p=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml($hex),$width);$owned.Add($p);return $p}
function Font($size){$f=[Drawing.Font]::new('Segoe UI',$size);$owned.Add($f);return $f}
$ink=Brush '#dce6ed';$muted=Brush '#a9b8c8';$gold=Brush '#efd18b';$panel=Brush '#182637';$teal=Brush '#8dcdd0';$dark=Brush '#102131'
$grid=Pen '#34485c';$curve=Pen '#8dcdd0' 2.5;$a=Brush '#82bec4';$b=Brush '#688fa3';$selected=Brush '#c4ab74'
$title=Font 23;$heading=Font 15;$body=Font 12;$small=Font 10
function Text($value,$x,$y,$font=$body,$brush=$ink){$g.DrawString([string]$value,$font,$brush,[single]$x,[single]$y)}
function X($p){90+[Math]::Log10($p)/6*805}
function Y($f){575-[Math]::Log10($f)/[Math]::Log10(600)*370}
try {
  $g.Clear([Drawing.ColorTranslator]::FromHtml('#0d1724'))
  Text 'Where rounded pitches merge' 30 15 $title $gold
  Text 'Exact integer bins for round(523.25 / cube-root(period))' 32 64 $body $muted
  $g.FillRectangle($panel,25,120,900,515);$g.FillRectangle($panel,950,120,465,515)
  Text 'One million periods, a much smaller pitch alphabet' 50 137 $heading
  foreach($p in @(1,10,100,1000,10000,100000,1000000)){
    $xx=X $p;$g.DrawLine($grid,[single]$xx,190,[single]$xx,575)
    Text ($p.ToString('N0',[Globalization.CultureInfo]::InvariantCulture)) ($xx-24) 590 $small $muted
  }
  foreach($f in @(5,10,50,100,500)){
    $yy=Y $f;$g.DrawLine($grid,90,[single]$yy,895,[single]$yy);Text $f 52 ($yy-9) $small $muted
  }
  $points=[Collections.Generic.List[Drawing.PointF]]::new()
  foreach($row in $rows){
    if([int]$row.hz -le 0){continue}
    $points.Add([Drawing.PointF]::new((X ([double]$row.first)),(Y ([int]$row.hz))))
    $points.Add([Drawing.PointF]::new((X ([double]$row.last)),(Y ([int]$row.hz))))
  }
  $g.DrawLines($curve,$points.ToArray())
  Text 'period (log axis); rounded Hz on the vertical log axis' 270 617 $small $muted
  Text 'The declared seven-period bank' 975 137 $heading
  $yy=183
  foreach($period in @(1,2,4,6,12,45,180)){
    $hz=$r.selected_bank.PSObject.Properties[[string]$period].Value
    Text ('{0,3}  →  {1,3} Hz' -f $period,$hz) 987 $yy $body;$yy+=34
  }
  Text 'Seven different pitches within this bank.' 975 450 $body $teal
  Text ('1,000,000 periods use '+$rows.Count+' pitches.') 975 484 $body
  Text ('First zero-Hz period: '+([long]$r.first_zero_period).ToString('N0',[Globalization.CultureInfo]::InvariantCulture)) 975 518 $small $muted
  Text 'Unique within a chosen bank is a local property.' 975 565 $small $gold
  Text 'Zoom: periods 160 through 210' 35 660 $heading $gold
  foreach($row in $rows){
    $first=[Math]::Max(160,[long]$row.first);$last=[Math]::Min(210,[long]$row.last)
    if($first -gt $last){continue}
    $xx=70+($first-160)*25;$width=($last-$first+1)*25
    $brush=if([int]$row.hz -eq 93){$selected}elseif([int]$row.hz%2){$a}else{$b}
    $g.FillRectangle($brush,[single]$xx,720,[single]($width-2),100)
    Text ($row.hz+' Hz') ($xx+$width/2-23) 737 $body $dark
    Text ($first.ToString()+'-'+$last.ToString()) ($xx+$width/2-29) 774 $small $dark
  }
  foreach($period in @(180,181)){$g.FillRectangle($gold,(71+($period-160)*25),823,22,8)}
  Text '180 and 181 share the 93 Hz bin. The pitch alone cannot tell those periods apart.' 35 849 $body
  Text 'Integer boundaries are exact. The curve is a finite diagram; no audio/channel robustness is claimed.' 35 886 $small $muted
  Text 'The Loom Room / original mathematical study' 35 919 $small $muted
  $canvas.Save((Join-Path $PSScriptRoot 'results\study.png'),[Drawing.Imaging.ImageFormat]::Png)
}finally{foreach($value in $owned){$value.Dispose()};$g.Dispose();$canvas.Dispose()}
