param(
  [Parameter(Mandatory=$true)][string]$GameDir,
  [switch]$Preview
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath $PSScriptRoot).Path
$game=(Resolve-Path -LiteralPath $GameDir).Path
if(!(Test-Path -LiteralPath (Join-Path $game 'Graveyard Keeper.exe'))){throw 'Graveyard Keeper.exe not found.'}
$plugins=(Resolve-Path -LiteralPath (Join-Path $game 'BepInEx\plugins')).Path
function Inside([string]$base,[string]$path,[bool]$existing=$true){
  $prefix=(Resolve-Path -LiteralPath $base).Path.TrimEnd('\')+'\'
  $p=if($existing){(Resolve-Path -LiteralPath $path).Path}else{[IO.Path]::GetFullPath($path)}
  if(-not $p.StartsWith($prefix,[StringComparison]::OrdinalIgnoreCase)){throw 'Unexpected path outside allowed folder.'}
  if($existing -and ((Get-Item -LiteralPath $p).Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Unexpected symbolic link or junction.'}
  return $p
}
$entries=Get-Content -LiteralPath (Join-Path $root 'manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$result=foreach($m in $entries){
  $status='Skipped'
  if($m.mod -notmatch '^[A-Za-z0-9]+$' -or $m.dll -ne ($m.mod+'.dll') -or $m.en -ne ($m.mod+'.en.json') -or $m.bg -ne ($m.mod+'.bg.json')){throw 'Malformed manifest.'}
  $folder=Inside $plugins (Join-Path $plugins $m.mod) $false
  if(!(Test-Path -LiteralPath (Join-Path $folder $m.dll))){$status='Not installed'}
  else {
    $folder=Inside $plugins $folder
    $langPath=Join-Path $folder 'lang'
    if(!(Test-Path -LiteralPath (Join-Path $langPath $m.en))){$status='No compatible English file'}
    else{
      $lang=Inside $folder $langPath
      $en=Inside $lang (Join-Path $lang $m.en)
      if((Get-FileHash -LiteralPath $en).Hash -ne $m.en_sha256){$status='Source changed; skipped'}
      else{
        $source=Inside $root (Join-Path $root ('mods\'+$m.mod+'\'+$m.bg))
        if((Get-FileHash -LiteralPath $source).Hash -ne $m.bg_sha256){throw 'Translation checksum mismatch.'}
        $target=Inside $lang (Join-Path $lang $m.bg) $false
        if(Test-Path -LiteralPath $target){
          $target=Inside $lang $target
          $status=if((Get-FileHash -LiteralPath $target).Hash -eq $m.bg_sha256){'Already installed'}else{'Different BG file; preserved'}
        }elseif($Preview){$status='Would install'}
        else{
          # Create only if absent, never replace user's own translation.
          [IO.File]::Copy($source,$target,$false)
          if((Get-FileHash -LiteralPath $target).Hash -ne $m.bg_sha256){throw 'Verification failed.'}
          $status='Installed'
        }
      }
    }
  }
  [pscustomobject]@{Mod=$m.mod;Version=$m.version;Keys=$m.keys;Status=$status}
}
$result | Format-Table -AutoSize