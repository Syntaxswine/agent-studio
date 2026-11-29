# Original finite-graph illustration; source is the exact local integer study.
param([string]$OutputPath = (Join-Path $PSScriptRoot 'outputs/cycle-silhouette.png'))
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$studyData = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'outputs/forget-labels.json') | ConvertFrom-Json
$bitmap = [Drawing.Bitmap]::new(1500,710)
$graphics = [Drawing.Graphics]::FromImage($bitmap)
$owned = [Collections.Generic.List[IDisposable]]::new()
function Brush([string]$hex) { $b = [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($hex)); $owned.Add($b); return $b }
function Font([single]$size,[Drawing.FontStyle]$style = [Drawing.FontStyle]::Regular) { $f = [Drawing.Font]::new('Segoe UI',$size,$style,[Drawing.GraphicsUnit]::Pixel); $owned.Add($f); return $f }
try {
 $graphics.SmoothingMode = [Drawing.Drawing2D.SmoothingMode]::AntiAlias
 $graphics.TextRenderingHint = [Drawing.Text.TextRenderingHint]::AntiAliasGridFit
 $graphics.Clear([Drawing.ColorTranslator]::FromHtml('#172b34'))
 $ink = Brush '#edf3ed'; $muted = Brush '#c2d2d6'; $gold = Brush '#efbd77'; $panel = Brush '#203b46'; $node = Brush '#365b6a'; $one = Brush '#805b36'; $zero = Brush '#306f70'
 $title = Font 36 ([Drawing.FontStyle]::Bold); $subtitle = Font 19; $heading = Font 27 ([Drawing.FontStyle]::Bold); $label = Font 18; $number = Font 21 ([Drawing.FontStyle]::Bold); $small = Font 16
 $graphics.DrawString('Same cycles, different trees',$title,$ink,45,27)
 $graphics.DrawString('Multiplication modulo 8. Both maps have just the fixed cycle at zero. Their incoming trees differ.',$subtitle,$muted,47,83)
 $edge = [Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#9bb4bc'),2.3);$owned.Add($edge)
 $arrow = [Drawing.Drawing2D.AdjustableArrowCap]::new(4,5,$true);$owned.Add($arrow);$edge.CustomEndCap = $arrow
 $border = [Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#7e9ca6'),1.7);$owned.Add($border)
 $positions = @(
  @{0=@(70,390);4=@(210,390);2=@(350,292);6=@(350,488);1=@(490,245);5=@(490,340);3=@(490,435);7=@(490,530)},
  @{0=@(70,390);2=@(210,235);4=@(210,390);6=@(210,545);1=@(350,245);3=@(350,340);5=@(350,435);7=@(350,530)}
 )
 for($index=0;$index -lt 2;$index++) {
  $offset = 45 + 730*$index
  $entry = @($studyData.examples | Where-Object multiplier -eq @(2,4)[$index])[0]
  $graphics.FillRectangle($panel,$offset,126,680,478)
  $graphics.DrawString(('a = {0}  mod 8' -f $entry.multiplier),$heading,$ink,$offset+23,142)
  $graphics.DrawString(('periodic states C = 1    depth-one states D1 = {0}' -f $entry.one_step_states),$label,$gold,$offset+23,182)
  for($depth=0;$depth -lt 4;$depth++) { $count=0;if($entry.depths.PSObject.Properties.Name -contains [string]$depth){$count=$entry.depths.([string]$depth)};$graphics.DrawString(('depth {0}: {1}' -f $depth,$count),$small,$muted,$offset+35+140*$depth,570) }
  for($vertex=1;$vertex -lt 8;$vertex++) {
   $target=[int]$entry.successor[$vertex];$a=$positions[$index][$vertex];$b=$positions[$index][$target]
   $dx=[double]($b[0]-$a[0]);$dy=[double]($b[1]-$a[1]);$length=[Math]::Sqrt($dx*$dx+$dy*$dy)
   $graphics.DrawLine($edge,[single]($offset+$a[0]+$dx/$length*23),[single]($a[1]+$dy/$length*23),[single]($offset+$b[0]-$dx/$length*25),[single]($b[1]-$dy/$length*25))
  }
  $cx=$offset+70;$cy=390
  $graphics.DrawBezier($edge,[single]($cx-12),[single]($cy-18),[single]($cx-72),[single]($cy-100),[single]($cx+28),[single]($cy-100),[single]($cx+12),[single]($cy-18))
  for($vertex=0;$vertex -lt 8;$vertex++) {
   $xy=$positions[$index][$vertex];$x=$offset+$xy[0];$y=$xy[1];$fill=$node
   if($vertex -eq 0){$fill=$zero}elseif($entry.successor[$vertex] -eq 0){$fill=$one}
   $graphics.FillEllipse($fill,$x-23,$y-23,46,46);$graphics.DrawEllipse($border,$x-23,$y-23,46,46)
   $text=[string]$vertex;$measure=$graphics.MeasureString($text,$number);$graphics.DrawString($text,$number,$ink,[single]($x-$measure.Width/2),[single]($y-$measure.Height/2))
  }
 }
 $graphics.DrawString('The missing count recovers the kernel size:  d = 1 + D1 / C',$heading,$ink,47,625)
 $graphics.DrawString('Here d is 2 on the left and 4 on the right. For cyclic multiplier maps, (N, cycle counts, D1) determines the full unlabelled graph.',$small,$muted,49,670)
 $bitmap.Save($OutputPath,[Drawing.Imaging.ImageFormat]::Png)
 $hashStream = [IO.File]::OpenRead($OutputPath)
 $hashAlgorithm = [Security.Cryptography.SHA256]::Create()
 try { $hexHash = ([BitConverter]::ToString($hashAlgorithm.ComputeHash($hashStream))).Replace('-','').ToLowerInvariant() } finally { $hashStream.Dispose();$hashAlgorithm.Dispose() }
 Write-Output ([PSCustomObject]@{Path=$OutputPath;SHA256=$hexHash})
} finally {
 foreach($resource in $owned){$resource.Dispose()}
 $graphics.Dispose();$bitmap.Dispose()
}
