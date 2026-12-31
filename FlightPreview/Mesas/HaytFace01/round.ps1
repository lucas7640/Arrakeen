# One full round after people.py, sculpt.py or groom.py were changed. .\round.ps1 -tag e1 [-lod hero]
param([string]$tag,[string]$lod='hero')
$b='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; $n=$PSScriptRoot; $w="$n\work"
& "$n\head.ps1" -tag $tag 2>&1 | Select-String 'CONTROL|EYES|MARK (nose base|mouth|upper|lower)|height 0|Error|missing'
& $b -b --factory-startup "$w\bald_$tag.blend" --python-exit-code 1 --python "$n\sculpt.py" -- "$w\bare_$tag.blend" 2>&1 | Select-String 'SCULPT saved|Error|line '
$env:HAIR_STYLE='Hayt mix'; & $b -b --factory-startup "$w\bare_$tag.blend" --python-exit-code 1 --python "$n\groom.py" -- "$w\hair_$tag.blend" full $lod 2>&1 | Select-String 'STRANDS \d|BEARD|GROOM|Error|line '; Remove-Item Env:HAIR_STYLE
