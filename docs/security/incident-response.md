# Incident response outline (bootstrap — not a full IR program)

## Severity
- **S1:** Suspected exfil / phone-home / unsigned update accepted  
- **S2:** Auth bypass / seat token leak  
- **S3:** Availability (gateway down) without data risk  

## Immediate actions (appliance)
1. Preserve audit JSONL and Admin export.  
2. Set network mode airgap; apply egress deny; pull NIC if needed.  
3. Rotate API tokens via Admin/seat reissue.  
4. Do not upload customer source to vendor cloud.  

## Notify
Customer Security champion + AirCode contact in `SECURITY.md` (private advisory).  

## Post-incident
Root cause note; patch/update via signed media; threat-model update if network/auth touched.
