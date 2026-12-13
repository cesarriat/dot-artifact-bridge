param([Parameter(Mandatory=$true)][string]$Directory, [switch]$Fresh)
$ErrorActionPreference = 'Stop'
$item = Get-Item -LiteralPath $Directory -Force
if (-not $item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Unsafe installation path' }
$sid = [Security.Principal.WindowsIdentity]::GetCurrent().User
$acl = Get-Acl -LiteralPath $Directory
if ($acl.GetOwner([Security.Principal.SecurityIdentifier]) -ne $sid) { throw 'Choose a directory owned by your account' }
if ($Fresh -and -not (Get-ChildItem -LiteralPath $Directory -Force | Select-Object -First 1)) {
    $acl.SetAccessRuleProtection($true, $false)
    foreach ($rule in @($acl.Access)) { $acl.RemoveAccessRuleSpecific($rule) }
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($sid,'FullControl','ContainerInherit,ObjectInherit','None','Allow'))
    Set-Acl -LiteralPath $Directory -AclObject $acl
}
$acl = Get-Acl -LiteralPath $Directory
$rules = @($acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]))
if (-not $acl.AreAccessRulesProtected -or $rules.Count -ne 1 -or $rules[0].IdentityReference -ne $sid -or
    $rules[0].AccessControlType -ne 'Allow' -or $rules[0].FileSystemRights -ne 'FullControl' -or
    [int]$rules[0].InheritanceFlags -ne 3) { throw 'Private ACL required. Choose a new empty directory.' }
