# Windows creator-side GUI; no console interaction or administrator elevation.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()
$engine=$PSScriptRoot
$root=Split-Path -Parent $engine
$form=New-Object Windows.Forms.Form
$form.Text='Run and Gun Recomp - Publication 1.0.0'
$form.Size=New-Object Drawing.Size(800,650)
$form.MinimumSize=$form.Size
$form.StartPosition='CenterScreen'
$form.Font=New-Object Drawing.Font('Segoe UI',10)
$form.BackColor=[Drawing.Color]::FromArgb(245,247,250)
function Label($text,$x,$y,$w,$h) {
 $l=New-Object Windows.Forms.Label; $l.Text=$text; $l.SetBounds($x,$y,$w,$h); $form.Controls.Add($l); return $l
}
function Button($text,$x,$y,$w,$h) {
 $b=New-Object Windows.Forms.Button; $b.Text=$text; $b.SetBounds($x,$y,$w,$h); $form.Controls.Add($b); return $b
}
$title=Label 'RUN AND GUN | Publication utilisateur' 20 15 740 36
$title.Font=New-Object Drawing.Font('Segoe UI',19,[Drawing.FontStyle]::Bold)
$null=Label 'Recompiled by LoVeMaKeRz - 1.0.0 - moteur V104 - diagnostic GPU - Windows x64' 22 55 740 27
$null=Label 'Dossier de la ROM de travail (rungun.zip)' 22 90 740 24
$rom=New-Object Windows.Forms.TextBox;$rom.SetBounds(22,118,595,27);$rom.Text=Join-Path $root 'roms';$form.Controls.Add($rom)
function HasRoms([string]$p){
 foreach($n in @('rungun.zip')){if(!(Test-Path -LiteralPath (Join-Path $p $n) -PathType Leaf)){return $false}}
 return $true
}
if(!(HasRoms $rom.Text)){
 $parent=Split-Path -Parent $root
 $siblings=@(Get-ChildItem -LiteralPath $parent -Directory -ErrorAction SilentlyContinue|Where-Object {$_.Name -like 'RunAndGun*' -and $_.FullName -ne $root}|Sort-Object LastWriteTime -Descending)
 foreach($s in $siblings){
  $candidates=@((Join-Path $s.FullName 'roms'))+@(Get-ChildItem -LiteralPath $s.FullName -Directory -ErrorAction SilentlyContinue|Where-Object {$_.Name -like 'RunAndGun*'}|ForEach-Object {Join-Path $_.FullName 'roms'})
  foreach($p in $candidates){if(HasRoms $p){$rom.Text=$p;break}}
  if(HasRoms $rom.Text){break}
 }
}
$romBtn=Button 'Parcourir...' 628 115 125 32
$null=Label 'Dossier de sortie du ZIP joueur' 22 156 740 24
$out=New-Object Windows.Forms.TextBox;$out.SetBounds(22,183,595,27);$out.Text=Join-Path $root 'PUBLICATION';$form.Controls.Add($out)
$outBtn=Button 'Parcourir...' 628 180 125 32
$start=Button 'CREER LE ZIP UTILISATEUR' 22 228 340 45
$start.BackColor=[Drawing.Color]::FromArgb(218,237,224)
$open=Button 'Publications' 370 228 120 45
$logsBtn=Button 'Logs' 495 228 100 45
$test=Button 'Tester le jeu' 600 228 153 45
$state=Label 'Pret. Les shaders sont recuperes automatiquement. Aucun fichier a recopier.' 22 287 730 45
$progress=New-Object Windows.Forms.ProgressBar;$progress.SetBounds(22,337,731,22);$progress.Minimum=0;$progress.Maximum=7;$form.Controls.Add($progress)
$log=New-Object Windows.Forms.TextBox;$log.Multiline=$true;$log.ReadOnly=$true;$log.ScrollBars='Vertical';$log.Font=New-Object Drawing.Font('Consolas',9);$log.SetBounds(22,371,731,205);$log.Anchor='Top,Bottom,Left,Right';$form.Controls.Add($log)
$script:proc=$null
$script:stampLog=$null
$script:errLog=$null
$script:isPlayTest=$false
function Pick($box) {
 $d=New-Object Windows.Forms.FolderBrowserDialog
 if(Test-Path -LiteralPath $box.Text -PathType Container){$d.SelectedPath=$box.Text}
 if($d.ShowDialog($form) -eq 'OK'){$box.Text=$d.SelectedPath}
 $d.Dispose()
}
function ShowError($msg){[void][Windows.Forms.MessageBox]::Show($form,$msg,'Publication',[Windows.Forms.MessageBoxButtons]::OK,[Windows.Forms.MessageBoxIcon]::Error)}
function OpenDir($path){try{New-Item -ItemType Directory -Force -Path $path|Out-Null;Invoke-Item -LiteralPath $path}catch{ShowError $_.Exception.Message}}
$romBtn.Add_Click({Pick $rom});$outBtn.Add_Click({Pick $out});$open.Add_Click({OpenDir $out.Text});$logsBtn.Add_Click({OpenDir (Join-Path $root 'publication_logs')})
function FindToolchain {
 $candidates=@($env:RUNGUN_MSYS2_ROOT,(Join-Path $env:SystemDrive 'msys64'),'C:\msys64')
 foreach($key in @('HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*','HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*','HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*')){
   $candidates+=@(Get-ItemProperty $key -ErrorAction SilentlyContinue|Where-Object {$_.DisplayName -like '*MSYS2*'}|ForEach-Object {$_.InstallLocation})
 }
 foreach($path in $candidates){
   if(!$path){continue};$bin=Join-Path $path 'ucrt64\bin';$gcc=Join-Path $bin 'gcc.exe';$py=Join-Path $bin 'python.exe'
   if((Test-Path -LiteralPath $gcc -PathType Leaf) -and (Test-Path -LiteralPath $py -PathType Leaf) -and ((Test-Path -LiteralPath (Join-Path $bin 'glslang.exe')) -or (Test-Path -LiteralPath (Join-Path $bin 'glslangValidator.exe')))){return $bin}
 }
 return $null
}
# Quote all Win32 argv fields including trailing backslashes (no shell interpolation).
function Quote([string]$s){return '"'+($s -replace '(\\*)"','$1$1\"' -replace '(\\+)$','$1$1')+'"'}
function ReadLog($path) {
 if(!(Test-Path -LiteralPath $path)){return ''}
 try {
  $f=[IO.File]::Open($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::ReadWrite)
  try {$r=New-Object IO.StreamReader($f,[Text.Encoding]::UTF8);try{return $r.ReadToEnd()}finally{$r.Dispose()}}finally{$f.Dispose()}
 }catch{return ''}
}
$timer=New-Object Windows.Forms.Timer;$timer.Interval=500
$timer.Add_Tick({
 if(!$script:proc){return}
 $text=(ReadLog $script:stampLog)+"`r`n"+(ReadLog $script:errLog)
 if($text.Length -gt 50000){$text=$text.Substring($text.Length-50000)}
 if($log.Text -ne $text){$log.Text=$text;$log.SelectionStart=$log.TextLength;$log.ScrollToCaret()}
 $matches=[regex]::Matches($text,'(?m)^([1-7])/7 - (.+)$');if($matches.Count){$m=$matches[$matches.Count-1];$progress.Value=[int]$m.Groups[1].Value-1;$state.Text=$m.Value}
 if($script:proc.HasExited){
   $timer.Stop();$code=$script:proc.ExitCode;$script:proc.Dispose();$script:proc=$null
   $start.Enabled=$true;$test.Enabled=$true;$romBtn.Enabled=$true;$outBtn.Enabled=$true;$rom.Enabled=$true;$out.Enabled=$true
   if($script:isPlayTest){
     $script:isPlayTest=$false
     if($code -eq 0){$state.Text='Test joueur termine normalement.'}else{$state.Text='Echec du test joueur.';ShowError ('Le test du jeu a echoue (code '+$code+'). Consulte les logs.')}
   }elseif($code -eq 0 -and $text -match '(?m)^ZIP cree : (.+)\s*$'){
     $progress.Value=7;$state.Text='ZIP candidat cree et teste. Le bouton Tester le jeu lance une copie privee.'
     [void][Windows.Forms.MessageBox]::Show($form,'Archive creee et testee. Utilise Tester le jeu pour jouer avec le vrai EXE avant diffusion.','Succes');OpenDir $out.Text
   }else{$state.Text='Echec - voir les logs.';ShowError ('La validation a echoue (code '+$code+'). Le detail de l''etape en echec figure dans la zone de logs. Les ROM et les sauvegardes restent intactes.')}
 }
})
$start.Add_Click({
 try{
   foreach($n in @('rungun.zip')){if(!(Test-Path -LiteralPath (Join-Path $rom.Text $n) -PathType Leaf)){throw "ZIP manquant : $n"}}
   $bin=FindToolchain;if(!$bin){throw 'MSYS2 UCRT64, GCC, Python ou glslang introuvable. Installe les prerequis de compilation indiques dans README.md. Aucun outil ne sera requis par le joueur.'}
   $pydir=Join-Path $bin 'python.exe';$gcc=Join-Path $bin 'gcc.exe'
   $ld=Join-Path $root 'publication_logs';New-Item -ItemType Directory -Force -Path $ld|Out-Null
   $stamp=Get-Date -Format 'yyyyMMdd_HHmmss_fff';$script:stampLog=Join-Path $ld ('publication_'+$stamp+'.log');$script:errLog=Join-Path $ld ('publication_'+$stamp+'_stderr.log')
   $env:PATH=$bin+';'+$env:PATH;$env:PYTHONUTF8='1';$env:PYTHONUNBUFFERED='1'
   $arguments=@((Join-Path $engine 'publish_v100.py'),'--cc',$gcc,'--roms',$rom.Text,'--out',$out.Text)|ForEach-Object {Quote $_}
   $script:proc=Start-Process -FilePath $pydir -ArgumentList ($arguments -join ' ') -WorkingDirectory $engine -WindowStyle Hidden -RedirectStandardOutput $script:stampLog -RedirectStandardError $script:errLog -PassThru
   $null=$script:proc.Handle;$start.Enabled=$false;$test.Enabled=$false;$romBtn.Enabled=$false;$outBtn.Enabled=$false;$rom.Enabled=$false;$out.Enabled=$false;$progress.Value=0;$state.Text='Preparation en cours...';$log.Clear();$timer.Start()
 }catch{ShowError $_.Exception.Message}
})
$test.Add_Click({
 try{
   if(!(Test-Path -LiteralPath (Join-Path $rom.Text 'rungun.zip') -PathType Leaf)){throw 'rungun.zip manquant dans le dossier ROM de travail.'}
   $bin=FindToolchain;if(!$bin){throw 'Python de publication introuvable.'}
   $d=New-Object Windows.Forms.OpenFileDialog;$d.Filter='ZIP utilisateur 1.0.0 (*.zip)|*.zip';$d.Title='Choisir le ZIP utilisateur cree';$d.InitialDirectory=$out.Text
   if($d.ShowDialog($form) -ne 'OK'){$d.Dispose();return};$zip=$d.FileName;$d.Dispose()
   $ld=Join-Path $root 'publication_logs';New-Item -ItemType Directory -Force -Path $ld|Out-Null
   $stamp=Get-Date -Format 'yyyyMMdd_HHmmss_fff';$script:stampLog=Join-Path $ld ('test_joueur_'+$stamp+'.log');$script:errLog=Join-Path $ld ('test_joueur_'+$stamp+'_stderr.log')
   $arguments=@((Join-Path $engine 'publish_v100.py'),'--play-test',$zip,'--roms',$rom.Text)|ForEach-Object {Quote $_}
   $env:PYTHONUTF8='1';$env:PYTHONUNBUFFERED='1'
   $script:proc=Start-Process -FilePath (Join-Path $bin 'python.exe') -ArgumentList ($arguments -join ' ') -WorkingDirectory $engine -WindowStyle Hidden -RedirectStandardOutput $script:stampLog -RedirectStandardError $script:errLog -PassThru
   $null=$script:proc.Handle;$script:isPlayTest=$true;$start.Enabled=$false;$test.Enabled=$false;$romBtn.Enabled=$false;$outBtn.Enabled=$false;$rom.Enabled=$false;$out.Enabled=$false;$state.Text='Test prive du vrai EXE joueur en cours...';$log.Clear();$timer.Start()
 }catch{ShowError $_.Exception.Message}
})
$form.Add_FormClosing({param($sender,$e)if($script:proc -and !$script:proc.HasExited){$e.Cancel=$true;[void][Windows.Forms.MessageBox]::Show($form,'La publication est en cours. Laisse la validation se terminer.','Publication')}})
[void]$form.ShowDialog();$timer.Dispose();$form.Dispose()
