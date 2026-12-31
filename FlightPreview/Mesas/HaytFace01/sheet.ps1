# Puts pictures side by side. .\sheet.ps1 OUT.jpg COLUMNS WIDTH "pic1=label" "pic2=label" ...
$out=$args[0]; $cols=[int]$args[1]; $w=[int]$args[2]; $it=$args[3..($args.Count-1)]
Add-Type -AssemblyName System.Drawing
$ims=@(); foreach($a in $it){ $p,$cap=$a -split '=',2; $i=[Drawing.Image]::FromFile((Resolve-Path $p).Path); $ims+=,@($i,$cap,[int]($i.Height*$w/$i.Width)) }
$bar=if(($ims | Where-Object { $_[1] }).Count){44}else{0}; $h=($ims | ForEach-Object { $_[2] } | Measure-Object -Maximum).Maximum+$bar; $rows=[Math]::Ceiling($ims.Count/$cols); $g=8
$B=New-Object Drawing.Bitmap ([int]($cols*$w+($cols-1)*$g)),([int]($rows*$h+($rows-1)*$g)); $cv=[Drawing.Graphics]::FromImage($B); $cv.InterpolationMode='HighQualityBicubic'; $cv.TextRenderingHint='AntiAliasGridFit'; $cv.Clear([Drawing.Color]::FromArgb(24,24,26))
$f=New-Object Drawing.Font 'Segoe UI',18; $br=New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(235,235,235)); $sf=New-Object Drawing.StringFormat; $sf.Alignment='Center'; $sf.LineAlignment='Center'
for($k=0;$k -lt $ims.Count;$k++){ $x=($k%$cols)*($w+$g); $y=[Math]::Floor($k/$cols)*($h+$g); $cv.DrawImage($ims[$k][0],$x,$y+$bar,$w,$ims[$k][2]); if($ims[$k][1]){ $cv.DrawString($ims[$k][1],$f,$br,(New-Object Drawing.RectangleF $x,$y,$w,$bar),$sf) } }
$enc=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }; $ep=New-Object Drawing.Imaging.EncoderParameters 1; $ep.Param[0]=New-Object Drawing.Imaging.EncoderParameter ([Drawing.Imaging.Encoder]::Quality),([long]92)
$full=if([IO.Path]::IsPathRooted($out)){$out}else{Join-Path (Get-Location) $out}; $B.Save($full,$enc,$ep); "$full $($B.Width)x$($B.Height)"; $cv.Dispose(); $B.Dispose(); $ims | ForEach-Object { $_[0].Dispose() }


