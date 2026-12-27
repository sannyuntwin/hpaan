# Downloads the real positions of buildings and trees around Hpa-An (open data, free to use).
#   Buildings: Microsoft Global ML Building Footprints
#   Trees:     ESA WorldCover 2021 (CC BY 4.0)
# Run from the project folder:
#   powershell -ExecutionPolicy Bypass -File game\get_real_positions.ps1
param([string]$Links = '', [string]$Cover = 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N15E096_Map.tif')
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
$root = Split-Path -Parent $PSScriptRoot
$out = Join-Path (Join-Path $root 'mapdata') 'real'
New-Item -ItemType Directory -Force $out | Out-Null
Set-Content -Path (Join-Path $out '.gitignore') -Value '*' -Encoding ASCII
$tiles = '132201232', '132201233'

Add-Type -TypeDefinition @'
using System; using System.IO; using System.IO.Compression; using System.Globalization;
public static class HpaanCut {
  // keep only the buildings inside the map of the game
  public static int[] Cut(string gz, StreamWriter w) {
    int all = 0, kept = 0;
    using (FileStream f = File.OpenRead(gz)) using (GZipStream z = new GZipStream(f, CompressionMode.Decompress)) using (StreamReader r = new StreamReader(z)) {
      string s;
      while ((s = r.ReadLine()) != null) {
        int i = s.IndexOf("coordinates"); if (i < 0) continue; all++;
        i = s.IndexOfAny("-0123456789".ToCharArray(), i); if (i < 0) continue;
        int c = s.IndexOf(',', i); if (c < 0) continue; int e = s.IndexOf(']', c); if (e < 0) continue;
        double lon, lat; string b = s.Substring(c + 1, e - c - 1); int k = b.IndexOf(','); if (k >= 0) b = b.Substring(0, k);
        if (!double.TryParse(s.Substring(i, c - i).Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out lon)) continue;
        if (!double.TryParse(b.Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out lat)) continue;
        if (lon > 97.48 && lon < 97.77 && lat > 16.72 && lat < 16.99) { w.Write(s); w.Write('\n'); kept++; }
      }
    }
    return new int[] { all, kept };
  }
}
'@

$ok = $true
try {
    Write-Host '1 of 2: buildings. Looking for the newest list...'
    $try = @()
    if ($Links) { $try += $Links } else {
        try {
            $md = (Invoke-WebRequest -UseBasicParsing 'https://raw.githubusercontent.com/microsoft/GlobalMLBuildingFootprints/main/README.md').Content
            $try += [regex]::Matches($md, 'https://[^\s\)\]"''<>`]+dataset-links\.csv') | ForEach-Object { $_.Value }
        } catch { }
        $try += 'https://bfppub.blob.core.windows.net/%24web/2026-08-13/dataset-links.csv'
        $try += 'https://minedbuildings.z5.web.core.windows.net/global-buildings/dataset-links.csv'
    }
    $csv = Join-Path $out 'dataset-links.csv'; $rows = @()
    foreach ($u in ($try | Select-Object -Unique)) {
        try {
            Invoke-WebRequest -UseBasicParsing $u -OutFile $csv
            $rows = @(Import-Csv $csv | Where-Object { $tiles -contains $_.QuadKey.Trim().PadLeft(9, '0') })
            if ($rows.Count) { break }
        } catch { Write-Host "   (not available: $u)" }
    }
    if (-not $rows.Count) { throw 'The list has no file for Hpa-An.' }
    $w = New-Object IO.StreamWriter((Join-Path $out 'buildings.geojsonl'), $false); $sum = 0; $n = 0
    try {
        foreach ($r in $rows) {
            $n++; $gz = Join-Path $out "part$n.csv.gz"
            Write-Host "   Downloading file $n of $($rows.Count) ($($r.Size))..."
            Invoke-WebRequest -UseBasicParsing $r.Url -OutFile $gz
            $c = [HpaanCut]::Cut($gz, $w); $sum += $c[1]; Remove-Item $gz
        }
    } finally { $w.Close() }
    Remove-Item $csv
    Write-Host "   $sum real buildings found around Hpa-An."
    if ($sum -lt 1000) { $ok = $false }
} catch { $ok = $false; Write-Host "   PROBLEM with the buildings: $($_.Exception.Message)" }

try {
    Write-Host '2 of 2: trees. This file is large, please wait...'
    Invoke-WebRequest -UseBasicParsing $Cover -OutFile (Join-Path $out 'landcover.tif')
    Write-Host ('   Tree map saved ({0:N0} MB).' -f ((Get-Item (Join-Path $out 'landcover.tif')).Length / 1MB))
} catch { $ok = $false; Write-Host "   PROBLEM with the trees: $($_.Exception.Message)" }

if ($ok) { Write-Host 'Done. Tell Claude: done' } else { Write-Host 'Something is missing. Copy the text above and send it to Claude.' }
