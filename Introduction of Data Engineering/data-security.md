# Data Security

Enterprise data platforms and repositories need security at **four levels**, across the **data life cycle**.

---

## CIA triad

| Letter | Meaning |
|---|---|
| **C — Confidentiality** | Control unauthorized access |
| **I — Integrity** | Confirm resources are trustworthy and not tampered with |
| **A — Availability** | Authorized users can reach resources when needed |

The CIA triad applies to every level: infrastructure, network, application, and data.

---

## 1. Physical infrastructure

Protects the facilities that house the system. In **cloud**, this extends to the provider’s facilities.

- **Perimeter:** authenticated access; 24/7 surveillance at entry and exit points
- **Power:** multiple feeds from independent utilities; dedicated generators; **UPS** battery backup
- **Climate:** heating and cooling to control temperature and humidity
- **Site choice:** avoid flood plains and earthquake zones; earthquake-resistant building; multi-level **lightning protection** and **earthing**

---

## 2. Network security

Keeps interconnected systems and data safe.

| Control | Purpose |
|---|---|
| **Firewalls** | Block unauthorized access from the internet to private networks |
| **Network access control** | Endpoint security: allow only authorized, compliant devices (e.g. block outdated patches) |
| **Segmentation** | Split the network into **VLANs** or silos by security level |
| **Secure protocols** | Stop attackers from reading data in transit |
| **IDS / IPS** | Intrusion detection and prevention: inspect traffic for attacks and vulnerabilities |

---

## 3. Application security

Protects customer data and keeps apps fast and responsive. Security must be part of the **foundation**, so other apps and services do not add vulnerabilities.

- **Threat modeling:** find weaknesses and attack patterns
- **Secure design:** reduce risk in the architecture
- **Secure coding:** guides and practices that prevent vulnerabilities
- **Security testing:** find and fix issues before deployment; check for known problems

---

## 4. Data security

Data is either **at rest** (stored) or **in transit** (moving between systems, apps, services, or workloads). Protect it in both states.

### Access control

- **Authentication:** verify identity (passwords, tokens, biometrics, or a combination)
- **Authorization:** grant access by **role** and assigned privileges

### Data at rest

Files, objects, and storage: databases, warehouses, tapes, off-site backups, mobile devices.

**Encryption** protects against disclosure, even if the data is lost or intercepted.

### Data in transit (in motion)

Data sent over the internet or between systems.

**Encryption:** **HTTPS**, **SSL**, **TLS**.

---

## Monitoring and response

- Monitor, track, and respond to security violations **in time**.
- Requires **end-to-end visibility** and tools integrated across the enterprise.
- **Security monitoring and intelligence** systems keep a full **audit history** (for triage and compliance) and send **reports and alerts**.

---

## Enterprise security policy

- A **corporate security policy** sets goals for business, IT, and all stakeholders.
- Security combines **people, policy, processes, systems, and tools**.

---

**See also:** `data-repositories.md` → *Designing a data store* (privacy and regulations such as GDPR, CCPA, HIPAA).
