# Data Governance & Compliance

**Data governance:** principles, practices, and processes that keep data **secure**, **private**, and **accurate** through its life cycle. A governance framework covers the whole data management process: technology, databases, and data models.

**Compliance:** the processes an organization follows to meet regulations and operate legally and ethically. It needs controls, checks, and a **verifiable audit trail**. It is an **ongoing** effort that combines people, process, and technology.

---

## What regulations protect

**Personal and sensitive data:** data that can identify a person, or that could cause harm if misused (e.g. race, sexual orientation, genetic information).

| Regulation | Scope | Focus |
|---|---|---|
| **GDPR** | European Union | Personal data and privacy of EU citizens in transactions within EU member states |
| **CCPA** | California, US | Customer data protection (US states set their own rules) |
| **HIPAA** | Healthcare | Collection and disclosure of protected health information |
| **PCI DSS** | Retail | Credit card data |
| **SOX** | Finance | Handling and reporting of financial information |

**Consequences of non-compliance:** financial penalties, damage to public perception, and loss of trust from clients and partners.

**Governance principle:** be clear about the **purpose** of data, and be **transparent** at every step of the life cycle.

---

## Life cycle checklist

Each stage needs decisions and an auditable record.

| Stage | Decide |
|---|---|
| **Acquisition** | What to collect. The legal basis (contract or consent). The intended use, published in a privacy policy. The minimum data needed (e.g. is an email enough, or are phone and pincode needed too?) |
| **Processing** | How personal data is processed, and its legal basis |
| **Storage** | Where data is stored, and the measures against internal and external breaches |
| **Sharing** | Which third-party vendors can access data, and how to hold them contractually to the same rules |
| **Retention and disposal** | How long data is kept, how it is deleted, and how deletion reaches all locations, including third parties |

**Audit trail:** keep records of acquisition, processing, storage, access, retention, and deletion.

---

## Controls in tools and platforms

| Control | What it does |
|---|---|
| **Authentication and access control** | Layered login (passwords, tokens, biometrics). Access by role and group, down to tables, rows, or columns. See `data-security.md` |
| **Encryption** | Converts data to a coded form that only a secure key can read. Covers data at rest and in transit. See `data-security.md` |
| **Data masking** | Hides data in the display layer without changing stored data (e.g. showing symbols for characters). Anonymizes data for downstream use |
| **Pseudonymization** | Replaces personal identifiers with artificial ones, so a data set cannot be traced to a person (e.g. a random name from a list) |
| **Hosting** | On-premise or cloud options that meet rules for international data transfer |
| **Monitoring and alerting** | Tracks security events and keeps detailed audit reports. Alerts fire as breaches happen, with urgency set in advance |
| **Data erasure** | Permanently overwrites data so it cannot be recovered. Plain deletion can still be undone |

---

**See also:** `data-security.md` (security levels and CIA triad), `data-repositories.md` (privacy in store design).
