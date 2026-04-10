# PurpleMerit — Smart Collections Release Notes

## Version 4.2.0 | Released: 2026-03-28

### Feature: Smart Collections

Smart Collections is an AI-powered organizational feature that automatically groups, sorts, and surfaces related items across a user's workspace. It uses on-device ML and server-side inference to categorize projects, documents, and tasks based on content similarity, usage patterns, and user-defined rules.

**Target users:** Power users and teams managing 50+ workspace items.

**Rollout:** Phased rollout — currently at 80% of active users (accelerated from original 25% plan due to initial positive reception).

---

### What's New

- Auto-generated collections based on content and activity signals
- Customizable sorting rules per collection
- Cross-device sync for collection state
- Smart suggestions sidebar (AI-powered)
- Batch actions within collections (move, archive, tag)
- New server-side inference engine (replaced legacy system)

---

### Known Issues (as of 2026-04-10)

1. **Critical: Widespread crash on multiple platforms**
   Crash rate has escalated from 0.5% to 8.2% across iOS and Android. Root cause identified as memory leak in the new inference engine. No hotfix deployed yet.

2. **Critical: Data corruption in Smart Collections**
   Reports of files appearing in wrong projects and data loss. Approximately 2% of users affected. Backend data integrity checks were insufficient.

3. **Critical: API latency at 8x baseline**
   P95 latency has increased from ~200ms to 1600ms. The new server-side inference pipeline is overloading database connections under load.

4. **High: Payment processing failures**
   Payment success rate dropped to 89.5%. The payment service shares database connections with the inference engine, causing cascading failures.

5. **High: Enterprise API returning 500 errors**
   Enterprise customers report constant HTTP 500 errors from the Smart Collections API and related endpoints.

6. **Medium: App store rating collapsed**
   Rating dropped from 4.8 to 1.8 stars. Volume of 1-star reviews is the highest ever recorded.

---

### Risk Assessment (Internal)

- **Severity:** CRITICAL — multiple P0 incidents open simultaneously
- **User impact:** All users affected by latency. ~15% experiencing crashes. ~2% data corruption.
- **Revenue risk:** HIGH — payment failures + enterprise churn signals. Two enterprise customers have formally escalated.
- **Reputation risk:** CRITICAL — negative press coverage, social media backlash, app store rating collapse.
- **Rollout recommendation from Engineering:** IMMEDIATE ROLL BACK. Pause was recommended 5 days ago but rollout was increased instead.
