param(
  [Parameter(Mandatory=$true)][string]$SqlFile,
  [string[]]$ConnectorJars=@()
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$flinkHome=Join-Path $root '.tools\flink-1.20.1'
$native=Join-Path $root '.tools\native-flink'
$conf=Join-Path $native 'conf'
$javaDir=Get-ChildItem (Join-Path $root '.tools') -Directory -Filter 'jdk-17*' | Select-Object -First 1
if(!$javaDir){throw 'Project-local JDK 17 unavailable'}
$java=Join-Path $javaDir.FullName 'bin\java.exe'
$cp=(Join-Path $flinkHome 'lib\*')+';'+(Join-Path $flinkHome 'opt\flink-sql-client-1.20.1.jar')+';'+(Join-Path $flinkHome 'opt\flink-sql-gateway-1.20.1.jar')+';'+(Join-Path $flinkHome 'opt\flink-python-1.20.1.jar')+';'+$conf
$opts=([string](Get-Content (Join-Path $conf 'config.yaml') | Where-Object {$_ -match '^      all:'}) -replace '^      all: ','').Split(' ')
$env:FLINK_HOME=$flinkHome
$env:FLINK_CONF_DIR=$conf
$checkpoint=Join-Path $native 'checkpoints'
New-Item -ItemType Directory -Force $checkpoint | Out-Null
$uri=([uri]$checkpoint).AbsoluteUri
$sql=Join-Path $native ((Split-Path $SqlFile -Leaf)+'.native.sql')
$source=(Get-Content -LiteralPath (Join-Path $root $SqlFile) -Raw).Replace('kafka:29092','127.0.0.1:19092').Replace("'hostname'='postgres'", "'hostname'='127.0.0.1'").Replace("'port'='5432'","'port'='15432'")
[IO.File]::WriteAllText($sql,"SET 'state.checkpoints.dir' = '$uri';`n"+$source)
$jarArgs=@()
foreach($jar in $ConnectorJars){
  $jarArgs+=@('-j',(Resolve-Path -LiteralPath (Join-Path $root $jar)).Path)
}
& $java '-Xmx768m' @opts -cp $cp org.apache.flink.table.client.SqlClient embedded '-Dexecution.target=remote' '-Drest.address=127.0.0.1' '-Drest.port=18081' @jarArgs -f $sql
if($LASTEXITCODE -ne 0){throw 'SQL submission failed'}
