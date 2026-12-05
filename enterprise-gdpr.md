---
title: Sharplight Server and the GDPR
lead: >-
  Sharplight Server runs on your machines, so you stay in control of the personal data your staff put into it. This page
  sums up what the product stores, what it sends where, and which GDPR duties it helps you meet.
description: >-
  Data protection with Sharplight Server: you are the controller, nothing goes to the vendor, where personal data lives,
  data subject rights and retention in the product, security measures (Art. 32) and what the operator does.
permalink: /enterprise/gdpr/
status: Early access
---

This is product information, not legal advice. It describes the current Sharplight Server release; your data protection
officer or counsel decides how it fits your processing.

## Roles

- **You are the controller.** Sharplight Server runs on your servers. Prompts, documents, answers and user accounts stay
  in your PostgreSQL database and on your nodes. The models run inside the server; no external AI provider is involved.
- **Infernity is not a processor** when you run Server on your premises without giving us access. Nothing is sent to us.
- **We become a processor only with access to personal data**, for example in a remote support session or when you send
  us database dumps or logs. Support with such access is covered by a data processing agreement. The diagnostics bundle
  you can send us holds no prompts, answers or database content and masks secrets, but its log lines can contain user
  names and client IP addresses.

## No data to the vendor

- **No telemetry**, no crash reports and no update check.
- **The license is a signed file checked offline.** It holds your organization's name and the licensed limits, no personal
  data. License use (users, nodes, GPUs) is counted locally and never reported to us.
- **Metrics and traces (OpenTelemetry) are off** until you configure your own collector. They carry no content and no
  tenant labels.
- **Model feed and database download:** installing a model from the signed model feed, or the embedded PostgreSQL on a
  single machine, is a plain download that shows the server's IP address and nothing about your users. A local mirror or
  a file-based feed avoids even that.

## Where personal data lives

| Data | What | Kept until |
|---|---|---|
| User accounts | user name, display name, e-mail, password hash, second-factor secret, last sign-in; identities and groups at an external provider | the user is erased |
| Sessions | client IP address, browser, times | one day after they expire, or erasure |
| API keys | owner, name, last use; the secret only as a hash | revoked or expired keys stay until the user is erased |
| Audit log | who did what, from which address | the account's audit retention (at most 13 months by default) |
| Chat | everything users write and upload, the answers, tool calls and their results | the space's retention, otherwise until the owner deletes them, or erasure |
| Tool connections | users' sign-in tokens at MCP servers, encrypted | disconnect or erasure |
| Usage | user and API key per request and per hour, token counts, no content | 30 days per request, 25 months as hourly totals |
| Saved voices | voices made from a reference recording | deleted by space administrators, or with the space |
| Server log | user and provider names in warnings, client addresses when requests are throttled; no prompts or answers | your log rotation |

The OpenAI- and Anthropic-compatible APIs store no content, only usage records. Only the chat in the browser keeps
prompts and answers.

## Data subject rights in the product

| Right | How |
|---|---|
| Information (Art. 13/14) | your privacy notice to your users; the chat tells users when administrators may export conversation content |
| Access and portability (Art. 15/20) | each user exports their conversations as Markdown or JSON; administrators export the audit log filtered by user |
| Rectification (Art. 16) | users from an external directory are updated at sign-in and directory sync; administrators edit local users |
| Erasure (Art. 17) | **Erase user** in the console or the API |
| Restriction (Art. 18) | disable the user: sign-in, sessions and API keys stop at once, the data stays |
| Objection (Art. 21) | the product does no profiling and no marketing processing |

**Erase user** first disables the user and ends their sessions, then deletes their conversations with all messages,
attachments and tool calls, their tool connections, sessions, API keys, roles, external identities and recovery codes,
and the account itself. The erasure is recorded in the audit log and can safely be repeated if it is interrupted. Audit
and usage records keep only the user's id, which no longer resolves to a name, and end with their retention. Backups and
the server log keep the user until they rotate. Saved voices belong to a space, not a person; space administrators delete
them.

## Privacy by default

- Conversations are private to their owner. Database row-level security hides them from everyone else, administrators
  included.
- Administrators see a space's conversation content only after a switch for that space is turned on; users are told, and
  every export is audited.
- Prompts, answers, tool arguments and tool results are never written to the server log or the audit log.
- The web console sets only strictly necessary cookies, keeps only the theme and accent colour in the browser's storage, and loads no
  third-party scripts, fonts or images. No cookie banner is needed.

## Retention controls

| Data | Default | Set by |
|---|---|---|
| Conversations | until the owner deletes them | space administrators: days after the last message |
| Sessions | one day after they expire | session lifetime settings |
| Audit log | 13 months | per account, up to the cluster's maximum |
| Usage | 30 days per request, 25 months hourly totals | fixed |
| Backups and logs | yours | you |

## Security of processing (Art. 32)

| Measure | In the product |
|---|---|
| Transport | HTTPS on the public listener with your certificate; mutual TLS 1.2/1.3 between nodes; verified TLS to PostgreSQL available |
| Sign-in | PBKDF2 password hashes with a 12-character minimum, lockout and per-address throttling, TOTP second factor with one-time recovery codes; Active Directory / LDAP, Kerberos, OpenID Connect, SAML |
| Sessions | stored on the server, revocable at once on every node; 8 hours sliding, 7 days at most |
| Authorization and isolation | roles per cluster, account and space; PostgreSQL row-level security on every tenant- or owner-scoped table; API keys bound to one space |
| Secrets | cluster master key (AES-256-GCM, a derived key per purpose, rotation); tool and MCP secrets and second-factor secrets are encrypted |
| Accountability | append-only audit log of sign-ins, administration, exports, erasures and retention purges, exportable as CSV or JSON lines |
| Outbound traffic | only through the egress policy: allow lists, no redirects, the resolved address is checked |
| Availability | a cluster of equal nodes with failover |

## What you do as the operator

- **Encrypt the disks** of PostgreSQL, the file store and the model store. Server has no encryption at rest of its own.
- **Keep backups** (and a separate copy of the cluster master key) with a retention that matches what you promise for
  erasure.
- **Inform your users** in a privacy notice, name the legal basis and record the processing (Art. 30). A data protection
  impact assessment is advisable when chat content is exported for compliance or tools reach third parties.
- **Set the retention:** a chat retention per space, and review the audit retention per account.
- **Control tools and MCP servers.** They receive the arguments the model produces, which can contain prompt content.
  They are reached only through the space's egress rules, and a tool can ask the user before every call. Restrict the
  allowed hosts and decide which tools may run without asking.
- **Choose your identity provider.** With an external provider such as Microsoft Entra ID or Google, sign-in data flows
  as with any single sign-on; the provider and its region are your choice. Remove a person there too when you erase them,
  or the next sign-in creates a new account.
- **Answer requests** with Erase user, the conversation exports and the audit log export.

## Contracts

A **data processing agreement** and an annex of **technical and organizational measures** are available on request, for
support cases where we get access to personal data. [Write to us](mailto:{{ site.contact_email }}?subject=Sharplight%20Server%20GDPR)
for them or for any question your data protection officer has. Back to [Sharplight Server]({{ '/enterprise/' | relative_url }}).
