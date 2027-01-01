---
documento: API Watchlist
fuente: runbook
origen: https://raw.githubusercontent.com/easttimor/aws-incident-response/954ded8f1162ffb2ca3947bc441d5e5f9376e93a/README.md
licencia: MIT
---

# API Watchlist
> these are better suited for event driven alerting, and that's what the Terraform in this repo aims to provide.

## IAM
### Root Credential Use
* Technique: T1078 Valid Accounts
* Tactic:
  * TA0001 Initial Access
  * TA0003 Persistence
* GuardDuty:
  * Policy:IAMUser/RootCredentialUsage

All Root account events

```
select * 
from cloudtrail_000000000000
where year = '####' and month = '##' 
and useridentity.type = 'Root'
```

Only ConsoleLogin event from Root

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' 
and eventname = 'ConsoleLogin'
and useridentity.type = 'Root'
```

### Remove MFA from an IAM User
While IAM Policy may still include a condiion that requires MFA, removing MFA from an IAM User enables a pivot to that principal.

* Technique: T1531 Account Access Removal

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' 
and eventname IN ('DeactivateMFADevice', 'DeleteVirtualMFADevice')
```

### All IAM Changes
* GuardDuty
  * Persistence:IAMUser/UserPermissions

The IAM API has numerous actions for establishing persistence and expanding permissions. The following query removes read only actions.
```
select useridentity.principalid, eventname, count(*) as total
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventsource = 'iam.amazonaws.com'
and eventname not like 'Get%' 
and eventname not like 'List%'
and eventname not like 'Generate%'
group by useridentity.principalid, eventname
order by total desc
```

### Creation of IAM Principals
```
select useridentity.principalid, eventname, count(*) as total
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventsource = 'iam.amazonaws.com'
and evenname in ('CreateUser','CreateRole','CreateServiceLinkedRole')
```

### Privilege Escalation: IAM Policy
IAM Policy updates used to expand permissions of associated principals (IAM Users, IAM Roles).

* RhinoSec
  * (1) Creating a new policy version
  * (2) Setting the default policy version to an existing version

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventName IN ('CreatePolicyVersion','SetDefaultPolicyVersion')
order by eventtime desc
```

### Add/Update Credentials
* RhinoSec:
  * (4) Creating a new user access key
  * (5) Creating a new login profile
  * (6) Updating an existing login profile
* Pacu:
  * ```iam__backdoor_users_keys```
  * ```iam__backdoor_users_password```

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventName IN ('CreateAccessKey', 'UpdateAccessKey',
'CreateLoginProfile','UpdateLoginProfile',
'CreateVirtualMFADevice','DeactivateMFADevice','DeleteVirtualMFADevice','EnableMFADevice'
'CreateServiceSpecificCredential','UpdateServiceSpecificCredential',
'ResetServiceSpecificSredential','DeleteServiceSpecificCredential',
'UploadServerCertificate','DeleteServerCertificate',
'UploadSigningCertificate','UpdateSigningCertificate','DeleteSigningCertificate',
'UploadSSHPublicKey','UpdateSSHPublicKey','DeleteSSHPublicKey'
)
order by eventtime desc
```

### Privilege Escalation: Adding permissions
Permission expansion may include disassociating a principal from an IAM Policy due to the removal of explicit Deny effects.
* Technique:
  * T1098 Account Manipulation
* Tactic:
  * TA0003 Persistence
  * TA0006 Account Manipulation
* RhinoSec:
  * (7) Attaching a policy to a user
  * (8) Attaching a policy to a group
  * (9) Attaching a policy to a role
  * (10) Creating/updating an inline policy for a user
  * (11) Creating/updating an inline policy for a group
  * (12) Creating/updating an inline policy for a role
  * (13) Adding a user to a group

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventSource = 'iam.amazonaws.com' 
and eventName IN ('AttachUserPolicy', 'DetachUserPolicy',
'AttachRolePolicy', 'DetachRolePolicy',
'PutUserPolicy','PutGroupPolicy','PutRolePolicy',
'DeleteUserPolicy','DeleteGroupPolicy','DeleteRolePolicy',
'DeleteRolePermissionsBoundary')
order by eventtime desc
```

### Privilege Escalation: Expand Access to an IAM Role
* RhinoSec
  * (14) Updating the AssumeRolePolicyDocument of a role
* Pacu
  * ```iam__backdoor_assume_role```

> Updating a trust policy (`UpdateAssumerolePolicy`) allows a service, local account principal, or external account to assume the associate IAM Role and its permissions.

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventSource = 'iam.amazonaws.com' 
and eventName IN ('UpdateAssumeRolePolicy')
order by eventtime desc
```
Action | Impact
------------ | -------------
UpdateAssumeRolePolicy | Persistence / Privilege escalation allowing an IAM User to assume an IAM Role and its associated permissions

### Modify Federated Access
* Tactics
  * TA0001 Initial Access
  * TA0003 Persistence
* Techniques
  * T1098 Account Manipulation
  * T1199 Trusted Relationship

> Adding a new identity provider (`CreateSAMLProvider`)  also requires adding or updating an IAM's Role's trust policy.

> Updating the metadata (`UpdateSAMLProvider`) for a SAML IdP would hijack an existing trusted relationship, but break existing federated access.

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventName IN ('CreateSAMLProvider','UpdateSAMLProvider','DeleteSAMLProvider',
'CreateOpenIDConnectProvider','DeleteOpenIDConnectProvider','UpdateOpenIDConnectProviderThumbprint',
'AddClientIDToOpenIDConnectProvider','RemoveClientIDFromOpenIDConnectProvider')
order by eventtime desc
```

## S3
* Tactics
  * TA0005 Defense Evasion
  * TA0010 Exfiltration
  * TA0006 Credential Access
* Techniques
  * T1029 Scheduled Transfer
  * T1537 Transfer Data to Cloud Account
  * T1081 Credentials in Files
* GuardDuty
  * Stealth:S3/ServerAccessLoggingDisabled

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname in ('DeleteBucket','DeleteBucketPolicy',
'PutBucketAcl','PutBucketCORS','PutBucketPolicy','PutReplicationConfiguration',
'PutBucketLogging','PutEncryptionConfiguration','PutLifecycleConfiguration','PutObjectAcl',
'RestoreObject')
order by eventtime desc
```

> For object access logging suppression, in addition to `s3:PutBucketLogging` see also `cloudtrail:PutEventSelectors` for logging configuration of data events.

Action | Impact
------------ | -------------
DeleteBucket | Stealth, if bucket contains logs
DeleteBucketPolicy | Expand access if explicit denies are removed
PutBucketAcl | Expand access (exfil, pivot)
PutBucketCORS | Potential for data exfiltration
PutBucketPolicy | Expand access to bucket
PutReplicationConfiguration | Expand access if target bucket is less restrictive, exfil data
PutBucketLogging | Stealth, disable logging
PutEncryptionConfiguration | Disable encryption, exfil cleartext data
PutLifecycleConfiguration | Exfil data if lifecycle rule incluces a more permissive target
PutObjectAcl | Expand access to object
RestoreObject | Access an archived object

## EC2

### General
* Tactics
  * TA0010 Exfiltration
  * TA0003 Persistence
* Technique
  * T1108 Redundant Access

Action | Impact
------------ | -------------
GetPasswordData | Credential access
ModifyImageAttribute | Exfiltration
ModifySnapshotAttribute | Exfiltration

### EBS Encryption Account-wide Setting
* Technique
  * T1492 Stored Data Manipulation
  * T1486 Data Encrypted for Impact
* Tactic
  * TA0040 Impact

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventsource = 'ec2.amazonaws.com'
and eventname IN ('EnableEbsEncryptionByDefault','DisableEbsEncryptionByDefault')
```

### Share EBS Snapshot
* Tactics
  * TA0010 Exfiltration
* Techniques
  * T1537 Transfer Data to Cloud Account

> ```--user-ids 000000000000``` is used to share with an external account

> ```--group-names all``` is used to share publicly

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventsource = 'ec2.amazonaws.com'
and eventname = 'ModifySnapshotAttribute'
```

### Modify UserData
* Technique
  * T1108 Redundant Access
  * T1089 Disabling Security Tools
  * T1496 Resource Hijacking
* Tactic
  * TA0003 Persistence
  * TA0005 Defensive Evasion
* General
  * Tampering / Defacement
  * Data exfiltration
  * Secrets collection
  * Pivot from trusted access

> An EC2 instance will execute UserData with root-level permissions on start/re-start. The instance must be in a stopped state to configure the userdata update.

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname = 'ModifyInstanceAttribute'
and requestParameters like '%userData%'
```

### Network Access
* Technique
  * T1108 Redundant Access
  * T1089 Disabling Security Tools
* Tactic
  * TA0003 Persistence
  * TA0005 Defensive Evasion

Network Access Control List (NACL) configuration

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname IN (
   'CreateNetworkAcl',
   'CreateNetworkAclEntry',
   'DeleteNetworkAcl',
   'DeleteNetworkAclEncry'
   )
order by eventtime desc
```

Security group configuration

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname IN (
   'AuthorizeSecurityGroupIngress',
   'AuthorizeSecurityGroupEgress'
   'CreateSecurityGroup',
   'ModifyInstanceAttribute'
   )
order by eventtime desc
```

Action | Impact
------------ | -------------
AuthorizeSecurityGroupIngress | expand EC2 isntance inbound traffic permissions (persistance, exfil, or exploit)
AuthorizeSecurityGroupEgress | expand EC2 instance initiated outbound traffic permissions (exfil data or pivot)
CreateSecurityGroup | supports ingress/egress permissions for any associated EC2 instance
ModifyInstanceAttribute | in this context, may be used to attach a security group to an EC2 instance network interface

### Traffic Mirroring
Traffic Mirroring is a full packet capture (pcap) capability that may be used by an adversary to exfil secrets and sensitive data from unencrypted internal traffic. Within a VPC a traffic mirroring `session` is established with collection `filter` `rules` that identify what traffic to collect and forward to a `target`.

> https://docs.aws.amazon.com/vpc/latest/mirroring/what-is-traffic-mirroring.html
> https://docs.aws.amazon.com/vpc/latest/mirroring/traffic-mirroring-filters.html
```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname IN (
    'CreateTrafficMirrorFilter',
    'CreateTrafficMirrorFilterRule',
    'CreateTrafficMirrorSession',
    'CreateTrafficMirrorTarget'
    )
```

Action | Impact
------------ | -------------
CreateTrafficMirrorFilter | expand EC2 isntance inbound traffic permissions (persistance, exfil, or exploit)
CreateTrafficMirrorFilterRule | configures the traffic to capture rules applied to a filter
CreateTrafficMirrorSession | establishes a packet capture session
CreateTrafficMirrorTarget | forwards captures traffic to an adversary controlled resource

### Network Routing

> Actions in this category have a high degree of legitimate use and are most helpful when correlated with other IoCs

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname IN (
    'CreateRoute',
    'CreateRouteTable',
    'DeleteRouteTable',
    'DeleteRoute',
    'DisassociateRouteTable',
    'ReplaceRoute',
    'ReplaceRouteTableAssociation' 
    )
order by eventtime desc
```

Action | Impact
------------ | -------------
CreateRoute | adds a new route (reroute/hijack traffic)
CreateRouteTable | adds a new route table (reroute/hijack traffic)
DeleteRouteTable | remove existing routing
DeleteRoute |  remove existing routing
DisassociateRouteTable | remove existing routing
ReplaceRoute | re-route existing traffic flow (hijack)
ReplaceRouteTableAssociation | re-route traffic (reroute/hijack traffic)

> The following events are less common than routing changes above, but should be correlated with other IoCs

> These events are high impact to a VPC's ingress/egress traffic flow

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname IN (
    'CreateCustomerGateway',
    'DeleteCustomerGateway',
    'AttachInternetGateway',
    'CreateInternetGateway',
    'DeleteInternetGateway',
    'DetachInternetGateway'
)
order by eventtime desc
```

## Lambda
No API event in isolation should be concerning, so the importance of establishing context around Lambda service events is critical. Attackers may use existing Lambda functions to inherit elevated permissions as a pivot, for establishing persistence, or for accessing data. The actions indicated in this section are the most important to look for, but are by no means the only Lambda actions to care about in incident response.

* Technique
  * T1108 Redundant Access
  * T1089 Disabling Security Tools
  * T1496 Resource Hijacking
* Tactic
  * TA0003 Persistence
  * TA0005 Defensive Evasion
* RhinoSec
  * (15) Passing a role to a new Lambda function, then invoking it
  * (17) Updating the code of an existing Lambda function
* General
  * Tampering / Defacement
  * Data exfiltration
  * Secrets collection
  * Pivot from trusted access

Action | Impact
------------ | -------------
AddLayerVersionPermission | increase permissions for lambda:InvokeFunction (e.g. external account)
AddPermission | increase permissions for lambda:InvokeFunction (e.g. external account)
PublishLayerVersion | rogue update of function code
PublishVersion | rogue update of function code
UpdateFunctionCode | rogue update of function code

## Disruption and Evasion

### CloudTrail
* Technique
  * T1089 Disabling Security Tools
* Tactic
  * TA0005 Defensive Evasion
* GuardDuty Findings:
  * Stealth:IAMUser/CloudTrailLoggingDisabled
  * Stealth:IAMUser/LoggingConfigurationModified
* Pacu:
  * ```detection__disruption``` - `DeleteTrail` (del), `StopLogging` (dis), UpdateTrail (min)

#### CloudTrail Disruption
```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname IN ('DeleteTrail','StopLogging','UpdateTrail',
'PutEventSelectors')
```

Action | Impact
------------ | -------------
DeleteTrail | disrupt recording
StopLogging | disrupt recording and delivery
UpdateTrail | disrupt log delivery, minify * --no-include-global-service-events * --no-is-multi-region-trail * --no-enable-log-file-validation
PutEventSelectors | disrupt data events for S3 and/or Lambda

To-do:
- [ ] bucket deletion
- [ ] bucket object deletion
- [ ] bucket tampering

### Config

#### Disrupt Config Recording, Evaluation, and Remediation
* Technique
  * T1089 Disabling Security Tools
* Tactic
  * TA0005 Defensive Evasion
* Pacu
  * ```detection__disruption``` | `DeleteConfigurationRecorder` (del), `StopConfigurationRecorder` (dis)

> CloudTrail may still log resource configuration actions
> Goals here are to prevent resource configuration history (for forensics), non-compliance detection, and remediation
> Offensive capability may be introduced through Systems Manager Automation as remediation action

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventsource = 'config.amazonaws.com'
and eventname IN ('DeleteConfigRule','DeleteOrganizationConfigRule',
'DeleteConfigurationAggregator','DeleteConfigurationRecorder',
'DeleteConformancePack','DeleteOrganizationConformancePack',
'DeleteDeliveryChannel','PutDeliveryChannel',
'DeleteRemediationConfiguration','DeleteRetentionConfiguration',
'PutConfigRule', 'PutConfigurationAggregator','PutConformancePack',
'PutOrganizationConfigRule','PutOrganizationConformancePack',
'PutRemediationConfigurations','PutRemediationExceptions',
'PutRetentionConfiguration',
'StopConfigurationRecorder')
```

Action | Impact
------------ | -------------
DeleteConfigRule | Update to not detect non-compliant resources configurations
DeleteConfigurationAggregator | Update to not detect non-compliant resources configurations
DeleteConfigurationRecorder | Resource configuration changes will no longer be recorded
DeleteConformancePack | Update to not detect non-compliant resources configurations
DeleteDeliveryChannel | Remove Config service settings (s3 bucket, sns topic, delivery frequency). Requires StopConfigurationRecorder
DeleteOrganizationConfigRule | Update to not detect non-compliant resources configurations
DeleteOrganizationConformancePack | Update to not detect non-compliant resources configurations
DeleteRemediationConfiguration | Update to not auto-remediate compromised resource configuration
DeleteRetentionConfiguration | Update to not retain resource configuration history
PutConfigRule | Update to not detect non-compliant resources configurations
PutConfigurationAggregator | Update to not detect non-compliant resources configurations
PutConformancePack | Update to not detect non-compliant resources configurations
PutDeliveryChannel | Update Config service settings (s3 bucket, sns topic, delivery frequency)
PutOrganizationConfigRule | Update to not detect non-compliant resources configurations
PutOrganizationConformancePack | Update to not detect non-compliant resources configurations
PutRemediationConfigurations | Update to not remediate compromised resource configuration, update to execute arbitrary API actions
PutRemediationExceptions | Update to not remediate compromised resource configuration
PutRetentionConfiguration | Update to not retain resource configuration history
StopConfigurationRecorder | resource configuration changes will no longer be recorded

To-do:
- [ ] S3 Bucket disruption
- [ ] Disable stream configuration changes and notifications to an Amazon SNS topic
- [ ] Explain use of AWS Config role for privilege escalation

### GuardDuty
GuardDuty is AWS' managed threat detection services. The service evaluates VPC Flow Logs, CloudTrail, and Route53 query logs using signature and machine learning-backed detection methods. There are numerous methods for bypassing detection both through GuardDuty re-configuration and operating within its blind spots.

#### GuardDuty Disruption
* Technique
  * T1089 Disabling Security Tools
* Tactic
  * TA0005 Defensive Evasion
* Pacu
  * ```guardduty__whitelist_ip``` - UpdateIPSet
  * ```detection__disruption``` - DeleteDetector, UpdateDetector --no-enable

> `Disable GuardDuty` in the Web console translates to the `DeleteDetector` API call and Pacu's `Delete` option

> `Suspend GuardDuty` in the Web console translates to the `UpdateDetector --no-enable` API call and Pacu's `Disable` option

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname IN ('CreateFilter','CreateIPSet','CreateSampleFindings','CreateThreatIntelSet',
'DeleteDetector','DeleteMembers','DeletePublishingDestination','DeleteThreatIntelSet',
'DisassociateFromMasterAccount','DisassociateMembers','StopMonitoringMembers',
'UpdateDetector','UpdateFilter','UpdateIPSet','UpdatePublishingDestination','UpdateThreatIntelSet')
order by eventtime desc
```

Action | Impact
------------ | -------------
CreateFilter | Evate detection. Exempts findings (auto-archive)
CreateIPSet | Evate detection. Exempts a potentially malicious IP as trusted
CreateSampleFindings | Chaos. Flood GuardDuty with sample findings as a diversion
CreateThreatIntelSet | Chaos. Flood GuardDuty with false positives as a diversion
DeleteDetector | Evate detection
DeleteMembers | Evate detection. Master unaware of member findings. Significant impact if event handling for findings is handled only at the master.
DeletePublishingDestination | Disrupt event flow for threat findings
DeleteThreatIntelSet | Custom IP threat list not evaluated
DisassociateFromMasterAccount | Bypass detection. Master unaware of member findings
DisassociateMembers | Evate detection. Master unaware of member findings
StopMonitoringMembers | Master unaware of member findings
UpdateDetector | Evate detection. set -no-enable
UpdateFilter | see CreateFilter
UpdateIPSet | see CreateIPSet
UpdatePublishingDestination | see DeletePublishingDestination
UpdateThreatIntelSet | see DeleteThreatIntelSet

#### GuardDuty Recon
```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname IN ('ListMembers','GetMembers',
'ListDetectors','GetDetector',
'ListFilters','GetFilter',
'ListIPSets','GetIPSet',
'ListThreatIntelSets','GetThreatIntelSet')
order by eventtime desc
```

### IAM Access Analyzer
* Technique
  * T1089 Disabling Security Tools
* Tactic
  * TA0005 Defensive Evasion

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname IN ('CreateArchiveRule','DeleteAnalyzer',
'UpdateArchiveRule','UpdateFindings')
order by eventtime desc
```

> Note: `organizations.amazonaws.com` has an API action for `DeregisterDelegatedAdministrator`

Action | Impact
------------ | -------------
CreateArchiveRule | Evade detection. Auto-archive matched findings
DeleteAnalyzer | Evade detection. Suppress all findings
UpdateArchiveRule | Evade detection. Auto-archive matched findings
UpdateFindings | Evate detection. Archive sepcific findings

### Inspector

> https://docs.aws.amazon.com/IAM/latest/UserGuide/list_amazoninspector.html

> https://docs.aws.amazon.com/cli/latest/reference/inspector/index.html

* Technique
  * T1089 Disabling Security Tools
* Tactic
  * TA0005 Defensive Evasion

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname IN ('DeleteAssessmentRun','DeleteAssessmentTarget',
'DeleteAssessmentTemplate','UnsubscribeFromEvent','UpdateAssessmentTarget')
order by eventtime desc
```

### Macie(2)
> This section applies to the new Macie ```macie2.amazonaws.com``` which is not Macie "classic"

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventname IN ('ArchiveFindings','CreateFindingsFilter',
'DeleteMember','DisassociateFromMasterAccount','DisassociateMember',
'DisableMacie',
'UpdateFindingsFilter','UpdateMacieSession','UpdateMemberSession','DisableOrganizationAdminAccount',
'UpdateClassificationJob','UpdateFindingsFilter')
order by eventtime desc
```
> Note that DeregisterDelegatedAdministrator is an eventsource organizations.amazonaws.com

Action | Impact
------------ | -------------
ArchiveFindings | Bypass detection by retroactively removing findings
CreateFindingsFilter | Bypass detection by setting auto-archive rules (suppress findings)
Organizations:DeregisterDelegatedAdministrator | sever delegated admin account from organization master configuration
DeleteMember | Bypass detection. After disassociation (still enabled, not reported to master), deleting a member disabled Macie for the Member.
DisassociateFromMasterAccount | Bypass detection. Macie is still enabled on member, but findings are not reported to master
DisassociateMember | Bypass detection. Macie is still enabled on member, but findings are not reported to master
DisableMacie | Bypass detection. Disables Macie and deletes Macie resources
UpdateFindingsFilter | Bypass detection by setting auto-archive rules (suppress findings)
UpdateMacieSession | "requestParameters": {"status": "PAUSED"}, Bypass decection by suspending Macie or updating Macie configurations
UpdateMemberSession | "requestParameters": {"status": "PAUSED"}, Bypass detection by suspending Macie or updating Macie configurations
DisableOrganizationAdminAccount | Remove delegated administration account for Macie
UpdateClassificationJob | Bypass detection by removing scanned resources
UpdateFindingsFilter | Bypass detection by suppressing findings

### EC2

#### Disrupt VPC Flow Logs
* Technique
  * T1089 Disabling Security Tools
* Tactic
  * TA0005 Defensive Evasion

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventsource = 'ec2.amazonaws.com'
and eventname = 'DeleteFlowLogs'
```

> Note: GuardDuty, if enabled, monitors VPC Flow Logs independent of logging configuration. This disruptions primarily impacts custom monitoring solutions and 3rd party software.

Action | Impact
------------ | -------------
DeleteFlowLogs | Bypass detection by disabling collection of net flow

### S3
* Tactic
  * TA0009 Collection
  * TA0010 Exfiltration
* Technique
  * T1530 Data from Cloud Storage Object
  * T1029 Scheduled Transfer
  * T1537 Transfer Data to Cloud Account

#### Permissions Update

```
select eventTime, eventSource, eventName, awsRegion, errorCode, errorMessage, userIdentity.arn, sourceIPAddress, requestParameters
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventsource = 's3.amazonaws.com'
and eventname in (
    'PutAccessPointPolicy',
    'PutAccountPublicAccessBlock',
    'PutBucketAcl',
    'PutBucketCORS',
    'PutBucketPolicy',
    'PutBucketPublicAccessBlock',
    'PutObjectAcl'
)
order by eventTime desc
```

API Actions

Action | Type | Impact
------------ | ------------- | -------------
PutAccessPointPolicy | access permissions | expand permissions, data exfil
PutAccountPublicAccessBlock | access permissions |  expand permissions, data exfil
PutBucketAcl | access permissions |  expand permissions, data exfil
PutBucketCORS | access permissions |  expand permissions, data exfil
PutBucketPolicy | access permissions |  expand permissions, data exfil
PutBucketPublicAccessBlock | access permissions |  expand permissions, data exfil
PutObjectAcl | access permissions |  expand permissions, data exfil

#### Data Management

```
select eventTime, eventSource, eventName, awsRegion, errorCode, errorMessage, userIdentity.arn, sourceIPAddress, requestParameters
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventsource = 's3.amazonaws.com'
and eventname in (
    'PutBucketLogging',
    'PutBucketWebsite',
    'PutEncryptionConfiguration',
    'PutLifecycleConfiguration',
    'PutReplicationConfiguration',
    'ReplicateObject',
    'RestoreObject'
)
order by eventTime desc
```

API Actions

Action | Type | Impact
------------ | -------------| -------------
PutBucketLogging | data management | suppress logging
PutBucketWebsite | data management | potential to expose data for exfil
PutEncryptionConfiguration | data management | disable encryption
PutLifecycleConfiguration | data management | transfer objects to an accessible target resource, data exfil
PutReplicationConfiguration | data management | transfer objects to an accessible target resource, data exfil
ReplicateObject | data management | transfer objects to an accessible target resource, data exfil
RestoreObject | data management | access potentially sensitve (deleted/archived) data object, secrets access

### SecurityHub

References:
* https://docs.aws.amazon.com/IAM/latest/UserGuide/list_awssecurityhub.html
* More info: https://aws.amazon.com/security-hub/faqs/

#### Terminology

Term | Description
------------ | -------------
Insight | saved findings filter
Master | designated account for security hub configuration and findings aggregation
Member | account associated with a master for findings forwarding and inheritence of configurations
Standard | collection of controls that may be enabled/disabled
Target | actions in Events

#### API Actions

Action | Type | Impact
------------ | ------------- | -------------
BatchDisableStandards | service | suppression of detection; deletes associated Config Rules
BatchUpdateFindings | finding | suppression of findings
DeleteActionTarget | service | suppression of alerting
DeleteInsight | finding | suppression of existing findings filter
DeleteMembers | service | sever master-member reporting to suppress findings alerting
DisableImportFindingsForProduct | service | suppress findings from source detection product
DisableSecurityHub | service | suppression of detection and alerting
DisassociateFromMasterAccount | service | sever master-member reporting to suppress findings alerting
DisassociateMembers | service | sever master-member reporting to suppress findings alerting
UpdateActionTarget | service | suppression of alerting
UpdateFindings | finding | suppression of existing findings
UpdateInsight | finding | see DeleteInsight
UpdateStandardsControl | service | suppression of findings detection

#### SecurityHub Service Disruption
* Technique
  * T1089 Disabling Security Tools
  * T1054 Indicator Blocking
* Tactic
  * TA0005 Defensive Evasion

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventsource = 'securityhub.amazonaws.com'
and eventname in ('BatchDisableStandards',
'DeleteActionTarget','DeleteMembers',
'DisableImportFindingsForProduct','DisableSecurityHub',
'DisassociateFromMasterAccount','DisassociateMembers',
'UpdateActionTarget','UpdateStandardsControl')
```

#### SecurityHub Findings Disruption
* Technique
  * T1054 Indicator Blocking
* Tactic
  * TA0005 Defensive Evasion

```
select *
from cloudtrail_000000000000
where year = '####' and month = '##' and day = '##'
and eventsource = 'securityhub.amazonaws.com'
and eventname in ('BatchUpdateFindings',
'DeleteInsight',
'UpdateFindings','UpdateInsight')
```

### Web Application Firewall (WAF)
* Technique
  * T1089 Disabling Security Tools
* Tactic
  * TA0005 Defensive Evasion

```
select *
from cloudtrail_000000000000
where (year = '####' and month = '##' and day = '##')
and eventname in ('DeleteFirewallManagerRuleGroups','DeleteIPSet',
'DeleteLoggingConfiguration','DeletePermissionPolicy','DeleteRegexPatternSet',
'DeleteRuleGroup','DeleteWebACL','DisassociateWebACL',
'PutLoggingConfiguration','PutPermissionPolicy',
'UpdateIPSet','UpdateRegexPatternSet','UpdateRuleGroup','UpdateWebACL')
```

Action | Impact
------------ | -------------
DeleteFirewallManagerRuleGroups | rexpand network access; if not managed by Firewall manager
DeleteIPSet | expand network access
DeleteLoggingConfiguration | disrupt logging
DeletePermissionPolicy | expand network access
DeleteRegexPatternSet | expand network access
DeleteRuleGroup | expand network access
DeleteWebACL | expand network access
DisassociateWebACL | expand network access
PutLoggingConfiguration | see DeleteLoggingConfiguration
PutPermissionPolicy | expand network access
UpdateIPSet | expand network access - allow attack network
UpdateRegexPatternSet | expand network access
UpdateRuleGroup | expand network access
UpdateWebACL | expand network access
