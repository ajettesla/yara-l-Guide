# Labs — Hands-On YARA-L Practice

This directory contains synthetic datasets and lab exercises for practicing YARA-L rule writing. All examples use invented records that you can adapt to your environment.

## Lab 01 — Rule Syntax Fundamentals

Practice writing basic YARA-L rules with synthetic login events.

```yaral
rule Learn_LoginFailure {
  meta:
    author = "Detection Lab"
    description = "Detect login failure events"
    severity = "LOW"

  events:
    $e.metadata.event_type = "USER_LOGIN"
    $e.security_result.action = "FAIL"
    $e.target.user.userid != ""

  match:
    $e

  outcome:
    $account = $e.target.user.userid

  condition:
    $e
}
```

**Expected output:** One detection per failed login event.

---

## Lab 02 — Threshold Detection

Practice threshold-based detection with grouped events.

```yaral
rule Learn_BruteForce {
  meta:
    author = "Detection Lab"
    description = "Detect 5+ login failures from one account/IP in 10 minutes"
    severity = "MEDIUM"

  events:
    $e.metadata.event_type = "USER_LOGIN"
    $e.security_result.action = "FAIL"
    $user = $e.target.user.userid
    $ip = $e.principal.ip
    $user != ""
    $ip != ""

  match:
    $user, $ip over 10m

  outcome:
    $failures = count_distinct($e.metadata.id)

  condition:
    $failures >= 5
}
```

**Expected output:** One detection when 5+ failures occur from the same account/IP within 10 minutes.

---

## Lab 03 — Multi-Event Correlation

Practice detecting event sequences across multiple event types.

```yaral
rule Learn_WriteThenGrant {
  meta:
    author = "Detection Lab"
    description = "Cloud Storage object write followed by viewer grant within 30 minutes"
    severity = "HIGH"

  events:
    $write.metadata.log_type = "GCP_CLOUDAUDIT"
    $write.metadata.product_event_type = "storage.objects.create"
    $write.security_result.action = "ALLOW"
    re.capture($write.target.resource.name, `^(projects/[^/]+/buckets/[^/]+)/objects/.+`) = $bucket_path

    $grant.metadata.log_type = "GCP_CLOUDAUDIT"
    $grant.metadata.product_event_type = "storage.buckets.setIamPolicy"
    $grant.security_result.action = "ALLOW"
    $grant.target.resource.name = $bucket_path
    $bucket_path != ""

  match:
    $bucket_path over 30m after $write

  outcome:
    $object_names = array_distinct($write.target.resource.name)
    $writers = array_distinct($write.principal.user.email_addresses)
    $grantors = array_distinct($grant.principal.user.email_addresses)

  condition:
    $write and $grant
}
```

**Expected output:** One detection when a Cloud Storage object write is followed by a broad viewer grant within 30 minutes on the same bucket.
